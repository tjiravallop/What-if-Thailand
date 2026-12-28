# What If Thailand · คิวงาน Active ยุค 2.5D (อัปเดต 28 ธ.ค. 2026)

> **ทิศทางล่าสุดจากเจ้าของ:** ระบบผลิตหลักคือ **Stage 2.5D / One-Scene HD-2D (`wit-stage-onescene`, Three.js + SwiftShader) + P9 + Studio + Gemini TTS + QC/Delivery** · **EP001 จะรีบูตใหม่ทั้งหมดบนระบบ 2.5D One-Scene** โดยอิงสูตรล้านวิว [REF_002](docs/references/REF_002_THAI_2D_MILLION_BENCHMARK.md) (งาน EP001 2D ยุคเก่า V1/V2/v1.4 และประวัติก่อน 2.5D ปิดเข้า Archive ที่ [`docs/archive/PROJECT_STATUS_PRE_25D.md`](docs/archive/PROJECT_STATUS_PRE_25D.md) — ไม่ต้องเปิดอ่านเป็นค่าเริ่มต้น) · **เสียงและ Asset ที่ใช้ซ้ำได้** (Signature B, Charon TTS, Casting, P9, `T14–T48`, `soi_demo`) รวมไว้ใน [ASSET_INDEX.md](ASSET_INDEX.md) · โฟลเดอร์ Drive หลัก: [`What if : Thailand`](https://drive.google.com/drive/folders/1ckAk9cMxZK34VRb7K1XgUt-4QF5vZIFD) (`1ckAk9cMxZK34VRb7K1XgUt-4QF5vZIFD`)

---

## 1. สถานะสาย P2 & โครงสร้าง 2.5D (ฐาน `main @ 9d7f15c` · ดู [docs/P2_NEXT.md](docs/P2_NEXT.md))

- **จัดระเบียบลด Usage & เพิ่ม One-Scene + REF_002 (รวมเข้า `main` แล้ว):** `.agents/skills/` มี **5 สกิล Active** (`wit-production`, `wit-stage-onescene`, `wit-reel-direction`, `ffmpeg-skill`, `wit-handoff` · 7 สกิล AIhubSkill เก่าย้ายไป `docs/archive/legacy_skills/`), เพิ่ม [REF_002 Benchmark](docs/references/REF_002_THAI_2D_MILLION_BENCHMARK.md) (11 FB + 10 YT 1M+) และเอนจิน [wit-stage-onescene](.agents/skills/wit-stage-onescene/SKILL.md)
- **P2-E / P2-F / P2-G / P2-H (ส่วนออฟไลน์ + CI · ผ่านแล้วบน `6a075ab`):**
  - GitHub Actions ผ่านทั้ง `P2-E CI` (run `52084199003`) และ `Rig handoff` (run `52084198979`)
  - ตรวจ Pilot local 5/5 ชุด + ตรวจ H02 registry กับ Pilot timing + ตรวจไฟล์อ้างอิง `wit/p1/pilot @ 64bc181` SHA ตรง 5/5 และภาพ B 576f ตรงแฮชเดิม (คง A ย้อนกลับ)
  - **ค้างส่วนรีวิวคน:** 06 ตรวจชุด compose A เต็มเทียบ B + ฟังเทียบบนมือถือจริง + ทดลองกับเทค Charon อิสระอีก 1 ประโยค + ตรวจสิทธิ์เชิงพาณิชย์ก่อนเผยแพร่
- **P2-I (คิวถัดไปในแผน P2 · 00 ประสาน 01–06):** ซ้อมช่วงสั้น 10–15 วิจากบอร์ดที่อนุมัติ (มีคัตข้าม F3 ↔ Stage 2.5D + ทดสอบเปลี่ยนเสียง 1 วลีโดยเรนเดอร์ภาพใหม่ 0 ช็อต) แล้วค่อยอัปเดตวิธีใช้เข้า `wit-production` / `wit-reel-direction`

## 2. คิวผลิตตอน (EP001 2.5D One-Scene Reboot · EP002 · EP003 · Pilot)

- **EP001 (รีบูต 2.5D One-Scene · V2 3.6M-Grade + Live P9 Phone Clips · Stills QA ผ่าน 6/6 ด่าน):** อัปเกรดบทเป็นโครงเร่งเดือด V2 ([OUTLINE.md](episodes/EP001/onescene_v1/OUTLINE.md) · [scene.json](episodes/EP001/onescene_v1/scene.json) 22 บีต / 3,240f / 135 วิ · `tts.enabled: false`) + เพิ่มคลิปขยับจริงในจอมือถือแบบ 1 (`phone_clip_1750` บน `T15/far.png` และ `phone_clip_1745` บน `T17/far.png` ใช้ตัวละคร **P9 จริง** `05/Z05`, `26/26A`, `W08/T08`, `W16/T16`), แผนที่ 6 สถานีไล่ไฟทีละจุด (`bts_6stations_anim`) และ Survival Status Cards (`status_card`) · ผ่าน `--lint` (0 error/0 warning) และ `--stills-only` ครบ **Gate 1, 2, 3, 4, 5, 7** (ซับ 22/22 คิว) — **รอเจ้าของรีวิว Contact Sheet V2 (16 คีย์เฟรม + Ending Probe `f3120`) ก่อนเรนเดอร์พรีวิว/เสียงจริง**
- **Pilot P1 คิวถัดไป ([PILOT.md](production/pilots/hospital_queue/PILOT.md)):** P1-D เจ้าของเลือกเสียง B ภาพตรง A 576/576f · **ค้าง:** P1-A/B (ภาพ 6 ช็อต + คลิปเงียบ 540p) รอรีวิวเจ้าของ, P1-C ขาด VO จริง 7 คิว และ SFX 4 รายการ (`waiting_room`, `ticket_printer`, `chair_slide`, `warm_pad`) รอตรวจสิทธิ์
- **EP002 R03 (`wit/ep002/r03-g5-motion` @ `569fb40`, แยกอยู่นอกสาขานี้):** R03 G1 ผ่านแล้ว · **ค้าง:** R03 G2 (39 ช็อต 140 วิ) รอรีวิว/ล็อกเวลาหลังฟังเสียงจริง, คลิป `EP002_R03` บน Drive รอตรวจ QA และสิทธิ์ SFX ก่อนรวมเข้า `work`
- **S01 & EP003 Story:** [S01 Director’s Cut V2](episodes/S01-story/directors-cut-v2/README.md) (EP001–003, 120 คิว) และ [EP003 G1 R04/R05](episodes/EP003/r04/README.md) (40 คิว, 149 วิ) รอเจ้าของรีวิว G1 และทดสอบเวลาเสียงจริง

## 3. เอนจิน สกิล Rig และคลัง Asset (สถานะใช้งาน)

- **Stage 2.5D & One-Scene HD-2D:** ผ่าน Benchmark CPU VM (`docs/STAGE_25D_SPEC.md`) + เพิ่ม [wit-stage-onescene](.agents/skills/wit-stage-onescene/SKILL.md) (รองรับ `outdoor` / `indoor` / `transit|bts`, `pack_bkk_street`, `pack_indoor_room`, `pack_thai_mart`, 7-Gate QA และ `--export-wit-shot`)
- **สกิล `wit-reel-direction`:** รวมแนวทาง 9 สกิลเดิมพร้อมโปรไฟล์ WIT 2.5D (`AUDIT.md` ผ่านแล้ว) · รอเจ้าของรีวิวและทดสอบบน renderer ล่าสุด
- **Rig P9 & Casting:** `eatDrink` รอบใหม่ + Master Rig 96 ท่า × 8 มุม รอรีวิว · Gemini TTS Casting 01–02 (ผ่านชายสูงวัย 3, หญิงสูงวัย 3, เด็กชาย 2) เหลือเลือกคิว 09–12 และเด็กหญิงยังว่าง
- **F3 Asset Factory & Render Node:** คัด FAR 15 ภาพรอ PNG ต้นฉบับ+SHA-256 · Render Node (`wit/p8/node-safety`, ดู [docs/RENDER_NODE.md](docs/RENDER_NODE.md)) เหลือ benchmark `P8_NODE_BENCH_10S_R01`
- **ก่อนเผยแพร่ (G7):** ตรวจบนมือถือจริงทั้งเปิด/ปิดเสียงและหลักฐานสิทธิ์เชิงพาณิชย์ตาม [PRODUCTION_COMPLIANCE.md](PRODUCTION_COMPLIANCE.md) — เจ้าของอนุมัติการเผยแพร่เท่านั้น
