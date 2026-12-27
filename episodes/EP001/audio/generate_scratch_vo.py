#!/usr/bin/env python3
"""Generate offline EP001 Scratch Audio (1 Narrator + 3 Character Voices via espeak-ng),
measure exact 48 kHz sample/frame durations, flag tight shots, and emit voice_timing_report.json.
Zero paid APIs used.
"""
from __future__ import annotations

import json
import math
import subprocess
import wave
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[3]
OUT_DIR = Path(__file__).resolve().parent / "scratch_cues"
REPORT_PATH = Path(__file__).resolve().parent / "voice_timing_report.json"

FPS = 24
SAMPLE_RATE = 48000
SAMPLES_PER_FRAME = SAMPLE_RATE // FPS  # 2000

# Draft storyboard v1.3 parent shot durations (frames @ 24fps, sum = 3720 = 155s)
DRAFT_SHOT_FRAMES: dict[str, int] = {
    "EP001-S001": 72,
    "EP001-S002": 144,
    "EP001-S003": 120,
    "EP001-S004": 120,
    "EP001-S005": 144,
    "EP001-S006": 144,
    "EP001-S007": 120,
    "EP001-S008": 144,
    "EP001-S009": 120,
    "EP001-S010": 144,
    "EP001-S011": 144,
    "EP001-S012": 144,
    "EP001-S013": 120,
    "EP001-S014": 144,
    "EP001-S015": 144,
    "EP001-S016": 120,
    "EP001-S017": 120,
    "EP001-S018": 120,
    "EP001-S019": 120,
    "EP001-S020": 120,
    "EP001-S021": 120,
    "EP001-S022": 120,
    "EP001-S023": 120,
    "EP001-S024": 144,
    "EP001-S025": 144,
    "EP001-S026": 144,
    "EP001-S027": 120,
    "EP001-S028": 120,
    "EP001-S029": 120,
}

