# EP002 Voice Production (`episodes/EP002/audio/`)

ชุดเตรียมคิวพากย์เสียงและรายการ SFX สำหรับ **EP002 · แชร์ก่อน วิ่งทีหลัง** ตามบท **G1 v1.4** (`episodes/EP002/EP002_G1_STORY.md`) และ `episodes/EP002/EP002_shot_list_g1.csv` บนฐาน `work @ 3118926`

- **Pipeline**: ใช้ `.agents/skills/wit-production/scripts/tts.py` เดิมโดยตรง (`gemini-3.8-flash-tts`, `v1beta/interactions`, Pure Python 3.12 stdlib + FFmpeg/ffprobe — ไม่แก้ Engine, ไม่ต้องรัน Node/Playwright)
- **สถานะ Timeline**: `timeline_locked: false` — **ยังไม่ล็อก Timeline** ใช้ค่าร่าง G1 v1.4 (120 วิ / 2,880 เฟรม @ 24 fps) เพื่อเทียบระยะเวลาหลังสร้างเสียงจริงเท่านั้น
- **ความปลอดภัย**: ไม่เก็บ `GEMINI_API_KEY` ใน Repo/Log/Manifest/ZIP และมีตัวกรอง secret ก่อนสร้าง ZIP ทุกครั้ง

---

## 1. คำสั่งเดียวสำหรับเจ้าของรันบน VM (Ubuntu 24.04)

> ตรวจสอบก่อนรันว่าตั้งค่า `GEMINI_API_KEY` ใน Environment แล้ว (`test -n "$GEMINI_API_KEY" && echo OK`) และมี `ffmpeg`/`ffprobe` บน PATH

### 1.0 Opening Voice R02 — เจนเฉพาะ `SC01_SH02` (ห้ามเจนอีก 22 คิวซ้ำ)
สำรอง `voice/SC01_SH02.wav` และ `voice/raw/SC01_SH02.wav` เดิมอัตโนมัติ → เจนเฉพาะ `SC01_SH02` 1 คิว (`Charon` B+C) → วัดความยาวจริงเทียบเป้าหมาย `<= 6.80 วิ` → ส่งออก WAV ให้เจ้าของฟังที่ `episodes/EP002/audio/SC01_SH02_R02_review.wav`:
```bash
python3 episodes/EP002/audio/run_ep002_voice.py --execute --cue SC01_SH02 --max-requests 1 --max-cost-usd 0.02 --backup-existing --max-duration-sec 6.8 --export-review episodes/EP002/audio/SC01_SH02_R02_review.wav --no-zip
```
*(หากต้องการทดสอบ Dry Run เฉพาะคิวนี้ก่อนโดยไม่เรียก API: `python3 episodes/EP002/audio/run_ep002_voice.py --dry-run --cue SC01_SH02`)*

### 1.1 สร้างเสียงครบ 23 คิว + วัดระยะเวลาจริง + แพ็ก ZIP ส่งกลับ (คำสั่งเดียว)
```bash
python3 episodes/EP002/audio/run_ep002_voice.py --execute
```
คำสั่งนี้จะทำครบ 3 ขั้นต่อเนื่องในครั้งเดียว:
1. สร้างเสียงทุกคิวผ่าน `gemini-3.8-flash-tts` (`--rpm 15 --concurrency 1 --max-requests 30 --max-cost-usd 0.25`) พร้อม **SHA256 Cache / Resume** (รันซ้ำได้ทันทีหากหยุดกลางทางหรือชน 429 โดยไม่ยิงซ้ำคิวที่สำเร็จแล้ว)
2. วัดระยะเวลาเสียงจริงรายคิวทุกไฟล์ด้วย `ffprobe` → เขียน `episodes/EP002/audio/voice/tts_timing_report.json`, `voice/duration_report.json` และ `voice/duration_report.md`
3. แพ็กไฟล์ส่งกลับที่ `episodes/EP002/audio/EP002_voice_pack.zip` (รวม `voice/*.wav`, `voice/raw/*.wav`, รายงานระยะเวลา, `tts_manifest.json`, `usage.json`, `SHA256SUMS` พร้อม secret guard)

