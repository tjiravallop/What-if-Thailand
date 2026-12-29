# What If Thailand · คิวงาน Active ยุค 2.5D (อัปเดต 27 ธ.ค. 2026)

**03 มูฟ · Phase 2 รอ 00 ตรวจ** [Motion Library และ Preview](creative/library/motion/PHASE2.md) · [Skill](.agents/skills/wit-motion-reuse/SKILL.md) · READY 34 (native 26 + Adapter 8) / ADAPT 187 / MISSING 12 · wit/library/motion
## P3-F · 00 ต้น · สาขาทดลอง wit/p3/unified-integration · รอ 06 ตรวจอิสระ

รวมจาก work b67b683 พร้อม REF_002 และ REF_003, P3-D 9f7ba8a, ภาพ ff4cbd3, ศิลป์ 09de684, เสียง a3e2e4f และ OneScene 0aee49e เฉพาะโมดูลและเดโม ดู [ผลตรวจและคิว 06](docs/p3_unified/F.md) สถานะ E ด้านล่างเป็นบันทึกตอนส่งงาน ใช้ภายในเท่านั้น ยังไม่เปิด G/H หรือผลิตตอนจริง

**02 อาร์ต · P3-E.2** · [สัญญาและ Mockup](creative/environments/stage_25d_art/p3e/README.md) บน wit/p3/unified-art จาก 9f7ba8a · รอ 00 ตรวจ E.2 และ 03 ตรวจ runtime · ภายในเท่านั้น

