# คู่มือ Gemini 3.8 Flash TTS (`studio.py tts`)

ระบบเจนเสียงพากย์ภาษาไทยอัตโนมัติจาก `episode.json` เชื่อมต่อระบบ `sound.py` เดิม (48 kHz stereo PCM, `loudnorm -14 LUFS`, `contacts.json`, SFX, censor `beep`, SRT) โดยใช้ **Python 3.12 stdlib + FFmpeg เดิม** ไม่เพิ่ม pip dependency

- **Model ที่อนุญาต:** `gemini-3.8-flash-tts` เท่านั้น (ผ่าน API **`v1beta/interactions`**)
- **Endpoint Lock & Security:** ล็อกปลายทางเป็น `https://generativelanguage.googleapis.com/v1beta/interactions` เท่านั้น บล็อก HTTP Redirect ทั้งหมด และไม่อนุญาตให้ Config หรือ CLI เปลี่ยนปลายทางเมื่อใช้ `GEMINI_API_KEY` จริง
- **ห้ามใช้ Flash-Lite:** `gemini-3.8-flash-lite-tts` ยังไม่รองรับภาษาไทย (`—` ในตาราง Google Docs) สคริปต์จะบล็อกทันทีและไม่สลับโมเดลอัตโนมัติ
- **ค่าเริ่มต้นปลอดภัย:** รัน `studio.py tts` จะเป็น **Offline Dry-Run** เสมอ ต้องใส่ `--execute` เท่านั้นจึงจะยิง API จริง
- **แก้เสียงไม่เรนเดอร์ภาพใหม่:** `movie_name()` แฮชเฉพาะฟิลด์ภาพ (`VISUAL_SHOT_KEYS`) แก้ `text` / `speech` / `lines` / `captions` / WAV แล้วใช้ `silent-*.mp4` เดิมซ้ำได้ทันที

---

## 1. ติดตั้งจาก Fresh Clone (ครั้งเดียว · รันจาก root ของ Repo)

บน Fresh Clone ยังไม่มีไฟล์ `creative/pose_rig/output/f3-*.js` (ไม่ถูก track ใน Git) จึงต้องมี **Node.js 20+** และรัน **`node creative/pose_rig/build.mjs`** ก่อนรัน `studio.py plan` / `tts` / `video` / `finish` / `qc`

### Ubuntu 24.04 (เครื่อง Render Node / Dev)
```bash
sudo apt-get update && sudo apt-get install -y python3.12-venv ffmpeg fonts-noto-core libsndfile1
bash setup.sh
node creative/pose_rig/build.mjs
python3 --version && node --version && ffmpeg -version | head -n 1 && ffprobe -version | head -n 1
```

### Windows 11 (Notebook / Desktop · PowerShell)
```powershell
# 1) ติดตั้งเครื่องมือหลัก (ข้ามตัวที่มีแล้วได้)
winget install --id Python.Python.3.12 -e
winget install --id OpenJS.NodeJS.LTS -e
winget install --id Gyan.FFmpeg -e

# 2) ปิดแล้วเปิด PowerShell ใหม่ที่ root ของ Repo แล้วตรวจคำสั่งบน PATH
py -3.12 --version
node --version
ffmpeg -version | Select-Object -First 1
ffprobe -version | Select-Object -First 1

# 3) สร้าง .venv และติดตั้ง Python dependencies จาก requirements.txt ที่ root ของ Repo
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r .\requirements.txt
.\.venv\Scripts\python.exe -m pip check

# 4) สร้างไฟล์ Rig/Catalog ที่จำเป็นก่อนรัน studio.py (จำเป็นบน Fresh Clone)
node .\creative\pose_rig\build.mjs
```
*(หากต้องการเรนเดอร์วิดีโอด้วย Playwright บน Windows ให้รัน `.\.venv\Scripts\python.exe -m playwright install chromium` เพิ่ม)*

---

## 2. ตั้งค่า `GEMINI_API_KEY` ครั้งเดียวแบบปลอดภัย

ห้ามใส่ Key ลงใน Repo, `episode.json`, `voice_profiles.json`, Log หรือ ZIP (`.gitignore` และ `bundle.py` กัน `.env*`, `*.key` และแพตเทิร์น `AIza...` ให้อัตโนมัติ)

### Windows 11 (PowerShell — เก็บเป็น User Environment Variable)
```powershell
[Environment]::SetEnvironmentVariable("GEMINI_API_KEY", "YOUR_KEY_HERE", "User")
# ปิดแล้วเปิด PowerShell ใหม่ จากนั้นตรวจว่ามีค่าโดยไม่พิมพ์คีย์ออกหน้าจอ:
if ($env:GEMINI_API_KEY) { "GEMINI_API_KEY is set" } else { "MISSING" }
```

### Ubuntu 24.04 (`~/.bashrc`, สิทธิ์ `600`)
```bash
echo 'export GEMINI_API_KEY="YOUR_KEY_HERE"' >> ~/.bashrc
chmod 600 ~/.bashrc
source ~/.bashrc
# ตรวจว่ามีค่าโดยไม่พิมพ์คีย์ออกหน้าจอ:
test -n "$GEMINI_API_KEY" && echo "GEMINI_API_KEY is set" || echo "MISSING"
```

