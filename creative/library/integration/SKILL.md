---
name: wit-library-integration
description: Orchestrate and harden What If Thailand's 5 reusable libraries (Direction, Assets, Motion, Camera, Audio) read-only across Git branches into deterministic 9:16 24fps HD-2D scenes without duplicating Engine or library code. ใช้เมื่อเชื่อมคลังกลางทั้ง 5, สร้าง Pilot/ตอนใหม่, ตรวจรอยต่อข้ามคลัง, รัน Preflight/Regression หรือส่งต่อข้อบกพร่องกลับทีมเจ้าของ
---

# What If Thailand — 5-Library Integration Skill (`wit-library-integration`)

คู่มือกลางสำหรับ AI ที่รับช่วงงานเชื่อมคลังกลางทั้ง 5 ใน `creative/library/integration/` ให้ทำงานซ้ำได้บน Environment ใหม่ **ไม่แก้คลังทีมอื่น ไม่คัดลอก Engine ซ้ำ และไม่ Audit ทั้ง 5 คลังใหม่ทุกครั้ง**

---

## 1. ลำดับการเรียกใช้ 5 Library (อ้างอิง Skill ต้นทาง — ไม่คัดลอกเนื้อหาซ้ำ)

เรียกตามลำดับล่างนี้เสมอ โดยเปิดอ่าน Skill ของทีมเจ้าของเฉพาะส่วนที่เกี่ยวกับช็อตนั้นผ่าน `git show <SHA>:<path>`:

| ลำดับ | คลัง | Branch / Pinned SHA | Skill ต้นทางของทีม (Pointer เท่านั้น) | หน้าที่ใน Pipeline |
| :-: | :--- | :--- | :--- | :--- |
| 1 | **Direction** | `wit/library/direction` @ `fa1de89` | `creative/library/direction/SKILL.md` | เลือก `DIR-*` ตามอารมณ์เรื่อง/สถานการณ์ก่อนแตะกล้องและท่า |
| 2 | **Assets** | `wit/library/assets` @ `6d97fc6` | `creative/library/assets/SKILL.md` | ค้นหาตัวละคร/ฉาก/พร็อพ/สิทธิ์ ตรวจ `CAST-01..06` (`check_cast_selection`) ก่อนเลือกคู่ |
| 3 | **Motion** | `wit/library/motion` @ `316b90b` | `.agents/skills/wit-motion-reuse/SKILL.md` | เลือก `masterIds` (`f3.*`) หรือ `ids` (P9 scenes) คอมไพล์ผ่าน `WitMotion.compile` และสกัด event ด้วย `WitMotionContacts.collect` |
| 4 | **Camera** | `wit/library/camera` @ `5390d9b` | `creative/library/camera/SKILL.md` | จับคู่ `DIR-*` → `CAM-*` บนฉาก 3D และ `OneSceneCamera` (`camera_rig.js`) |
| 5 | **Audio** | `wit/library/audio` @ `13e8666` | `creative/library/audio/AUDIO_SELECTION_SKILL.md` | ส่ง event จริง + `surface` + `hold_windows` เข้า `motion_audio_selector.py` (`resolve_timeline`) แล้วแยก Stem สังเคราะห์/ตรวจ Sync |

---

## 2. ค้นหาของเดิมก่อนสร้างใหม่ (Read-Only Cross-Branch)

1. ดึงเฉพาะ ref ที่ขาดและอ่านข้ามสาขาแบบ **Read-only** ด้วย `git show` หรือ `git archive` ลงโฟลเดอร์ชั่วคราวที่ถูก ignore (`output/.readonly_libs/`) — **ห้าม Merge เพื่อแค่อ่าน และห้ามคัดลอกไฟล์คลังหรือ Engine มาเก็บใน `integration/`**
2. ใช้ Engine กลางแบบ Read-only จาก path สัมพัทธ์ของ Repo (`REPO`):
   - `.agents/skills/wit-production/scripts/vendor/three.min.js`
   - `.agents/skills/wit-stage-onescene/engine/camera_rig.js`
3. ห้าม Hardcode path ส่วนตัวหรือ worktree ของเครื่องใดเครื่องหนึ่ง ให้ใช้ `bash creative/library/integration/run_pilot.sh` และให้ `resolve_f3_runtime()` หาหรือ build `creative/pose_rig/output/f3-{rig,wardrobe,scenes}.js` (gitignored) ผ่าน `node creative/pose_rig/build.mjs`
4. คง `internalOnly: true` และ `commercialLicenseApproved: false` จนกว่าทีมที่เกี่ยวข้องและ `00 ต้น` จะอนุมัติสิทธิ์เชิงพาณิชย์

