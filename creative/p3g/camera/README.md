# P3-G Camera Blocking — EP001 V4 (`หกโมงเย็นที่อโศก`) • รวมชุดหลัก `W05/T05` + Motion Polish

- **Branch:** `wit/p3/g-camera` • **Base:** `wit/p3/unified-integration @ 3445461`
- **ฐานล่าสุดที่ใช้ (อ่านข้ามสาขาโดยไม่ Merge / ไม่แก้ Engine กลาง):**
  - **Direction V4:** `2c8d5cf` (`EP001_DIRECTION_V4.md`)
  - **Art:** `c7f4723` (ล็อก `G03` เป็น **`W05/T05`** เชิ้ตฟ้า `#46749d` แขนสั้น 5 กระดุม + กระโปรงพลีท `#f8e0b1` + กิ๊บชมพูด้านซ้ายมวยผม, ใช้พร็อพบัตร GLB เดิม `b1ee3609...66` + จุดยึดกระดุมจริงเม็ดที่ 3 `[0.0, 1.147, 0.096]`, ยกเลิกตัวล็อกสายสะพาย W16; คงผังบันได `6f07468` งดเสา `Z=7.20`)
  - **Motion Polish:** `d705c87` (`polish.cjs` + `v4.cjs` + `touch.json` + `replay.py --version v4`, คง `G03.csv` เดิมจาก `6dbbac8`)
  - **Audio Cues Ref:** `c84a7f9` (`S19_21_cues.csv` — คงคิวเสียงและเฟรมล็อกเดิม 100%)

---

## 1. คลิป 540p ปิดเสียงเวอร์ชันใหม่ทั้ง 3 ชุด (`540×960`, `24 fps`, `-an`)

| ชุด | ช่วงเฟรม / ความยาว | ไฟล์ผลลัพธ์ (gitignored `output/`) | SHA-256 |
|---|---|---|---|
| **1. S14** | `F708–767` (`60f` / `2.50s`) | `output/phase2/S14_camera_540x960_24fps_silent.mp4` | `b517c9caa33a3faceaa1c687d33ad681a9b4be025eb091e89657654d4676f90c` |
| **2. S19–21** | `F1032–1223` (`192f` / `8.00s`) | `output/S19-21_camera_540x960_24fps_silent.mp4` | `dcebc76e7febb16e9ea41f77d7d6b8e1796b60f04bc092869d77ef088e5e3cfa` |
| **3. S45–49** | `F2892–3239` (`348f` / `14.50s`, รวม `S47 replay.py --version v4`) | `output/phase2/S45-49_camera_540x960_24fps_silent.mp4` | `8ed2e74e459e25179808c6777dca73b422bab78dc350a1b2c1624146da5c5030` |

### คลิปเปรียบเทียบและตรวจกล้องนิ่ง (REOPEN — Stair Motion Fix, `F1032–1135`)

| คลิปตรวจการเดินลงบันได | ความละเอียด / ความยาว | ไฟล์ผลลัพธ์ (gitignored `output/`) | SHA-256 |
|---|---|---|---|
| **Before vs After (1x)** | `1080×960`, `24fps`, `4.33s` (`104f`) | `output/S19_20_before_after_1x.mp4` | `fcbebe4355827e933c305f517082411b723b312611ad90bb02e34ff2f3fb0f83` |
| **Before vs After (0.5x)** | `1080×960`, `24fps` @ 0.5x, `8.67s` (`208f`) | `output/S19_20_before_after_0.5x.mp4` | `22cfd4f2dea41959d61221640f0e25d35dbfc5604ea65be7f489a0d9aa283b4c` |
| **Static Side Cam (1x)** | `540×960`, `24fps`, `4.33s` (`104f`) | `output/S19_20_static_cam_walk_1x.mp4` | `49e16560df98a0d0343935145342bdd4389da1bf6649c8282388c50bf4906f90` |
| **Static Side Cam (0.5x)** | `540×960`, `24fps` @ 0.5x, `8.67s` (`208f`) | `output/S19_20_static_cam_walk_0.5x.mp4` | `4ce81cedc1aa2ee9c789290e7d3a5a59e89b7b9d0e82f8978a61539dd5b8b7ed` |

