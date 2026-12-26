# Corridor · local audit fixture

One 72-frame stage shot. Uses Noto Sans Thai, clean_neutral, ease, 3ps shake, two
P9 actors and the existing ping SFX. No TTS. Run from repo root with normal WIT
dependencies and Chromium WebGL2/SwiftShader available.

```sh
S=.agents/skills/wit-production/scripts
D=creative/stage_25d_demo
node creative/pose_rig/build.mjs
python3 "$S/validate_stage_25d.py" --self-test
python3 "$S/studio.py" video "$D" --full --workers 2
python3 "$S/studio.py" video "$D" --full --workers 2
python3 "$S/studio.py" finish "$D" --full --guide
python3 "$S/studio.py" qc "$D" --full --guide
```

The second video pass should log reuse ER01. The master-size preview is
`output/1080/guide.mp4`. See `contacts.json` (no steps during idle/look),
`qa.json` and `qa_report.json` alongside it. Stage captions use a separate
temporary ASS layout with glyph-mask and head checks at finish. The original SRT
remains time-aligned for external editors. No burnt text in silent shot caches.

## Owner-only benchmark

On the configured Ubuntu CPU Render Node with a systemd user session and cgroup v2
memory.peak and memory.swap.peak counters, run from this branch at repo root:

```sh
.venv/bin/python creative/stage_25d_demo/benchmark.py --owner-run
```

This rebuilds local rig output, then measures three fresh 12×48 frame video jobs per
mode and worker count (1, 12) with temporary output and a separate service per trial.
The baseline approximates the framing on T37. The modes share cast and actions.
Reports wall seconds including process startup, memory peak, swap and cache hits.
Aborts on failure, including a budget overrun. No automatic retries, no provisioning,
no upload. Time and memory alone do not approve production. Review the remaining
[architecture gates](../../docs/STAGE_25D_SPEC.md) before rollout.

## Local audit

[Preview](corridor_preview.mp4) · [Frames 0, 14, 28, 43, 57, 71](keyframes.jpg)

Chromium 156.0.8078.79, ANGLE SwiftShader, 2 CPU quota, one shot on a
two-worker limit. Local video step 213.44 s cold, 3.28 s warm, one reuse.
Shot MP4 and both telemetry files retained SHA-256. QA covered 72 frames
with zero warnings. Caption mask x 321–576, y 1107–1153. The fixture has
a guide ping only. It is not a loudness or speech test.

An isolated 1:1 texture probe against black and white before the final floor
shadow adjustment gave max opaque RGB error 0 and sub-unit alpha blend error.
Eight bearings produced 0 through 315 degrees at 45 degree intervals.
Final sheet inspected after projecting far-shoe shadows through the visible soles.
This is a local smoke test. VM thresholds, split render parity and full 2D
pixel regression remain unverified.
