# Library Integration Pilot 01 — Hardening (5-Library Workflow)

Workflow เดียวสำหรับเชื่อมคลังกลางทั้ง **5 คลัง** แบบ Read-only ข้ามสาขาบน `wit/library/integration-pilot` (ฐาน `3445461`, ต่อยอดจาก Prototype Baseline `3be0a46`) เขียนเฉพาะใน `creative/library/integration/` ไม่แก้ Engine กลาง คลังทีมอื่น `EP001` หรือ Production

- **คู่มือสำหรับ AI รับช่วงงาน:** [SKILL.md](SKILL.md)
- **สถานะ `INT-GAP-01..06` & ข้อจำกัดที่เหลือ:** [issues_and_gaps.md](issues_and_gaps.md)
- **ตาราง Event → Frame → Sound ID:** [events_table.md](events_table.md)
- **สถานะสิทธิ์:** `internalOnly: true` · `commercialLicenseApproved: false` *(ใช้ภายในเท่านั้น)*
- **คลิปผลลัพธ์:** `540×960` · `24 fps` · `216 เฟรม` (`9.00 วินาที`, `1×`) · `H.264 + AAC 48 kHz stereo` (`1,453,315 bytes`)
- **MP4 SHA-256:** `f06b3d974a0eb0b1e8aaf64287f51dcd0c34183c896b597253655975b5dbf62d`

## ลิงก์ Google Drive โครงการ (`Library_Integration_Pilot01_Hardening`)
- **โฟลเดอร์หลัก:** https://drive.google.com/drive/folders/1itZ9eQcubEhtm2-HH0Z8P_kHQP3DwO3-
- **MP4 พร้อมเสียง (`pilot01_hardening_540x960_24fps.mp4`):** https://drive.google.com/file/d/1Rf8-ZTi_Rfzv61wsSP2IkxaG4BcG8JY8/view
- **Contact Sheet (`pilot01_hardening_contact_sheet.jpg`):** https://drive.google.com/file/d/1tPszj9jFeC7vbPQgYTidz7d7HYbfSlFB/view
- **F024–029 Blend Strip (`pilot01_hardening_F024_029_strip.jpg`):** https://drive.google.com/file/d/1uVPId272elGS8pjt5XnTFZNWp4Es0Gbb/view

## คลังทั้ง 5 ที่ปักหมุด Read-only
| คลัง | Branch | Full SHA | Short | สิ่งที่ใช้จริงใน Hardening |
| :--- | :--- | :--- | :---: | :--- |
| **Direction** | `wit/library/direction` | `fa1de89acbe4a2a8ad15c27e619c36adab7149ab` | `fa1de89` | `DIR-CT-01`, `DIR-CH-01`, `DIR-RX-03`, `DIR-ST-02` |
| **Assets** | `wit/library/assets` | `6d97fc602bf71b1cbd5a38e6f7258efb4c355646` | `6d97fc6` | `actor:W05/T05` (`G03`, `1.68 m`, `READY`, rights `VERIFY_BEFORE_RELEASE`, Cast Guard `BLOCK` / `sameEp=False` / `crossEp=True`) |
| **Motion** | `wit/library/motion` | `316b90b00ec01e9dbb9eaceac71a864244aad9fa` | `316b90b` | `WitMotion.compile()`, `WitMotion.projectMaster()`, `track.draw()` (`W05 hem`), `WitMotionContacts.collect()` (direct `turn_pivot`) |
| **Camera** | `wit/library/camera` | `5390d9bb6a1c7fa3a53899ac8bbe8c07801bd892` | `5390d9b` | ฉาก `WIT CAMERA BAY 01` + `CAM-MV-03`, `CAM-AC-01`, `CAM-MV-01`, `CAM-FR-02` |
| **Audio** | `wit/library/audio` | `13e86663e76974576f0bd546aa5738298aafcb01` | `13e8666` | `motion_audio_selector.py` (`landing_tile` dry), `FT_LANDING_TILE_RUBBER`, `FT_HEEL_PLANT_BRAKE`, `FL_CLOTH_MOVEMENT_RUSTLE`, 4 stems + master `-14 LUFS` |