---

## 2. สรุปผลการตรวจแยกชุด (หลัง `W05/T05` + `d705c87` + Stair Motion Fix)

### A) S19–21 (`W05/T05` + Motion Polish `d705c87` + REOPEN Stair Motion Fix)
- **แก้ปัญหาตัวตกเป็นขั้น 0.16 ม. (2 สาเหตุร่วมกัน):**
  1. แยกระดับสะโพก/ลำตัวโลก (`pelvisWorldY`) ออกจาก `STEP_FLOOR(stInfo.i)` โดยขับจากความสูงต่อเนื่องของ `G03.csv` (`row.y`) ผสมการย่อถ่ายน้ำหนัก `balance()` แบบต่อเนื่องและ 3D soft-max reach fit ที่ไม่ขึ้นกับมุมกล้อง → **`maxPelvisDeltaYM_S19_20 = 0.0370 ม./เฟรม`** (ลดลงจาก `0.1600 ม.` แบบขั้นบันได, ไม่มีลำตัวกระตุก/ตกเป็นขั้นที่ `F1039→1040`, `F1054→1055`, `F1083→1084`, `F1105→1106`, `F1113→1114`)
  2. ล็อก `fixedOrigin` ของแผ่น Standee `g03Stairs` (`originY = 425`) ไม่ให้ `renderPose` ดึง `vtx.setY` กลับไปยึด `bounds.bottom` ทุกเฟรม แล้วโปรเจกต์พิกัด 3D ของเท้าหลัก (ล็อกตายบนขั้นบันไดจริง `STEP_CENTRES_Z` / `STEP_FLOOR`) และเท้าก้าว (ยกพ้นขอบขั้นตาม `d705c87:steps.cjs`) ด้วย ray-plane intersection + 2-bone analytic leg IK งอเข่าไปด้านหน้าตามธรรมชาติ → **`maxAbsFootDeltaM = 0.0000 ม.`** (เท้าไม่ลอย ไม่ไถล ไม่ทะลุขั้น ทั้งในกล้องนิ่งด้านข้างและกล้องจริง S19/S20)
- **ชายกระโปรงและการถ่ายน้ำหนัก:** คง `drawW05Skirt` จาก `d705c87:polish.cjs` + ย้ายขอบปูนด้าน `+X` เข้า `s20CutawayRail` เพื่อไม่ให้บังน่องใน S20 (`F1104–1109`); คง S21 (`F1164–1223`) จากแคชเดิมโดยไม่แตะต้อง
- **ท่าแตะแขน S20 (`F1126–1128`):** แขนซ้ายแตะต้นแขนขวาชัดกลางภาพในท่าเบรกสองเท้าปักมั่นคง (`S20_touch_F1125_1129_strip.jpg`), `s20ChestFacingCamFrames: []` (ไม่มีด้านหน้าอก/กระดุมโผล่)
- **คง Audio Cue & Determinism เดิมครบ:** `SEEK_DETERMINISM_OK F1086=6de25b7d887a F1127=69aab7fa8f51`, `doorClearanceFailFrames: []`, คง S19 กล้องเสียหลัก `F1084–1094` (peak `F1087 roll=-5.2°`), Foot Contact `STEP_LAND` เดิม และ S21 ประตูปิดสนิท `F1221` ตรงเดิม