---

## 3. ตำแหน่ง Config และ Cache นอก Repo (ปรับได้)

- `WIT_TTS_CACHE_DIR` — ย้ายโฟลเดอร์ Cache เสียงดิบ (ค่าเริ่มต้นอยู่นอก Repo:
  - Windows: `%LOCALAPPDATA%\wit-studio\tts-cache`
  - Linux/macOS: `$XDG_CACHE_HOME/wit-studio/tts-cache` หรือ `~/.cache/wit-studio/tts-cache`)
- `WIT_VOICE_PROFILES` หรือ `--profiles` — ใช้ไฟล์ `voice_profiles.json` นอก Repo
- Override เฉพาะตอน: วาง `voice_profiles.json` ไว้ในโฟลเดอร์ตอน หรือกำหนดใน `episode.json`

---

## 4. คำสั่งใช้งาน (คัดลอกรันได้จาก root ของ Repo)

### 4.1 Dry Run (Offline — ไม่เรียก API, ไม่ต้องมี Key)

**Ubuntu / Bash:**
```bash
PY=.venv/bin/python
P=.agents/skills/wit-production/scripts/studio.py
$PY "$P" init /tmp/tts_demo --template tts_test_3cues.json
$PY "$P" tts /tmp/tts_demo
```

**Windows 11 / PowerShell:**
```powershell
$PY = ".\.venv\Scripts\python.exe"
$P  = ".\.agents\skills\wit-production\scripts\studio.py"
$DEMO = Join-Path $env:TEMP "tts_demo"
& $PY $P init $DEMO --template tts_test_3cues.json
& $PY $P tts $DEMO
```

### 4.2 ทดสอบจริง 3 คิวสำหรับเจ้าของ (คุมเพดานคำขอและงบ)

**Ubuntu / Bash:**
```bash
$PY "$P" tts /tmp/tts_demo --execute --max-requests 3 --max-cost-usd 0.05
```

**Windows 11 / PowerShell:**
```powershell
& $PY $P tts $DEMO --execute --max-requests 3 --max-cost-usd 0.05
```

ผลลัพธ์อยู่ใน `tts_demo/voice/`:
- `raw/<cue_id>.wav` — เสียงดิบจาก API (24 kHz mono)
- `<cue_id>.wav` — เสียงแปลงให้ `sound.py` (48 kHz stereo PCM s16le)
- `tts_manifest.json` — ประวัติ hash/duration ต่อคิว (ไม่มี API key)
- `usage.json` — บันทึก Token และต้นทุนประเมินสะสม
- `tts_timing_report.json` — ผลเทียบความยาวเสียงจริงกับ Timeline

### 4.3 แก้เฉพาะคิวเดียว / Manual Override
```bash
# Ubuntu: เจนซ้ำเฉพาะ 1 คิว
$PY "$P" tts /path/to/EP002 --execute --cue SH02_CHARON_SUSPENSE --force
```
```powershell
# Windows (PowerShell): เจนซ้ำเฉพาะ 1 คิว
& $PY $P tts "C:\path\to\EP002" --execute --cue SH02_CHARON_SUSPENSE --force
```
- **Manual WAV Override:** วางไฟล์เสียงอัดเองไว้ที่ `<EP_DIR>/voice/manual/<cue_id>.wav` หรือระบุ `"manual_audio": "voice/custom_take.wav"` ใน `episode.json` — ระบบจะไม่เรียก API ทับไฟล์ manual และ `sound.py` จะดึงไฟล์นี้ไปมิกซ์ก่อนอัตโนมัติ

### 4.4 ผลิตเสียงเต็มตอน (Resume ได้หากหยุดหรือชน 429)

**Ubuntu / Bash:**
```bash
$PY "$P" plan /path/to/EP002
$PY "$P" tts /path/to/EP002
$PY "$P" tts /path/to/EP002 --execute --rpm 15 --concurrency 1 --max-requests 80 --max-cost-usd 0.50
$PY "$P" video /path/to/EP002 --workers 2
$PY "$P" finish /path/to/EP002
$PY "$P" qc /path/to/EP002
```

**Windows 11 / PowerShell:**
```powershell
$EP = "C:\path\to\EP002"
& $PY $P plan $EP
& $PY $P tts $EP
& $PY $P tts $EP --execute --rpm 15 --concurrency 1 --max-requests 80 --max-cost-usd 0.50
& $PY $P video $EP --workers 2
& $PY $P finish $EP
& $PY $P qc $EP
```
*(หากแก้เฉพาะบทพูด/WAV ภายหลัง ข้ามขั้น `video` แล้วรัน `tts --execute` → `finish` → `qc` ได้เลย)*

---

## 5. ข้อกำหนดบทพูด & แท็ก

