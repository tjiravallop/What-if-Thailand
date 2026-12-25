# EP002 R03 · G5 Full Motion Pipeline (39 ช็อต · 3,360 เฟรม @ 24 fps)

- **เจ้าของงาน:** 03 มูฟ (MOVE) · **Branch:** `wit/ep002/r03-g5-motion` (ฐาน `work @ 9a917a7`)
- **ขอบเขต:** เฉพาะ `episodes/EP002/r03/motion/` (ไม่ทับ R02, ไม่แก้ G1/G2/G3 หรือ Core Rig)
- **ล็อกเวลา G3:** 39 ช็อต · 3,360 เฟรม · 140.00 วินาที @ 24 fps (`episodes/EP002/r03/audio/EP002_R03_timing_locked.csv`)
- **ล็อกตัวละคร EP001:**
  - `G01 = 26/26A` (เสื้อส้ม · แผลท่อนแขนซ้าย · คิว `085`)
  - `G02 = W08/T08` (เสื้อเทา · แผลหลังมือขวา · เงาในกระจก/เบาะหลังแท็กซี่)
  - `G03 = W16/T16` (เสื้อฟ้า · แผลต้นแขนขวา + สายคล้องเทปเหลือง · คิว `084` · เฉลยหน้าครั้งแรกที่ `SH34`)
- **ช็อตเว้นเสียงพูด 100%:** `R03_SC03_SH18`, `R03_SC05_SH27`, `R03_SC06_SH36`, `R03_SC06_SH38`, `R03_SC06_SH39`
- **คิวเสียงพิเศษ:** เสียงเซนเซอร์ `[ติ๊ด!]` 8 เฟรมที่เฟรม `2288` (`SH28`, 1000 Hz) · เสียงเครื่องสแกนบัตร `SH36` แยกโทนชัดเจน (Fail Buzz 220 Hz → Green Dual-Tone 1760/2349 Hz)

## ไฟล์ในชุดงาน
- `r03_stage.html` — Stage 1080×1920 โหลด `f3-rig.js`, `f3-wardrobe.js`, `f3-scenes.js`, `camera_scale.js` v1.4.2 และ `r03_director.js`
- `r03_director.js` — Director ครบ 39 ช็อต ใช้สูตร 3 ชั้น (`scaleAtY`, `invDepthLerp`, `propScaleAtY`, `projectToVP`, `drawContactShadow`, `sceneTintColor`, `drawCalloutCard`, `F3Scenes.silhouette()`)
- `mix_audio_r03.py` — มิกซ์เสียงพูดจริง 36 คิวจาก `episodes/EP002/r03/audio/voice/` + สังเคราะห์ SFX/Ambient/BGM ตาม `sfx_plan.json` + Ducking -8 dB + EBU R128 `-14.0 LUFS / -1.5 dBTP`
- `render_r03.py` — Render Node CLI รองรับแบ่งช่วง `[start, end)`, `--workers`, Cache/Resume รายช็อต, `--small` (540×960) และ `--full` (1080×1920 H.264 BT.709 + AAC 48 kHz + ซับไทย `EP002_R03.srt`)
- `EP002_R03_contact_sheet_39shots.jpg` — Contact Sheet ครบ 39 ช็อต (42 มุมสำคัญ)

## คำสั่งรันบน VM (Ubuntu 24.04 · 32 vCPU / 64 GB RAM)

> ใช้เสียงพูดจริง 36 คิวที่มีอยู่แล้วใน `episodes/EP002/r03/audio/voice/` (ห้ามเจนเสียงใหม่)

### 1) อัปเดตโค้ดและตรวจความพร้อม (Offline)
```bash
git fetch origin wit/ep002/r03-g5-motion && git checkout wit/ep002/r03-g5-motion && git pull --ff-only origin wit/ep002/r03-g5-motion
ls -1 episodes/EP002/r03/audio/voice/*.wav | wc -l
.venv/bin/python episodes/EP002/r03/motion/render_r03.py plan
```

### 2) เรนเดอร์ Preview 540×960 ทั้งตอน (140 วิ · Parallel + Cache/Resume)
```bash
.venv/bin/python episodes/EP002/r03/motion/render_r03.py render --small --workers 12
```
ผลลัพธ์: `episodes/EP002/r03/motion/output/540p/EP002_R03_preview_540p.mp4`

### 3) เรนเดอร์ Master 1080×1920 ทั้งตอน (140 วิ · H.264 BT.709 · AAC 48 kHz · -14 LUFS)
```bash
.venv/bin/python episodes/EP002/r03/motion/render_r03.py render --full --workers 12
```
ผลลัพธ์: `episodes/EP002/r03/motion/output/1080p/EP002_R03_master_1080p.mp4` (พร้อม `qa_report.json` และ `SHA256SUMS`)
