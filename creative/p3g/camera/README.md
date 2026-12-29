# P3-G Camera Blocking — EP001 V4 (`หกโมงเย็นที่อโศก`) • Deliverable #1: S19–21 (V4 Touch Update)

งานทดลองฉากและกล้องต่อเนื่อง 8 วินาที (`F1032–1223`, `192` เฟรม, `540×960` แนวตั้ง, `24 fps`, ปิดเสียง `-an`) สำหรับตรวจสอบความเข้าใจเรื่องด้วยภาพล้วน + การแตะต้นแขนขวา S20 (`touch.json`) + เฟรมล็อกเสียงส่ง `04 โทน` ก่อนผลิตเต็มตอน

## 1. Provenance & Branching

- **Branch:** `wit/p3/g-camera` (isolated worktree, write-only inside `creative/p3g/camera/`)
- **Base:** `wit/p3/unified-integration @ 3445461`
- **Direction V4 (read-only via `git show`):** `2c8d5cf:episodes/EP001/onescene_v1/EP001_DIRECTION_V4.md`
- **Art Spec (read-only via `git show`):** `6f07468:creative/p3g/art/ASOK_BLOCKOUT_SPEC.json` (**งดเสา `Z=7.20`**) & `PROP_CONTINUITY_SPEC.json`
- **Motion Spec (read-only via `git show`):**
  - `6dbbac8:creative/p3g/motion/G03.csv` (`SHA-256: ee6dbc7e6287e6d413b856f78629b24d67631d53c96fe47ae890f3a83340a532`) + `steps.cjs`
  - `88d5a3c:creative/p3g/motion/v4/touch.json` (`SHA-256: 3ba9338d87820b02857b5d2284b24eae646c9579a57e8f0bccc52892b5bcfd7b`) — ผสมเฉพาะแขนซ้าย `g03_w16_t16` (`F1118–1135`, แตะ `F1126–1128` 3 เฟรม = local `22–24`, นอกช่วงน้ำหนักศูนย์) จุดฝ่ามือ `[0.165, 1.240, 0.020]` ม. วัดจากเท้าในแกนตัวละคร แปลงตาม `p.yaw` จริงด้วย 2-bone analytic IK
- **Audio Cues Reference (read-only via `git show`):** `c84a7f9:creative/p3g/audio/S19_21_cues.csv` (ไม่ได้มิกซ์เสียงเอง ส่งเฉพาะเฟรมภาพล็อกกลับ `04 โทน` ผ่าน `00 ต้น`)
- **Scene Split (แยก 2 `THREE.Scene` อิสระ):**
  - **S19–20 (`F1032–1163`) → `stairsWorld` (OneScene แยก):** บันไดอโศก 3D blockout ตาม `6f07468` (งดเสา `Z=7.20`), ลงถึงชานพัก `Y=-1.60` และบันไดลงถนน `Y=-3.20`
  - **S21 (`F1164–1223`) → `btsWorld` (BTS เดิมจาก P3-B):** ใช้ `buildBtsStage` เดิมตรง ๆ ตัดข้ามเวลา Hard Cut ที่ `F1164`

## 2. Files in `creative/p3g/camera/`

| ไฟล์ | หน้าที่ | SHA-256 |
|---|---|---|
| `s19_21_cameras.json` | คีย์กล้อง S19–21 (`eye`, `target`, `fov`, `rollDeg`, `focusDist`) + คีย์ประตู BTS + probe frames | `6b6dcb785770f8d7e915c31c76bd952f4cf2eadf1802cc2c1a4638389cc747d0` |
| `s19_21_stage.js` | WebGL2 stage แยก `stairsWorld`/`btsWorld` + P9 standee + S20 left-arm `touch.json` IK + telemetry | `359476dafacd51f4d1e342d1e2660e18f17ed927afab8d67c2416183c1481e4f` |
| `render_s19_21.py` | Playwright/SwiftShader renderer (`--stills-only`, `--update-range START END`, `--workers N`) + seek check | `6e4cfea11ddf2a065c0f310823213e955bfe7023d32801c5cf6cbe3b2b569f7d` |
| `data/g03_route.json` | เส้นทาง `G03` ช่วง `F1032–1223` (`192` แถว) จาก `6dbbac8:G03.csv` | `30b44c5f7790ba2966ad3caf385a70d92b727cc55f14cd36b849794d6c9055f9` |
| `data/g03_s20_touch.json` | น้ำหนักแขนซ้าย S20 (`F1117–1136`) จาก `88d5a3c:creative/p3g/motion/v4/touch.json` | `3ba9338d87820b02857b5d2284b24eae646c9579a57e8f0bccc52892b5bcfd7b` |

*(ไฟล์ผลลัพธ์ `output/` ถูก gitignore ไว้ตามกฎ)*

## 3. S20 V4 Touch Verification (`F1118–1136`)

