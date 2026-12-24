# EP002 Full Motion Production (`episodes/EP002/motion/`)

- **ผู้รับผิดชอบ**: `03 มูฟ (MOVE)` — Lead Animation & Rig Engineer
- **Branch**: `wit/ep002/motion` | **ฐาน**: `work @ 6b170e6`
- **Timeline (Locked สูงสุด)**: `episodes/EP002/audio/EP002_timing_locked.csv` — **20 ช็อต · 3,346 เฟรม · 24 fps · 1080×1920 (`139.417` วินาที)**
- **Engine**: Unified P9 + G5 (`creative/pose_rig/output/{f3-rig,f3-wardrobe,f3-scenes}.js` + `.agents/skills/wit-production/scripts/{sound,qc_checks}.py`) โดยไม่แก้ Core Engine

## ไฟล์หลัก

- `ep002_episode_locked.json` — แผน 20 ช็อต 3,346 เฟรมตรง `EP002_timing_locked.csv`, ซับไทย Safe Zone (`MarginR=34`), คิวเสียง 23 คิว, จุดเซนเซอร์ `[ติ๊ด!]` เดียวที่เฟรม `2433–2441` (`8f`), และ SFX จากคลังเดิม
- `ep002_director.js` + `ep002_stage.html` — Animation ครบ 20 ช็อต (Parallax, Camera Beats ทุก ~3 วิ, Micro-Action, Expression, Prop Attachment, `T32` ครอป `x=360..1440`, `T31` เงา `Z` ตัวเดียว, `SH04` ล็อกเลนถนนซ้าย/ฟุตบาทขวา, ซ่อน `T14/near.png` ใน `SH19`, ไม่ยืด `T34/near.png` และ HTML Overlays ของ 02 Art)
- `render_ep002.py` — ตัวรันครบ 3 โหมด (`plan`, `contact-sheet`, `render`) พร้อม HTTP server บน `('127.0.0.1', 0)`, Playwright Chromium headless `--disable-gpu`, Parallel `--workers N`, SHA-256 Cache/Resume + Atomic Writes
- `EP002_MOTION_BLOCKING.json`, `validate_ep002_motion.cjs`, `preview_ep002_blocking.py` — ไฟล์อ้างอิงและตัวตรวจ Blocking
- **R02 Full Visual Scale & Composition Deliverables**:
  - `EP002_contact_sheet_20shots.jpg` — Contact Sheet ใหม่ครบ 20 ช็อต (29 มุมสำคัญ, `1800×4008`)
  - `EP002_R02_before_after.jpg` — เปรียบเทียบ Before (`da3252c`) / After (`R02`) ครบ 12 คู่ (`SH04`, `SH06`, `SH08`, `SH12`, `SH13`, `SH15`, `SH16`, `SH17`)
  - `EP002_R02_taxi_zoom_showcase.jpg` — ภาพขยายฉากแท็กซี่ทั้งภายในและภายนอก (`2160×3966`, `720×1280` ต่อช่อง 9 มุม)
  - `EP002_R02_SH15_SH16_preview_540p.mp4` — Motion Preview 540p (`540×960`, `24fps`, `431` เฟรม / `17.958` วิ) เฉพาะ `SC05_SH15` + `SC05_SH16`
  - `EP002_opening_r02_{01s,04s,07s}.jpg` + `EP002_opening_r02_triptych_1s_4s_7s.jpg` — ภาพนิ่ง Composition 3 เฟรม (วินาทีที่ 1, 4, 7) ของ `SC01_SH01` (Option B จาก 02 Art) + Title Sequence แบบไร้กล่องบน `SH01`–`SH02` (ใช้ซ้ำต่อใน EP003+ ผ่าน `OPENING_IDENTITY`)

---

## คำสั่งสำหรับรันบน VM (Ubuntu 24.04 LTS · 32 vCPU / 64 GB RAM)

> ดึงโค้ดล่าสุด ตรวจ SHA และเตรียม `.venv` ด้วย `bash setup.sh` (ถ้ายังไม่ได้ติดตั้ง) ก่อนรัน

### คำสั่งที่ 1 — สร้าง Contact Sheet ครบ 20 ช็อต (29 มุมสำคัญ) เพื่อตรวจก่อน Full Render

```bash
.venv/bin/python episodes/EP002/motion/render_ep002.py contact-sheet --workers 8
```

ผลลัพธ์สำหรับเจ้าของตรวจ:
- `episodes/EP002/motion/output/contact_sheet/EP002_contact_sheet_20shots.jpg`
- `episodes/EP002/motion/output/contact_sheet/EP002_contact_sheet.html`

### Full Review R02 บน VM ก่อนอนุมัติ Final

ใช้ Python จาก .venv ที่ติดตั้งแล้ว รันจากราก repo รุ่น work ที่รวม R02 แล้ว
ใช้เสียงเดิม 22 คิวใน audio/voice และต้นฉบับ audio/SC01_SH02_R02_review.wav ที่ผ่านแล้วเท่านั้น
ระบบตรวจ SHA-256 ของ WAV ก่อนเรนเดอร์ ตัดหางสำเนาที่ 162 เฟรม และไม่เขียนทับต้นฉบับ
กราฟิก ซับ และจังหวะ SFX ของ SH02 อิง waveform ที่ผ่านแล้ว ถ้าเปลี่ยนเทคให้ตรวจจังหวะและอัปเดตค่าล็อกพร้อมกัน
มิกซ์เต็มใช้ sound.py ต้องตรวจระดับเสียงและรอยต่ออีกครั้ง

```bash
M=episodes/EP002/motion
node creative/pose_rig/build.mjs &&
node "$M/validate_ep002_motion.cjs" &&
.venv/bin/python "$M/render_ep002.py" plan &&
.venv/bin/python "$M/render_ep002.py" render --workers 8 &&
ffmpeg -v error -xerror -i "$M/output/540/EP002_master_540p.mp4" -f null -
```

### คำสั่งที่ 2 — Full Render 1080p แบบ Parallel + Cache/Resume (รันหลังเจ้าของผ่าน Contact Sheet แล้ว)

```bash
.venv/bin/python episodes/EP002/motion/render_ep002.py render --full --workers 8 --voice-dir episodes/EP002/audio/voice
```

หมายเหตุ:
- ใช้ไฟล์เสียงจริงที่มีอยู่บน VM (`episodes/EP002/audio/voice/*.wav` 22 คิว กับ R02 อีก 1 คิว) **ไม่เจนเสียงใหม่และไม่แก้ Timeline**
- มี **SHA-256 Cache/Resume** ต่อช็อตที่ `episodes/EP002/motion/cache/shots_1080/` หากหยุดกลางทางสามารถรันคำสั่งเดิมซ้ำเพื่อต่อจากช็อตที่ค้างได้ทันที
- ผลลัพธ์สุดท้าย: `episodes/EP002/motion/output/1080/EP002_master_1080p.mp4`, `EP002_captions.srt`, `qa_report.json`, `SHA256SUMS`

### ตรวจ Offline (ไม่ต้องเรนเดอร์)

```bash
python3 episodes/EP002/motion/render_ep002.py plan
```
