#!/usr/bin/env python3
"""EP001 V5.1 Voice Production Runner & Assembler (stdlib + FFmpeg only).

Usage (from repo root):
  # 1) Offline dry-run (default, $0):
  python3 episodes/EP001/onescene_v1/production/V51/run_voice.py

  # 2) Execute Paid Gemini TTS (gemini-3.8-flash-tts, hard cap $0.15) + assemble WAV/MP3/reports:
  export GEMINI_API_KEY="..."   # set in shell, never commit or echo
  python3 episodes/EP001/onescene_v1/production/V51/run_voice.py --execute

  # 3) Re-assemble full WAV/MP3 and timing reports from existing voice/*.wav without calling API:
  python3 episodes/EP001/onescene_v1/production/V51/run_voice.py --assemble-only
"""
from __future__ import annotations

import argparse
import csv
import json
import math
import os
import subprocess as sp
import sys
import wave
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[4]
STUDIO_PY = REPO_ROOT / ".agents" / "skills" / "wit-production" / "scripts" / "studio.py"
TTS_SCRIPTS = REPO_ROOT / ".agents" / "skills" / "wit-production" / "scripts"
VOICE_DIR = HERE / "voice"
FPS = 24
SR = 48000

PRONUNCIATION_REVIEW = [
    ("อโศก → อะโศก", ["V51_S03", "V51_S08", "V51_S22", "V51_S37", "V51_S42"], "ใช้ pronunciation mapping เดิม"),
    ("ฟุตบาท", ["V51_S17"], "ตรวจจังหวะและสำเนียงธรรมชาติ"),
    ("รอดละ", ["V51_S25"], "ตรวจวรรณยุกต์และโทนผ่อนคลาย"),
    ("พร้อมพงษ์", ["V51_S03", "V51_S22", "V51_S37"], "ตรวจความชัดชื่อสถานี"),
    ("บางจาก", ["V51_S34", "V51_S35"], "ตรวจทั้งเสียง PA และผู้เล่า + Anchor F2064"),
    ("พี่ยาม", ["V51_S10", "V51_S12", "V51_S31"], "ตรวจวรรณยุกต์และจังหวะ"),
    ("เหรอ", ["V51_S06", "V51_S17"], "ตรวจหางเสียงคำถามหน้าตาย"),
    ("สิบเจ็ดนาที", ["V51_S27"], "ตรวจความชัดตัวเลขและจบก่อนวิทยุซ่า 5f"),
    ("หกป้าย", ["V51_S37"], "ตรวจความชัดตัวเลข"),
    ("เดี๋ยวนะ", ["V51_S35"], "ตรวจอารมณ์เพิ่งนึกออก"),
    ("ทีนี้เอาไงครับ", ["V51_S48"], "ตรวจโทนนิ่งและช่วงเงียบ F3120–3131 ก่อนคำว่า คุณ"),
]


def probe_wav_duration(path: Path) -> float:
    out = sp.check_output(
        [
            "ffprobe", "-v", "error", "-select_streams", "a:0",
            "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1",
            str(path),
        ],
        text=True,
    ).strip()
    return round(float(out), 4)


def assemble_full_voice(ep: dict) -> dict:
    """Place all generated 48kHz stereo takes at exact target_start_frame without speed-up or trim."""
    shots = ep["shots"]
    total_frames = sum(int(s["frames"]) for s in shots)
    total_sec = total_frames / float(FPS)

    inputs = []
    filter_parts = []
    placed = []
    missing = []
    max_end_sec = total_sec

    for s in shots:
        if not s.get("speech"):
            continue
        wav_path = VOICE_DIR / f"{s['id']}.wav"
        if not wav_path.is_file():
            missing.append(s["id"])
            continue
        dur = probe_wav_duration(wav_path)
        start_f = int(s["target_start_frame"])
        start_sec = start_f / float(FPS)
        delay_ms = int(round(start_sec * 1000.0))
        end_sec = start_sec + dur
        if end_sec > max_end_sec:
            max_end_sec = end_sec
        idx = len(inputs)
        inputs.extend(["-i", str(wav_path)])
        filter_parts.append(f"[{idx}:a]adelay={delay_ms}|{delay_ms},apad[a{idx}]")
        placed.append((s, dur, start_sec, end_sec))

    if missing:
        raise RuntimeError(f"Missing generated WAV files ({len(missing)}): {missing}")

    full_wav = VOICE_DIR / "EP001_V5_1_Voice_Full.wav"
    full_mp3 = VOICE_DIR / "EP001_V5_1_Voice_Full.mp3"
    out_dur = round(max_end_sec + 0.1, 3)

    mix_in = "".join(f"[a{i}]" for i in range(len(placed)))
    fc = (
        ";".join(filter_parts)
        + f";{mix_in}amix=inputs={len(placed)}:duration=longest:dropout_transition=0:normalize=0,"
        + f"atrim=0:{out_dur},asetpts=PTS-STARTPTS[out]"
    )

    sp.run(
        [
            "ffmpeg", "-nostdin", "-v", "error", "-y",
            *inputs,
            "-filter_complex", fc,
            "-map", "[out]",
            "-ar", str(SR), "-ac", "2", "-c:a", "pcm_s16le",
            str(full_wav),
        ],
        check=True,
    )
    sp.run(
        [
            "ffmpeg", "-nostdin", "-v", "error", "-y",
            "-i", str(full_wav),
            "-vn", "-ar", str(SR), "-ac", "2", "-c:a", "libmp3lame", "-b:a", "192k",
            str(full_mp3),
        ],
        check=True,
    )

    return {
        "full_wav": str(full_wav.relative_to(HERE)),
        "full_mp3": str(full_mp3.relative_to(HERE)),
        "full_wav_duration_sec": probe_wav_duration(full_wav),
        "target_episode_sec": total_sec,
        "target_episode_frames": total_frames,
        "placed": placed,
    }


