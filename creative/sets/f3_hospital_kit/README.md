# WIT TRUE F3 Modular 3D Hospital Kit (`creative/sets/f3_hospital_kit/`)

ชุดชิ้นส่วนกลาง (Modular 3D Kit) สำหรับประกอบห้องต่าง ๆ ในโรงพยาบาลสไตล์ **TRUE F3** (`T37` palette + เส้นหมึก `#1D3338` แนว Telltale Clean Ink + Selective PMREM IBL + Auto-Calibrate สัดส่วนจริง Rig F ตามสกิล [`wit-f3-3d-set`](../../../.agents/skills/wit-f3-3d-set/SKILL.md))

## ชิ้นส่วนที่มีใน `f3_hospital_kit.js` (1 หน่วย = 1 เมตร)
- `createWorld()` / `setMood('daylight' | 'dusk_1845' | 'night_2044')`
- `buildRoomShell()` — พื้นกระเบื้อง + ฝ้าทีบาร์ + โคมฟลูออเรสเซนต์
- `buildHospitalWall()` — ผนัง 2 สี (`#C8D6CF` / `#7FA298`) + แถบกันชนสแตนเลสเงา IBL + บัวพื้น/บัวฝ้า
- `buildDoubleOPDDoor()` — ประตูบานคู่ รพ. สูง `2.18 ม.` พร้อม Kickplate สแตนเลสและช่องกระจก
- `buildQueueScreen()` — จอเรียกคิว OPD ภาษาไทยเปลี่ยนเลข/ช่อง/เวลาได้ทันที
- `buildTriageCounter()` — เคาน์เตอร์คัดกรองสูง `0.95 ม.` + ฉากกั้นใส + จอคอมหลบแนวหน้าพยาบาล
- `buildWaitingChairRow()` — แถวเก้าอี้รอตรวจ (เบาะ `0.42 ม.` / พนัก `0.81 ม.`)
- `buildQueueKiosk()` — ตู้กดบัตรคิวอัตโนมัติ
- `buildPillarAndTrash()` — เสาอาคารหุ้มแถบกันชน + ถังขยะ + ใบคิวตก `084`
- `buildExamBed()` & `buildIVStand()` — เตียงตรวจ (`2.00×0.85 ม.`) และเสาน้ำเกลือสแตนเลส (สำหรับห้องตรวจ `T40/T41`)
- `createRigFStandee(scene, pairId, realHeightM)` — วางตัวละคร Rig F พร้อม `calibrate()` สัดส่วนจริงอัตโนมัติ

## วิธีทดสอบเรนเดอร์ 3 ห้องตัวอย่าง (`Waiting` / `Exam` / `Catalog`)
```bash
python3 creative/sets/f3_hospital_kit/render_showcase.py
```
