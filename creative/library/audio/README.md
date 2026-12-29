# Universal Audio Library — SIGNAL STUDIO (WHAT IF THAILAND)

- **Branch:** `wit/library/audio` (ฐาน `work @ 074a989` · ขอบเขตเฉพาะ `creative/library/audio/`)
- **เป้าหมาย:** คลังเสียงและระบบเสียงกลางสำหรับใช้ซ้ำทุก EP แยก **เสียงจริง vs Procedural DSP** และแยกสถานะ **`READY` / `ADAPT` / `MISSING`**
- **ข้อจำกัดที่รักษาไว้:** อนุมัติใช้ DSP สำหรับ Prototype เท่านั้น, ไม่อนุมัติสิทธิ์เชิงพาณิชย์โดยอัตโนมัติ, ไม่ซื้อเสียง, ไม่เรียก API เสียเงิน, ไม่ Generate VO, ไม่แก้ EP001 หรือ Engine กลาง

## สรุปจำนวน Sound ID (31 รายการ · 7 หมวด — ตรวจตรง `CATALOG.json`)
| สถานะ | จำนวน | ความหมาย |
|---|---:|---|
| **READY** | **17** | ใช้ซ้ำได้ทันทีจากระบบ/DSP เดิมใน repo (สำหรับ Prototype; รอตรวจสิทธิ์ก่อนเชิงพาณิชย์) |
| **ADAPT** | **10** | ใช้ DSP เดิมได้ใน Prototype แต่แนะนำปรับพารามิเตอร์หรืออัปเกรดเป็นเสียงบันทึกจริงใน Final Mix (รวม `IMP_BODY_FALL_IMPACT`) |
| **MISSING** | **4** | ยังไม่มีไฟล์เสียงบันทึกจริงใน repo (`FL_CARD_READER_CHIME`, `DV_TAXI_DOOR_WINDOW`, `AMB_HOSPITAL_FACTORY`, `IMP_BODY_FALL_GLASS_CRACK`) |

## ไฟล์ในคลัง (`creative/library/audio/`)
- [CATALOG.json](CATALOG.json) — ทะเบียน Sound ID ครบ 31 รายการ (**READY 17 / ADAPT 10 / MISSING 4**) พร้อมแหล่งที่มา, สิทธิ์, วิธีเรียกใช้, พารามิเตอร์ และกฎกันชน
- [AUDIO_SELECTION_SKILL.md](AUDIO_SELECTION_SKILL.md) — Skill ให้ AI เลือกเสียงตามเหตุการณ์ + กฎ **INT-GAP-04** ป้องกันพื้นแห้งเลือกเสียงเปียกและป้องกันเสียงซ้ำข้ามชนิด (`turn_pivot` / `scuff` / `foot_contact`)
- [motion_audio_selector.py](motion_audio_selector.py) — **Hardening 01 (`INT-GAP-04`):** รองรับ `turn_pivot` โดยตรงจาก `frame`, `actor`, `foot`, `part`, `surface`, `speed_mps`, `motion`, เลือกวัสดุพื้นแห้ง/เปียกด้วย token matching (ห้ามพื้นแห้งดึง `FT_SHOE_SCUFF_WET_TILE`), ปรับความดังตามแรง/ความเร็ว, กันซ้ำข้าม `turn_pivot`/`scuff`/`foot_contact` และรองรับ `hold_windows` ราย Actor + `list` เดิม (`internalOnly: true`, `commercial_license_approved: false`)
- [test_hardening_01.py](test_hardening_01.py) + `hardening_01_test_report.json` — Regression Test 6 ชุด (`316b90b:events-f3.json` F162, เลื่อนเป็น F197, พื้นแห้ง/เปียก + ความเร็ว, กันซ้ำข้ามชนิด, Multi-actor + ทุก Event เดิม, และ `d376b10:events-04.json` 32 เหตุการณ์)
- [build_turn_pivot_preview.py](build_turn_pivot_preview.py) — Preview เสียงหมุนตัวก่อน/หลัง + Pilot 9 วิ (`prev_turn_pivot_before_wet_fallback.wav`, `prev_turn_pivot_after_dry_surface.wav`, `prev_f3_pilot_9s_after.wav`)
- [integrate_motion_21.py](integrate_motion_21.py) + [MOTION_21_SYNC_REPORT.md](MOTION_21_SYNC_REPORT.md) + `motion_21_1x_with_audio.mp4` — ทดสอบ 32 เหตุการณ์จริงจาก `03 Motion @ d376b10`
- [build_motion_demos.py](build_motion_demos.py) + [build_previews.py](build_previews.py) — ตัวอย่าง Motion Prototype 4 ชุด และ Preview 4 หมวดหลัก (`48 kHz Stereo`, `-14 LUFS`)
- [ENVIRONMENT_PRESETS.json](ENVIRONMENT_PRESETS.json) + [env_audio_processor.py](env_audio_processor.py) — **Universal Environment Audio Phase 1:** 8 สภาพแวดล้อม (`outdoor_street`, `bts_station`, `train_interior`, `building_corridor`, `stairwell`, `closed_room`, `open_plaza`, `tunnel`), ปรับระยะ/สิ่งกีดขวาง/ซ้ายขวา, Equal-power Ambient Crossfade และรองรับ Optional Terrain Metadata (`ground_height`, `step_index`, `slope_angle`, `terrain_segment`)
- [build_env_demos.py](build_env_demos.py) + [test_env_audio_phase1.py](test_env_audio_phase1.py) + `env_audio_phase1_test_report.json` + `previews/env_demo_01..05.wav` — Demo เปรียบเทียบ 4 สภาพแวดล้อม + 1 Crossfade ต่อเนื่องบน Event จริง `316b90b:events-f3.json`

## วิธีป้องกันปัญหาซ้ำ (`INT-GAP-04`)
1. ห้าม Hardcode เฟรมใด ๆ ใน Selector — อ่านจาก Event จริงและทดสอบเลื่อนเฟรม (`F162 → F197`) ทุกครั้งก่อนส่ง
2. ห้ามใช้ substring matching เช็กความเปียก (เช่น `"rain" in "train_floor"`) — ใช้ token matching เฉพาะคำบอกความเปียก และแยก `articulation: "turn_pivot"` บน Sound ID พื้นผิวเดิม
3. ตรวจ anti-duplication ข้ามกลุ่ม `GROUND_CONTACT_TYPES = {"turn_pivot", "scuff", "foot_contact"}` ต่อ Actor เดียวกันเสมอ เพื่อไม่ให้เกิดเสียงเท้าซ้อนกันในเฟรมใกล้กัน