### 1.2 คำสั่งเสริม (Dry Run / ตรวจ Offline / เจนซ้ำเฉพาะคิว)
```bash
# Dry Run (Offline — ไม่เรียก API, ไม่ต้องมี Key)
python3 episodes/EP002/audio/run_ep002_voice.py --dry-run

# ตรวจ Offline + Mock E2E (Cache/Resume + วัดเวลา + ZIP)
python3 episodes/EP002/audio/run_ep002_voice.py --check-offline

# เจนซ้ำเฉพาะคิวเดียว (เช่น ปรับจังหวะ SH01 หรือ SH16_L01)
python3 episodes/EP002/audio/run_ep002_voice.py --execute --cue SC01_SH01 --force

# วัดระยะเวลาใหม่ / แพ็ก ZIP ใหม่โดยไม่เรียก API
python3 episodes/EP002/audio/run_ep002_voice.py --measure-only
python3 episodes/EP002/audio/run_ep002_voice.py --zip-only
```

---

## 2. สรุป Casting & คิวพากย์ (23 คิว · 7 เสียง ไม่ซ้ำ Voice ID)

| Character ID | ตัวละคร | Voice ID | อ้างอิงทะเบียน Casting | จำนวนคิว | อารมณ์ที่ใช้ |
|---|---|---|---|---:|---|
| `NARRATOR` | ผู้บรรยายหลัก | `Charon` | Casting 01 (B+C หลักช่อง) | 12 | `deadpan`, `conversational`, `amused`, `suspense` |
| `FASAI` | ฟ้าใส (`01A`) | `Aoede` | Casting 01 (ธรรมชาติ) | 3 | `urgent`, `shocked`, `deadpan` |
| `TAXI` | แท็กซี่ (`24A`) | `Fenrir` | Casting 01 (เหน่อเล็กน้อย ตลก) | 4 | `deadpan`, `conversational`, `shocked` |
| `WIN_MOTO` | พี่วิน (`07A`) | `Orus` | Casting 01 (ชายหลัก) | 1 | `deadpan` |
| `AUNTIE_JIM` | ป้าจิ๋ม (`10A`) | `Gacrux` | Casting 02 (หญิงสูงวัย ผ่านแล้ว) | 1 | `urgent` |
| `NURSE` | พยาบาล รพ. H01 (`19A`) | `Laomedeia` | Casting 02 (หญิงผู้ใหญ่) | 1 | `urgent` |
| `FACTORY_WORKER` | พนักงานโรงงาน (`21A`) | `Iapetus` | Casting 02 (ชายสูงวัย ผ่านแล้ว — แยกจาก `Orus`) | 1 | `conversational` |

### จุดสำคัญในบทพากย์
- **Charon Deadpan & Suspense**: ใส่ `<short pause>` ก่อนจังหวะตบมุกและช่วงพลิกอารมณ์ทุกจุด พร้อมปรับ Style Prompt รายคิว (`SC01–SC03` โทน B หน้าตาย/เสียดสี → `SC04–SC06` โทน C ลดเสียงต่ำระทึก) และแยก `SC06_SH19_L01` / `SC06_SH19_L02` เว้นช่องเงียบ `15f (~0.6s)` ตามบท G1 v1.4
- **จุดเซนเซอร์เดียวในตอน (`SC05_SH16`)**: แยกเป็น 2 คิวขาดจากกัน — `SC05_SH16_L01` (`"เฮ้ย!"`) และ `SC05_SH16_L02` (`"พี่ไม่ได้หลับใช่มั้ย?!"`) วางช่องว่างสำหรับ SFX `[ติ๊ด!]` 1010 Hz (~0.33s / 8f) ตรงกลาง **ห้ามส่งคำหยาบหรือ `[ติ๊ด!]` เข้า TTS**
- **การออกเสียง (`voice_profiles.json`)**: เพิ่ม `"กรุงเทพฯ": "กรุงเทพ"` ร่วมกับ `"อโศก": "อะโศก"` และ `"รพ.": "โรงพยาบาล"` จากไฟล์กลาง
- **`SC06_SH20`**: End Card เงียบ 2 วินาที (ไม่มีคิวพากย์)

