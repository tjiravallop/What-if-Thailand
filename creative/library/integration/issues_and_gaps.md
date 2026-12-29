# สถานะ INT-GAP-01 ถึง INT-GAP-06 — Library Integration Pilot 01 (Hardening)

อัปเดตสถานะหลังเชื่อมคลังทั้ง 5 รุ่น Hardening (`Direction @ fa1de89`, `Assets @ 6d97fc6`, `Motion @ 316b90b`, `Camera @ 5390d9b`, `Audio @ 13e8666`) เทียบกับฐาน Pilot 01 เดิม (`3be0a46`)

## ตารางสถานะ `INT-GAP-01` .. `INT-GAP-06`

| ID | ระดับ | ทีมเจ้าของ | สถานะ | สรุปผลตรวจสอบใน Hardening |
| :--- | :---: | :---: | :---: | :--- |
| `INT-GAP-01` | `P1` | `03 มูฟ` | **CLOSED** | ถอด `safeM` เฉพาะกิจออกทั้งหมด เปลี่ยนมาใช้ `WitMotion.projectMaster(rig, s, relYaw)` จาก `316b90b:adapter.js` โดยตรง ตรวจ `F024–F029` แล้ว `f24To29NaNCount = 0`, ตรงกับ `explicitWalkTravel`, throw เมื่อส่ง `cycleTravel: NaN/Infinity`, ภาพ `seam_F024_029_strip.jpg` เดินต่อเนื่องไม่มีคว่ำ/กระโดด |
| `INT-GAP-02` | `P2` | `03 มูฟ` | **CLOSED** | ใช้ `WitMotion.compile()`, `track.draw()` (พร้อม `hem` กระโปรง `W05` ในตัว), และ `WitMotionContacts.collect()` จาก `316b90b` โดยตรง ลบ `hemW05`, loop root-lock และ event extractor เฉพาะกิจออกจาก `pilot_stage.js` แล้ว (`lockedFramesCount = 196`, `maxLockedSlipMm = 0.000000 mm`) |
| `INT-GAP-03` | `P0_BLOCK` (Release Gate) | `02 อาร์ต` / `00 ต้น` | **HARDENED / OPEN_CAST_DECISION** | อัปเดตเป็น Cast Guard `6d97fc6` แล้ว ยืนยันว่า `G03@EP001` คืน `sameEpisodeCollision: false`, `crossEpisodeReservation: true`, **`EP001` ไม่อยู่ในตอนของ `YUM`**, `sameEpisodeOverlap: []`, และคง `verdict: "BLOCK"` + `rights: "VERIFY_BEFORE_RELEASE"` ตามจริง *(ตรวจซ้ำเคสชนจริง `YUM@EP027` คืน `sameEpisodeCollision: true`)* |
| `INT-GAP-04` | `P2` | `03 มูฟ` / `04 โทน` | **CLOSED** | `WitMotionContacts.collect` (`316b90b`) ส่ง `turn_pivot` จริงที่ `F162` (`f3.turn`, `R.toe`, `speed=0.782 m/s`) → `motion_audio_selector.py` (`13e8666`) เลือกเสียงพื้นแห้ง `FT_LANDING_TILE_RUBBER` (`articulation="turn_pivot"`, `wet_surface=false`, `weight=0.481`, `gain_db=-6.36`) ไม่ใช้ `FT_SHOE_SCUFF_WET_TILE`, ไม่เกิดเสียงซ้ำ (`rejected=0`, cross-type & shifted `F197` probes PASS), onset drift `0.44 ms` (`0.011f ≤ 1f`), `holdViolations=0` |
| `INT-GAP-05` | `P2` | `04 โทน` | **DEFERRED_BY_DESIGN (`INTERNAL_ONLY`)** | คงเสียง Prototype DSP (`ADAPT`, `PROCEDURAL_DSP`) และ `internalOnly: true` / `commercialLicenseApproved: false` ตามคำสั่งรอบนี้ (ยังไม่เปิดงานจัดหาเสียงจริง) |
| `INT-GAP-06` | `P3` | `00 ต้น` | **CLOSED** | ลบ path ส่วนตัว/worktree อื่นออกทั้งหมด เพิ่ม `requirements.txt` (pin รุ่นทดสอบครบ), `run_pilot.sh` (คำสั่งเดียว auto-bootstrap `.venv`), `resolve_f3_runtime()` (auto-build `creative/pose_rig/output/f3-*.js` ผ่าน `build.mjs`), `run_preflight()`, และทดสอบใน Environment สะอาดแยกต่างหาก (`/tmp/wit-pilot01-clean-env`) ผ่านครบทุกด่าน |

## ข้อจำกัดที่ยังเหลือจริง (Remaining Real Limitations)
1. **การจองตัวละครข้ามตอน (`INT-GAP-03` — `OPEN_CAST_DECISION`):** `W05/T05` ยังคง `verdict: "BLOCK"` (`CROSS_EPISODE_RESERVATION`) กับบท `YUM` ใน `EP025–027, EP030` ใน `episodes/S01-story/r02/cast.csv` (ยังไม่ถูกปลดล็อก) รอ `00 ต้น` ตัดสินใจย้ายบท `YUM` ก่อนปล่อยใช้งานจริง
2. **สิทธิ์ Asset & เสียงเชิงพาณิชย์ (`INT-GAP-05` + `rights`):** `actor:W05/T05` ยังมี `rights: "VERIFY_BEFORE_RELEASE"` และเสียง `FT_LANDING_TILE_RUBBER`, `FT_HEEL_PLANT_BRAKE` ยังเป็น `PROCEDURAL_DSP` (`ADAPT`, `commercial_license_approved: false`) — ใช้ภายในเท่านั้น
3. **ขอบเขตพื้นราบของ `WitMotion.compile`:** Pilot 01 ยืนยันการทำงานบนพื้นราบ (`y = 0`) ของ `WIT CAMERA BAY 01` เท่านั้น ยังไม่ครอบคลุมบันไดลาดชันที่มีต่างระดับ (งานบันไดแยกอยู่ที่ `wit/p3/g-camera`)
4. **ความต่าง 1-LSB ระหว่างเบราว์เซอร์คนละ build:** เมื่อรันใน `env -i` ที่ไม่มี `CHROME_EXECUTABLE` Playwright จะเลือก `chromium-1234` แทน `/usr/bin/google-chrome` ทำให้ `F050` มีผลต่าง `max_diff = 1/255` จำนวน `5` พิกเซล (`mean_diff = 0.000003`, `F155` ตรง 100%) ส่วนเมื่อใช้ `google-chrome` ตัวเดียวกันทั้งสอง Environment ได้ `diff_px = 0` (`max_diff = 0`) ตรงกันทุกไบต์
5. **การติดตั้งแบบ Offline 100%:** `run_pilot.sh` รองรับ `WIT_PIP_ARGS` สำหรับ wheelhouse ภายใน หากนำไปรันในเครื่องที่ไม่มีทั้งอินเทอร์เน็ตและ pip cache ต้องเตรียม wheel ของ `playwright`, `numpy`, `scipy`, `Pillow` และ Chromium binary ไว้ล่วงหน้า
6. **ยังไม่มี CI / Full Production Render:** รอบนี้ทดสอบเฉพาะ Pilot 01 (`9.00s / 216f`, `540×960`, `24fps`) ไม่ได้เปิด Phase 3 หรือผลิตตอนเต็ม