- แยกข้อความแสดงซับ (`text` / `captions`) ออกจากข้อความส่งพากย์ (`speech`) ได้
- คำย่อ/ชื่อเฉพาะแก้ได้ใน `voice_profiles.json` → `pronunciation` (เช่น `BTS` → `บีทีเอส`, `กทม.` → `กรุงเทพมหานคร`, `อโศก` → `อะโศก`)
- คำกำกับใน `[...]`, `(...)`, `{...}` และชื่อผู้พูดหน้าบรรทัด เช่น `ผู้บรรยาย:` จะถูกตัดออกอัตโนมัติ
- **`[ติ๊ด!]`** จะถูกตัดออกจากข้อความพากย์ (และแจ้ง `[WARN] CENSOR_SPLIT` หากอยู่กลางประโยค เพื่อให้แยกคิวก่อน/หลังเสียงบี๊บตาม Bible)
- Inline vocal tags ที่อนุญาต (ตามเอกสาร Gemini 3.8 TTS): `<short pause>`, `<long pause>`, `<pause>`, `<laugh>`, `<chuckle>`, `<sigh>`, `<gasp>`, `<breath>`, `<cough>`, `<clear throat>`, `<yawn>`, `<hum>`
- รองรับหลายตัวละคร/หลายประโยคต่อช็อตผ่านฟิลด์ `"lines": [{"id": "...", "character": "...", "emotion": "...", "speech": "...", "text": "...", "delay": 0, "gap": 4, "gain": 1.0}]`

---

## 6. ราคาอ้างอิง & ข้อจำกัดที่ทราบ (จาก Google Docs ธ.ค. 2026)

- **Pricing (`gemini-3.8-flash-tts`, 25 audio tokens/วินาที):**
  - Free Tier: ฟรี (Google อาจนำข้อมูลไปปรับปรุงบริการตาม Terms)
  - Paid Standard ถึง **31 ธ.ค. 2026**: `$0.50 / 1M` text input, `$9.00 / 1M` audio output (~`$0.00225` ต่อเสียง 10 วิ)
  - Paid Standard ตั้งแต่ **1 ม.ค. 2027**: `$1.00 / 1M` text input, `$18.00 / 1M` audio output (~`$0.0045` ต่อเสียง 10 วิ)
  - สคริปต์คำนวณเรต 2026/2027 ให้อัตโนมัติตามวันที่ UTC
- **Concurrency:** มีรายงานบนฟอรัม Google ว่ายิงหลาย request พร้อมกันเกิน 2 เส้นอาจค้างโดยไม่คืน 429/503 จึงตั้งค่าเริ่มต้น `--concurrency 1` (hard cap สูงสุด `2`) และ timeout `45s`
- **Quota Tier 1:** บางบัญชีอาจติดเพดาน **100 RPD** สคริปต์จึงหยุดทันทีเมื่อเจอ HTTP 429 (`RESOURCE_EXHAUSTED`) โดยไม่วน retry และบันทึก `usage.json` + `tts_manifest.json` เพื่อ `--execute` ต่อ (resume) ได้ภายหลัง
- **เสียงท้ายประโยค:** บางคำขอ raw API อาจมีเสียงซ่าสั้น ๆ ~50–150 ms ท้ายประโยค ควรฟังตรวจจริงในการทดสอบ 3 คิวแรกก่อนขยายเต็มตอน
- **ไม่ตัดคำ/ไม่เร่งเสียงอัตโนมัติ:** หากเสียงยาวเกินช็อต ระบบจะแจ้ง `TTS_TOO_LONG` พร้อมจำนวนเฟรมที่เกิน และ `sound.py` จะหยุดไม่ยอมตัดเสียง
- **Puck (`SECONDARY_MALE`):** ยังเป็นเสียงทดลอง ต้องฟังตรวจสำเนียงและโทนจริงในการทดสอบ 3 คิว

## ล็อกเสียงเมื่อแก้บทเพียงบางคิว

วาง voice_profiles.json คู่กับ episode.json ค่าจาก --profiles แทนที่ไฟล์รายตอน ห้ามแทนด้วยโปรไฟล์ผู้บรรยายเดี่ยวเมื่อมีหลายบทบาท ตัวละครที่ระบุ character ต้องมี voice จากโปรไฟล์หรือระบุให้ชัดในคิว

สำหรับตอนที่เลือกล็อก ให้เก็บ tts_lock.cues เป็นตารางตาม ID มี character, voice และ cache_key จากแผนที่ตรวจแล้ว และ tts_lock.allow_generate เป็นรายการ ID ที่อนุญาตให้ส่งสร้างใหม่ รายการว่างปิดการสร้างทั้งชุด ระบบตรวจแผนเต็มก่อนจำกัดด้วย --cue ถ้าขาดแคชนอกสิทธิ์ จะแสดง restore_locked_take ใน --dry-run และหยุดชุดที่เลือกก่อนเรียก API ใน --execute แม้ใช้ --force ตรวจไฟล์ manual และ waveform ต่างหาก ตัวอย่างใน repo ดู episodes/S01-story/directors-cut-v2/README.md