---

## 3. ผล Dry Run & ประมาณการค่าใช้จ่าย (`gemini-3.8-flash-tts`)

- **จำนวนคิว**: `23` คิว (ประมาณความยาวเสียงพูดรวม `~111.8 วินาที`)
- **ประมาณการ Token**: `4,109` input text tokens / `2,794` output audio tokens (25 tok/s)
- **ค่าใช้จ่ายประมาณการต่อ 1 รอบเต็ม (ยังไม่หัก Cache Hit)**:
  - **เรตปี 2026** (`$0.50 / 1M` in, `$9.00 / 1M` out): **`$0.02720`** *(ประมาณ **0.95 บาท** @ 35 THB/USD)*
  - **เรตปี 2027+** (`$1.00 / 1M` in, `$18.00 / 1M` out): **`$0.05440`** *(ประมาณ **1.90 บาท** @ 35 THB/USD)*

---

## 4. รายการ SFX และการตรวจของเดิมที่ใช้ซ้ำได้ (`sfx_plan.json`)

- **ของเดิมใน Repo ที่ใช้ซ้ำได้ทันที (Procedural / Commercial Safe)**:
  - `sound.py` → `beep` (`1010 Hz`) สำหรับจุดเซนเซอร์ `[ติ๊ด!]` ที่ `SC05_SH16`
  - `effects.py` → `step`, `rush`, `impact`, `pulse`, `siren` (และ `ping` ใช้เป็น draft ได้ แต่รอบจริง G6 ควรแยกโทนแจ้งเตือนแชตให้ห่างจาก `1010 Hz` ชัดเจน)
  - `production/lib/audio.py` → `crowd_rumble`, `tense_drone`, `phone_buzz`
- **รายการที่ต้องจัดหาเพิ่มพร้อมตรวจสิทธิ์เชิงพาณิชย์ในขั้น G6**:
  - กระจกรถยนต์ไฟฟ้าเลื่อนขึ้น (`SH04`)
  - แจ้งเตือนแชตรัวที่ไม่ซ้ำแบรนด์และแยกโทนจาก `[ติ๊ด!]` 1010 Hz (`SH08`, `SH09`, `SH10`, `SH18`)
  - แตรรถติดกรุงเทพฯ และบรรยากาศถนน/ฝนตก (`SH01`, `SH03`, `SH04`, `SH07`, `SH10`, `SH11`, `SH15`, `SH16`, `SH18`)
  - เครื่องยนต์แท็กซี่เดินเบา + ฝนกระทบกระจก + ประตูแท็กซี่เปิดพรวด (`SH15`, `SH16`)
  - เสียงห้องรอตรวจ รพ. (`SH12`), โรงงานกะดึก + เครื่องสแกนบัตรไฟเขียว (`SH17`), และเสียงไฟถนนดับวูบ (`SH18`, `SH19`)

---

## 5. ไฟล์ในโฟลเดอร์นี้

- `ep002_voice_plan.json` — แผนคิวพากย์ทั้ง 20 ช็อต (23 คิว + 1 จุดเซนเซอร์) แบบ Unlocked Timeline
- `voice_profiles.json` — Override ตัวละคร EP002 ทั้ง 7 เสียงตาม Casting 01–02 และคำออกเสียงเฉพาะ
- `sfx_plan.json` — ทะเบียน SFX ที่ใช้ซ้ำได้จาก Repo และรายการที่ต้องจัดหาเพิ่ม/ตรวจสิทธิ์ใน G6
- `run_ep002_voice.py` — สคริปต์คำสั่งเดียวสำหรับ Dry Run, Execute (Cache/Resume), วัดระยะเวลา และแพ็ก ZIP ส่งกลับ