# Exact lines from planning/EP001_scratch_voice.md (Storyboard v1.3)
VOICE_LINES: list[dict[str, Any]] = [
    {"id": "VO-S001-01", "shot_id": "EP001-S001", "mode": "NARRATOR", "speaker": "NARRATOR", "voice": "narrator", "text": "ถ้าซอมบี้บุกกรุงเทพฯ ล่ะ?"},
    {"id": "VO-S002-01", "shot_id": "EP001-S002", "mode": "NARRATOR", "speaker": "NARRATOR", "voice": "narrator", "text": "กรุงเทพฯ วันที่เจ็ด รถไม่ติดสักคัน... แต่ไม่มีใครกล้าออกจากบ้าน"},
    {"id": "VO-S003-01", "shot_id": "EP001-S003", "mode": "NARRATOR", "speaker": "NARRATOR", "voice": "narrator", "text": "ย้อนมาเช้าวันศุกร์ ทุกอย่างปกติดี... โดยเฉพาะรถติด"},
    {"id": "VO-S004-01", "shot_id": "EP001-S004", "mode": "VO_QUOTE", "speaker": "NARRATOR", "voice": "narrator", "text": "ต้นขออีกห้านาที... ผ่านไปครึ่งชั่วโมง"},
    {"id": "VO-S005-01", "shot_id": "EP001-S005", "mode": "NARRATOR", "speaker": "NARRATOR", "voice": "narrator", "text": "ต้น อายุยี่สิบเก้า ทำงานห้าวัน เพื่อรอวันหยุดสองวัน"},
    {"id": "VO-S006-01", "shot_id": "EP001-S006", "mode": "NARRATOR", "speaker": "NARRATOR", "voice": "narrator", "text": "ห้าโมงตรง หัวหน้าส่งงานมาอีก"},
    {"id": "DL-S006-02", "shot_id": "EP001-S006", "mode": "CHARACTER_DIALOGUE", "speaker": "ต้น", "voice": "ton", "text": "นิดนึงของพี่นี่กี่ชั่วโมงครับ?"},
    {"id": "VO-S007-01", "shot_id": "EP001-S007", "mode": "NARRATOR", "speaker": "NARRATOR", "voice": "narrator", "text": "เลิกงานได้แล้ว เหลือแค่เอาชีวิตรอดจากรถติด"},
    {"id": "VO-S008-01", "shot_id": "EP001-S008", "mode": "NARRATOR", "speaker": "NARRATOR", "voice": "narrator", "text": "ถึงอโศกแล้ว มีรถให้ขึ้น แต่ที่นั่งเป็นเพียงตำนาน"},
    {"id": "VO-S009-01", "shot_id": "EP001-S009", "mode": "NARRATOR", "speaker": "NARRATOR", "voice": "narrator", "text": "พอประตูเปิด ต้นก็รู้ว่าเย็นนี้ไม่ต้องห่มผ้า"},
    {"id": "VO-S010-01", "shot_id": "EP001-S010", "mode": "NARRATOR", "speaker": "NARRATOR", "voice": "narrator", "text": "แน่นยิ่งกว่าปลากระป๋อง"},
    {"id": "DL-S010-02", "shot_id": "EP001-S010", "mode": "CHARACTER_DIALOGUE", "speaker": "ต้น", "voice": "ton", "text": "ปลายังมีที่ว่างกว่ากูเลย!"},
    {"id": "DL-S011-01", "shot_id": "EP001-S011", "mode": "CHARACTER_DIALOGUE", "speaker": "แดเนียล", "voice": "daniel", "text": "Is it always this crowded?"},
    {"id": "VO-S011-02", "shot_id": "EP001-S011", "mode": "NARRATOR", "speaker": "NARRATOR", "voice": "narrator", "text": "ต้นพยักหน้า... ยินดีต้อนรับสู่ประเทศไทย"},
    {"id": "VO-S012-01", "shot_id": "EP001-S012", "mode": "NARRATOR", "speaker": "NARRATOR", "voice": "narrator", "text": "แต่มีผู้โดยสารคนหนึ่ง ยืนนิ่งผิดจากทุกคน"},
    {"id": "VO-S013-01", "shot_id": "EP001-S013", "mode": "NARRATOR", "speaker": "NARRATOR", "voice": "narrator", "text": "เขาเซไปชนคนข้าง ๆ แต่ไม่ตอบสักคำ"},
    {"id": "VO-S014-01", "shot_id": "EP001-S014", "mode": "NARRATOR", "speaker": "NARRATOR", "voice": "narrator", "text": "ชายเสื้อส้มคิดว่าเขาป่วย จึงเข้าไปช่วย"},
    {"id": "VO-S015-01", "shot_id": "EP001-S015", "mode": "VO_QUOTE", "speaker": "NARRATOR", "voice": "narrator", "text": "บางคนว่าเมา บางคนว่าน้ำตาลตก หมอออนไลน์เริ่มประชุมกันแล้ว"},
    {"id": "DL-S018-01", "shot_id": "EP001-S018", "mode": "CHARACTER_DIALOGUE", "speaker": "ต้น", "voice": "ton", "text": "เฮ้ย! กัดคนจริงดิ!"},
    {"id": "VO-S019-01", "shot_id": "EP001-S019", "mode": "NARRATOR", "speaker": "NARRATOR", "voice": "narrator", "text": "ชายเสื้อเทาเข้าไปช่วย แต่กลับถูกกัดที่มือ"},
    {"id": "VO-S020-01", "shot_id": "EP001-S020", "mode": "NARRATOR", "speaker": "NARRATOR", "voice": "narrator", "text": "อีกคนรีบแจ้งเจ้าหน้าที่ว่ามีผู้บาดเจ็บ"},
    {"id": "VO-S021-01", "shot_id": "EP001-S021", "mode": "NARRATOR", "speaker": "NARRATOR", "voice": "narrator", "text": "ทุกคนอยากถอย แต่รถยังวิ่ง และไม่มีที่ให้ถอย"},
    {"id": "VO-S022-01", "shot_id": "EP001-S022", "mode": "NARRATOR", "speaker": "NARRATOR", "voice": "narrator", "text": "หญิงเสื้อฟ้ากลายเป็นคนที่สามที่ถูกกัด"},
    {"id": "VO-S023-01", "shot_id": "EP001-S023", "mode": "NARRATOR", "speaker": "NARRATOR", "voice": "narrator", "text": "ในที่สุด รถก็เริ่มชะลอ ทุกคนมีทางออกแล้ว"},
    {"id": "VO-S024-01", "shot_id": "EP001-S024", "mode": "NARRATOR", "speaker": "NARRATOR", "voice": "narrator", "text": "ถึงพร้อมพงษ์ คนรีบออกจากขบวน คนเจ็บถูกพยุงตามมา"},
    {"id": "VO-S025-01", "shot_id": "EP001-S025", "mode": "NARRATOR", "speaker": "NARRATOR", "voice": "narrator", "text": "เจ้าหน้าที่กันคนออกจากพื้นที่ แล้วประสานขอความช่วยเหลือ"},
    {"id": "DL-S026-01", "shot_id": "EP001-S026", "mode": "CHARACTER_DIALOGUE", "speaker": "ชายเสื้อส้ม (โทรศัพท์)", "voice": "orange", "text": "ไม่ต้องห่วง เดี๋ยวไปโรงพยาบาลก่อน"},
    {"id": "VO-S027-01", "shot_id": "EP001-S027", "mode": "NARRATOR", "speaker": "NARRATOR", "voice": "narrator", "text": "ส่วนอีกสองคน ยังอยู่ในความดูแลของเจ้าหน้าที่"},
    {"id": "VO-S028-01", "shot_id": "EP001-S028", "mode": "VO_QUOTE", "speaker": "NARRATOR", "voice": "narrator", "text": "คลิปถึงป้าจิ๋ม งานนี้ต้องส่งเข้ากลุ่มหมู่บ้านด่วน"},
    {"id": "VO-S029-01", "shot_id": "EP001-S029", "mode": "NARRATOR", "speaker": "NARRATOR", "voice": "narrator", "text": "แต่ไม่ได้มีแค่คลิปที่แพร่ไป"},
]

