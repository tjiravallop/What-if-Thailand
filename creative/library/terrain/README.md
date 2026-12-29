# WIT Terrain Motion Phase 1 & Phase 2 (`creative/library/terrain/`)

ระบบพื้นต่างระดับกลางแบบ **Parametric Multi-Segment** สำหรับใช้ซ้ำทุก EP ของ **What If Thailand** บนสาขา `wit/library/terrain`
*(Phase 1 Push ยืนยันแล้ว @ `27b1d12` · Base `wit/library/integration-pilot @ a4dd473`)* — **ไม่ Hardcode เฟรม EP001 ไม่ผูกกับ `G03` คนเดียว และไม่แก้ Engine กลางหรือคลังทีมอื่น**

- **คู่มือสำหรับ AI (Phase 1 + Phase 2):** [SKILL.md](SKILL.md)
- **รายงานผล QA (แยกผลวัดเชิงตัวเลข vs ตรวจสายตา):** [REPORT.md](REPORT.md)
- **JSON Schema & Presets (`presets` P1 + `pathSchema`/`pathPresets` P2):** [schema.json](schema.json)
- **ตัวอย่างเส้นทาง JSON 5 ชุด (Phase 2):** [p01](examples/paths/p01_flat_stairs_landing_walk.json) · [p02](examples/paths/p02_stairs_up_turn90_up.json) · [p03](examples/paths/p03_stairs_down_uturn180_down.json) · [p04](examples/paths/p04_run_decel_stairs_down.json) · [p05](examples/paths/p05_ramp_step_stop.json)
- **ข้อเสนอ Event Contract เพิ่มเติมถึง `03`/`04`/`00`:** [contract_proposal.json](contract_proposal.json)
- **ตัวอย่างเรียกใช้ JS:** [examples/example_usage.js](examples/example_usage.js)
- **ตาราง Event → Sound ID:** [events_table.md](events_table.md) (Phase 1) · [events_table_p2.md](events_table_p2.md) (Phase 2)
- **สถานะสิทธิ์:** `internalOnly: true` · `commercialLicenseApproved: false`

## หลักฐานภาพบน Google Drive โครงการ

### Phase 2 — Universal Continuous Paths (`Terrain_Motion_Phase2`)
- **โฟลเดอร์หลัก:** https://drive.google.com/drive/folders/1BNMFEYqitnr2fZK87s4aGpOBN5jd94KC
- **Showcase 1× พร้อมเสียง (`32.29s / 775f`, `540×960`, `24fps`):** https://drive.google.com/file/d/1TrpOgrfJ-sX31V9QIKi2lbtA6s7YktPK/view
- **U-Turn & Transitions 0.5× (`43.33s / 1040f`, `P02+P03+P04`):** https://drive.google.com/file/d/1RKm0VHNn8rTBUvQcLDluT64d5uNvseyH/view
- **Debug Overlay 1× (`32.29s / 775f`):** https://drive.google.com/file/d/1DjYXH9xFNXbCkfZOh60hJqrfIpTO69kr/view
- **Contact Sheet (12 เฟรมครบ 5 เส้นทาง):** https://drive.google.com/file/d/1ZUc24rPSY4bgdFEqzPHXcR2Gxguim1EU/view
- **4-Camera & 3-Actor Compare (`P03`):** https://drive.google.com/file/d/1E0CYTQbwfsG0Ky24glPKfE0zPruaidPW/view

### Phase 1 — Single-Segment Baseline (`Terrain_Motion_Phase1`, @ `27b1d12`)
- **โฟลเดอร์หลัก:** https://drive.google.com/drive/folders/1svYG9UBfF1p2LzIU9z_di4C6RWXPmpaG
- **คลิปรวม 6 สถานการณ์ 1× พร้อมเสียง (`21.50s / 516f`):** https://drive.google.com/file/d/1yQ0JhvUp0ZWo4Fm2xyUu-JHwBzeQ_N-S/view
- **คลิปขึ้น-ลงบันได 0.5× (`13.33s / 320f`):** https://drive.google.com/file/d/1Ftp9uNEC_VytfgrHJfYvgPBMAdqae4tr/view
- **Debug Overlay 1×:** https://drive.google.com/file/d/1QrYj1FNdqnaVG9LYRMsfudG3UW8C46Q9/view
- **ภาพเปรียบเทียบ 4 มุมกล้อง + 3 ตัวละคร:** https://drive.google.com/file/d/1ZC59m-h3DH0sGtFxhHVcBWlAS8XM9uOA/view
- **Contact Sheet (12 เฟรม):** https://drive.google.com/file/d/1w_tsMy6VVFYfKOGHgEV_v5g37nDwbCVM/view

## คำสั่งเดียวสำหรับเรียกใช้งาน (Zero Hardcoded Paths)
`run_terrain.sh` รองรับ `--phase 1 | 2 | all` (ค่าเริ่มต้น `2`), สร้าง `output/.venv` จาก [requirements.txt](requirements.txt) และ auto-build `creative/pose_rig/output/f3-*.js` อัตโนมัติ

```bash
# ตรวจ Environment / Preflight (Phase 2)
bash creative/library/terrain/run_terrain.sh --phase 2 --preflight-only

# รันทดสอบ Phase 1 regression (18 runs + EP001) + Phase 2 (15 runs + seams + 4 cams)
bash creative/library/terrain/run_terrain.sh --phase 2 --test-only

# เรนเดอร์หลักฐาน Phase 2 ครบชุด (1x, 0.5x, debug overlay, audio sync, contact sheets)
bash creative/library/terrain/run_terrain.sh --phase 2 --workers 2

# รัน Phase 1 หรือทั้งคู่
bash creative/library/terrain/run_terrain.sh --phase 1 --workers 2
bash creative/library/terrain/run_terrain.sh --phase all --workers 2
```

ตัวแปรเสริม: `WIT_PYTHON`, `WIT_PIP_ARGS` (offline wheelhouse), `WIT_F3_DIR`, `CHROME`

## ไฟล์ในโฟลเดอร์นี้
- `terrain_adapter.js` — `WitTerrain` UMD adapter (Phase 1 + read-only helper exports)
- `terrain_path.js` — `WitTerrainPath` UMD multi-segment continuous path engine (Phase 2)
- `terrain_stage.js` / `terrain_path_stage.js` — WebGL2 test bays (`BAY 01` / `BAY 02`) + single-pass debug overlay
- `run_terrain.sh` / `run_terrain.py` / `run_terrain_p2.py` / `requirements.txt` — ตัวรันอัตโนมัติพร้อม Preflight & QA
- `schema.json` / `examples/paths/p01..p05_*.json` / `examples/example_usage.js` / `contract_proposal.json`
- `manifest.json` / `manifest_p2.json` / `events_table.md` / `events_table_p2.md`
- `SKILL.md` / `REPORT.md` / `.gitignore`