## Dependencies และเวอร์ชันที่ทดสอบแล้ว ([requirements.txt](requirements.txt))
| รายการ | ขั้นต่ำ | เวอร์ชันที่ทดสอบผ่าน |
| :--- | :--- | :--- |
| `Python` | `>= 3.10` | `3.12.16` |
| `playwright` | `1.62.0` (pinned) | `1.62.0` |
| `numpy` | `2.3.5` (pinned) | `2.3.5` |
| `scipy` | `1.17.0` (pinned) | `1.17.0` |
| `Pillow` | `13.0.0` (pinned) | `13.0.0` |
| `Node.js` | `>= 18` | `v22.23.5` |
| `ffmpeg` / `ffprobe` | `>= 5.0` | `6.1.1-3ubuntu5` |
| `git` | `>= 2.34` | `2.56.1` |
| Browser | Chromium / Chrome | `/usr/bin/google-chrome` และ `/opt/ms-playwright/chromium-1234` |

## คำสั่งเดียวสำหรับเรียกใช้งาน (Zero Hardcoded Paths)
`run_pilot.sh` จะเลือก Python (`WIT_PYTHON` → `VIRTUAL_ENV` → `output/.venv` → `python3`) และสร้าง `output/.venv` จาก `requirements.txt` อัตโนมัติหากยังไม่มี ส่วน `run_pilot.py` จะรัน **Preflight** และ auto-build F3 runtime (`creative/pose_rig/output/f3-{rig,wardrobe,scenes}.js`, gitignored) ผ่าน `node creative/pose_rig/build.mjs` ก่อนเรนเดอร์

```bash
# รัน Pilot 01 ครบวงจร (Preflight -> F3 auto-build -> 5-lib checks -> render 216f -> 4 stems -> mux MP4)
bash creative/library/integration/run_pilot.sh --workers 2

# ตรวจ Environment / Preflight อย่างเดียว (เร็วสุด)
bash creative/library/integration/run_pilot.sh --preflight-only

# ตรวจ Contract 5 คลัง + Seek + Audio Sync โดยไม่เรนเดอร์ทั้ง 216 เฟรม
bash creative/library/integration/run_pilot.sh --skip-render

# Smoke test เฉพาะเฟรมรอยต่อ
bash creative/library/integration/run_pilot.sh --smoke-frames 0,24,25,26,27,28,29,76,110,162,178,215
```

ตัวแปรเสริม: `WIT_PYTHON`, `WIT_PIP_ARGS` (เช่น `--no-index --find-links=/path/to/wheels`), `WIT_F3_DIR`, `CHROME`

## ผลตรวจรอยต่อ & การทดสอบจาก Environment สะอาด
- **Full Hardening Run (216f, `google-chrome`):** `140.6s` · `f3=auto_built_via_build_mjs (2.33s)` · `f24To29NaN=0` · `rejectsNaN=True` · `locked=196` · `maxSlip=0.000000 mm` · `clipped=0 (minClear=0.860 m)` · `outOfFrame=0` · `audio=11 accepted, 0 rejected` · `pivotF162=FT_LANDING_TILE_RUBBER (dry, w=0.481, -6.36 dB)` · `maxDrift=0.44 ms (0.011f)` · `holdViolations=0` · `seek=(ec8f4879e990, f85f2e93e672)`
- **Clean Isolated Environment (`git clone --shared` + `env -i`, ไม่มี `pose_rig/output` และไม่มี `output/.venv`):**
  1. `--preflight-only`: bootstrap `.venv` ใหม่จาก `requirements.txt` + auto-build F3 (`3.94s`) → **`PREFLIGHT_OK`** (เวลารวม `32s`)
  2. `--smoke-frames 0,24,25,26,27,28,29,76,110,162,178,215`: **`SMOKE_OK` (`122.7s`)** · `f24To29NaN=0` · `maxSlip=0.000000 mm` · `clipped=0` · `outOfFrame=0` · `pivotF162=FT_LANDING_TILE_RUBBER` · `maxDrift=0.44 ms` · `holdViolations=0`
  3. **Browser Parity Check:**
     - `google-chrome` (ตัวเดียวกับรันหลัก): `F050 = ec8f4879e990` (**`diff_px=0, max_diff=0`**) · `F155 = f85f2e93e672` (ตรงกันทุกไบต์)
     - `chromium-1234` (เมื่อ `env -i` ตัด `CHROME_EXECUTABLE`): `F050 = 1136414b4410` (`max_diff=1/255`, `5/518,400 px`, `mean_diff=0.000003`) · `F155 = f85f2e93e672` (ตรงกัน 100%)