> **ทิศทางล่าสุดจากเจ้าของ:** ระบบผลิตหลักคือ **Stage 2.5D (HD-2D, Three.js + SwiftShader) + P9 + Studio + Gemini TTS + QC/Delivery** · **EP001 จะรีบูตใหม่ทั้งหมดบนระบบ 2.5D** (งาน EP001 2D ยุคเก่า V1/V2/v1.4 และประวัติก่อน 2.5D ปิดเข้า Archive ที่ [`docs/archive/PROJECT_STATUS_PRE_25D.md`](docs/archive/PROJECT_STATUS_PRE_25D.md) — ไม่ต้องเปิดอ่านเป็นค่าเริ่มต้น) · **เสียงและ Asset ที่ใช้ซ้ำได้** (Signature B, Charon TTS, Casting, P9, `T14–T48`) รวมไว้ใน [ASSET_INDEX.md](ASSET_INDEX.md) · โฟลเดอร์ Drive หลัก: [`What if : Thailand`](https://drive.google.com/drive/folders/1ckAk9cMxZK34VRb7K1XgUt-4QF5vZIFD) (`1ckAk9cMxZK34VRb7K1XgUt-4QF5vZIFD`)

---

## P3-E.1 · 03 มูฟ · รอ 00 ตรวจภาพ

- `wit/p3/unified-visual` จาก P3-D `9f7ba8a` · [ภาพและผล Dev](creative/bts_unified_demo/README.md) · opt-in 4 ช็อต 312f ตรวจภาพตัวอย่างและกระจกสองฝั่ง · ส่ง 06 ตรวจ f231–248 · ภายในเท่านั้น รอสิทธิ์ P3-C.1

## P3-D · BTS Visual Integration · รอ 00 ตรวจภาพ

- **03 มูฟ** · `wit/p3/bts-integration` · work `9fd0698` + P3-B `62a9b64` + P3-C `4f0c74b` · [เดโม 4 ช็อต](creative/bts_visual_demo/README.md) · [ภาพเทียบ 8 คู่](creative/bts_visual_demo/before_after.jpg) · [ผลตรวจ](creative/bts_visual_demo/REPORT.md)
- ใช้ภายในเท่านั้น วัสดุ P3-C.1 รอตรวจสิทธิ์ ยังไม่เปิด P3-E ไม่แก้ตอนจริง

## P3-B · BTS 2.5D · ผ่าน Architecture Review

- **03 มูฟ** · `wit/p3/bts-geometry` จาก work `9fd0698` อ้างอิง P3-A `dff77ea` · [Pilot 4 ช็อต](creative/bts_25d_demo/README.md) · [ผลตรวจ](creative/bts_25d_demo/REPORT.md) · ภายในรถ ประตู และชานใช้พิกัดร่วมกัน เก็บสีทดสอบไว้เทียบ P3-D ยังไม่มีท่านั่งและจับราวใน Stage P9 ไม่ใช้กับตอนจริงจนกว่าจะผ่านรีวิว

## 1. สถานะสาย P2 & โครงสร้าง 2.5D (ฐาน `wit/p2/integration @ 6a075ab` · ดู [docs/P2_NEXT.md](docs/P2_NEXT.md))

- **P3-E.3 · 04 โทน · รอ 00 ฟัง** [Unified Foley](docs/p3_unified/audio/E3.md) เปิดเฉพาะงาน 14 ประเภท A/B 192f ผ่านหลังปรับขาเข้า Pilot AAC เดิม −14.71 LUFS ขาด H01–H07 สำหรับประกอบใหม่
- **จัดระเบียบลด Usage (`wit/p2/slim-25d`, แตกจาก `wit/p2/integration @ 6a075ab`):** ลด `.agents/skills/` เหลือ 4 สกิล Active (ย้าย 7 สกิล AIhubSkill เก่าไป `docs/archive/legacy_skills/`), ย่อเอกสาร Always-On (`AGENTS.md`, `PROJECT_STATUS.md`), แยก [docs/RENDER_NODE.md](docs/RENDER_NODE.md), เพิ่ม `wit-handoff` และ [ASSET_INDEX.md](ASSET_INDEX.md)
- **P2-E / P2-F / P2-G / P2-H (ส่วนออฟไลน์ + CI · ผ่านแล้วบน `6a075ab`):**
  - GitHub Actions ผ่านทั้ง `P2-E CI` (run `52075596683`) และ `Rig handoff` (run `52075596670`)
  - ตรวจ Pilot local 5/5 ชุด + ตรวจ H02 registry กับ Pilot timing + ตรวจไฟล์อ้างอิง `wit/p1/pilot @ 64bc181` SHA ตรง 5/5 และภาพ B 576f ตรงแฮชเดิม (คง A ย้อนกลับ)
  - **ค้างส่วนรีวิวคน:** 06 ตรวจชุด compose A เต็มเทียบ B + ฟังเทียบบนมือถือจริง + ทดลองกับเทค Charon อิสระอีก 1 ประโยค + ตรวจสิทธิ์เชิงพาณิชย์ก่อนเผยแพร่
- **P2-I ซ้อมออฟไลน์ผ่าน · รอคนดูบนมือถือ 1×:** [EP002 R03 SH19–21](docs/P2_NEXT.md#p2-i-trial) 12 วิ 540p รวม 4 ช็อต 785.64 วิ เปลี่ยนหนึ่งวลี 2.10 วิ เรนเดอร์ภาพเพิ่ม 0 ช็อต ภาพตรง 288/288f · ตรวจป้ายบนจอและคัตพยาบาลก่อนใช้จริง

## 2. คิวผลิตตอน (EP001 2.5D Reboot · EP002 · EP003 · Pilot)

- **EP001 (รีบูต 2.5D ใหม่ทั้งหมด):** ไม่ต่อยอดภาพจาก EP001 2D เดิม — ดึงเฉพาะเสียง/Signature B/Casting และคลัง P9 + `T14–T48` ที่ใช้ซ้ำได้จาก [ASSET_INDEX.md](ASSET_INDEX.md) เริ่มวางแผนใหม่บน Stage 2.5D + `wit-reel-direction`
- **Pilot P1 คิวถัดไป ([PILOT.md](production/pilots/hospital_queue/PILOT.md)):** P1-D เจ้าของเลือกเสียง B ภาพตรง A 576/576f · **ค้าง:** P1-A/B (ภาพ 6 ช็อต + คลิปเงียบ 540p) รอรีวิวเจ้าของ, P1-C ขาด VO จริง 7 คิว และ SFX 4 รายการ (`waiting_room`, `ticket_printer`, `chair_slide`, `warm_pad`) รอตรวจสิทธิ์
- **EP002 R03 (`wit/ep002/r03-g5-motion` @ `569fb40`, แยกอยู่นอกสาขานี้):** R03 G1 ผ่านแล้ว · **ค้าง:** R03 G2 (39 ช็อต 140 วิ) รอรีวิว/ล็อกเวลาหลังฟังเสียงจริง, คลิป `EP002_R03` บน Drive รอตรวจ QA และสิทธิ์ SFX ก่อนรวมเข้า `work`
- **S01 & EP003 Story:** [S01 Director’s Cut V2](episodes/S01-story/directors-cut-v2/README.md) (EP001–003, 120 คิว) และ [EP003 G1 R04/R05](episodes/EP003/r04/README.md) (40 คิว, 149 วิ) รอเจ้าของรีวิว G1 และทดสอบเวลาเสียงจริง

## 3. เอนจิน สกิล Rig และคลัง Asset (สถานะใช้งาน)

- **02 P3-A · ผ่าน Architecture Review** [แบบ BTS และภาพเทียบ P9 สามมุม](creative/environments/stage_25d_art/p3/README.md) · ตรวจคลัง 239 ไฟล์ เสนอ 20 ชุดประกอบ ส่งต่อ 03 ตรวจรอยต่อ ยังไม่เรนเดอร์ BTS หรือเปิดผลิตจริง
- **02 P3-C · ผ่าน Architecture Review รอตรวจสิทธิ์** [วัสดุ BTS](creative/environments/stage_25d_art/p3c/MATERIAL_QC.md) ครบ 20 kits ส่ง 03 ทดลอง UV และแสง ค้างตรวจสิทธิ์และ Stage จริง

- **Stage 2.5D (HD-2D):** ผ่าน Benchmark CPU VM แล้ว (`docs/STAGE_25D_SPEC.md`) พร้อมใช้ opt-in `"mode": "stage_25d"` + `rig: "p9"`
- **คลังเรฟ** [REF_003](docs/references/REF_003_REUSABLE_DIRECTION_TECHNIQUES.md) เพิ่มวิธีเทียบภาพตามเวลาและทดสอบ A/B ต่อจาก REF_002 ข้อเสนอรอทดลอง ยังไม่ได้ตรวจเสียงต้นทาง
- **สกิล `wit-reel-direction`:** รวมแนวทาง 9 สกิลเดิมพร้อมโปรไฟล์ WIT 2.5D (`AUDIT.md` ผ่านแล้ว) · รอเจ้าของรีวิวและทดสอบบน renderer ล่าสุด
- **Rig P9 & Casting:** `eatDrink` รอบใหม่ + Master Rig 96 ท่า × 8 มุม รอรีวิว · Gemini TTS Casting 01–02 (ผ่านชายสูงวัย 3, หญิงสูงวัย 3, เด็กชาย 2) เหลือเลือกคิว 09–12 และเด็กหญิงยังว่าง
- **F3 Asset Factory & Render Node:** คัด FAR 15 ภาพรอ PNG ต้นฉบับ+SHA-256 · Render Node (`wit/p8/node-safety`, ดู [docs/RENDER_NODE.md](docs/RENDER_NODE.md)) เหลือ benchmark `P8_NODE_BENCH_10S_R01`
- **ก่อนเผยแพร่ (G7):** ตรวจบนมือถือจริงทั้งเปิด/ปิดเสียงและหลักฐานสิทธิ์เชิงพาณิชย์ตาม [PRODUCTION_COMPLIANCE.md](PRODUCTION_COMPLIANCE.md) — เจ้าของอนุมัติการเผยแพร่เท่านั้น
