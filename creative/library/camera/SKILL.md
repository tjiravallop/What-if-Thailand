---
name: wit-camera-library
description: Select, configure, and audit reusable 9:16 2.5D/OneScene camera presets and multi-shot camera recipes for What If Thailand episodes. ใช้เมื่อวางมุมกล้อง เลือก FOV ระยะกล้อง การเคลื่อนกล้อง การบังสายตา (Occlusion) และตรวจคุณภาพกล้องในทุกตอนของ What If Thailand
---

# What If Thailand — AI Camera Skill (`wit-camera-library`)

ใช้สกิลนี้ร่วมกับ `wit-cinematic-direction-library` เมื่อต้องแปลงแผนกำกับ (`DIR-*`) ให้เป็นสเปกกล้องจริง (`eye`, `target`, `fov`, `rollDeg`, `focusDist`, `easing`) สำหรับ `OneSceneCamera` หรือ `Stage 2.5D`

---

## 1. ตารางจับคู่เจตนากำกับ → พรีเซ็ตกล้อง (`cameras.json`)

| เจตนาในช็อต / รหัสกำกับ | พรีเซ็ตแนะนำ | สถานะ | Engine / วิธีเรียกใช้ |
| :--- | :--- | :---: | :--- |
| เปิดฉากกว้างเห็นพื้นที่ / ทางตัน (`DIR-HK-01`) | `CAM-MV-02` (`craneDrop`), `CAM-FR-01` | `READY` | `OneSceneCamera.craneDrop` / keyframes |
| แฟลชหน้าจอมือถือ / ตาแมว (`DIR-HK-02`) | `CAM-PV-04` (Feed/Peephole Insert) | `READY` | `WITCameraAdapters.phonePeepholePOV` |
| ดันเข้าหาตา / ความสงสัย (`DIR-HK-03`, `DIR-SP-02`) | `CAM-MV-01` (Slow Push-In), `CAM-FR-02` | `READY` | Keyframe `smoothstep` eye/fov push |
| แอบมองผ่านช่องไหล่/เสา (`DIR-MD-01`) | `CAM-PV-01` (`peekThroughGap`) | `READY` | `OneSceneCamera.peekThroughGap` |
| เดินลงบันได / โดนชนเสียหลัก (`DIR-CH-03`) | `CAM-PV-03` (`handheldPOV`) | `READY` | `OneSceneCamera.handheldPOV` + roll key |
| เดินข้าง / เปลี่ยนทาง / จบที่ป้าย (`DIR-RX-03`) | `CAM-MV-03` (Lateral Parallel Track) | `READY` | Keyframe `lateral_track` |
| รับตัวละครขึ้นรถผ่านประตู (`DIR-CT-03`) | `CAM-MV-04` (Wide Oblique Doorway) | `READY` | Locked wide oblique (`fov 57.5–60°`) |
| มาโครพร็อพ / เฉลยหลักฐาน (`DIR-RV-01`) | `CAM-FR-03` (Macro Prop Push-Hold) | `READY` | Keyframe push → steady `>=18f` |
| จำได้แล้ว / พื้นยวบ (`DIR-RV-02`) | `CAM-OP-01` (`dollyZoomVertigo`) + `CAM-OP-02` | `READY` | `OneSceneCamera.dollyZoomVertigo` + `depthOfFieldAt` |
| ตัดดำก่อนเห็นตา (`DIR-EN-02`) | `CAM-FR-04` (Blocked-Eyes Pole-Cut CU) | `READY` | Locked CU continuations + 3D pole depth |
| ปะทะ / กระจกร้าว / ช็อก (`DIR-JS-03`) | `CAM-AC-02` (`impactStateAt`) / `CAM-AC-05` (`cameraFall`) | `READY` | `OneSceneCamera.applyImpactShake` / `WITCameraAdapters.cameraFall` |
| สวิงกล้องเร็วข้ามคัต (`DIR-RV-03`) | `CAM-AC-03` (`whipCut`) | `READY` | `WITCameraAdapters.whipCut` + `applyWhipBlur` |
| ผังมุมบนฝ่าฝูงชน (`DIR-CH-02`) | `CAM-AC-04` (`topDownCutaway`) | `READY` | `WITCameraAdapters.topDownCutaway` (`hideRoof=true`) |
| ติดตามวัตถุร่วง (ใบไม้/กระดาษ/แก้ว) | `CAM-AC-01` (`objectLockTrack`) | `READY` | `OneSceneCamera.objectLockTrack` |
| ตรวจการเดิน / ตรวจ 8 มุม P9 (`QA`) | `CAM-QA-01` / `CAM-QA-04` (`orbit8ViewQA`) | `READY` | `overrideCam` static side / `WITCameraAdapters.orbit8ViewQA` |