- **จังหวะแขนซ้าย (`88d5a3c:touch.json`, local = global − 1104):**
  - `F1117` (`w=0.000`): แขนซ้ายปกติ
  - `F1118` (`w=0.034`, local `14`): เริ่มยกมือซ้าย
  - `F1125` (`w=0.966`, local `21`): เท้าซ้ายปักเบรกที่ `[5.460, -1.600, 10.880]`
  - **`F1126–1128` (`w=1.000`, local `22–24`, `contact=true`, 3 เฟรม / 125 ms):** ฝ่ามือซ้ายแตะต้นแขนขวา (`[0.165, 1.240, 0.020]` ม. แปลงตาม `p.yaw`) กลางภาพชัดเจน
  - `F1129` (`w=0.957`, local `25`): เริ่มปล่อยมือพร้อมหันไหล่ (`shoulderYaw = -7.3°`)
  - `F1135` (`w=0.043`, local `31`): สะโพกหมุนตาม (`hipYaw = -11.2°`)
  - `F1136` (`w=0.000`, local `32`): คืนมือลงข้างลำตัวเต็มที่
- **การตรวจการบังจากภาพกล้องจริง (ไม่อาศัยแค่ `cardVisible`):**
  - ตรวจรอบแรกพบ `dot=+0.01..+0.06` ที่ `F1127–1128` (และ `F1115`) ทำให้ด้านหน้าชุด/กล้องติดอก `W16` กระพริบโผล่ 2 เฟรม → ปรับ `eye.z` ของกล้อง S20 ถอยหลังแนวไหล่เล็กน้อย (`F1104: 9.48, F1115: 9.96, F1125: 10.56, F1129: 10.82, F1135: 11.42`)
  - ผลหลังแก้: **`S20_MAX_CHEST_DOT_CAM = -0.041` (ติดลบทุกเฟรมทั้ง 60 เฟรมของ S20)**, ตรวจภาพจริง `F1125–1129` (`S20_touch_F1125_1129_strip.jpg`) เห็นเฉพาะหลัง/ข้างลำตัว, แขนซ้ายก้าวข้ามหน้าอกไปแตะต้นแขนขวาแวบเดียวกลางภาพชัด, ไม่มีการกระพริบด้านหน้า, ไม่ดึงสายและไม่เห็นเทปเหลือง
  - ใช้ `--update-range 1104 1141` เรนเดอร์ซ่อมเฉพาะ 38 เฟรมที่กระทบ (คงเฟรมแคชเดิม `F1032–1103` และ `F1142–1223` ทั้งหมด, `F1086` hash ตรงเดิมทุกไบต์ `9cd01a306f86`)

## 4. Visual Lock Table ส่ง `04 โทน` (อ้างอิง `c84a7f9:creative/p3g/audio/S19_21_cues.csv`)

| Cue ใน `S19_21_cues.csv` | จุดที่ `04 โทน` รอ (`WAIT_VISUAL_LOCK`) | เฟรมจริงจาก OneScene | คำแนะนำล็อกคิวเสียงให้ `04 โทน` |
|---|---|---|---|
| `P3G_S19_SHOE_SCUFF` | เฟรมกล้องเอียง/เสียหลักจริงใน S19 เพื่อวางเสียงปัดนำหน้า 2–4f | กล้องเริ่มเอียงชน **`F1084`** (`roll=-0.5°`), เอียงสุด/เสียหลักที่ **`F1087`** (`roll=-5.2°`), คืนระดับ **`F1094`** (`roll=-1.6°`) *(คนเดินสวนชนผ่านช่วง `F1060–1094`)* | เลื่อนเสียงพื้นรองเท้าปัดจาก `1088–1096` มาวางที่ **`F1080–1084`** (นำหน้าจุดเริ่มเอียง `F1084` / พีก `F1087` 3–4 เฟรม) |
| `P3G_S20_STEP_R1106` & `P3G_S20_STEP_L1114` | ตรวจจังหวะ `root` `F1109` / `F1115` เทียบขั้นบันได | • **`F1106`**: `steps.cjs` ลงเท้าขวา `R` ขั้นสุดท้าย (`y=-1.44`, root `z=9.780`, ยังอยู่ขอบขั้นบน `-1.28` เล็กน้อย `dY=-0.16m` 1f)<br>• **`F1109`**: root `G03.csv` ลงถึงระดับ `-1.440` เต็มขั้น (`z=9.920`, `dY=0.00m`, ยืนเต็มขั้นสุดท้าย)<br>• **`F1114`**: `steps.cjs` ลงเท้าซ้าย `L` แตะชานพัก (`y=-1.60`, root `z=10.153`, `dY=0.00m`)<br>• **`F1115`**: root `G03.csv` ลงถึงระดับชานพัก `-1.600` เต็ม (`z=10.200`, `dY=0.00m`) | • คง `STEP_R1106` ได้ถ้าผูกกับจังหวะก้าวลง (`F1106`) หรือขยับเป็น `F1107–1109` หากต้องการให้เสียงลงตรงน้ำหนักเต็มขั้น<br>• คง `STEP_L1114` (แตะพื้นชานพัก `F1114`, น้ำหนักเต็ม `F1115`) ตรงภาพจริง |
| `P3G_S21_DOOR_CLOSE` | เฟรมประตูปิดสนิทจริงใน S21 | ประตูเปิดเต็ม `1.000` ถึง `F1201` → เริ่มเลื่อนปิด **`F1202`** (`0.993`) → ครึ่งทาง **`F1211`** (`0.500`) → **ปิดสนิท `0.000` ที่ `F1221`** (ปิดค้าง `F1221–1223`) | วางเสียงเตือนสั้นช่วง `F1201–1208`, เสียงเลื่อนปิด `F1202–1220`, และเสียงกระแทกล็อกปิดสนิทที่ **`F1221`** |

