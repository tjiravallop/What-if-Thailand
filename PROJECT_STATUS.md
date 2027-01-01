# What If Thailand · คิวงาน Active ยุค 2.5D (อัปเดต 28 ธ.ค. 2026)

**พักตามเจมส์ • ข้อมือยืดไม่ผ่าน** ยังไม่ระบุช็อตหรือเฟรม ห้ามถือว่าผ่านจากผล QA อัตโนมัติ ข้ามไปทำระบบตรวจ Rig ก่อน เก็บภาพเดิมไว้จนกว่าจะกลับมาแก้

รอบตรวจสด • Live Preview แสดงผลตรวจข้อต่อแต่ละเฟรม ทดสอบ Chromium 3 ขนาดจอและหัวท้าย 49 ช็อต ไม่เปลี่ยนภาพหรือสถานะอนุมัติ

## EP001 • ตรวจมือและการจับพร็อพรอบ 3 • HOLD

จาก 91b11ab ปรับมือชี้ S05, หยิบและปล่อยวิทยุ S12/13 (S02 อิง S13), การถือโทรศัพท์ S22/27/36/38, แตะบัตร S25 และแนบหู S33 ใช้ F3Hands.open หลังปล่อยวิทยุ เก็บจังหวะเดิมและช็อตล็อกเดิม ตรวจ readcheck ใน variant-hands3 รวม 744 เฟรม 2448 จุด ไม่พบคำเตือนในขอบเขตที่ตรวจ ตรวจ S06 F244 เท่าภาพก่อนแก้ รอเจมส์ดู Live Preview และคลิปตรวจ ไม่มีเสียง ยังไม่รับรองภาพทั้งตอน

- EP001 ลำดับ 2 ตรวจการใช้คลังที่ฐาน 3c49cf6 จำนวน 125 เฟรม 41 ช็อต พบ P9 ใน 34 ช็อต และ reach/grip เฉพาะฉาก 19 ช็อต คง HOLD ยังไม่แก้ภาพ [ผลและวิธีตรวจ](episodes/EP001/onescene_v1/boards/RESOURCE_AUDIT.md)

## EP001 • ตรวจชุด Rig F ก่อนผลิต

ฐาน 22b777e เพิ่มการตรวจไฟล์ 5 รายการ การเรียก P9 สำหรับ cast ตอนวาด motion และหลักฐานคลิปก่อนประกอบ ทดสอบแยก S03/06/19/22 ผ่าน S06 เทียบก่อนและหลังด้วยอินพุตเดียวกันตรงทุกไบต์ ต่างจากแคช S06 เก่า เก็บไว้ตรวจย้อนหลัง คง HOLD ไม่ได้รับรองมือวาดหรือช็อตล็อก ไม่ได้รีสตาร์ท Live

## EP001 • Live Preview ระยะ 1 สำหรับตรวจภาพภายใน

