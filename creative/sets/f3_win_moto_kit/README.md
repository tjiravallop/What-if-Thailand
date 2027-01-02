# TRUE F3 3D Thai Win-Moto Stand & Motorcycle Kit (`f3_win_moto_kit`)

คลังชิ้นส่วนกลาง 3D สไตล์ **TRUE F3** สำหรับ **ซุ้มคิววินมอเตอร์ไซค์รับจ้างริมทางเท้ากรุงเทพฯ** ออกแบบให้ประกอบต่อบนฉากถนนสุขุมวิท [`f3_taxi_street_kit.js`](../f3_taxi_street_kit/f3_taxi_street_kit.js) ได้ทันที อิงโทนสีและบรรยากาศจาก `T30` (`Phrom Phong Sidewalk Win-Moto Stand 18:20`)

## ชิ้นส่วนใน [`f3_win_moto_kit.js`](f3_win_moto_kit.js)
- `buildThaiMotorbike(parent, wm, opts)` — รถมอเตอร์ไซค์วินทรงโค้ง (สไตล์ Honda Wave ขึ้นทรงด้วย `ExtrudeGeometry` + Bezier ไม่เหลี่ยม), ล้อซี่ลวดกลม, ตะกร้าหน้าตาข่าย, ท่อไอเสียโครเมียม, ไฟหน้า-ไฟท้าย, กระจกข้าง และป้ายทะเบียนเหลืองเปล่า (Compliance-clean)
- `buildWinMotoStand(parent, wm, opts)` — ซุ้มคิววินริมฟุตบาทพร้อมผ้าใบลายฟ้า-ขาว-ส้ม, หลอดไฟอุ่น, ป้ายราคาค่าโดยสารไทย **`วินรับจ้าง • ปากซอยพร้อมพงษ์`**, ม้านั่งไม้รอคิว, ราวแขวนเสื้อวินสีส้มสำรอง และถังขยะ กทม.
- `buildHelmetProp(parent, wm, opts)` — หมวกกันน็อก 3D แบบเปิดหน้าพร้อมชิลด์หน้าสีชาและสายรัดคางห้อย (`S19`)
- `createWinStandee(scene, pairId, realHeightM, opts)` — Auto-Calibrated Rig F รองรับทั้ง **เสื้อวินสีส้มคาดแถบสะท้อนแสงพร้อมหมายเลข (`winVest: true`)** และ **สายบัตรเทปเหลือง G03 (`lanyard: true`)**
