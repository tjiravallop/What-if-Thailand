# WIT TRUE F3 Modular 3D Thai Taxi & Sukhumvit Street Kit

คลังชิ้นส่วนกลาง 3D สไตล์ **TRUE F3** (ดูดพาเลตจริงจาก `T30` ถนนสุขุมวิทใต้ BTS + `T32` ภายในแท็กซี่, เส้นขอบหมึก `#102026`, PMREM IBL สะท้อนถนนเปียกและกระจกรถ, Compliance-clean ไม่มีโลโก้แบรนด์จริง/ทะเบียนเหลืองเกลี้ยง)

## ชิ้นส่วนใน [`f3_taxi_street_kit.js`](f3_taxi_street_kit.js)
- `buildSukhumvitRoad` — ถนนเปียก 3 เลน + ฟุตบาทกระเบื้อง + ขอบขาวแดง + ทางม้าลาย
- `buildBTSViaduct` — โครงทางยกระดับและเสาตอม่อ BTS
- `buildShophouseRow` — ตึกแถวริมถนนพร้อมหน้าต่างไฟอุ่นสะท้อนพื้นเปียก
- `buildTrafficLight` — เสาไฟจราจรสลับสีได้ (`.setState('red' | 'green')`)
- `buildThaiTaxi` — รถแท็กซี่ไทย 3D (`'green_yellow'` รถ A มีพวงมาลัยดอกไม้ / `'pink'` รถ B เบาะลาย) เปิดประตูและเลื่อนกระจกได้
- `buildTaxiCabinInterior` — ห้องโดยสารพวงมาลัยขวาละเอียด (`T32` style) พร้อมกระจกมองหลัง Dynamic (`shadow` / `white_eyes`), มิเตอร์, ป้าย `ส่งรถ 18:00`, พวงมาลัยดอกไม้ และมือพันผ้ากดพนักเบาะ
- `buildTrafficCar` — รถยนต์รถติดแนวถนนพร้อมไฟเบรกและประตูเปิดได้
- `createRigFStandee` — ตัววาง Rig F (`calibrate()` + `placeSeated()` + ผ้าพันมือขวา `G02` + โหมดเงา `silhouette`)

## ฉากที่ต่อยอดจาก Kit นี้
- [`episodes/EP002/sets/taxi_asok_s01_s38/`](../../../episodes/EP002/sets/taxi_asok_s01_s38/README.md) — ผังฉากจริง EP002 ช่วงแท็กซี่และแยกอโศก (`S01–S10`, `S21–S22`, `S30–S38`)
