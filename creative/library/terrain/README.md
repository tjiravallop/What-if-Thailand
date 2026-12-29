# WIT Terrain Motion Phase 1 (`creative/library/terrain/`)

ระบบพื้นต่างระดับกลางสำหรับใช้ซ้ำทุก EP ของ **What If Thailand** บนสาขา `wit/library/terrain` (Base `wit/library/integration-pilot @ a4dd473`) — **ไม่ Hardcode เฟรม EP001 ไม่ผูกกับ `G03` คนเดียว และไม่แก้ Engine กลางหรือคลังทีมอื่น**

- **คู่มือสำหรับ AI ป้องกันการทำผิดซ้ำ:** [SKILL.md](SKILL.md)
- **รายงานผลทดสอบ / READY-ADAPT-MISSING / ข้อจำกัด:** [REPORT.md](REPORT.md)
- **JSON Schema & 6 Presets (+ EP001 Ref):** [schema.json](schema.json)
- **ข้อเสนอ Event Contract เพิ่มเติมถึง `03`/`04`/`00`:** [contract_proposal.json](contract_proposal.json)
- **ตัวอย่างการเรียกใช้:** [examples/example_usage.js](examples/example_usage.js)
- **ตาราง Event → Sound ID:** [events_table.md](events_table.md)
- **สถานะสิทธิ์:** `internalOnly: true` · `commercialLicenseApproved: false`

## หลักฐานภาพบน Google Drive โครงการ (`Terrain_Motion_Phase1`)
- **โฟลเดอร์หลัก:** https://drive.google.com/drive/folders/1svYG9UBfF1p2LzIU9z_di4C6RWXPmpaG
- **คลิปรวม 6 สถานการณ์ 1× พร้อมเสียง (`21.50s / 516f`, `540×960`, `24fps`):** https://drive.google.com/file/d/1yQ0JhvUp0ZWo4Fm2xyUu-JHwBzeQ_N-S/view
- **คลิปขึ้น-ลงบันได 0.5× (`13.33s / 320f`):** https://drive.google.com/file/d/1Ftp9uNEC_VytfgrHJfYvgPBMAdqae4tr/view
- **Debug Overlay 1× (`21.50s`, แสดงจุดสัมผัสเท้า/ระยะเคลียร์/เส้นสะโพก):** https://drive.google.com/file/d/1QrYj1FNdqnaVG9LYRMsfudG3UW8C46Q9/view
- **ภาพเปรียบเทียบ 4 มุมกล้อง + 3 ตัวละคร (`1.68m / 1.82m / 1.32m`):** https://drive.google.com/file/d/1ZC59m-h3DH0sGtFxhHVcBWlAS8XM9uOA/view
- **Contact Sheet จุดเปลี่ยนระดับ (12 เฟรม):** https://drive.google.com/file/d/1w_tsMy6VVFYfKOGHgEV_v5g37nDwbCVM/view

## คำสั่งเดียวสำหรับเรียกใช้งาน (Zero Hardcoded Paths)
`run_terrain.sh` จะสร้าง `output/.venv` จาก [requirements.txt](requirements.txt) และ `run_terrain.py` จะ auto-build `creative/pose_rig/output/f3-{rig,wardrobe,scenes}.js` (gitignored) ผ่าน `node creative/pose_rig/build.mjs` อัตโนมัติ

```bash
# ตรวจ Environment / Preflight อย่างเดียว
bash creative/library/terrain/run_terrain.sh --preflight-only

# รันชุดทดสอบเชิงตัวเลข (18 runs + 4 cams + EP001 Stair Ref, ~44s ไม่เรนเดอร์ MP4)
bash creative/library/terrain/run_terrain.sh --test-only

# รันทดสอบ + เรนเดอร์หลักฐานครบชุด (1x, 0.5x, debug overlay, audio sync, contact sheets)
bash creative/library/terrain/run_terrain.sh --workers 2
```

ตัวแปรเสริม: `WIT_PYTHON`, `WIT_PIP_ARGS` (สำหรับ offline wheelhouse), `WIT_F3_DIR`, `CHROME`

## สรุปค่าที่ปรับผ่าน Config ได้ ([schema.json](schema.json))
- **เรขาคณิตพื้น:** `scenario`, `stepHeightM`, `stepDepthM`, `stepCount`, `slopeDeg`, `rampLengthM`, `gapM`, `floorHeightM`, `directionDeg`, `surface` (`landing_tile`, `concrete_stairs`, `street_asphalt`, `train_floor`, `wet_tile`)
- **ตัวละครและการเดิน:** `pair` (`W05/T05`, `05/05A`, `04/04A`, ...), `actor`, `heightM`, `speedMps`, `strideLengthM`, `stepFrames`, `holdFrames`, `fps` (`24`)

## ไฟล์ในโฟลเดอร์นี้
- `terrain_adapter.js` — `WitTerrain` UMD adapter (browser + Node)
- `terrain_stage.js` — ฉากทดสอบ WebGL2 `WIT TERRAIN BAY 01` + single-pass debug overlay
- `run_terrain.sh` / `run_terrain.py` / `requirements.txt` — ตัวรันอัตโนมัติพร้อม Preflight & QA
- `manifest.json` — full SHAs, 18-run telemetry, 4-cam invariance, EP001 ref, audio sync และลิงก์ Drive
- `schema.json` / `contract_proposal.json` / `examples/example_usage.js` / `events_table.md`
- `SKILL.md` / `REPORT.md` / `.gitignore`