---

## 3. วิธีตรวจความเข้ากันได้ข้ามคลัง (Compatibility Checks)

| รอยต่อ | สัญญาที่ต้องตรวจ |
| :--- | :--- |
| **Time & Coordinate** | `24 fps`, ช่วงเฟรม **`[start, end)`**, หน่วยเมตร **`+Y` ขึ้น**, Seed คงที่สำหรับงานสุ่ม, ตรวจ Seek Determinism ย้อนกลับ (เช่น `F050`, `F155`) |
| **Motion → Stage Scale** | `WitMotion.compile` (`316b90b:adapter.js`) คืน `track.unit === 2 * scale` แล้ว — เวลาตั้ง `aMesh.scale` ใช้ `(SIZE * track.unit) / DENSITY` **ห้ามคูณ `2` ซ้ำ** |
| **Motion Master vs Scene** | แยก `WitMotion.masterIds` (`f3.idleBreath`, `f3.walk`, `f3.run`, `f3.brake`, `f3.turn`) ออกจาก 8 ท่า `WitMotion.ids` ของ P9 scenes ห้ามปนใน `motionTrack.clips` เดียวกัน |
| **Assets Cast Guard** | ตรวจทั้ง `rights` (`VERIFY_BEFORE_RELEASE` ≠ ปลดล็อก) และ `collisionScope` (`SAME_EPISODE_COLLISION` vs `CROSS_EPISODE_RESERVATION`) โดยคง `BLOCK` ตามจริง ห้ามแก้ `cast.csv` |
| **Motion → Audio** | ส่ง **`turn_pivot` ตรง** จาก `WitMotionContacts.collect` เข้า `motion_audio_selector.py` (`13e8666`) — **ห้ามเรียก `forAudio04()`** และห้ามนำ 32 events เดิมมาวางซ้ำ หรือเดา event ที่ไม่มีใน Motion |
| **Audio Surface & Stems** | ระบุ `surface` แห้ง/เปียกตามจริง (`landing_tile`, `train_floor`, `concrete_stairs`, `street_asphalt` ≠ `wet_tile`) แยก Stem (`footsteps`, `brake_impact`, `cloth_follow`, `turn_pivot`) แล้ววัด onset drift **`≤ 1 เฟรม` (`≤ 41.67 ms`)** และความเงียบใน `hold_windows` บน Master WAV |
| **Visual Framing** | ตรวจ `clippedFrames == []`, `actorOutOfFrame == []`, `maxPlantedSlipMm < 0.01 mm` และเปิดดูภาพ seam strip จริง |

---

## 4. ปัญหาที่เคยเกิดและวิธีป้องกัน (`INT-GAP-01` .. `INT-GAP-06`)

| ID | อาการที่เคยเกิด | วิธีป้องกันถาวร |
| :--- | :--- | :--- |
| `INT-GAP-01` | `F024–029` blend `idleBreath → walk` ขาด `cycleTravel` ทำให้ `F3Motion.project` คืน `NaN` ตัวคว่ำจมพื้น | ถอด `safeM` ออกและเรียก `WitMotion.projectMaster(rig, s, relYaw)` เท่านั้น + รัน `verifyMotionHardening()` |
| `INT-GAP-02` | โค้ด integration ต้องลอก `hemW05`/root-lock/contact loop เอง | ใช้ `WitMotion.compile`, `track.draw` และ `WitMotionContacts.collect` จาก `316b90b` โดยตรง |
| `INT-GAP-03` | `CAST-01` เดิมเอาตอนของทุกบทบาทมารวมกัน ทำให้รายงานผิดว่า `YUM` ชน `EP001` | ใช้ `6d97fc6` ที่แยก `episodesByActor` และตรวจทั้ง `G03@EP001` (`sameEp=False, crossEp=True`) และ `YUM@EP027` (`sameEp=True`) |
| `INT-GAP-04` | `f3.turn` (`F162`) ไม่มี contract `turn_pivot` หรือเสี่ยง fallback ไปเสียงพื้นเปียก/เสียงซ้ำ | ใช้ `turn_pivot` ตรงจาก `316b90b` → `13e8666` + รัน 4 probes (hold+dup, cross-type `<4f`, shifted `F197`, dry vs wet token guard) |
| `INT-GAP-05` | เสียงเป็น Prototype DSP (`ADAPT`, ยังไม่อนุมัติเชิงพาณิชย์) | คง `internalOnly: true` / `commercialLicenseApproved: false` ใน `manifest.json` จนกว่าจัดหาเสียงจริง |
| `INT-GAP-06` | พึ่งพา `.venv` หรือ `f3-*.js` จาก worktree อื่นและ system `python3` ขาด `scipy` | ใช้ `run_pilot.sh` + `requirements.txt` + `run_preflight()` + auto-build `creative/pose_rig/build.mjs` และทดสอบบน clean env แยก |

