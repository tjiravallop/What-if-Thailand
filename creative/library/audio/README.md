# Universal Audio Library — SIGNAL STUDIO (WHAT IF THAILAND)

- **Branch:** `wit/library/audio` (ฐาน `work @ 074a989` · ขอบเขตเฉพาะ `creative/library/audio/`)
- **เป้าหมาย:** คลังเสียงและระบบเสียงกลางสำหรับใช้ซ้ำทุก EP แยก **เสียงจริง vs Procedural DSP** และแยกสถานะ **`READY` / `ADAPT` / `MISSING`**
- **ข้อจำกัดที่รักษาไว้:** ไม่เรียก API เสียเงิน, ไม่ Generate VO, ไม่แก้ EP001 หรือ Engine กลาง

## สรุปจำนวน Sound ID (30 รายการ · 7 หมวด)
| สถานะ | จำนวน | ความหมาย |
|---|---:|---|
| **READY** | **16** | ใช้ซ้ำได้ทันทีจากระบบ/DSP เดิมใน repo (สิทธิ์ปลอดภัย 100%) |
| **ADAPT** | **10** | ใช้ DSP เดิมได้ใน Prototype แต่แนะนำปรับพารามิเตอร์หรืออัปเกรดเป็นเสียงบันทึกจริงใน Final Mix |
| **MISSING** | **4** | ยังไม่มีไฟล์เสียงบันทึกจริงใน repo (`FL_CARD_READER_CHIME`, `DV_TAXI_DOOR_WINDOW`, `AMB_HOSPITAL_FACTORY`, `IMP_BODY_FALL_GLASS_CRACK`) |

## ไฟล์ในคลัง (`creative/library/audio/`)
- [CATALOG.json](CATALOG.json) — ทะเบียน Sound ID ครบ 30 รายการ พร้อมแหล่งที่มา, สิทธิ์, วิธีเรียกใช้, พารามิเตอร์ และกฎกันชน
- [AUDIO_SELECTION_SKILL.md](AUDIO_SELECTION_SKILL.md) — Skill ให้ AI เลือกเสียงตามเหตุการณ์ และป้องกันเสียงซ้ำ/เสียงชนกัน
- [build_previews.py](build_previews.py) — สคริปต์สร้าง Preview WAV 48 kHz Stereo (`-14 LUFS`)
- `previews/` — ไฟล์ Preview 4 หมวดหลัก (`prev_01_footsteps_surfaces.wav`, `prev_02_foley_cloth_props.wav`, `prev_03_doors_train_ambience.wav`, `prev_04_impact_zombie_horror.wav`) + `previews_manifest.json`