- จากฐาน 4bca3b1 บน wit/ep001/rig-f-review เปิดด้วย [lab.py live](episodes/EP001/onescene_v1/boards/README.md#live-preview--ตรวจภาพ-ep001-แบบไม่มีเสียง) ใช้ renderer เดิมของ Rig F, V5.1 3,240 เฟรม แยกแคช variant-live คง Pass04 และ HOLD ใช้ตรวจภาพเท่านั้น ไม่มีเสียง ไม่มีอนุมัติอัตโนมัติ
- ตรวจการเล่น หยุด เลือกช็อต วน เลื่อนทีละเฟรม ลากเร็วและข้าม S12 ทั้งสองทิศบน Chromium 320×568, 390×844, 1280×800 ตรวจหัวท้าย 49 ช็อต ตรวจไหล่ 6,000 ท่าและ test_lab.py ผ่าน ตรวจภาพตัวอย่าง 27 เฟรมกับคลิปต้นทาง/คลิป Lab รวม S06–08 และจอโทรศัพท์ ไม่ได้เทียบมาสเตอร์ Pass04 ทั้งตอน
- รอเจมส์ลองบน iPhone จริง เครือข่ายและความเร็ววาดภาพอาจทำให้เล่นต่ำกว่า 24 fps ห้ามใช้ตัดสินจังหวะเสียง ออกจากโปรแกรมแล้วเริ่มใหม่เมื่อแก้โค้ดฉาก

## EP001 • ผลแก้ภาพบังหลังผสาน Explainer • รอเจมส์ดูคลิป

- ฐาน 876104b บน wit/ep001/rig-f-review คง V5.1, Rig F, เสียง และ Pass04 ปรับ S20 ระยะก้าวช่วงท้าย S24 วาด E5 ครั้งเดียว S36 นิ้วตามกริดที่ F2206/2250 และข้อมือคงที่ S38 ย้ายข้อความขึ้นก่อนลดมือถือ S41–43 จัดคนหน้าแถวทางขวาให้มองเห็นครบ คงกล้องและเวลาเดิม
- ตรวจใหม่ใน WORK แยก 41 ช็อต 2,712 เฟรม 16,512 ข้อต่อ และ 720 เฟรมข้อความ 9 ช็อต ไม่พบคำเตือนในขอบเขตที่ตรวจ (S01 เฉพาะ 24 เฟรมแรก ข้าม S02/19/21/45/46/47/48/49) ตรวจภาพ S03 เฟรมท้องถิ่น 42 → S22/23 และ S29 เฟรม 68 → S27 จากคลิปจริงแล้ว ตรวจ --layout ผ่าน 12 ไฟล์และ 3 ความสัมพันธ์
- คลิปตรวจรวม 7 ช็อต 23 วินาที เสียงไกด์ เลือกดูเฟรมก่อนและหลังรวมช่วงรอยต่อคิว ยังไม่ได้ตรวจมาสเตอร์ 49 ช็อต สถานะ HOLD คงเดิม ดู [รายการไฟล์](ASSET_INDEX.md) และ [วิธีทวนผล](.agents/skills/wit-motion-continuity/SKILL.md) สถานะรอบก่อนด้านล่างเป็นประวัติ

## อัปเกรด Explainer Video 4.0.0 • ทดลองภายใน

- wit/ep001/rig-f-review ต่อจาก 4a7cfa7 ใช้ [คู่มือ wit-production](.agents/skills/wit-production/references/explainer.md) มีตัวติดตั้งแบบล็อกรุ่น 204b6be คลัง 133 แบบ และเดโม Room404 จาก agy 3571e90 ทดสอบแยก PMREM ที่ F060 ได้แล้ว สองฝั่งใช้ตำแหน่งและกรอบ 02/02A ตรงกัน ไม่ได้ merge สาขาเดโม
- ทดสอบ Readcheck ของต้นทางกับ spotlight-map-flyover และ glb-3d-showcase แนวตั้ง ผัง wit-route ผ่าน 9:16 และ 16:9 ทดลองนำภาพแทรก S36 84 เฟรมมาประกอบกับเสียงไกด์เดิมได้ใน variant แยก ยังไม่อนุมัติแทนภาพมือถือจริง ไม่มีการเรนเดอร์ EP001 ใหม่ทั้งตอน
- Lab readcheck 41 ช็อต 2,712 เฟรม (S01 เฉพาะ F0–23) ตรวจข้อความใน overlay 9 ช็อต 720 เฟรม พบ S24 E5 วาดซ้ำ, S36 F2231–2267 นิ้วอาจบังข้อความ, S38 F2434–2447 ป้ายใกล้ขอบขณะลดมือถือ และ S22/23/27 ขาดภาพแทรกสำหรับตรวจ ต้องดูภาพจริงก่อนตัดสิน
- faceOverlap 218 เฟรม เมื่อเทียบ alpha ตัวหน้ากับวงประมาณใบหน้าตัวหลัง พบบังอย่างน้อยครึ่งวง S41 96, S42 32, S43 60 เฟรม ตรวจภาพที่ F2652/2743/2822 ก่อนเปลี่ยนกล้อง ส่วน S20 สูงสุด 15.3% ที่ F1163 คงสถานะ HOLD และ Pass04 ตามเดิม

**EP001 Rig F** ใช้กฎแยกแขนร่วมสำหรับท่าจับและเป้ามือด้านหน้า ปรับข้อศอก 01/02/05/W08 ตรวจพิกัด 41 ช็อต 2,712 เฟรม ไม่พบ fold/reach หลังแก้ เทียบเป้ามือ 2,336 รายการตรงเดิม ข้ามภาพแทรกจอที่ขาดและ S02/19/21/45–49 ตาม Lab ตรวจ S01 เฉพาะ 24 เฟรมแรก รอดูภาพจริงและทบทวน faceOverlap S20/41–43 ยังไม่ได้เรนเดอร์ใหม่

**EP001 S06–S08** แก้ลำดับแขนแม่ค้า 08/08A ใน angle.js และเพิ่มการทดสอบใน wit-production แล้ว รอตรวจภาพเมื่อเรนเดอร์ครั้งถัดไป ไกด์เดิมยังเป็นภาพก่อนแก้

## เริ่มแชทใหม่ • EP001 V5.1 และ Rig F

**รอบตรวจภายใน S06–08 บนฐาน c11a857** • [ไฟล์ตรวจ](ASSET_INDEX.md) รอเจมส์ดูช่วงกัด F269–270 และ F287–289 ที่ปลายไม้ซ้อนหน้า ไม่ปรับท่าหรือ Rig เอง แยกจาก Pass04 เดิม ชุดอินพุตผ่าน preflight --ep001 ใน WORK รอบนี้ Rig F ผ่าน 6,960 ท่า 290 คู่ 120 หัว ตรวจ Lab 288 เฟรม S01/06/07/08/13 พบ fold เฉพาะ S06 15 เฟรม S07 10 เฟรม ต้องแยกการบังจากท่าผิด

Lab trial S06–08 204 เฟรม 8.5 วินาที เสียงไกด์เท่านั้น แคชใช้ซ้ำได้ 3/3 คัต F287/288 และ F359/360 ต่างเฉลี่ย RGB 0.62 และ 0.58 หน้าต่างรถไฟ F406–419 เลื่อน 14–15 px/เฟรมที่ครึ่งขนาด เรนเดอร์ซ้ำสองรอบได้ภาพตรง S06–07 แต่ S08 F374–419 ต่างเล็กน้อย (สูงสุดเฉลี่ยต่อเฟรม 0.30/255 เมื่อถอดเป็นภาพเทา) ยังไม่ยืนยันสาเหตุ ไม่ได้เทียบไฟล์ Pass04 จริง

เสียง V51 @ d7eae10 ทดสอบออฟไลน์ด้วย Studio ใน checkout F ไม่พบแคชเครื่องนี้ 22 เทค ค้างตรวจแคช VM และอนุมัติงบก่อนเรียก Gemini แนะนำลอง S02 Orus, S34 Sulafat, S48 Charon ก่อน ไม่ได้ใช้ API จริง ชุดจำลอง test_tts.py ผ่าน 14 กลุ่ม ตรวจ dry-run สามคิวประมาณ USD 0.0017 และครบ 22 เทคประมาณ USD 0.0261 ตามเรต 2026 ประเมินใหม่ที่เครื่องผลิตก่อนขออนุมัติ

[ผลตรวจ 7 repo เทียบ 5 Skill ที่ฐาน c11a857](docs/EP001_SKILL_AUDIT.md) • คงระบบเดิม ก่อนทำภาพเตรียม WORK ตาม NEXT_CHAT แล้วตรวจ S06–07 ในกล้องจริง ค้างตรวจการส่งไม้ F246 และความเงียบทั้งมิกซ์ F3120–3131 ทดสอบเฉพาะข้อมูลและไฟล์จำลอง ยังไม่รับภาพ Rig F เต็มตอนหรือเสียงจริง

ใช้ [NEXT_CHAT.md](NEXT_CHAT.md) บน `wit/rig/approved-f` เป็นจุดรับงาน ภาพอ้างอิง F อนุมัติแล้ว แต่ MP4 Pass04 ยังเป็นคัตเดิมพร้อมเสียงไกด์ ตรวจสกิลและอินพุตด้วย `python .agents/skills/wit-handoff/preflight.py --ep001` ก่อนทำภาพใหม่

## EP001 V5.1 • Motion Pass 04 • เจ้าของให้ผ่านภาพ S01 และ S06–08

สาขา `wit/ep001/continuity-pass04` อิงบท `47b18b5` แก้ S01 จับราวตามพิกัดจริง และ S06–08 รับลูกชิ้น กลับขึ้นรถ เงยกล้องตามรถไฟ 3D เก็บ 45 ช็อตที่เหลือกับเสียงจาก Pass 03 ตรวจด้วย [wit-motion-continuity](.agents/skills/wit-motion-continuity/SKILL.md) ตอนประกอบ วิดีโอ 49 ช็อตมีเสียงเอฟเฟกต์ไกด์เท่านั้น ค้างเสียงพูด Google TTS V5.1 และเกลาท่ากับการบังภาพ ดู [วิธีสร้างและข้อค้าง](episodes/EP001/onescene_v1/boards/README.md) เก็บภายใน ยังไม่อนุมัติเผยแพร่

> **ทิศทางล่าสุดจากเจ้าของ:** ระบบผลิตหลักคือ **Stage 2.5D (HD-2D, Three.js + SwiftShader) + P9 + Studio + Gemini TTS + QC/Delivery** · **EP001 จะรีบูตใหม่ทั้งหมดบนระบบ 2.5D** (งาน EP001 2D ยุคเก่า V1/V2/v1.4 และประวัติก่อน 2.5D ปิดเข้า Archive ที่ [`docs/archive/PROJECT_STATUS_PRE_25D.md`](docs/archive/PROJECT_STATUS_PRE_25D.md) — ไม่ต้องเปิดอ่านเป็นค่าเริ่มต้น) · **เสียงและ Asset ที่ใช้ซ้ำได้** (Signature B, Charon TTS, Casting, P9, `T14–T48`) รวมไว้ใน [ASSET_INDEX.md](ASSET_INDEX.md) · โฟลเดอร์ Drive หลัก: [`What if : Thailand`](https://drive.google.com/drive/folders/1ckAk9cMxZK34VRb7K1XgUt-4QF5vZIFD) (`1ckAk9cMxZK34VRb7K1XgUt-4QF5vZIFD`)

---

## ข้อเสนอมินิซีรีส์หกตอน · รอเจ้าของรีวิว

[EP004–006 V3 และผลตรวจสามทีม](episodes/S01-story/ONESCENE_FINALE_EP004-006_V3.md) ต่อจาก V2 ที่ `8a17e71` เกลาทิศทางรถ เวลาเข้าหอ ถุงข้าวต้มกับก้านประตู และจังหวะช้อนกับกระจก ตอนจบถามผู้ชมว่าจะทำอย่างไรในฐานะคนขับ คง 140 ช็อต 10,008 เฟรม จบดำเงียบ 48 เฟรม ตรวจบทและคิวก่อนอัด ยังไม่ล็อกผลิต

[EP004–006 V2 และจังหวะส่งต่อทั้งหกตอน](episodes/S01-story/ONESCENE_FINALE_EP004-006_V2.md) เกลาต่อจาก `289f66c` บน `wit/onescene/ep004-006-finale-proposal` ตามหนุ่มกะดึกใน EP004 ตามไรเดอร์จาก EP005 ถึงมื้อข้าว EP006 แล้วคืนภาพเคาะกระจกจาก EP002 S09–10 จบปลายเปิด คง 140 ช็อต 10,008 เฟรมที่ 24 fps ตรวจคิวบทแล้ว รอตรวจเสียงกับแอนิเมติกเมื่ออนุมัติ ยังไม่รวมเข้าบทผลิต

[บท EP004–006 V1 และรอยต่อหกตอน](episodes/S01-story/ONESCENE_FINALE_EP004-006.md) บน `wit/onescene/ep004-006-finale-proposal` ต่อจากชุดเสนอ V5/V4/V3 ที่ `fda8474` รวมบทใหม่ 140 ช็อต 6:57 นาที จบปลายเปิดที่รถ A ยังไม่ล็อกผลิต ไม่แทนแผนยาว R02 ไม่มีการสร้างเสียง ภาพ หรือเพิ่ม Asset จริง

## ข้อเสนอ OneScene แยกสาขา · รอเจ้าของรีวิว

[EP001 V5](episodes/EP001/onescene_v1/EP001_DIRECTION_V5_PROPOSAL.md) · [EP002 V4](episodes/EP002/onescene_v1/EP002_STORY_V4_PROPOSAL.md) · [EP003 V3](episodes/EP003/onescene_v1/EP003_STORY_V3_PROPOSAL.md)

สาขา `wit/onescene/proposal-v5-v4-v3` ต่อยอดจาก `2c8d5cf` เพื่อเทียบเท่านั้น คิวเทค V4/V3/V2 ด้านล่างยังคงเดิม ไม่เปลี่ยนบทผลิตหรือ Bible

- ดูปิดเสียงจาก S12–14 ตอนแรกถึง S15 ตอนสอง แยกลุงเสื้อส้ม G01 คิว 085, เสื้อเทา G02 มือขวาพันผ้าในแท็กซี่ และเสื้อฟ้า G03 เทปเหลืองคิว 084 ให้ได้ เก็บ F3227–3238 ของตอนแรกไว้รับที่ S15 ตอนสอง
- ลองอ่านเสียงประจำช่องช่วง 3–10 วินาที เทียบข้อความท้ายตอนสองกับต้นตอนสาม แล้วตรวจการอ่านแชตและเบอร์ 42 บนมือถือ กติกาเวลาแสดงอาการยังรอพิจารณา ห้ามสรุปเวลาติดเชื้อจากเวลาที่เห็นตัวละครครั้งแรก

---

## ส่งต่อ OneScene · สามตอนรอตรวจเทค

[EP001 V4 · หกโมงเย็นที่อโศก](episodes/EP001/onescene_v1/EP001_DIRECTION_V4.md) · [EP002 V3 · วันนี้ห้ามขาดงาน](episodes/EP002/onescene_v1/EP002_STORY_V3.md) · [EP003 V2 · แม่ อย่าเพิ่งโทร](episodes/EP003/onescene_v1/EP003_STORY_V2.md)

[อ่านสรุปการตรวจสามทีม](episodes/S01-story/ONESCENE_AUDIT_EP001-003.md) · ตรวจบทและเฟรมตามแผนแล้ว ค้างทดลองเสียง ภาพและการอ่านซับบนมือถือ เก็บ R03 และบทก่อนหน้าทุกตอน

---

## 1. สถานะสาย P2 & โครงสร้าง 2.5D (ฐาน `wit/p2/integration @ 6a075ab` · ดู [docs/P2_NEXT.md](docs/P2_NEXT.md))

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

- **Stage 2.5D (HD-2D):** ผ่าน Benchmark CPU VM แล้ว (`docs/STAGE_25D_SPEC.md`) พร้อมใช้ opt-in `"mode": "stage_25d"` + `rig: "p9"`
- **คลังเรฟ** [REF_003](docs/references/REF_003_REUSABLE_DIRECTION_TECHNIQUES.md) เพิ่มวิธีเทียบภาพตามเวลาและทดสอบ A/B ต่อจาก REF_002 ข้อเสนอรอทดลอง ยังไม่ได้ตรวจเสียงต้นทาง
- **สกิล `wit-reel-direction`:** รวมแนวทาง 9 สกิลเดิมพร้อมโปรไฟล์ WIT 2.5D (`AUDIT.md` ผ่านแล้ว) · รอเจ้าของรีวิวและทดสอบบน renderer ล่าสุด
- **Rig P9 & Casting:** `eatDrink` รอบใหม่ + Master Rig 96 ท่า × 8 มุม รอรีวิว · Gemini TTS Casting 01–02 (ผ่านชายสูงวัย 3, หญิงสูงวัย 3, เด็กชาย 2) เหลือเลือกคิว 09–12 และเด็กหญิงยังว่าง
- **F3 Asset Factory & Render Node:** คัด FAR 15 ภาพรอ PNG ต้นฉบับ+SHA-256 · Render Node (`wit/p8/node-safety`, ดู [docs/RENDER_NODE.md](docs/RENDER_NODE.md)) เหลือ benchmark `P8_NODE_BENCH_10S_R01`
- **ก่อนเผยแพร่ (G7):** ตรวจบนมือถือจริงทั้งเปิด/ปิดเสียงและหลักฐานสิทธิ์เชิงพาณิชย์ตาม [PRODUCTION_COMPLIANCE.md](PRODUCTION_COMPLIANCE.md) — เจ้าของอนุมัติการเผยแพร่เท่านั้น

- OneScene EP001–006 • รอรีวิว [REF_004](docs/onescene/ref004/README.md) คิวกำกับเสริม 29 จุดบนบทเสนอ 4d85d78 ตรวจเวลาแล้ว ยังไม่ทดสอบภาพเสียงจริง

- EP001 V5 ล็อกบทโดย 00 @fda8474 • ตาราง 49 ช็อตใน episodes/EP001/onescene_v1/production • HOLD ตรวจ VM, S02/34 และฉากก่อน Render ไม่มี Paid API

- EP001 V5.1 • [คำเล่าต่อเนื่อง](episodes/EP001/onescene_v1/production/EP001_V5_1.txt) รอ 00 ตรวจ • 22 เทคพูดตรงกับ 49 ช็อต V5 เดิม ยังคงล็อก V5 จนอนุมัติ ตรวจ preset S02/34 และ cache VM ก่อนผลิต ไม่ได้เจนเสียง

## EP001 V5.1 production lab
Opt-in boards/lab.py on wit/ep001/production-lab. Pass04 unchanged. Local S41–42 trial 144 frames, two workers. Audit covered 2712 projected frames, 14 review ranges. Real voice alignment and physical VM performance unverified.

## Rig F • wit/rig/approved-f
Owner approved F proportions and portrait-based skin for the full P9 cast. Updated angle.js and motion.js as a pair. EP001 board loader and lab cache read both from this checkout. Existing Pass04 exports are unchanged. Full episode playback and contact review remain separate from pose checks.

### EP001 V5.1 • VM voice preflight (HOLD)
บน VM ที่เปิดแล้ว ใช้ checkout สะอาด wit/ep001/rig-f-review พร้อม .venv Python 3.12 และ git fetch origin wit/ep001/v51-voice ให้มีข้อมูล d7eae10 ครบก่อนตรวจ เปลี่ยน alias และ path ให้ตรงเครื่อง เก็บข้อมูลเชื่อมต่อนอก Git

```sh
ssh -o BatchMode=yes -o StrictHostKeyChecking=yes wit-vm 'cd ~/What-if-Thailand && git rev-parse HEAD'
# เทียบ SHA กับรีวิวก่อนรัน
ssh -o BatchMode=yes -o StrictHostKeyChecking=yes wit-vm 'cd ~/What-if-Thailand && .venv/bin/python tools/ep001_vm.py --cache ~/voice'
```

ตรวจรายชื่อ WAV เท่านั้น จากนั้นจำลอง S02/34/48 ในพื้นที่ว่าง จึงมี TTS_MISSING ตามคาด ห้ามใช้ยอด pending ตัดสินใจเจนซ้ำ ตรวจเสียงแยกส่วน S34/S48 ก่อนเสมอ