def write_reports(ep: dict, asm: dict) -> None:
    manifest = json.loads((VOICE_DIR / "tts_manifest.json").read_text(encoding="utf-8"))
    usage = json.loads((VOICE_DIR / "usage.json").read_text(encoding="utf-8"))

    rows = []
    overflow_budget = []
    overflow_shot = []

    for s, dur, start_sec, end_sec in asm["placed"]:
        cid = s["id"]
        shot_f = int(s["frames"])
        bud_f = int(s["voice_budget_frames"])
        actual_f = int(math.ceil(dur * FPS))
        delta_bud_f = actual_f - bud_f
        delta_shot_f = actual_f - shot_f
        if delta_shot_f > 0:
            status = "OVER_SHOT"
            overflow_shot.append((cid, dur, shot_f / FPS, delta_shot_f))
        elif delta_bud_f > 0:
            status = "OVER_BUDGET"
            overflow_budget.append((cid, dur, bud_f / FPS, delta_bud_f))
        else:
            status = "OK"

        mrec = (manifest.get("cues") or {}).get(cid, {})
        rows.append({
            "id": cid,
            "shotRange": s["shotRange"],
            "character": s["character"],
            "voice": mrec.get("voice", ""),
            "emotion": s["emotion"],
            "target_start_frame": s["target_start_frame"],
            "target_end_frame_exclusive": s["target_end_frame_exclusive"],
            "shot_frames": shot_f,
            "shot_sec": round(shot_f / FPS, 3),
            "voice_budget_frames": bud_f,
            "voice_budget_sec": round(bud_f / FPS, 3),
            "actual_sec": dur,
            "actual_frames": actual_f,
            "delta_vs_budget_frames": delta_bud_f,
            "delta_vs_shot_frames": delta_shot_f,
            "status": status,
            "source": mrec.get("source", ""),
            "cache_key": mrec.get("cache_key", ""),
            "wav_rel": f"voice/{cid}.wav",
            "speech": s["speech"],
        })

    # Write OneScene timing manifest JSON
    timing_out = {
        "episode": "EP001",
        "version": "V5.1",
        "base_commit": ep.get("base_commit", "47b18b5"),
        "fps": FPS,
        "target_frames": asm["target_episode_frames"],
        "target_sec": asm["target_episode_sec"],
        "full_wav": asm["full_wav"],
        "full_mp3": asm["full_mp3"],
        "full_wav_duration_sec": asm["full_wav_duration_sec"],
        "anchors": ep.get("anchors", {}),
        "usage_totals": usage.get("totals", {}),
        "last_run": usage.get("last_run", {}),
        "overflow_shot_count": len(overflow_shot),
        "overflow_budget_count": len(overflow_budget),
        "takes": rows,
    }
    (HERE / "EP001_V5_1_voice_timing.json").write_text(
        json.dumps(timing_out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )

    # Write CSV
    with (HERE / "EP001_V5_1_voice_timing.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)

    # Write Markdown summary for 00 review
    totals = usage.get("totals", {})
    last = usage.get("last_run", {})
    usd = float(totals.get("estimated_cost_usd", 0.0))
    thb = usd * 36.0

    md = [
        "# EP001 V5.1 · Voice Production Report (รอ 00 ฟังตรวจ — HOLD)",
        "",
        f"- **ฐานบท:** `EP001 V5.1 @ {ep.get('base_commit', '47b18b5')}` (49 ช็อต / 3,240 เฟรม / 135.0 วิ @ 24 fps · 22 คิวพูด + 9 ช่วงเงียบ)",
        f"- **Model:** `{usage.get('model', 'gemini-3.8-flash-tts')}`",
        f"- **ไฟล์เสียงรวม:** `{asm['full_wav']}` ({asm['full_wav_duration_sec']:.3f} วิ) · มือถือ: `{asm['full_mp3']}`",
        f"- **ค่าใช้จ่ายจริงสะสม:** `${usd:.6f}` (~`{thb:.2f}` บาท @ 36 บาท/USD) · Cache Hits: `{totals.get('cache_hits', 0)}` · Requests: `{totals.get('requests', 0)}` · Retries: `{totals.get('retries', 0)}`",
        f"- **สรุปเวลา:** เกินกรอบช็อต `{len(overflow_shot)}` คิว · เกินกรอบ voice budget `{len(overflow_budget)}` คิว (ไม่เร่งเสียงและไม่ตัดคำ)",
        "",
        "## ตารางระยะเวลาจริงเทียบกับ Shot List (22 คิวพูด)",
        "",
        "| Take ID | ช็อต | Voice | เฟรมเริ่ม | กรอบเสียง (วิ) | ยาวจริง (วิ) | ยาวจริง (f) | ส่วนต่าง Budget (f) | สถานะ |",
        "|---|---|---|---:|---:|---:|---:|---:|---|",
    ]
    for r in rows:
        md.append(
            f"| `{r['id']}` | {r['shotRange']} | {r['voice']} | {r['target_start_frame']} | "
            f"{r['voice_budget_sec']:.3f} | {r['actual_sec']:.3f} | {r['actual_frames']} | "
            f"{r['delta_vs_budget_frames']:+d} | **{r['status']}** |"
        )

    md += [
        "",
        "## จุดที่ต้องฟังตรวจเป็นพิเศษ",
        "- **`V51_S02` (Orus):** เสียงตะโกน `ลุง ระวัง!` (กรอบ 1.500 วิ)",
        "- **`V51_S03` (Charon):** Hook + Signature เจนสดเป็นฐาน A จบก่อน F204 (กรอบ 5.500 วิ, เว้น 12f แตร)",
        "- **`V51_S34` (Sulafat PA):** ตรวจตำแหน่งคำว่า `บางจาก` ให้ตรง F2064 (+2.000 วิ จากเริ่ม S34)",
        "- **`V51_S48` (Charon):** ตรวจช่วงเงียบ F3120–3131 (12f) ก่อนเข้าคำว่า `คุณ` ที่ F3132",
        "",
        "## รายการคำที่ควรฟังตรวจการออกเสียง",
    ]
    for word, cues, note in PRONUNCIATION_REVIEW:
        md.append(f"- **{word}** ({', '.join(cues)}) — {note}")

    (HERE / "EP001_V5_1_voice_report.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print(f"\n[OK] Full WAV : {VOICE_DIR / 'EP001_V5_1_Voice_Full.wav'} ({asm['full_wav_duration_sec']:.3f}s)")
    print(f"[OK] Mobile MP3: {VOICE_DIR / 'EP001_V5_1_Voice_Full.mp3'}")
    print(f"[OK] Reports  : EP001_V5_1_voice_timing.json / .csv / EP001_V5_1_voice_report.md")
    print(f"[COST] Actual USD=${usd:.6f} (~{thb:.2f} THB) | cache_hits={totals.get('cache_hits', 0)} | requests={totals.get('requests', 0)}")
    if overflow_shot or overflow_budget:
        print(f"[WARN] Timing overflows: OVER_SHOT={len(overflow_shot)}, OVER_BUDGET={len(overflow_budget)} (see EP001_V5_1_voice_report.md)")


def main() -> int:
    ap = argparse.ArgumentParser(description="EP001 V5.1 Voice Production Runner")
    ap.add_argument("--execute", action="store_true", help="Call Paid Gemini TTS API (gemini-3.8-flash-tts)")
    ap.add_argument("--assemble-only", action="store_true", help="Skip TTS API; assemble WAV/MP3 and timing reports from existing voice/*.wav")
    ap.add_argument("--max-cost-usd", type=float, default=0.15, help="Hard USD budget cap (default: 0.15)")
    ap.add_argument("--max-requests", type=int, default=25, help="Hard request cap (default: 25)")
    ap.add_argument("--rpm", type=float, default=15.0, help="Requests per minute pacing (default: 15)")
    ap.add_argument("--cue", action="append", default=[], help="Optional specific cue ID(s) to run/force")
    ap.add_argument("--force", action="store_true", help="Force regenerate selected cue(s)")
    args = ap.parse_args()

    sys.path.insert(0, str(TTS_SCRIPTS))
    import tts  # noqa: E402
    print(f"[INFO] Cache dir: {tts.default_cache_dir()} (exists={tts.default_cache_dir().exists()})")

    ep = json.loads((HERE / "episode.json").read_text(encoding="utf-8"))

    if not args.assemble_only:
        cmd = [
            sys.executable, str(STUDIO_PY), "tts", str(HERE),
            "--rpm", str(args.rpm),
            "--concurrency", "1",
            "--max-requests", str(args.max_requests),
            "--max-cost-usd", str(args.max_cost_usd),
        ]
        if args.execute:
            if not os.environ.get("GEMINI_API_KEY", "").strip():
                print("[ERROR] GEMINI_API_KEY is not set in environment. Export it first (never commit or paste in chat).", file=sys.stderr)
                return 2
            cmd.append("--execute")
        else:
            cmd.append("--dry-run")
        for c in args.cue:
            cmd.extend(["--cue", c])
        if args.force:
            cmd.append("--force")
        res = sp.run(cmd)
        if res.returncode != 0:
            return res.returncode
        if not args.execute:
            print("\n[DRY-RUN COMPLETE] Zero API calls made. Pass --execute to generate audio.")
            return 0

    asm = assemble_full_voice(ep)
    write_reports(ep, asm)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
