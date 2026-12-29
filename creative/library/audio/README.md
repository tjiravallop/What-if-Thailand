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
- [CATALOG.json](CATALOG.json) — ทะเบียน Sound ID ครบ 31 รายการ พร้อมแหล่งที่มา, สิทธิ์, วิธีเรียกใช้, พารามิเตอร์ และกฎกันชน
- [AUDIO_SELECTION_SKILL.md](AUDIO_SELECTION_SKILL.md) — Skill ให้ AI เลือกเสียงตามเหตุการณ์ และป้องกันเสียงซ้ำ/เสียงชนกัน
- [motion_audio_selector.py](motion_audio_selector.py) — **Phase 2.1:** ระบบเลือก Sound ID แบบ **surface-first + speed-scaled**, แยก `IMP_BODY_FALL_IMPACT` ออกจาก `IMP_CAMERA_BUMP`, และรองรับ `hold_windows` แยกตาม Actor (คงความเข้ากันได้กับ list เดิม)
- [integrate_motion_21.py](integrate_motion_21.py) + [MOTION_21_SYNC_REPORT.md](MOTION_21_SYNC_REPORT.md) + `motion_21_sync_report.json` — ทดสอบ 32 เหตุการณ์จริงจาก `03 Motion @ d376b10` พร้อม `motion_21_integration_master.wav` (`22.25s`, 534f) และ `stems_motion21/` (รองรับ mux `-c:v copy` ทันทีเมื่อได้รับ MP4 1x ของ 03)
- [build_motion_demos.py](build_motion_demos.py) — สร้างตัวอย่าง Motion Prototype 4 ชุด (`demo_01_walk_concrete.wav`, `demo_02_run_asphalt.wav`, `demo_03_brake_stop.wav`, `demo_04_fall_impact.wav`) + `previews/demo_motion_manifest.json`
- [build_previews.py](build_previews.py) — สคริปต์สร้าง Preview WAV 4 หมวดหลัก (`prev_01`..`prev_04`, 48 kHz Stereo, `-14 LUFS`) + `previews/previews_manifest.json`
