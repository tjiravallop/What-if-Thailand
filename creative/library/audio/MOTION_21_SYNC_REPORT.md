# Motion Audio Integration — Sync Report (`03 Motion @ d376b10`)

- **ฐานเสียง:** `wit/library/audio` (ต่อจาก `2a5ff55`) · **ข้อมูล Motion:** `wit/library/motion @ d376b10` (`events-04.json` · อ่านอย่างเดียว ไม่แตะไฟล์ 03)
- **ความยาวรวม:** `534` เฟรม (`22.25s @ 24 fps`) · **ชุดตัวละคร:** `W05/T05` (`G03`, พื้น `landing_tile`)
- **สถานะสิทธิ์:** Prototype DSP เท่านั้น (`commercial_license_approved: false`) · ไม่ใช้ API เสียเงิน · ไม่สร้างเสียงใหม่นอกระบบ DSP เดิม

## 1. ผลแก้ครบทั้ง 3 จุด
1. **เลือกวัสดุพื้นก่อน แล้วปรับตามความเร็ว (`surface-first`):**
   - ก้าวเร็ว `>= 2.2 m/s` ทั้ง **21 ก้าว** (`flee` / `escape` บน `landing_tile`) ไม่ถูกบังคับเป็น `FT_STREET_RUN_ASPHALT` แล้ว — เลือก `FT_LANDING_TILE_RUBBER` ครบทั้ง **30 ก้าว** (เดิน 9 + วิ่งเร็ว 21) พร้อมปรับ `weight`, `attack_scale`, และ `pace_tier` (`walk`/`jog`/`sprint`) ตาม `speed_mps`
2. **แยก `fall_impact` ออกจาก `IMP_CAMERA_BUMP`:**
   - เพิ่ม Sound ID เฉพาะ `IMP_BODY_FALL_IMPACT` (`status: ADAPT`, Prototype DSP เสียงฝ่ามือ+ลำตัวกระทบพื้น) สำหรับ `F465` (`fall_impact`) แยกจาก `IMP_CAMERA_BUMP` (`READY`) และระบุชัดว่ายังต้องอัปเกรดเป็นเสียงบันทึกจริงก่อน Final Mix (`commercial_license_approved: false`)
3. **แยก `hold_windows` ตาม Actor + คงความเข้ากันได้เดิม:**
   - รองรับทั้ง `dict[actor, list[(a, b)]]` (เช่น `{"G03": [(44, 74)], "HERO": [(100, 120)]}` — ทดสอบแล้วผ่านว่า `HERO` เดินที่ `F50` ได้ขณะ `G03` ถูก hold) และรองรับ `list[(a, b)]` แบบเดิมของ `events-04.json` 100%

## 2. สรุปผลทดสอบกับ Motion Events จริงทั้ง 32 เหตุการณ์ (`motion_21_sync_report.json`)
- **รับทั้งหมด:** `32 / 32` · **ปฏิเสธ:** `0` (ตรวจทั้งโหมด `legacy_global_list` และ `per_actor_dict` ได้ผลตรงกัน)
- **การกระจาย Sound ID:**
  - `FT_LANDING_TILE_RUBBER`: **30 คิว** (`walk`: 9, `sprint`: 21)
  - `FT_HEEL_PLANT_BRAKE`: **1 คิว** (`F243` เบรกส้นขวา + ผ้าตาม `F244`)
  - `IMP_BODY_FALL_IMPACT`: **1 คิว** (`F465` มือยันพื้นตอนล้ม + ผ้าตาม `F466`)
- **ไฟล์เสียงที่สร้าง (48 kHz Stereo PCM, `-14 LUFS`, `22.25s`):**
  - `motion_21_integration_master.wav` (`4.27 MB`)
  - `stems_motion21/stem_01_footsteps_landing_tile.wav`
  - `stems_motion21/stem_02_brake_and_body_fall.wav`
  - `stems_motion21/stem_03_cloth_follow.wav`

## 3. สถานะคลิป 1x MP4 ของ 03 (รอไฟล์ภาพต้นฉบับ)
- ตรวจทั้งใน Git (`d376b10`) และ Google Drive แล้ว ยังไม่พบไฟล์คลิป 1x ต้นฉบับ (`preview.mp4` 534f / `22.25s`) ของ 03 (ตาม `PHASE2.md` ระบุว่าส่งแยกจาก Git)
- ตามกติกา **“ใช้ภาพเดิม ไม่เรนเดอร์ใหม่ ไม่แตะไฟล์ 03”** จึงส่งมอบ `motion_21_integration_master.wav` + Stem + รายงาน Sync ก่อน และเตรียมคำสั่ง mux แบบ `-c:v copy` ไว้พร้อมใช้งานทันทีเมื่อได้รับไฟล์ `preview.mp4`:
```bash
python3 creative/library/audio/integrate_motion_21.py /path/to/preview_1x.mp4
```
