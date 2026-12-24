# EP002 Scene Anchors, Compliance & Handoff (Audited — สำหรับ 00 และ 03)

- **ฐาน**: `work @ 3118926` | **Branch**: `wit/ep002/art`
- **แหล่งอ้างอิง**: `episodes/EP002/EP002_G1_STORY.md` (G1 v1.4 Final) + `episodes/EP002/EP002_shot_list_g1.csv` (20 ช็อต)
- **Canvas เป้าหมาย**: `1080 × 1920` (24 fps) · Plate ต้นฉบับ `1600 × 1920` (overscan X = `520 px`, center crop `x: 260..1340`)
- **ขอบเขตงาน**: เฉพาะ `episodes/EP002/art/` (ไม่แก้ Engine, ไม่แก้บท, ไม่ Render, ไม่เปิด VM, ไม่เจนภาพ AI ใหม่)

---

## 1. จุดอ้างอิงความสูงตัวละครกับ BG และระดับพื้น (วัดจริงจากไฟล์ `far.png` / `near.png` ทั้ง 10 ฉาก)

> พิกัดวัดบนความสูง `1920 px` (`y=0` บนสุด, `y=1920` ล่างสุด) และ `vp` วัดบน plate `1600 × 1920` (กรอบกลาง `1080 × 1920` คือ `x: 260..1340`)  
> `char_height_px` คือความสูงอ้างอิงของตัวละครผู้ใหญ่มาตรฐาน (~168 ซม.) เพื่อล็อกสเกลให้หัวอยู่ใกล้เส้นขอบฟ้า (`horizon_y`) ตามหลัก Perspective

| BG ID | ช็อตที่ใช้ | `alpha_cutout` | `has_near` | `horizon_y` / `vp` | `ground_y` (px) | `char_height_px` | หมายเหตุสำคัญสำหรับ 03 |
|---|---|---|---|---|---:|---:|---|
| `T14` | `SH19` | `none` | `true` *(นกบิน)* | Aerial (สะพาน `y:840–1360`) | — | — | **ต้องซ่อน `T14/near.png` (นกบินตอนเย็น)** ใน `SH19` (กลางคืน 22:45 น.) แล้วซ้อน `effects/bkk_night_blackout.html` เพื่อทำ Night Grade + Clean Blackout + ไฟท้ายแดง + จุดแสงจอมือถือ |
| `T19` | `SH01`, `SH11` | `none` | `true` *(ราวสะพานลอย)* | `740` / `[800, 740]` | ถนน `800–1540` | — | มุมจากสะพานลอย: วางรถ `T19_HighAngle_Rear/*` + `B05/altis_taxi_green_yellow.png` **ใต้ชั้น `T19/near.png`** (อยู่ใต้ราวสะพานลอย) ไล่สเกลจากใหญ่ (`y≈1400`) ไปเล็ก (`y≈820`) |
| `T25` | `SH02` | `sky` | `true` *(เสาหน้าซ้าย)* | `1080` / `[760, 1080]` | **1580** (หลัก) / **1340–1480** (ลึก) | **560–620** (หลัก) / **360–460** (ลึก) | ชานชาลา BTS พร้อมพงษ์: วาง `05A` (`idleBreath`) ข้างเสา ฝูงชน `runPanic/walk` วิ่งผ่านหลังเสา `T25/near.png` + แปะ `effects/time_badges.html` (`17:55 น.`) |
| `T28` | `SH08` | `windows` | `false` | `1140` / มุมห้อง | **1660–1760** (พื้น) / **1340** (ท็อปโต๊ะ) | **680** (อ้างอิงยืน) / **540** (นั่ง) | บ้านป้าจิ๋ม `10A` (`sit`): ขอบบัวพื้นอยู่ที่ `y≈1420` วางโต๊ะ `furn_pajim_teak_table.png` + เก้าอี้ `furn_pajim_wood_chair.png` บนพื้น `y≈1660–1760` ให้ศีรษะ `10A` อยู่ `y≈780–860` |
| `T30` | `SH03`, `SH04`, `SH06`, `SH07`, `SH10` | `sky` | `false` | `1140` / `[1420, 1140]` | **1640** (ฟุตบาท `1560–1720`) / **1520–1600** (ถนน) | **620–680** | ริมถนนพร้อมพงษ์/วิน: แท็กซี่ `props/taxi_green_yellow_clean.png` ล้อแตะถนน `y≈1560` สูง ~`360 px` · วิน `07A` ใช้ `b01/work/T10/props/scooter_maroon.png`, `scooter_teal.png`, `helmet.png` |
| `T31` | `SH15`, `SH16` | `windows` | `true` *(พนักเบาะหน้า)* | `840` (ขอบล่างกระจก) | **1340** (ผิวเบาะหลัง `1280–1440`) | **640** (`24A` ใกล้) / **560** ref (`Z` นั่งเบาะหลัง) | พนักพิงศีรษะเบาะหลังอยู่ `y:630–780` ตัดกับช่องกระจก `y:400–880` · วาง `effects/taxi_rim_backlight.svg` ใต้ชั้นกระจกเพื่อตัดขอบเงา `F3Scenes.silhouette()` ชัดบนจอมือถือ |
| `T34` | `SH10`, `SH16`, `SH18` | `sky` | `true` *(**เตือน: `824×960` บานม้วน**)* | `1140` / `[1120, 1140]` | **1700** (ฟุตบาท `1620–1780`) | **640–700** | **ห้ามยืด `T34/near.png` (`824×960`) เต็มจอ** เป็น prop บานม้วนหน้าร้าน (`x:240..880, y:680..1760`) · ใน `SH18` ฟ้าใส `01A` ยืน `ground_y=1700` พื้นที่บน `y:288–720` โล่งพอดีสำหรับ `overlays/ride_th_searching.html` |
| `T37` | `SH12`, `SH13`, `SH14` | `none` | `false` | `960` / `[800, 960]` | **1620** (หลัก) / **1360–1440** (แถวม้านั่ง) | **620–680** (หลัก) / **420–500** (หลัง) | ห้องรอตรวจ รพ. H01: ขอบล่างประตูไกลสุด `y≈1160` วาง `prop_h01_waiting_bench_4seat.png`, `furn_hospital_patient_chair_34.png`, `furn_hospital_triage_desk.png` |
| `T44` | `SH12` (0–3s) | `sky` | `false` | `1080` / `[1520, 1080]` | **1560** (ทางรถ) → **1400** (หน้าประตู) | **480** → **400** | หน้า รพ. H01 ใต้กันสาด: กรอบประตูบานเลื่อนสูง ~`420 px` (`y:940–1360`) ให้ `HERO` (`hero`) เดินเข้าจาก `ground_y=1560` ไป `1400` |
| `T47` | `SH17` | `none` | `true` *(เสาเหลือง-ดำขวา)* | `1060` / `[460, 1060]` | **1480** (เข้าประตู) → **1660** (กลางเฟรม) | **480** → **600** | โรงงานสมุทรปราการ F01: `21A` เดินเซ (`hurtStagger`) ตามทางเดินเส้นเหลือง + `effects/clock_overlay_2230.html` (`22:30 น.`) + `props/factory_badge_scanner.svg` |

