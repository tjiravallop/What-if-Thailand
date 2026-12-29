# Skill: Universal Audio Selection & Anti-Collision (`wit-audio-library`)

ใช้คู่มือนี้ทุกครั้งเมื่อ AI (`04 โทน` หรือทีมประกอบตอน) เลือกเสียงและวางคิวจาก `creative/library/audio/CATALOG.json` เพื่อใช้ซ้ำทุก EP ของ **SIGNAL STUDIO — WHAT IF THAILAND**

## 1. ลำดับการเลือกเสียง (Decision Order)
1. **เปิด `CATALOG.json` ก่อนเสมอ** — เลือก Sound ID ที่สถานะ `READY` หรือ `ADAPT` ก่อนห้ามสร้างระบบหรือเขียน DSP ซ้ำใหม่
2. **แยกเสียงจริงกับ Procedural DSP:**
   - รอบ Prototype / Blocking / Timing Sync → ใช้ `PROCEDURAL_DSP` (`READY` / `ADAPT`) ได้ทันที (สิทธิ์ปลอดภัย 100%, ไม่เสียเงิน)
   - รอบ Final Mix เผยแพร่หารายได้ → ตรวจรายการ `ADAPT` และ `MISSING` เพื่อแทนด้วยเสียงบันทึกจริงที่มีสิทธิ์เชิงพาณิชย์
3. **ห้ามเรียก Paid API หรือ Generate VO เอง** — ใช้ `SYS_VO_GEMINI_TTS` แบบ Offline Dry-Run เท่านั้นจนกว่าเจ้าของจะอนุมัติ `--execute`

## 2. ตาราง Event → Sound ID & Bus
| เหตุการณ์ในภาพ | Sound ID ที่เลือก | Bus | กฎเฉพาะ |
|---|---|---|---|
| ตัวละครลง/ขึ้นบันไดคอนกรีต | `FT_CONCRETE_STAIRS_RUBBER` | `FOLEY_SOLO` | 1 เฟรมสัมผัส = 1 คิว ตาม `contacts.json` / CSV |
| ตัวละครเบรกกะทันหัน/ปักส้น | `FT_HEEL_PLANT_BRAKE` | `FOLEY_SOLO` | Duck `AMB_CROWD` `-5 dB`; ห้ามใส่ก้าวซ้ำช่วงค้างน้ำหนัก |
| ตัวละครหมุนตัว (`turn_pivot`) บนพื้นแห้ง | Sound ID ตามพื้นผิวเดิม (`FT_LANDING_TILE_RUBBER` / `FT_CONCRETE_STAIRS_RUBBER` / `FT_TRAIN_FLOOR_VINYL` / `FT_STREET_RUN_ASPHALT`) + `articulation: "turn_pivot"` | `FOLEY_SOLO` | **ห้ามเลือก `FT_SHOE_SCUFF_WET_TILE` อัตโนมัติบนพื้นแห้ง**, ปรับความดัง (`weight`/`gain_db`) ตาม `speed_mps` และ `part` (`heel`/`toe`), ห้าม Hardcode เฟรม |
| ตัวละครหมุนตัว (`turn_pivot`) บนพื้นเปียก | `FT_SHOE_SCUFF_WET_TILE` | `SFX_HERO` | ใช้เฉพาะเมื่อ `surface` มี token เปียกชัดเจน (`wet`, `puddle`, `rain`, `soaked`, `slick`) หรือ `wet: true` เท่านั้น |
| รองเท้าปัดก่อนกล้องเสียหลัก | `FT_SHOE_SCUFF_WET_TILE` + `IMP_CAMERA_BUMP` | `SFX_HERO` / `SFX_IMPACT` | วางปัดนำหน้ากล้องเอียง 2–4 เฟรม |
| ก้าวขึ้น/เดินในรถไฟฟ้า | `FT_TRAIN_FLOOR_VINYL` + `DV_BTS_CABIN_AC_HUM` | `FOLEY_SOLO` / `AMB_TRAIN` | Hard-cut ออกจาก `AMB_BTS_CROWD_MURMUR`, หยุดก้าวเมื่อหมุนอยู่กับที่ |
| ประตูรถไฟฟ้าปิด | `DV_BTS_DOOR_CLOSE` | `SFX_TRAIN` | ซิงก์ 3 จุด: เริ่มเลื่อน → ครึ่งทาง → ปิดสนิท |
| เสื้อผ้า/ดึงเสื้อเชิ้ต | `FL_SHIRT_COLLARED_PULL` / `FL_CLOTH_MOVEMENT_RUSTLE` | `FOLEY_CLOTH` | คุมไม่เกิน `-18 dBFS` ไม่แย่ง VO |
| คลิปสายบัตรกระทบกระดุมจริง | `FL_BUTTON_REAL_CLICK` | `SFX_PROP` | วาง 1 ครั้งตรงเฟรมสัมผัส (เช่น `F2940`) |
| สายบัตรแกว่งมาโคร | `FL_LANYARD_CARD_TAP` | `SFX_PROP` | ลด `AMB_RAIN_BED` ลง `0.03` ก่อนเปิดเสียง |
| คัตเข้าคลิปมือถือ/วิทยุตก | `IMP_PHONE_CUT_CRACK` | `SFX_IMPACT` | สั้น 1–2 เฟรม ไม่ลากหางเข้าช็อตเงียบ |
| คำหยาบเซนเซอร์ `[ติ๊ด!]` | `ZH_CENSOR_BEEP_1000HZ` | `SFX_CENSOR` | แยก VO ก่อน/หลัง เว้น 8 เฟรม; **สงวน 1000 Hz เฉพาะ `[ติ๊ด!]`** |
| ตัดดำจบตอน | `ZH_DOLLY_TENSION_RISER` → `0 sample` | `MASTER` | บังคับ `0` sample ตรงเฟรมดำสุดท้าย |

