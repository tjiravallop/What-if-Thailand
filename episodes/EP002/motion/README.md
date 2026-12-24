# EP002 Motion & Blocking Source (03 มูฟ — MOVE)

- **Branch**: `wit/ep002/motion` (ฐานจาก `wit/ep002/art @ 6de02c5`, `work @ 3118926`)
- **เวอร์ชัน**: `motion-blocking-v2` (อัปเดตตาม `audited-final-r4-blocking-fix`)
- **ขอบเขต**: เฉพาะ `episodes/EP002/motion/` (ไม่แตะ Core Engine และไม่แก้ไฟล์ใน `episodes/EP002/art/`)
- **ความเข้ากันได้**: F3 Master Rig V5 + P9 8-angle (`creative/pose_rig/p9/scenes/`) · Canvas `1080 × 1920` (24 fps) · Plate `1600 × 1920`

## ไฟล์ในโฟลเดอร์นี้

- `EP002_MOTION_BLOCKING.json` — แผน Blocking ครบทั้ง 20 ช็อต (`SC01_SH01` – `SC06_SH20`, 120 วินาที) ระบุ Character ID, Motion ID (เลือกใช้ท่าเดิมใน P9/F3Rig 100%), Expression, Facing/Angle, `ground_y` / `seat_y`, Scale (`char_height_px / 540`), Layering (`near.png`), Prop Attachment, Shot/Reverse-Shot `T32 ↔ T31`, และ `F3Scenes.silhouette()` สำหรับ `SH15–SH16`
- `validate_ep002_motion.cjs` — สคริปต์ตรวจอัตโนมัติ (Node.js) เทียบ `F3Rig`, `F3Scenes.shots`, `EP002_ART_MANIFEST.json`, path ของ BG/sky_parallax ทุกไฟล์, และกฎล็อกฝั่ง `SC02_SH04` + แยก `T32`/`T31` ใน `SH15–SH16`
- `preview_ep002_blocking.py` — สคริปต์สร้างภาพ Preview Contact Sheet (`ep002_blocking_preview.jpg`) 8 ช่อง (รวม `SC02_SH04` และคู่ `T32`/`T31`) ซ้อนบน BG จริงเพื่อตรวจสเกลและ Safe Box ก่อน Render เต็ม

## วิธีตรวจสอบซ้ำ

```sh
node creative/pose_rig/build.mjs
node episodes/EP002/motion/validate_ep002_motion.cjs
python3 episodes/EP002/motion/preview_ep002_blocking.py
```

## ข้อจำกัดและข้อควรระวังสำหรับ 05 คิว (อัปเดต v2 ตาม `6de02c5`)

1. **ห้าม Render เต็มก่อนฟังเสียง TTS จริงครบทุกคิว** (ตามเงื่อนไข G1 v1.4 และ 02 อาร์ต)
2. **`SC02_SH04` (`T30` ล็อกฝั่งห้ามสลับ)**:
   - รถแท็กซี่ + `24/24A`: เลนถนนฝั่งซ้าย (`x: 120..560`, `road_y = 1560`, `flip: false` หันขวา)
   - `01/01A` (ฟ้าใส): ฟุตบาทฝั่งขวา (`x: 640..820`, `ground_y = 1640`, `flip: true` หันซ้ายโบกรถ)
3. **`SC05_SH15` & `SC05_SH16` (`T32 ↔ T31` Shot/Reverse-Shot)**:
   - **`T31` เบาะหลังใหญ่ (วางเฉพาะเงา `05/Z05` ตัวเดียว — ห้ามวาง `24/24A` ทับบนเบาะหลัง)**: `standing_ref = 1300 px` (`scale = 2.407`), เห็นลำตัวบน `~760 px`, นั่งเบาะกลาง–ขวา `x: 520..860`, ก้นแตะ `seat_y = 1400`, ศีรษะแตะพนัก `y: 620..800`, ใช้ `F3Scenes.silhouette()` มุม `0°` (`SH16` เปิด `eyes: true` 0.5s)
   - **`T32` ฝั่งคนขับ + กระจกมองหลัง**: `24/24A` ที่พวงมาลัยขวา (`plate x: 1080..1260` / canvas `x: 820..1000`, `standing_ref = 1100 px`, `scale = 2.037`, ศีรษะ `y: 560..760`), กระจกมองหลังกลาง `plate x: 646..954, y: 416..514`
   - **ทางเลือกสำรองหากไม่ใช้ `T32`**: pan `T31` ชิดซ้ายสุด (`plate x: 0..1080`) วาง `24/24A` เป็น OTS ขอบซ้าย `x: 0..320`, `standing_ref = 1350 px` (`scale = 2.500`)
4. **Layering สำคัญอื่น ๆ**:
   - `SH19` (`T14`): ซ่อน `T14/near.png` (นกบินตอนเย็น)
   - `SH16`, `SH18` (`T34`): ห้ามยืด `T34/near.png` (`824×960` เป็น prop บานม้วนหน้าร้าน)
   - `SH02` (`T25`): ฝูงชน `13A/14A` วิ่งผ่านหลังเสา `T25/near.png`
5. **Prop Attachment**:
   - `SH12`, `SH14`: ผ้าพันแผล `hero_arm_bandage.svg` ยึด `arm[1].forearm` ของ `hero` (ไม่มีเลือด/แผลเปิด)
   - `SH13`, `SH17`: ผ้าเช็ดหน้า `wrist_handkerchief.svg` ยึด `arm[0].wrist` ของ `21/21A`
