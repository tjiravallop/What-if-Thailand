# Corridor 01 · Stage motion demo

[Preview 540×960](preview_540.mp4) · [Contact sheet](contact_sheet.jpg) · [Source](episode.json)

172 frames at 24 fps (7.17 s). The guide uses the local corridor_v1 set and P9.
The visitor (01/01A) runs through the corridor, walks up to staff (19/19A),
then stops and turns towards them. Staff tracks the visitor at rest.

| Global frames | Camera | Check |
|---|---|---|
| 0–47 | Tracking | Run, gait shake, floor anchors and shadows |
| 48–95 | Dolly | Walk to local 36, settle and hold for the reverse shot |
| 96–135 | OTS | Foreground shoulder on the right and Thai subtitle mask |
| 136–171 | Close-up | Reverse onto staff |

### Local reproduction

Use the project virtual environment and the existing Chromium, SwiftShader,
FFmpeg and Noto Sans Thai setup. Run at repository root.

```sh
S=.agents/skills/wit-production/scripts
D=creative/stage_motion_demo
node creative/pose_rig/build.mjs
python "$S/validate_stage_25d.py" "$D/episode.json"
node --test "$S/test_world_motion.cjs" "$S/test_camera_motion.cjs"
python "$S/test_stage_25d.py"
python "$S/test_stage_motion.py" --pixels
python "$S/studio.py" video "$D" --workers 2
python "$S/studio.py" finish "$D" --guide
python "$S/studio.py" video "$D" --workers 2
python "$S/studio.py" qc "$D" --guide
python "$D/review.py"
```

The second video run should reuse all four shots. Check output/540/contacts.json
for shot-local and global step frames and output/540/qa.json for head boxes.
The review script checks the sidecars and extracts the two rows at shot-local
frames shown in the sheet. The optional pixel tests exercise all seven camera
presets in the real renderer and compare out-of-order seeks, including hidden
FPS actors. Run without --pixels for schema and cache tests only.

See the [stage contract](../../docs/STAGE_25D_SPEC.md). Choose a path that clears
the furniture and walls. The renderer uses the eight available costume views,
so sharp changes of direction can switch views immediately. Check leg reach on
tight corners and extreme foreground crops. No automatic collision avoidance.

### Review notes

The 540p guide has 7 unique steps. Thai glyph bounds in master coordinates
are (362, 1106)–(538, 1154). The four head warnings refer to non-targets:
staff outside the dolly frame, the intentional OTS foreground crop and the
visitor behind the reverse camera. Tracking has a knee-rate warning on four
frames (peak 0.52 rad/frame). Inspect the run at normal speed before reusing
this blocking. The guide mix measures −17.9 LUFS and is for motion review.