## 3. กฎป้องกันเสียงซ้ำและเสียงชนกัน (Anti-Duplication & Anti-Collision — INT-GAP-04)
1. **ห้ามฝีเท้าฝูงชนซ้ำกับตัวละครหลัก:** `AMB_BTS_CROWD_MURMUR` ต้องเป็น diffuse bed (bandpass 180–920 Hz) ที่ไม่มีเสียงก้าวเดี่ยวเด่น
2. **ห้ามเสียงซ้ำข้ามชนิดระหว่าง `turn_pivot` / `scuff` / `foot_contact`:** ระบบต้องเช็ก `last_ground_contact` ต่อ `actor` เดียวกันภายใน `< 4` เฟรม โดยให้สิทธิ์ `turn_pivot` / `brake_stop` (priority 0) > `scuff` (1) > `foot_contact` (2) และต้องเคารพ `hold_windows` แบบราย Actor (`dict`) และแบบ `list` เดิม
3. **ห้ามพื้นแห้งดึงเสียงพื้นเปียกอัตโนมัติ (Token-only Wet Check):** ตรวจความเปียกด้วย word token (`wet`, `puddle`, `rain`, `rainy`, `soaked`, `slick`) ห้ามใช้ substring matching เพื่อไม่ให้ `train_floor` ตรงกับคำว่า `rain`
4. **ห้าม Hardcode เฟรม:** อ่าน `frame`, `actor`, `foot`, `part`, `surface`, `speed_mps`, `motion` จาก Event จริงทุกครั้ง และต้องผ่าน Regression Test ทั้งเฟรมเดิม (เช่น `F162`) และเฟรมที่เลื่อนเวลา (เช่น `F197`)
5. **แยกความถี่ไม่ให้โทนชนกัน:**
   - `1000 Hz` สงวนเฉพาะ `ZH_CENSOR_BEEP_1000HZ` (`[ติ๊ด!]`) เท่านั้น
   - เครื่องสแกนบัตร (`FL_CARD_READER_CHIME`) ใช้ `320 Hz` (ไม่ติด) / `1760+2340 Hz` (ไฟเขียว)
   - ประตูรถไฟฟ้า (`DV_BTS_DOOR_CLOSE`) ใช้ chime `880+660 Hz`
6. **Ducking & Loudness Lock:**
   - ทุกช็อตที่มี `VO_MAIN` หรือ `VO_PA` ต้อง Duck `AMB_*` และ `BGM_*` ลง **`-8 dB`**
   - Master ทุกคลิปต้องผ่าน `SYS_MIX_LOUDNORM_14` (`-14.0 LUFS`, True Peak ≤ `-1.0 dBTP`, 48 kHz Stereo PCM)
7. **แยก Stem เสมอ:** ส่งออกแยกอย่างน้อย 5 บัส (`VO`, `FOLEY_SOLO`, `FOLEY_CLOTH`, `SFX`, `AMB/BGM`) เพื่อแก้ซ้ำได้โดยไม่ต้องสร้างใหม่

## 4. กฎปรับเสียงตามสภาพแวดล้อม ระยะ และ Terrain (`Universal Environment Audio Phase 1`)
- **8 Environment Presets (`ENVIRONMENT_PRESETS.json`):** `outdoor_street` (ถนนกลางแจ้ง), `bts_station` (สถานีรถไฟฟ้า), `train_interior` (ภายในรถไฟ), `building_corridor` (ทางเดินอาคาร), `stairwell` (บันได), `closed_room` (ห้องปิด), `open_plaza` (ลานกว้าง), `tunnel` (อุโมงค์)
- **ปรับมิติเสียงด้วย `env_audio_processor.apply_environment()`:** รองรับระยะจากกล้อง (`distance_m` → ลดระดับ+LPF อากาศ), สิ่งกีดขวาง (`obstruction: 0..1` → LPF+ลดระดับ), พื้นที่เปิด/ปิด (early reflections + RT60), และตำแหน่งซ้าย/ขวา (`pan: -1..1`)
- **เปลี่ยนสถานที่ต่อเนื่องด้วย `render_ambient_timeline()`:** ใช้ equal-power crossfade (`crossfade_sec >= 0.45s`) ระหว่างแต่ละช่วงเพื่อป้องกันเสียงตัด เสียงคลิก และระดับเสียงกระโดด
- **Optional Terrain Metadata:** `motion_audio_selector.py` รองรับ `ground_height`, `step_index`, `slope_angle`, `terrain_segment` (เมื่อมีข้อมูลจะปรับน้ำหนักก้าวตามความชันและส่งต่อใน `params.terrain` โดยยังเข้ากันได้ 100% กับ Event เดิมที่ไม่มีฟิลด์เหล่านี้)


