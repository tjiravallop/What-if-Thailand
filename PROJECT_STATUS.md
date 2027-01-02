# What If Thailand · คิวงาน Active ยุค 2.5D (อัปเดต 28 ธ.ค. 2026)

## เริ่มแชทใหม่ • EP001 V5.1 และ Rig F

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

## TRUE F3 Modular 3D Hospital Kit & EP002 H01 Blocking • wit/ep002/h01-blocking-3d
- Upgraded reusable kit [`creative/sets/f3_hospital_kit/f3_hospital_kit.js`](creative/sets/f3_hospital_kit/f3_hospital_kit.js) (v1.1: `buildGlassEntryWall`, `buildWallClock`, `buildShuttleBus`, full `F3Rig.actions` support including `chair`/`idleBreath` without editing `motion.js`, G03 yellow-tape lanyard, and seat-locked `placeSeated()` preventing chair Z-clipping).
- Built EP002 V4 H01 Waiting Room L-Shape 3D blocking at [`episodes/EP002/sets/h01_waiting_room/`](episodes/EP002/sets/h01_waiting_room/README.md) — 8 anchor shots (`S23, S25, S27, S29, S39, S42, S45, S47`) visually QA-verified by owner (zero chair clipping, L-Shape S42 sightline showing Queue Screen + G03 + Shuttle Bus through glass).
- Codified seated Rig F placement rule (`placeSeated()` + 3/4 angles) into [`.agents/skills/wit-f3-3d-set/SKILL.md`](.agents/skills/wit-f3-3d-set/SKILL.md).
- Drive Kit Showcase: [`Demo_F3_Hospital_Modular_Kit`](https://drive.google.com/drive/folders/1XMLqk_u4FUEin5ySsyJmM2pSFwTEOCuK) (`1XMLqk_u4FUEin5ySsyJmM2pSFwTEOCuK`).

## TRUE F3 Sukhumvit/Asok Taxi Street 3D Kit & EP002 S01–S38 Blocking • wit/ep002/taxi-street-3d
- Built reusable Thai street & vehicle 3D kit [`creative/sets/f3_taxi_street_kit/f3_taxi_street_kit.js`](creative/sets/f3_taxi_street_kit/f3_taxi_street_kit.js): 6-lane divided Sukhumvit Road with raised black-and-white center median island, fluted grey concrete BTS piers on Jersey crash plinths, trimmed shrubs & twin-arm lamps, crosswalk median gap, shophouses & distant Bangkok skyline, curved Altis-style Thai taxis (`green_yellow` / `pink`) with hollow cabin greenhouse & two-sided contoured openable doors (zero duplicate door overlap), plus T32 cabin interior (`buildTaxiCabinInterior`) with marigold garland, rearview mirror, and `ส่งรถ 18:00` card.
- Built EP002 V4 Taxi & Sukhumvit Asok 3D blocking at [`episodes/EP002/sets/taxi_asok_s01_s38/`](episodes/EP002/sets/taxi_asok_s01_s38/README.md) — 8 anchor shots (`S01, S03, S05, S10, S22, S31, S34, S38`) visually QA-verified by owner (v6 Contact Sheet).
- Codified exterior Thai road median/BTS pier, curved sedan, hollow openable door, and procedural TRUE F3 texture rules into [`.agents/skills/wit-f3-3d-set/SKILL.md`](.agents/skills/wit-f3-3d-set/SKILL.md) (Section 2.2).
- Drive Contact Sheet: [`EP002_Taxi_Asok_Blocking_3D`](https://drive.google.com/drive/folders/1PxBp315bnrU_CLEp61w-1blcFLMuhMQh) (`1PxBp315bnrU_CLEp61w-1blcFLMuhMQh`, `ep002_taxi_8shots_blocking.png`: `1AJnDIcCNv8ahCrKe603KttaDUJTKeMPt`).

## TRUE F3 Samut Prakan Factory Gate 3D Kit & EP002 S48–S53 Blocking • wit/ep002/factory-gate-3d
- Built reusable Thai industrial factory 3D kit [`creative/sets/f3_factory_kit/f3_factory_kit.js`](creative/sets/f3_factory_kit/f3_factory_kit.js) matching exact `T47/T48` palette: corrugated walls, steel roof trusses, warm-amber high-bay dome cones, green/yellow epoxy walkway, CNC/wire-mesh production lines, wall-to-wall security checkpoint (zero bypass gap: enclosed guard booth, locked emergency swing gate, 3 RFID tripod turnstiles, EP001-style double sliding staff doors), hollow animatable roll-up factory gate (`0..1`) with exterior night loading bay & chain lock, and S53 stainless break table (`กลุ่มกะดึก: ใครล็อกประตูโรงงาน?`, Thai lunch bag, iced coffee).
- Built EP002 V4 Factory Gate 3D blocking at [`episodes/EP002/sets/factory_gate_s48_s53/`](episodes/EP002/sets/factory_gate_s48_s53/README.md) — 6 anchor shots (`S48–S53`) + open-door QA verification (`TEST_DOORS_OPEN`), visually QA-verified by owner (v2).
- Codified wall-to-wall security barrier and hollow `0..1` openable door rules into [`.agents/skills/wit-f3-3d-set/SKILL.md`](.agents/skills/wit-f3-3d-set/SKILL.md).
- Drive Contact Sheet: [`EP002_Factory_Gate_Blocking_3D`](https://drive.google.com/drive/folders/1dqY74RohALuM0hn-LsC9V9f-bEA0vou7) (`1dqY74RohALuM0hn-LsC9V9f-bEA0vou7`, `ep002_factory_gate_6shots_blocking.png`: `1Gr70zdcdZuEXi5Ov0aNDsSQNs2JeaFOP`, `ep002_factory_test_doors_open.png`: `1S1TbqD3A5mjvDnhk6dLOg1Zbp3u0B3Pf`).

## TRUE F3 Phrom Phong Win-Moto Queue 3D Kit & EP002 S15–S19 Blocking • wit/ep002/win-moto-3d
- Built reusable Bangkok motorcycle-taxi stand & scooter 3D kit [`creative/sets/f3_win_moto_kit/f3_win_moto_kit.js`](creative/sets/f3_win_moto_kit/f3_win_moto_kit.js) (`T30` palette, layered onto `f3_taxi_street_kit.js`): sleek Honda Wave 110i-proportioned underbone scooters (skinny 17" spoked wheels, two-tone curved fairing + dark matte step-through inner shield, ribbed seat, tubular chrome U-grab rail, black muffler with chrome heat shield, kickstand, open wire front basket, blank yellow plate), authentic Bangkok sidewalk stand (striped tarp awning + rain flap + warm bulb, official orange-white Bangkok fare board `วินปากซอยพร้อมพงษ์`, red/blue plastic stools, wooden bench, red ice cooler jug, queue pegboard, spare vests), 3D passenger helmet with dangling chin-strap, and native Rig F `07/07A` & `07/07B` win-moto outfits (zero painted vest overlays).
- Built EP002 V4 Phrom Phong Win-Moto 3D blocking at [`episodes/EP002/sets/win_moto_s15_s19/`](episodes/EP002/sets/win_moto_s15_s19/README.md) — 5 anchor shots (`S15–S19`) + 5 progressive aerial Drone Fly-Down camera angles (`A1–A5`, `--mode aerial`), visually QA-verified by owner (v2).
- Codified native Rig F `outfits.json` usage, vehicle curb clearance, and aerial pitch leveling (`< 18°` near 2.5D standees) into [`.agents/skills/wit-f3-3d-set/SKILL.md`](.agents/skills/wit-f3-3d-set/SKILL.md).
- Drive Contact Sheets: [`EP002_Win_Moto_Blocking_3D`](https://drive.google.com/drive/folders/1FpaL92MY6E6Rl6QYKJlS_0thdE4yISLD) (`1FpaL92MY6E6Rl6QYKJlS_0thdE4yISLD`, `ep002_win_moto_5shots_blocking.png`: `1btz0rKhRViwqDyqOjFEsJYk2Hfu8yVjk`, `ep002_win_moto_5shots_aerial_flydown.png`: `1X8Z7Y9bdRRcEcw7XbEfBbMIO-jd3M-jX`).

## TRUE F3 Thai Residential House 3D Kit & EP002 S11–S13 Blocking • wit/ep002/auntie-house-3d
- Created central reusable 3D set catalog [`creative/sets/README.md`](creative/sets/README.md) indexing all reusable TRUE F3 kits (`f3_hospital_kit`, `f3_taxi_street_kit`, `f3_factory_kit`, `f3_win_moto_kit`, `f3_thai_house_kit`).
- Built reusable Thai family home 3D kit [`creative/sets/f3_thai_house_kit/f3_thai_house_kit.js`](creative/sets/f3_thai_house_kit/f3_thai_house_kit.js) (`T28/T29` exact palette: warm cream-taupe upper plaster + vintage sage-mint wainscot + teak trim + terracotta ceramic floor tiles + warm amber pendant lamp cone, animatable hollow louvered shutter windows & 4-panel wooden front door + sliding mosquito screen `0..1`, teak sofa with `placeSeated()`, coffee table props, muted breaking-news TV, standing blue fan, 3D smartphones with 2-layer TRUE F3 cel-shaded inked illustrated hands, plus commuter van interior backdrop for `S13`).
- Built EP002 V4 Auntie Jim's House & Match-Cut Chat 3D blocking at [`episodes/EP002/sets/auntie_house_s11_s13/`](episodes/EP002/sets/auntie_house_s11_s13/README.md) — 5 shots (`WIDE, S11, S12, S13, TEST_DOORS`) with native Rig F `10/10A` Auntie Jim and pixel-exact 1:1 `S12 ↔ S13` match-cut (`"ก่อนเขาปิด"` → `"ปิดแล้ว!"`), visually QA-verified by owner (v2).
- Drive Contact Sheet: [`EP002_Auntie_House_Blocking_3D`](https://drive.google.com/drive/folders/14qz1y-iuQ47CmnEreqfneR1EAmPzTFsS) (`14qz1y-iuQ47CmnEreqfneR1EAmPzTFsS`, `ep002_auntie_house_5shots_blocking.png`: `1-RaaVI9vJkU6AMdekKxcnKuZNdQ1lFEE`).

## TRUE F3 Expressway Bottleneck & Commuter Van 3D Kit & EP002 S14/S20 Blocking (100% EP002 Sets Complete!) • wit/ep002/expressway-van-3d
- Built reusable Bangkok elevated highway & commuter van 3D kit [`creative/sets/f3_expressway_kit/f3_expressway_kit.js`](creative/sets/f3_expressway_kit/f3_expressway_kit.js) (v2 high-detail): wet rainy Bangkok asphalt with `roughnessMap` puddles, tire wear tracks, tar seams, painted road arrows, storm drains & additive wet-road headlight/brake/hazard reflection pools (`addWetVehicleGlow`), weathered precast concrete viaduct & fluted T-piers on black-and-white Jersey islands, warm sodium rain-mist lamp cones, EXAT-style reflective truss gantry signs with hooded floodlights (`buildHighwayGantry`), and wet-sheen HiAce Commuter Van with reflective windshield/steering silhouette, multi-reflector headlights + fog lamps, crisp white triangle windshield sticker, and animatable sliding door (`0..1`).
- Built EP002 V4 Expressway On-Ramp & Commuter Van 3D blocking at [`episodes/EP002/sets/expressway_van_s14_s20/`](episodes/EP002/sets/expressway_van_s14_s20/README.md) — 4 shots (`S14, S14_VAN, S20, S20_GROUND`) visually QA-verified by owner (v2), completing **100% 3D set coverage across all 53 shots of EP002 V4 (6 reusable central kits in [`creative/sets/README.md`](creative/sets/README.md))**.
- Drive Contact Sheet: [`EP002_Expressway_Van_Blocking_3D`](https://drive.google.com/drive/folders/1kYQDbHbht41M6zqULtPoSl3wO0w7kN7P) (`1kYQDbHbht41M6zqULtPoSl3wO0w7kN7P`, `ep002_expressway_van_4shots_blocking.png`: `1hF70REjVSqcpdN4W0KPkqtFfzQMhQ_Rp`).




