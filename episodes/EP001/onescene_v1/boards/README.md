# EP001 V5.1 • ภาพตรวจรายช็อต

สำหรับตรวจภายในเท่านั้น อนุมัติให้ทำรอบตรวจการเคลื่อนไหว ใช้ช็อตลิสต์ 47b18b5 เป็นฐาน ภาพสีเขียว 6 ช็อตมาจาก Rough Cut ต้นทาง ภาพสีส้ม 43 ช็อตจัดใหม่ด้วย Three.js และ P9 ใช้ภาพนิ่งตรวจการจัดเฟรม แยกจากการตรวจการเคลื่อนไหวและเสียงด้านล่าง

## Reproduce

Set WORK to a parent containing the following project inputs.

- scratch/f checkout at 3445461 with creative/pose_rig/output built using node build.mjs in creative/pose_rig.
- input/episodes/EP001/art_production from 9f4f617.
- input/episodes/EP001/onescene_v1/production/motion from 51a818e. The sampler validates the selected frame range. Camera, hand targets, expressions and body poses for this review are hand staged in stage.js and grip.js.
- input/orig.mp4 is the OneScene rough cut with SHA-256 24a709a19e9381a387ac1c929535c142107bb4890a1ffcb6f5956b3109c73c9a.

Use Python 3.12, Pillow, Playwright, Chromium with WebGL2, FFmpeg, Noto Sans Thai, DejaVu Sans and ReportLab. Run from this directory.

    python stills.py all
    python sheets.py

To review a subset, pass space-separated shot numbers. Generate S03 before S22 and S23, and S29 before S27. Frames are 540×960 stills under WORK/previews. Contact sheets use shot number and zero-based global frame. MM:SS.FF is timecode at 24 fps. Deliverables are under WORK/shared/downloads/EP001_Hands.

## จุดตรวจ

- S01–S03 ดูแกนราว มือคว้าแขน และจังหวะเฉลยว่าเป็นคลิปมือถือ
- S06–S08 กับ S15–S18 รถและร้านเป็นโมเดลสำหรับจัดฉาก ยังต้องเก็บทรงรถ ประตู และจุดจับ
- S22–S25 กับ S27–S40 ตรวจความชัดของป้าย ทิศอ่านผัง มือถือ นิ้ว และลำโพง
- S41–S44 ตรวจแกนสายตาก่อนเข้าช็อตเดิม S45
- คงข้อจำกัดสิทธิ์เดิม internalOnly และรออนุมัติภาพก่อนทำภาพเคลื่อนไหว

## Hand review

The review poses use projected elbow and wrist targets. The palm follows the forearm. Devices and fingers use separate drawing layers. S20 now uses the stair kit with a rail at the supporting hand. For optional comparisons, place the previous review PNGs (S01.png through S49.png) in WORK/beforeHands before running sheets.py. The PDF includes the comparison pages when those inputs exist. These are single-frame checks only.

## Motion Pass 04 • ตรวจภายใน

Use the board inputs above, NumPy and the motion and expression libraries in WORK/input/creative/library from 8cd2269 and 3ee4ab8. Terrain is read from Git object ba19f6cd8a1ffb466824b275fde8d96dbcafd986 in this checkout. Keep the original 2.5D cut available for S19, S21, S45–46 and S48–49. The sampler uses the approved shot lengths. Generated frames and media stay outside Git.

    python stills.py motion
    python guide.py
    python assemble.py

For the opening revision, start with verified copies of the Pass 03 clips, sidecars and effects.wav under WORK/motion_pass04. Run `python stills.py motion 1 6 7 8` followed by `python assemble.py`. The first 24 frames use the actual Asok handrail anchor. Keep S06–08 together to preserve hand ownership and the bus position through boarding and the tilt up to the train. Review these actions in the motion export because the static boards lack the animated layers.

A full run replaces all segments in WORK/motion_pass04. For partial runs, include any derived shots when changing the parent. For example, run `python stills.py motion 13 1 2 14 47` when revising the grab and the group. For the feed, use `python stills.py motion 3 22 23 29 27`. The renderer schedules parents first. Never assemble while another process is changing clips.

The assembler checks each MP4 against its JSON sidecar, inherited shots and source hashes. It runs [wit-motion-continuity](../../../../.agents/skills/wit-motion-continuity/SKILL.md) before and after encoding and only replaces WORK/shared/downloads/EP001_V51_MotionPass04_Guide.mp4 after validation. Stills are for composition only. Use the decoded movie for continuity, replay and timing.

- S01 uses the terrain solver before cutting to the approach in S13. S02 reuses the grip at F684–695. S12 changes from the witness to the pickup at F624. S14 places G03, G02 and G01 from left to right. S47 repeats F736–742 and holds the last frame for 41 more frames.
- S03, S09–11 and S13 use 05/Z05. S29, S30 and S32 use 05/05A. S22–23 and S27 use frames from the corresponding clips. S15 and S18 use simulated crowd lanes. S25 moves the pass with the hand.
- This internal cut uses a synthesized ambience and effects guide from the motion events. It contains no final narration, dialogue or PA. No paid call is involved. Check the Google TTS cache, voice timing and rights before mastering.
- Review the S06 handoff, S17 door occlusion, S20 turn and S41–43 queue at speed. The inherited S45–46 badge close-ups still differ in sharpness. S48–49 retain the original restrained turn. Requires visual and listening sign-off before release.