---

## 2. ขั้นตอนวางกล้อง 5 ขั้น

1. **ล็อกกล้องตรวจการแสดงก่อนเสมอ (`CAM-QA-01` / `CAM-FR-02`):** ตรวจท่าทาง เท้าสัมผัสพื้น เงา และจุดสัมผัสพร็อพที่ความเร็ว 1× (และ 0.5× สำหรับบันได) **ห้ามใช้การสั่นกล้องกลบอาการเท้าไถลหรือตัวตกเป็นขั้น**
2. **เลือก FOV จากระยะและอารมณ์ ไม่ใช่ยืดสเกลตัวละคร:** ใช้ระยะจริงเป็นเมตร (`eye`, `target`) + `fovY` ที่เหมาะกับ 9:16 และเผื่อพื้นที่ล่างจอ `65–74%` สำหรับซับไทย
3. **เช็กเส้นแบ่ง 45° ของ P9 Standee:** การขยับกล้องหรือหมุน `orbit` ผ่านเส้นแบ่งมุม 45° อาจทำให้หัว/ลำตัวเด้งสลับมุม ให้เช็กเฟรมสองฝั่งของเส้นแบ่งทุกครั้ง
4. **เทียบ A/B กล้องล็อกเมื่อใช้ `dollyZoomVertigo`:** ตรวจขนาดไหล่ (`px`) และแนวตา (`normY`) ระหว่างเฟรมต้นกับเฟรมปลาย หากไหล่ลอยหรือแนวตาหลุดเกินเกณฑ์ ให้เลือกเทคล็อก (`CAM-PV-02`) แทน
5. **ตรวจ Determinism และ Occlusion จริง:** ทดสอบ `backward-seek` (กระโดดข้ามเฟรมแล้วย้อนกลับต้องได้ภาพ SHA-256 ตรงกัน 100%) และตรวจการบังด้วยภาพเรนเดอร์จริง ไม่เชื่อเฉพาะ flag ใน JSON

---

## 3. กฎเหล็กด้านกล้อง (Hard Guardrails)

- **100% Deterministic:** ทุกฟังก์ชันกล้องต้องคำนวณจากเลขเฟรม `f` หรือค่า `u ∈ [0,1]` โดยไม่มีตัวแปรสะสมข้ามเฟรม (`zero mutable state`)
- **แยก `eyeY` / `pelvisY` ออกจากการเดินบนบันได:** กล้อง POV หรือกล้องข้างต้องเคลื่อนต่อเนื่อง ไม่กระตุกตาม `STEP_FLOOR`
- **ห้ามกลับซ้าย-ขวา (`No Horizontal Flip`)** บนช็อตหลักฐานที่ต้อง Match Cut หรือ Replay
- **แยกฉาก 3D เมื่อข้ามชั้น:** ห้ามฝืนลากกล้องทะลุผนังหรือข้ามชั้นโดยไม่คัต ให้ใช้ `DIR-CT-03` + `CAM-MV-04`
- **เช็ก `ADAPT` ก่อนสั่งผลิต:** พรีเซ็ตที่ติดสถานะ `ADAPT` ต้องแจ้งทีม `03/00` เตรียม Adapter หรือ Overlay ก่อนนำเข้าแผนผลิตจริง