## 5. Camera Keyframes (`s19_21_cameras.json`, 24 fps, `[start, end)`)

- **S19 `[1032, 1104)` (`handheld_pov`, `stairsWorld`):** `F1032 [5.92,1.48,6.18]→[5.18,-0.35,9.20] FOV 54°` → โดนชน `F1084 (-0.5°) / F1087 (-5.2°) / F1094 (-1.6°)` → จบ `F1103 [5.86,0.50,7.82]→[4.50,-1.16,10.92] FOV 52°`
- **S20 `[1104, 1164)` (`lateral_track`, `stairsWorld`):** `F1104 [7.95,0.08,9.48]` → `F1115 [8.00,-0.06,9.96]` → ปักเท้า/เริ่มแตะ `F1125 [8.02,-0.10,10.56]` → ปล่อยมือ/หันไหล่ `F1129 [7.92,-0.08,10.82]` → สะโพกตาม `F1135 [7.62,-0.05,11.42]` → จบป้ายไปทางเคหะ `F1163 [5.62,0.04,13.08]→[4.78,-0.02,10.35] FOV 51°`
- **S21 `[1164, 1224)` (`locked_wide_oblique`, `btsWorld`):** `F1164 [-0.96,1.24,-0.96]→[1.88,1.26,0.14] FOV 60°` → ก้าวเข้าประตู `F1184–1190` → หันหลังประตูปิด `F1223 [-0.90,1.26,-0.78]→[1.58,1.28,0.08] FOV 57.5°`

## 6. Real Assets vs Temporary Proxies (และสิ่งที่ยังตรวจไม่ได้ในชุดนี้)

- **ของจริง:** `buildBtsStage` เดิม (P3-B), `bts_layout.js`, ป้ายจริง `bts_sign_e4_asok.png`, P9 F3 Rig จริง (`W16/T16`, `02/02A`, `03/03A`, `01/01A`), `G03.csv` + `steps.cjs` (`6dbbac8`), `touch.json` (`88d5a3c`)
- **ของแทนชั่วคราว:** ฉากบันได/ชานพัก/เมือง 3D Blockout (`6f07468` งดเสา `Z=7.20`, **ผัง Paid Area / จุดแตะบัตรยังไม่ได้ยืนยัน**), ป้ายชั่วคราว `ไปทางเคหะ` / `ทางลงถนน` (ไม่ใส่เลข Exit), แถบ `E4 → E5` ชั่วคราว (`x=1.348`), ซ่อนราวกระจกนอกชานพักเฉพาะ S20
- **ยังตรวจไม่ได้ใน S19–21 ชุดนี้:** พร็อพสายบัตร/เทปเหลืองจริง (`1f84135`) ยังไม่ได้ติดบนตัวละครใน S19–21 (จะใช้พร็อพ GLB จริงในคิวถัดไป `S14 + S45–49`), แสง/วัสดุจริงของบันไดอโศก, และผัง Paid Area

## 7. Verification Summary (`192` frames)

- **`ffprobe`:** `540×960`, `h264`, `24/1 fps`, `192` frames, `8.000000s`, `0` audio streams (`2,696,063` bytes, `SHA-256: f560127c284b7b0c3d0ca57e1ce5d1b613851dda885e26d543a62bd15c2f68e9`)
- **Backward-Seek Determinism:** PASS — `F1086=9cd01a306f86` (ตรงเดิมทุกไบต์), `F1127=05ff0a08ad9e`
- **`bts_layout.js` Swept-Capsule Check (S21 ทั้ง 60 เฟรม):** PASS (`doorClearanceFailFrames: []`)
- **S20 Chest Exposure:** `s20ChestFacingCamFrames: []`, `S20_MAX_CHEST_DOT_CAM = -0.041`
- **Foot-to-Tread Step Transition (`S19–20`):** `180/192` เฟรม `0.00m`; 12 เฟรมรอยต่อขั้นบันได `|delta| = 0.16m` (`+0.16m` ชั่วคราวที่ `F1039, 1053–1054, 1068–1069, 1081–1083, 1096, 1112–1113`; `-0.16m` ส้นเท้าแตะสันขั้น 1 เฟรมที่ `F1106`)

## 8. Reproduce Commands

```bash
# Re-render only changed S20 range and rebuild full 192-frame silent MP4 + strips
/home/antigravity/tjiravallop/wit-p2-ci/.venv/bin/python creative/p3g/camera/render_s19_21.py --update-range 1104 1141 --workers 2

# Full clean 192-frame render from scratch
/home/antigravity/tjiravallop/wit-p2-ci/.venv/bin/python creative/p3g/camera/render_s19_21.py --workers 2
```
