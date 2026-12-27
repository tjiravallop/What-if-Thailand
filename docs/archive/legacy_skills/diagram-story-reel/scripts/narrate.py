"""Generate and time one continuous Gemini 2.5 Flash TTS narration."""
import argparse
import base64
import json
import os
from pathlib import Path
import re
import subprocess
from urllib.error import HTTPError
from urllib.request import Request, urlopen
import wave

MODEL = "gemini-2.5-flash-preview-tts"
VOICE = "Kore"
STYLE = (
    "Read only the Thai transcript, verbatim, in natural Central Thai. "
    "Tell it like a quiet short film set on a rainy night. Start with restrained tension, "
    "use small pauses to let the images breathe, and end with a subtle sense of relief. "
    "No announcer voice. Keep one voice and a natural, steady pace throughout. "
    "Pause clearly at each blank line.\n\n"
)


def pause_bounds(path, paragraphs, duration):
    max_take = max(30, sum(map(len, paragraphs)) * .17 + 7)
    if not 4 <= duration <= max_take:
        raise RuntimeError("ความยาวเสียงพากย์ผิดปกติ")
    # Score pauses against the rough relative lengths of paragraphs, then cut at recorded pauses.
    run = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(path), "-af",
                          "silencedetect=n=-37dB:d=0.18", "-f", "null", "-"],
                         text=True, capture_output=True, check=True)
    gaps = [(float(e) - float(d), float(e), float(d)) for e, d in re.findall(
        r"silence_end: ([\d.]+)\s+\|\s+silence_duration: ([\d.]+)", run.stderr
    )]
    merged = []
    for start, end, _ in gaps:
        # Short noise spikes in a pause can split it into multiple detections.
        if merged and start - merged[-1][1] < .035:
            merged[-1] = (merged[-1][0], end)
        else:
            merged.append((start, end))
    active_start = next((end for start, end in merged if start < .03), 0)
    active_end = next((start for start, end in reversed(merged) if end > duration - .06), duration)
    if active_end - active_start < 4:
        raise RuntimeError("Gemini TTS returned insufficient speech")
    internal = [(end - .06, end-start) for start, end in merged
                if start > active_start + 1.2 and end < active_end - 1.2]
    total_chars = sum(map(len, paragraphs))
    expected = [active_start + (active_end-active_start) * sum(map(len, paragraphs[:i])) / total_chars
                for i in range(1, len(paragraphs))]
    tolerance = max(2.6, (active_end-active_start) * .072)
    required = {t for t, gap in internal if gap > 2.8}
    paths = {active_start: (0, [])}
    for pos in expected:
        next_paths = {}
        for t, gap in internal:
            if abs(t-pos) >= tolerance:
                continue
            for previous, (score, cuts) in paths.items():
                if t - previous <= 1.5 or any(previous < cut < t for cut in required):
                    continue
                candidate = (score + abs(t-pos)*.32-min(gap, 3), [*cuts, t])
                if t not in next_paths or candidate[0] < next_paths[t][0]:
                    next_paths[t] = candidate
        paths = next_paths
    finished = [result for t, result in paths.items()
                if active_end-t > 1.5 and not any(cut > t for cut in required)]
    if not finished:
        raise RuntimeError("Could not verify narration paragraph boundaries from the recorded pauses")
    return active_start, active_end, min(finished)[1]



def synthesize_take(destination, paragraphs):
    key = os.environ.get("GEMINI_API_KEY")
    if not key:
        raise RuntimeError("กรุณาตั้งค่า GEMINI_API_KEY สำหรับเสียงพากย์")
    endpoint = f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent"
    request = Request(endpoint, data=json.dumps({
        "contents": [{"parts": [{"text": STYLE + "\n\n".join(paragraphs)}]}],
        "generationConfig": {"responseModalities": ["AUDIO"], "speechConfig": {
            "voiceConfig": {"prebuiltVoiceConfig": {"voiceName": VOICE}}
        }},
    }).encode(), headers={"Content-Type": "application/json", "x-goog-api-key": key})
    try:
        with urlopen(request, timeout=100) as response:
            result = json.load(response)
    except HTTPError as error:
        raise RuntimeError(f"Gemini 2.5 Flash TTS HTTP {error.code}") from None
    parts = result["candidates"][0]["content"]["parts"]
    inline = next(p["inlineData"] for p in parts if p.get("inlineData", {}).get("data"))
    pcm = base64.b64decode(inline["data"])
    rate = int(re.search(r"rate=(\d+)", inline.get("mimeType", "")).group(1)) if "rate=" in inline.get("mimeType", "") else 24000
    raw = destination.with_name(destination.stem + "-raw.wav")
    with wave.open(str(raw), "wb") as wav:
        wav.setparams((1, 2, rate, 0, "NONE", "not compressed"))
        wav.writeframes(pcm)
    duration = len(pcm) / (2 * rate)
    start, end, cuts = pause_bounds(raw, paragraphs, duration)
    lead, tail = max(0, start - .12), min(duration, end + .20)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(lead), "-to", str(tail),
                    "-i", str(raw), "-ar", "48000", str(destination)], check=True)
    return [0, *[round(t-lead, 3) for t in cuts]], paragraphs


def synthesize(destination, paragraphs):
    for attempt in range(2):
        try:
            return synthesize_take(destination, paragraphs)
        except (RuntimeError, StopIteration, KeyError, IndexError) as error:
            if "HTTP " in str(error) or "GEMINI_API_KEY" in str(error):
                raise
            if attempt == 1:
                raise RuntimeError(f"ตรวจเสียงพากย์ไม่ผ่านหลังลองทั้งบทสองครั้ง: {error}") from None


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("script", type=Path, help="JSON list of paragraphs, opening title first, then one per scene in order")
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    paragraphs = json.loads(args.script.read_text())
    if (not isinstance(paragraphs, list) or not 2 <= len(paragraphs) <= 21
            or any(not isinstance(p, str) or not 28 <= len(p) <= 260 for p in paragraphs)):
        parser.error("Use 2–21 Thai paragraphs, 28–260 characters each")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    starts, _ = synthesize(args.output, paragraphs)
    marks = args.output.with_suffix(".marks.json")
    marks.write_text(json.dumps(starts) + "\n")
    print(marks.name, starts)


if __name__ == "__main__":
    main()