---

## 2. การแม็ปชื่อ P9 จริงในโค้ด (`creative/pose_rig/`)

- **ตัวละคร P9 (`creative/pose_rig/p5_pairs.csv` + `creative/pose_rig/p9/`)**: ครบทุกตัว (`01/01A`, `02/02A`, `02/02B`, `05/05A`, `07/07A`, `10/10A`, `13/13A`, `14/14A`, `19/19A`, `21/21A`, `24/24A`) + 9 สีหน้าครบ (`shock, fear, anger, worry, cry, smirk, happy, laugh, strain` + `neutral`)
- **HERO**: ใช้ `id: 'hero'` ใน `creative/pose_rig/cast-skins.js` (`F3 BASELINE HERO`)
- **ชื่อท่าจริงใน `pose_rig` / `p9`**:
  - `idle` → `idleBreath`
  - `walk` → `walk` / `walkBrisk`
  - `run` → `run` / `runPanic`
  - `sit` → `sit`
  - `ride_moto` (ใน G1) → **`ride`** (ชื่อจริงใน `poses.js` และ `p9/scenes/catalog.js`)
  - `stagger` (ใน G1) → **`hurtStagger`** (ชื่อจริงใน `extra-motions.js`)
- **`F3Scenes.silhouette(g, frame, view, opts)`** (`creative/pose_rig/p9/scenes/stage.js`):
  - `SC05_SH15` (เงาแบน): `{ color: '#2a2033', alpha: 0.92, eyes: false }`
  - `SC05_SH16` (ตาขาวจางๆ 0.5s): `{ color: '#2a2033', alpha: 0.95, eyes: true, eyeColor: '#f2f7c8' }`

---

## 3. ผลตรวจสิทธิ์และ Compliance (Audited ตาม `PRODUCTION_COMPLIANCE.md`)

1. **แท็กซี่เขียวเหลือง (`SC02_SH04`) — พบประเด็นและแก้แล้ว**:
   - ไฟล์เดิม `b01/vehicles_v02/B02_taxi/props/taxi_green_yellow_altis.png` มี **โลโก้ Toyota** และ **ทะเบียนลักษณะเหมือนจริง `ทศ 4837 กรุงเทพมหานคร`** + ข้อความข้างประตู
   - **การแก้ไข**: สร้างสำเนาปรับคลีนที่ `episodes/EP002/art/props/taxi_green_yellow_clean.png` (ลบโลโก้เป็นตราเปล่า, ป้ายทะเบียนเหลืองสมมติเกลี้ยงตามสไตล์ `B05`, ลบเลขทะเบียนข้างประตู) โดย **คงไฟล์ต้นฉบับในคลังเดิมไว้ 100%**
   - ส่วนมุมสูง `SC01_SH01`, `SC03_SH11` ใช้ `b01/vehicles_v02/B05_elevated_original/props/altis_taxi_green_yellow.png` (ไม่มีโลโก้/ทะเบียนเกลี้ยงอยู่แล้ว) + `props_library/T19_HighAngle_Rear/*` *(คัดออก `t19_rear_crossover_black.png` ที่ติดโลโก้ท้ายรถ และใช้ `t19_rear_pickup_cage_white.png` แทน; คัดออก `bkk_sign_sukhumvit_rd.png` ที่ติดตราราชการ กทม. และ `thai_pole_streetlight.png` ที่มีรอยตัดสายไฟ)*