---

## 5. Regression Test Matrix (เลือกคำสั่งตามจุดที่เปลี่ยน)

| จุดที่เปลี่ยน | คำสั่งที่ใช้ตรวจ (ขั้นต่ำที่สุด) |
| :--- | :--- |
| ย้ายเครื่อง / เปลี่ยน Python หรือ Node / แก้ `run_pilot.sh` | `bash creative/library/integration/run_pilot.sh --preflight-only` |
| เปลี่ยน SHA ของ Assets / Direction / Audio / Event Schema | `bash creative/library/integration/run_pilot.sh --skip-render` |
| เปลี่ยน SHA ของ Motion / Camera / `pilot_stage.js` (เช็กรอยต่อ `F024–029`, `F162`) | `bash creative/library/integration/run_pilot.sh --smoke-frames 0,24,25,26,27,28,29,76,110,162,178,215` |
| ก่อนส่งมอบ Milestone / เปลี่ยนแปลงครบวงจร | `bash creative/library/integration/run_pilot.sh --workers 2` + ตรวจ `ffprobe` + เปิดดู `seam_F024_029_strip.jpg` และ `pilot01_contact_sheet.jpg` |
| ตรวจย้าย Environment สะอาด | `git clone --shared` (ไม่มี `pose_rig/output` และ `output/.venv`) แล้วรัน `--preflight-only` + `--smoke-frames ...` เทียบ `seekDeterminismHashes` |

---

## 6. วิธีส่งปัญหากลับทีมเจ้าของ (Escalation Protocol)

- **ห้าม** แก้โค้ดข้ามทีมใน `creative/library/{direction,assets,motion,camera,audio}/`, `engine/`, `episodes/`, หรือ `cast.csv` เพื่อกลบอาการ
- บันทึกปัญหาใน [issues_and_gaps.md](issues_and_gaps.md) พร้อม **ID, ระดับ (`P0_BLOCK/P1/P2/P3`), SHA ที่พบ, หลักฐานซ้ำได้ (frame/hash/stdout/เสียง), และทีมเจ้าของ**:
  - **`02 อาร์ต`:** สิทธิ์ Asset, โมเดล GLB/anchor, `CAST-01..06`
  - **`03 มูฟ`:** `WitMotion`, `projectMaster`, slip, `hem`, `WitMotionContacts`
  - **`04 โทน`:** `motion_audio_selector.py`, `CATALOG.json`, DSP/เสียงจริง, hold windows, sync drift
  - **`06` / `00 ต้น`:** การรับรองอิสระ, การตัดสินใจ recast (`YUM`), การเปิดสิทธิ์เผยแพร่, การรวมสาขากลาง

---

## 7. วิธีประหยัด Context และ Render

1. อ่านไฟล์เฉพาะจุดเปลี่ยนด้วย `git diff <old>..<new>` และ `git show <SHA>:<path>` — **ไม่ Audit คลังเดิมทั้ง 5 ซ้ำ**
2. รัน `--preflight-only` → `--skip-render` → `--smoke-frames` ตามลำดับก่อนตัดสินใจเรนเดอร์เต็ม 216 เฟรม
3. ใช้ Seek Determinism Hash (`F050`, `F155`) ยืนยันว่าผลภาพตรงกันทุกเฟรมข้าม Environment โดยไม่ต้องเรนเดอร์ 216 เฟรมซ้ำทั้งชุด
4. แนบเฉพาะภาพหลักฐานที่กระทบจริง (`seam_F024_029_strip.jpg`, `pilot01_contact_sheet.jpg`, `seam_F162.png`) แทนการเปิด PNG ทั้ง 216 เฟรม
5. ไม่สร้างไฟล์ media ลง Git (`.gitignore` บังคับ ignore `output/` แล้ว) — ส่งออก MP4 และ Contact Sheet ขึ้น Google Drive โครงการเท่านั้น
