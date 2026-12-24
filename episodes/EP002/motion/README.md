# EP002 Motion & Blocking Source (03 มูฟ — MOVE)

- **Branch**: `wit/ep002/motion` (ฐานจาก `wit/ep002/art @ 555d21a`, `work @ 3118926`)
- **ขอบเขต**: เฉพาะ `episodes/EP002/motion/` (ไม่แตะ Core Engine และไม่แก้ไฟล์ใน `episodes/EP002/art/`)
- **ความเข้ากันได้**: F3 Master Rig V5 + P9 8-angle (`creative/pose_rig/p9/scenes/`) · Canvas `1080 × 1920` (24 fps) · Plate `1600 × 1920`

## ไฟล์ในโฟลเดอร์นี้

- `EP002_MOTION_BLOCKING.json` — แผน Blocking ครบทั้ง 20 ช็อต (`SC01_SH01` – `SC06_SH20`, 120 วินาที) ระบุ Character ID, Motion ID (เลือกใช้ท่าเดิมใน P9/F3Rig 100%), Expression, Facing/Angle, `ground_y`, Scale (`char_height_px / 540`), Layering (`near.png`), Prop Attachment และ `F3Scenes.silhouette()` สำหรับ `SH15–SH16`
- `validate_ep002_motion.cjs` — สคริปต์ตรวจสอบอัตโนมัติ (Node.js) เทียบกับ `F3Rig`, `F3Scenes.shots`, และ `episodes/EP002/art/EP002_ART_MANIFEST.json`
- `preview_ep002_blocking.py` — สคริปต์สร้างภาพ Preview Contact Sheet (`ep002_blocking_preview.jpg`) ซ้อนบน BG จริงเพื่อตรวจ `ground_y`, Scale, ระยะลึก และขอบเขต Safe Box ก่อน Render เต็ม

## วิธีตรวจสอบซ้ำ

```sh
node creative/pose_rig/build.mjs
node episodes/EP002/motion/validate_ep002_motion.cjs
python3 episodes/EP002/motion/preview_ep002_blocking.py
```

## ข้อจำกัดและข้อควรระวังสำหรับ 05 คิว

1. **ห้าม Render เต็มก่อนฟังเสียง TTS จริงครบทุกคิว** (ตามเงื่อนไข G1 v1.4 และ 02 อาร์ต)
2. **หัวซอมบี้ 90°/270°**: ใช้มุมทดแทนตามมติ 00 ต้น (ใน EP002 ใช้ `05/Z05` มุม `0°` แบบ `F3Scenes.silhouette()` เฉพาะ `SH15–SH16`)
3. **Layering สำคัญ**:
   - `SH19` (`T14`): ซ่อน `T14/near.png` (นกบินตอนเย็น)
   - `SH16`, `SH18` (`T34`): ห้ามยืด `T34/near.png` (`824×960` เป็น prop บานม้วนหน้าร้าน)
   - `SH02` (`T25`): ฝูงชน `13A/14A` วิ่งผ่านหลังเสา `T25/near.png`
4. **Prop Attachment**:
   - `SH12`, `SH14`: ผ้าพันแผล `hero_arm_bandage.svg` ยึด `arm[1].forearm` ของ `hero` (ไม่มีเลือด/แผลเปิด)
   - `SH13`, `SH17`: ผ้าเช็ดหน้า `wrist_handkerchief.svg` ยึด `arm[0].wrist` ของ `21/21A`
