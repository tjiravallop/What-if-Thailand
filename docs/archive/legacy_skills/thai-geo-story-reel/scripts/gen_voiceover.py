#!/usr/bin/env python3
"""Single-pass Gemini 2.5 Flash TTS generator with automatic pause-based scene alignment.

Usage:
    GEMINI_API_KEY=... python3 gen_voiceover.py script.json output_dir [--voice Puck]

Where script.json is either a JSON list of scene narration strings, or an object:
    {"voice": "Puck", "style": "...", "scenes": ["...", "..."]}
"""
import argparse
import base64
import json
import os
import re
import subprocess
import wave
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import Request, urlopen

MODEL = "gemini-2.5-flash-preview-tts"
DEFAULT_VOICE = "Puck"
DEFAULT_STYLE = (
    "Read only the following Thai transcript verbatim, in crisp natural Central Thai. "
    "Deliver it as a sharp, charismatic, upbeat young business storyteller explaining a real business breakdown on a short vertical video. "
    "Keep an engaging, confident, friendly conversational energy with clear enunciation on numbers, "
    "steady natural pace (not rushed, not robotic), and one consistent voice throughout. "
    "Pause clearly for about half a second at each blank line between scenes.\n\n"
)


def pause_bounds(path: Path, paragraphs: list[str], duration: float):
    run = subprocess.run(
        [
            "ffmpeg", "-hide_banner", "-i", str(path),
            "-af", "silencedetect=n=-36dB:d=0.16", "-f", "null", "-",
        ],
        text=True, capture_output=True, check=True,
    )
    gaps = [
        (float(e) - float(d), float(e), float(d))
        for e, d in re.findall(
            r"silence_end: ([\d.]+)\s+\|\s+silence_duration: ([\d.]+)",
            run.stderr,
        )
    ]
    merged = []
    for start, end, _ in gaps:
        if merged and start - merged[-1][1] < 0.04:
            merged[-1] = (merged[-1][0], end)
        else:
            merged.append((start, end))

    active_start = next((end for start, end in merged if start < 0.04), 0.0)
    active_end = next((start for start, end in reversed(merged) if end > duration - 0.08), duration)

    if len(paragraphs) == 1:
        return active_start, active_end, []

    internal = [
        (0.5 * (start + end), end - start)
        for start, end in merged
        if start > active_start + 1.0 and end < active_end - 1.0
    ]
    total_chars = sum(len(p) for p in paragraphs)
    expected = [
        active_start + (active_end - active_start) * sum(len(p) for p in paragraphs[:i]) / total_chars
        for i in range(1, len(paragraphs))
    ]
    tolerance = max(3.5, (active_end - active_start) * 0.12)
    paths = {active_start: (0.0, [])}
    for pos in expected:
        next_paths = {}
        for t, gap in internal:
            if abs(t - pos) >= tolerance:
                continue
            for prev, (score, cuts) in paths.items():
                if t - prev <= 1.8:
                    continue
                cand = (score + abs(t - pos) * 0.45 - min(gap, 1.5) * 1.2, [*cuts, t])
                if t not in next_paths or cand[0] < next_paths[t][0]:
                    next_paths[t] = cand
        paths = next_paths

    finished = [res for t, res in paths.items() if active_end - t > 1.8]
    if not finished:
        raise RuntimeError("Could not align scene pauses cleanly from recorded speech")
    return active_start, active_end, min(finished)[1]


def main():
    parser = argparse.ArgumentParser(description="Synthesize single-pass Gemini 2.5 Flash TTS voiceover.")
    parser.add_argument("script", type=Path, help="Path to JSON scene script")
    parser.add_argument("out_dir", type=Path, help="Output directory for voiceover.wav and marks JSON")
    parser.add_argument("--voice", default=None, help="Override Gemini prebuilt voice name (default: Puck)")
    args = parser.parse_args()

    key = os.environ.get("GEMINI_API_KEY")
    if not key:
        raise SystemExit("GEMINI_API_KEY environment variable is required")

    data = json.loads(args.script.read_text(encoding="utf-8"))
    if isinstance(data, list):
        scenes = data
        voice = args.voice or DEFAULT_VOICE
        style = DEFAULT_STYLE
    else:
        scenes = data["scenes"]
        voice = args.voice or data.get("voice", DEFAULT_VOICE)
        style = data.get("style", DEFAULT_STYLE)

    if not scenes or not all(isinstance(s, str) and s.strip() for s in scenes):
        raise SystemExit("Script must contain a non-empty list of scene narration strings")

    args.out_dir.mkdir(parents=True, exist_ok=True)
    endpoint = f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent"
    payload = {
        "contents": [{"parts": [{"text": style + "\n\n".join(scenes)}]}],
        "generationConfig": {
            "responseModalities": ["AUDIO"],
            "speechConfig": {
                "voiceConfig": {"prebuiltVoiceConfig": {"voiceName": voice}}
            },
        },
    }
    req = Request(
        endpoint,
        data=json.dumps(payload).encode(),
        headers={"Content-Type": "application/json", "x-goog-api-key": key},
    )
    try:
        with urlopen(req, timeout=120) as resp:
            result = json.load(resp)
    except HTTPError as err:
        raise SystemExit(f"Gemini TTS HTTP {err.code}: {err.read().decode(errors='ignore')[:300]}")

    parts = result["candidates"][0]["content"]["parts"]
    inline = next(p["inlineData"] for p in parts if p.get("inlineData", {}).get("data"))
    pcm = base64.b64decode(inline["data"])
    mime = inline.get("mimeType", "")
    rate = int(re.search(r"rate=(\d+)", mime).group(1)) if "rate=" in mime else 24000

    raw = args.out_dir / "voiceover-raw.wav"
    with wave.open(str(raw), "wb") as wav:
        wav.setparams((1, 2, rate, 0, "NONE", "not compressed"))
        wav.writeframes(pcm)

    duration = len(pcm) / (2 * rate)
    start, end, cuts = pause_bounds(raw, scenes, duration)
    lead = max(0.0, start - 0.12)
    tail = min(duration, end + 0.35)

    dest = args.out_dir / "voiceover.wav"
    subprocess.run(
        [
            "ffmpeg", "-v", "error", "-y",
            "-ss", f"{lead:.3f}", "-to", f"{tail:.3f}",
            "-i", str(raw),
            "-af", "highpass=f=85,equalizer=f=3200:width_type=o:width=1.2:g=2.2,loudnorm=I=-15:TP=-1.5:LRA=8",
            "-ar", "48000", "-ac", "2",
            str(dest),
        ],
        check=True,
    )

    final_dur = float(
        subprocess.check_output(
            ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(dest)],
            text=True,
        ).strip()
    )
    marks = [0.0, *[round(t - lead, 3) for t in cuts], round(final_dur, 3)]
    meta = {
        "voice": voice,
        "model": MODEL,
        "duration": round(final_dur, 3),
        "marks": marks,
        "scenes": scenes,
    }
    (args.out_dir / "voiceover.marks.json").write_text(
        json.dumps(meta, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps(meta, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