# Distinct offline voice profiles (1 Narrator + 3 Character Voices, natural pacing, never artificially sped up)
VOICE_PRESETS: dict[str, list[str]] = {
    "narrator": ["-v", "th", "-s", "152", "-p", "44"],
    "ton": ["-v", "th", "-s", "158", "-p", "54"],
    "daniel": ["-v", "en-us", "-s", "150", "-p", "48"],
    "orange": ["-v", "th", "-s", "150", "-p", "36"],
}


def synth_line(line: dict[str, Any], out_wav: Path) -> dict[str, Any]:
    out_wav.parent.mkdir(parents=True, exist_ok=True)
    raw = out_wav.with_suffix(".raw.wav")
    preset = VOICE_PRESETS[line["voice"]]
    subprocess.run(["espeak-ng", *preset, "-w", str(raw), line["text"]], check=True)
    # Trim leading/trailing pure silence slightly and normalize to 48kHz mono PCM16
    subprocess.run(
        [
            "ffmpeg", "-y", "-v", "error",
            "-i", str(raw),
            "-af", "silenceremove=start_periods=1:start_threshold=-55dB:stop_periods=-1:stop_duration=0.12:stop_threshold=-55dB,loudnorm=I=-18:TP=-2:LRA=7",
            "-ar", str(SAMPLE_RATE), "-ac", "1", "-c:a", "pcm_s16le",
            str(out_wav),
        ],
        check=True,
    )
    raw.unlink(missing_ok=True)
    with wave.open(str(out_wav), "rb") as wf:
        n_samples = wf.getnframes()
    dur_s = n_samples / float(SAMPLE_RATE)
    dur_f = math.ceil(n_samples / float(SAMPLES_PER_FRAME))
    return {
        **line,
        "wav_path": out_wav.relative_to(REPO_ROOT).as_posix(),
        "samples": n_samples,
        "duration_seconds": round(dur_s, 3),
        "duration_frames": dur_f,
    }


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    cues: list[dict[str, Any]] = []
    for line in VOICE_LINES:
        wav = OUT_DIR / f"{line['id']}.wav"
        cues.append(synth_line(line, wav))

    # Group by shot and compute retimed integer-frame durations (never speeding speech to fit!)
    by_shot: dict[str, list[dict[str, Any]]] = {sid: [] for sid in DRAFT_SHOT_FRAMES}
    for c in cues:
        by_shot[c["shot_id"]].append(c)

    shot_timing: list[dict[str, Any]] = []
    tight_shots: list[str] = []
    retimed_cursor = 0
    narrator_sec = 0.0
    dialogue_sec = 0.0

    for sid, draft_f in DRAFT_SHOT_FRAMES.items():
        scues = by_shot[sid]
        # Lead-in 6 frames (0.25s), inter-line gap 12 frames (0.50s), tail reaction 14 frames (0.58s)
        # S029 needs an extra 48 frames (2.0s) for end card + intentional fade to black!
        lead = 6 if scues else 0
        inter = 12 * max(0, len(scues) - 1)
        tail = 48 if sid == "EP001-S029" else (14 if scues else 0)
        spoken_f = sum(c["duration_frames"] for c in scues)
        required_f = lead + spoken_f + inter + tail

        for c in scues:
            if c["mode"] in {"NARRATOR", "VO_QUOTE"}:
                narrator_sec += c["duration_seconds"]
            else:
                dialogue_sec += c["duration_seconds"]

        margin_f = draft_f - required_f
        is_tight = margin_f < 0 or (scues and margin_f < 12)
        if is_tight:
            tight_shots.append(sid)

        # Retime cleanly in multiples of 6 frames (0.25s) when speech + breathing room exceeds draft_f
        if required_f > draft_f:
            retimed_f = int(math.ceil(required_f / 6.0) * 6)
        else:
            retimed_f = draft_f

        # Compute exact cue offsets inside the retimed shot
        offset = lead
        cue_placements = []
        for c in scues:
            cue_placements.append(
                {
                    "id": c["id"],
                    "speaker": c["speaker"],
                    "mode": c["mode"],
                    "offset_frames": offset,
                    "duration_frames": c["duration_frames"],
                    "duration_seconds": c["duration_seconds"],
                    "wav_path": c["wav_path"],
                    "text": c["text"],
                }
            )
            offset += c["duration_frames"] + 12

        shot_timing.append(
            {
                "shot_id": sid,
                "draft_frames": draft_f,
                "draft_seconds": round(draft_f / FPS, 3),
                "spoken_frames": spoken_f,
                "required_frames_with_pad": required_f,
                "margin_vs_draft_frames": margin_f,
                "tight_flag": is_tight,
                "retimed_frames": retimed_f,
                "retimed_start_frame": retimed_cursor,
                "retimed_end_frame": retimed_cursor + retimed_f,
                "retimed_seconds": round(retimed_f / FPS, 3),
                "delta_frames": retimed_f - draft_f,
                "cues": cue_placements,
            }
        )
        retimed_cursor += retimed_f

    spoken_total = narrator_sec + dialogue_sec
    report = {
        "source": "planning/EP001_scratch_voice.md (Storyboard v1.3)",
        "tts_engine": "espeak-ng (offline local, zero paid APIs)",
        "fps": FPS,
        "sample_rate": SAMPLE_RATE,
        "samples_per_frame": SAMPLES_PER_FRAME,
        "draft_total_frames": sum(DRAFT_SHOT_FRAMES.values()),
        "draft_total_seconds": round(sum(DRAFT_SHOT_FRAMES.values()) / FPS, 3),
        "retimed_total_frames": retimed_cursor,
        "retimed_total_seconds": round(retimed_cursor / FPS, 3),
        "delta_total_frames": retimed_cursor - sum(DRAFT_SHOT_FRAMES.values()),
        "spoken_summary": {
            "cue_count": len(cues),
            "narrator_seconds": round(narrator_sec, 3),
            "dialogue_seconds": round(dialogue_sec, 3),
            "spoken_total_seconds": round(spoken_total, 3),
            "narrator_share_pct": round((narrator_sec / max(0.001, spoken_total)) * 100.0, 1),
            "dialogue_share_pct": round((dialogue_sec / max(0.001, spoken_total)) * 100.0, 1),
            "unvoiced_seconds_retimed": round((retimed_cursor / FPS) - spoken_total, 3),
        },
        "tight_shots": tight_shots,
        "shots": shot_timing,
    }
    REPORT_PATH.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(
        f"Generated {len(cues)} scratch VO WAVs. "
        f"Draft={report['draft_total_frames']}f ({report['draft_total_seconds']}s) -> "
        f"Retimed={report['retimed_total_frames']}f ({report['retimed_total_seconds']}s). "
        f"Tight shots ({len(tight_shots)}): {', '.join(tight_shots)}"
    )


if __name__ == "__main__":
    main()