2. **UI แอปสมมติ (`SH05`, `SH09`, `SH10`, `SH18`) และการ์ดจบ (`SH20`)**:
   - `RIDE-TH` (`Amber-Slate`), `แชตหมู่บ้านของเรา` (`Slate-Navy`) — ไม่มีสีเขียว/ชื่อ/เลย์เอาต์แบรนด์จริง มีป้าย **`WHAT IF • เหตุการณ์สมมติ`** ทุกเฟรม
   - ตรวจวัด `getBoundingClientRect()` จริงใน Chromium แล้ว: ทุกองค์ประกอบอยู่ใน **Safe Box `x: 120–780, y: 288–1040`** (`0 overflow`, `0 out-of-safe-box`) พ้น UI TikTok/Reels และซับไทย (`y 1050–1220`) พร้อม deterministic API `window.setProgress(t)` / `window.setBeat(b)` สำหรับ 24 fps
3. **ความรุนแรง/เลือด (`SH12–16`)**:
   - ไม่มีเลือดสด ไม่มีแผลเปิด ใช้ `props/hero_arm_bandage.svg` (ผ้าพันแผลสะอาด), `props/wrist_handkerchief.svg` (ผ้าเช็ดหน้าสะอาด), `effects/taxi_rim_backlight.svg` และ `F3Scenes.silhouette(..., { eyes: true })` (0.5s)
4. **ความปลอดภัยของเด็ก**: งดใช้ตัวละครเด็ก (`04`, `28`) ในทุกช็อต
5. **แสงกะพริบ (`SH18`, `SH19`)**: `SH18` ลดไฟถนนฝั่งตรงข้ามโซนขวาของ `T34` (`x: 900..1340` บน plate `1600`) แบบ step เดียวสะอาด · `SH19` ใช้ `effects/bkk_night_blackout.html` แบบ Step Blackout 3 ช่วงห่างกัน ไม่มีการกะพริบเกิน `3 Hz`
6. **การ์ดจบ (`SH20`)**: `overlays/ep003_endcard.html` พื้นดำนิ่ง 48 เฟรม เงียบ ไม่มีเสียงอ่าน วางกลาง Safe Box `x: 120–780, y: 560–720`

---

## 4. รายการที่ยังขาด / ข้อส่งต่อให้ 00, 03 และทีมเสียง

1. **งานทีมเสียง (นอกขอบเขต `episodes/EP002/art/`)**:
   - เสียงพากย์ TTS จริง (`gemini-3.8-flash-tts`, 7 Voice IDs ไม่ซ้ำ) — **ห้ามล็อก Timeline หรือ Render เต็มก่อนฟังเสียงจริงครบทุกคิว**
   - SFX ที่ต้องเตรียม/ตรวจสิทธิ์เชิงพาณิชย์ในทะเบียนกลาง: กระจกรถเลื่อนขึ้น (`SH04`), แจ้งเตือนแชตรัวแยกโทนจาก `[ติ๊ด!]` (`SH08–10`), แตรรถติด (`SH10`, `SH16`), เสียงไฟดับวูบ (`SH18–19`), เสียงบี๊บ `[ติ๊ด!]` มาตรฐานช่องจุดเดียว (`SH16`)
2. **ข้อควรระวังให้ 03 ตอนประกอบภาพ**:
   - `b01/work/T10/props/helmet.png` ขนาดต้นฉบับเล็ก (`53×41 px`) เหมาะกับมุมกว้าง/กลางใน `SH06` หากคัตอินใกล้หมวกให้สเกลนุ่มหรือใช้ร่วมกับมือ `07A`
   - ตรวจฟอนต์ไทย (`Noto Sans Thai` / `IBM Plex Sans Thai` / `Sarabun`) บน Render Node Ubuntu 24.04 ก่อนเรนเดอร์ HTML overlays (ฟอนต์ฟรีเชิงพาณิชย์ OFL)
   - `T34/near.png` (`824×960`) เป็นบานม้วนหน้าร้าน ห้ามยืดเต็ม `1600×1920`
   - `T14/near.png` เป็นนกบินตอนเย็น ต้องซ่อนใน `SH19` (22:45 น.)
