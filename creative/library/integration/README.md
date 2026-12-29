# Library Integration Pilot 01 (5-Library End-to-End Workflow)

ทดสอบเชื่อมคลังกลางทั้ง **5 คลัง** แบบ Read-only ข้ามสาขา เข้าเป็น Workflow เดียวบนสาขา `wit/library/integration-pilot` (ฐาน `wit/p3/unified-integration @ 3445461`) ภายในโฟลเดอร์ `creative/library/integration/` เท่านั้น

- **สถานะสิทธิ์:** `internalOnly: true` · `commercialLicenseApproved: false` *(ใช้ทดสอบภายในเท่านั้น)*
- **คลิปผลลัพธ์:** `540×960` · `24 fps` · `216 เฟรม` (`9.00 วินาที`, ความเร็ว `1×`) · `H.264 + AAC 48 kHz stereo` (`1,440,005 bytes`)
- **MP4 SHA-256:** `5220233fa78001dd41fa38d975f88bfab7bf60c15d9d45cfe69b0ae5603aad3b`

## ลิงก์ผลลัพธ์บน Google Drive โครงการ
- **โฟลเดอร์หลัก:** https://drive.google.com/drive/folders/1Lsijrk5EWvSg7KNvpKjgFInno9wjliXK
- **MP4 พร้อมเสียง (`pilot01_5lib_integration_540x960_24fps.mp4`):** https://drive.google.com/file/d/10OfGQGpqYtfAgnKV0EGsEokZjcX5oRwo/view
- **Contact Sheet (`pilot01_contact_sheet.jpg`):** https://drive.google.com/file/d/19FuIEacGl8VJMUWG6tlDFh1y0OLz_TrG/view

## คลังทั้ง 5 ที่ปักหมุด Read-only
| คลัง | Branch | Full SHA | Short | ID / รายการที่เลือกใช้ |
| :--- | :--- | :--- | :---: | :--- |
| **Direction** | `wit/library/direction` | `fa1de89acbe4a2a8ad15c27e619c36adab7149ab` | `fa1de89` | `DIR-CT-01`, `DIR-CH-01`, `DIR-RX-03`, `DIR-ST-02` |
| **Assets** | `wit/library/assets` | `66df1a7da81434f1306d2f1f9582a10977f53cbf` | `66df1a7` | `actor:W05/T05` (`G03`, `1.68 m`, `READY`, rights `VERIFY_BEFORE_RELEASE`, Cast Guard `BLOCK` → `CAST-01`) |
| **Motion** | `wit/library/motion` | `d376b10dccf45b0edc671861ebf78a5d89a2bf54` | `d376b10` | `idleBreath → f3.walk → f3.run → f3.brake → f3.turn → idleBreath` + F3 Blend + `hemW05` + support-foot root lock |
| **Camera** | `wit/library/camera` | `5390d9bb6a1c7fa3a53899ac8bbe8c07801bd892` | `5390d9b` | ฉาก `WIT CAMERA BAY 01` + Preset `CAM-MV-03`, `CAM-AC-01`, `CAM-MV-01`, `CAM-FR-02` |
| **Audio** | `wit/library/audio` | `81afe9119dceb3136aed9338c3557875d2d643fd` | `81afe91` | `motion_audio_selector.py` (`landing_tile`), `FT_LANDING_TILE_RUBBER`, `FT_HEEL_PLANT_BRAKE`, `FL_CLOTH_MOVEMENT_RUSTLE`, `SYS_MIX_LOUDNORM_14` |

## ผลตรวจรอยต่อใหม่ (QA Summary)
| รายการตรวจ | ผลจริง | สถานะ |
| :--- | :--- | :---: |
| Seek Determinism (`F050`, `F155`) | `15d6656e6ec1`, `0b29152fb55d` (ตรงเมื่อกระโดดย้อน) | ผ่าน |
| การเคลื่อนที่ & Planted-Foot Slip | ระยะ `6.768 m` (`x ∈ [-3.384, 3.384]`), `maxPlantedSlipMm = 0.0000 mm` (raw ก่อน lock `22.9409 mm`) | ผ่าน |
| กล้องทะลุฉาก (`clippedFrames`) | `0` เฟรม (`minObstacleClearanceM = 0.860 m`) | ผ่าน |
| ตัวละครหลุดเฟรม (`actorOutOfFrame`) | `0` เฟรม | ผ่าน |
| Audio Sync & Hold Windows | รับจริง `10` / ตัดทิ้ง `0`, `maxDrift = 0.17 ms` (`0.004f` ≤ `1f`), `holdViolations = 0`, `syntheticGuardProbePass = true` | ผ่าน |
| ภาพรอยต่อ (`seam_F024/076/110/162/178`) | ไม่พบตัวละครคว่ำจมพื้นหรือภาพกระโดดผิดปกติ (แก้ `cycleTravel` `NaN` ฝั่ง stage แล้ว — ดู `INT-GAP-01`) | ผ่าน |

## ไฟล์ในโฟลเดอร์นี้
- `pilot_stage.js` — ฉาก WebGL2 Three.js เชื่อม `WIT CAMERA BAY 01`, `OneSceneCamera`, `F3Rig.sequence`, `hemW05`, root lock และตัวสกัด event จริง
- `run_pilot.py` — ตัวรันอัตโนมัติ: แตกไฟล์ 5 คลังแบบ read-only ด้วย `git archive` ลง `output/.readonly_libs/`, ตรวจ Asset/Cast Guard/IDs, เรนเดอร์ขนาน, เรียก `motion_audio_selector.py`, สังเคราะห์ 3 stems + master `-14 LUFS`, ตรวจ onset drift, mux MP4 และออกรายงาน
- `manifest.json` — Full SHAs, IDs ทั้ง 5 คลัง, ผล Cast Collision Guard, QA metrics, acoustic sync และลิงก์ Drive
- `events_table.md` — ตาราง `Event → Frame → Sound ID` พร้อม `hold_windows` และโน้ต `F162` ที่ไม่เดาเสียง
- `issues_and_gaps.md` — รายการปัญหา/ช่องว่าง 6 ข้อ (`INT-GAP-01` .. `INT-GAP-06`) ระบุทีมเจ้าของ

## วิธีเรียกใช้งานซ้ำ
> ต้องมี built F3 rigs (`f3-rig.js`, `f3-wardrobe.js`, `f3-scenes.js`) จาก `creative/pose_rig/output/` (Pilot 01 อ่านแบบ read-only จาก worktree `wit-p3g-camera`) และ Python env ที่มี `numpy`, `scipy`, `PIL`, `playwright` (เช่น `wit-p2-ci/.venv/bin/python`) พร้อม `node` และ `ffmpeg`

```bash
# ตรวจสอบ syntax JS
node --check creative/library/integration/pilot_stage.js

# รัน Pipeline ครบวงจร (แตก 5 คลัง read-only -> QA -> render 216f -> audio -> mux MP4)
/home/antigravity/tjiravallop/wit-p2-ci/.venv/bin/python creative/library/integration/run_pilot.py --workers 2

# ตรวจ stream MP4
ffprobe -v error -show_entries stream=codec_type,codec_name,width,height,r_frame_rate,nb_frames,sample_rate,channels,duration \
  -show_entries format=duration,size,nb_streams -of json \
  creative/library/integration/output/pilot01_5lib_integration_540x960_24fps.mp4
```

*ไฟล์เรนเดอร์และ `.readonly_libs/` ถูก ignore ไว้ใน `.gitignore` เพื่อไม่ให้ repo บวม*