### B) S14 + S45–49 (`W05/T05` + กระดุมจริงเม็ดที่ 3 `c7f4723` — คงเดิมไม่ย้อนทำ)
- **ยกเลิกตัวล็อกสายสะพาย W16 แล้ว 100%** → เปลี่ยนเป็น **กระดุมหน้าจริงเม็ดที่ 3 (`#FFF0CE`, `11×11×3 มม.`)**
- **วัดระยะสัมผัส `F2940` หลัง `updateMatrixWorld(true)` (เกณฑ์ `<= 4.0 มม.`):**
  - **ค่าดิบ `c7f4723` (`origin [0.008, 1.033, 0.104]`, Euler XYZ `[0°, 18°, -12°]`):** ห่างศูนย์กลางกระดุม **`29.052 มม.`** / ห่างผิว **`23.249 มม.`**
  - **ปรับเฉพาะ transform ในฉากทดลอง (`origin [-0.02019, 1.03549, 0.11325]` คงมุมหมุน/จุดยึด/เฟรม `F2940` เดิม, ไม่แก้ไฟล์ 02):** ห่างผิวกระดุม **`1.198 มม.`** / ห่างศูนย์กลาง **`2.698 มม.`** (ผ่านเกณฑ์ `<= 4.0 มม.` ทั้งผิวและศูนย์กลาง; ในฉากสด S45 `F2940` วัดได้ **`1.20 มม.`** ผิว / **`2.70 มม.`** ศูนย์กลาง)
- **S14 (`W05/T05`) + S46 + S47 Replay V4:**
  - สร้าง `F736.png–F742.png` เต็มเฟรมก่อนครอปใหม่บนชุด `W05/T05` (`F742.png SHA-256: 66f244aff82ee87fd4bd10a04adca096f5acbdda1a379e0a8a9c993d0aee7e0c`, `foldCenter=(24.9%, 49.9%)`, กิ๊บชมพูอยู่ซ้ายของมวยผม, `flipCheckPass=True`)
  - S46 นิ่ง **`29` เฟรม (`F2995–3023` >= 18f)**, `foldCenter=(45.0%, 46.7%)`, รอยพับ 28° ชี้ลงซ้ายบนพื้นแขนเสื้อฟ้า `#46749d` ไม่กลับด้าน (`flipCheckPass=True`)
  - S47 รัน `d705c87:replay.py --version v4` บน `F736–742` ใหม่ ยืนยัน byte-for-byte ครบ `48/48` เฟรม (`F3024–3030 = F736–742` + `F3031–3071 = F742` ค้าง 41f)
- **S48 (`S48_dolly`) + S49 (`W05/T05`):**
  - S48 ไหล่ `178.04 → 178.47 px` (`0.43 px` drift), แนวตา `0.4174 → 0.4173`
  - S49 เสาจริง 3D บังแนวดวงตาตรงเรฟ `d705c87:v4/S49.jpg`, เห็นกิ๊บชมพูซ้าย + คางหยุดค้าง `F3227–3238` (`142.0°`) + บัตรเทปเหลืองนิ่งตลอด `F3192–3238` + **ตัดดำ `F3239` = `0` พิกเซลสว่าง**

---

## 3. ของแทนและข้อจำกัดเดิมที่คงไว้
- บันไดอโศก 3D blockout (`6f07468` งดเสา `Z=7.20`, ผัง Paid Area ยังไม่ยืนยัน), ฉากหลังคิววิน E5 + เสา BTS blockout, นิ้วบังเลนส์ 2D `F744–767`, รอยย่นผ้าเสื้อจริง `F2926` (P9 2D cutout), และเสียงมิกซ์จริงจาก `04 โทน`

## 4. Reproduce Commands
```bash
/home/antigravity/tjiravallop/wit-p2-ci/.venv/bin/python creative/p3g/camera/render_s19_21.py --update-range 1032 1163 --workers 2
/home/antigravity/tjiravallop/wit-p2-ci/.venv/bin/python creative/p3g/camera/render_stair_compare.py --workers 2
/home/antigravity/tjiravallop/wit-p2-ci/.venv/bin/python creative/p3g/camera/render_s14_s45_49.py --s48-choice dolly --workers 2
```
