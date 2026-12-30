# EP001 V5.1 • ภาพตรวจรายช็อต

สำหรับตรวจภายในเท่านั้น อนุมัติให้ทำรอบตรวจการเคลื่อนไหว ใช้ช็อตลิสต์ 47b18b5 เป็นฐาน ภาพสีเขียว 8 ช็อตมาจาก Rough Cut ต้นทาง ภาพสีส้ม 41 ช็อตจัดใหม่ด้วย Three.js และ P9 ใช้ภาพนิ่งตรวจการจัดเฟรม แยกจากการตรวจการเคลื่อนไหวและเสียงด้านล่าง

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

## Motion Pass 02 • วิดีโอตรวจภายใน

Use the same inputs as the boards. Start with an empty WORK/motion_pass folder for a fresh build. The renderer reuses completed clips on resume. Pass specific shot numbers to replace those clips, e.g. `python stills.py motion 3 22 23`. Rebuild S03 before S22/S23 and S29 before S27.

    python stills.py motion
    python assemble.py

The output is WORK/shared/downloads/EP001_V51_MotionPass02_Guide.mp4. The assembler verifies the frame count of every shot and decodes the full output. It copies the existing internal guide audio from input/orig.mp4. No TTS request is made.

The infected guard uses 05/Z05 and the P9 infected palette in S02, S03, S09, S10, S11 and S13. The earlier guard uses 05/05A in S29, S30 and S32. S22/S23 and S27 reuse frames from the corresponding clips. S13 uses the planned reach and an authored forearm target. S02 is staged separately, so the replay is not yet a pixel-identical crop.

Static set lighting and distant extras are cached per shot. P9 samples the foreground rig on the shot clock. The taxi door and fare card have their own layers. This workprint still needs final voice timing and checks for contact, foreground occlusion and continuity. The eight locked shots come from the original cut.
