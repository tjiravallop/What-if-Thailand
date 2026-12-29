# What If Thailand — Reusable Camera Library (`creative/library/camera/`)

คลังพรีเซ็ตกล้อง สูตรจัดเฟรมแนวตั้ง 9:16 และคู่มือเลือกใช้กล้องสำหรับทุกตอนของ **What If Thailand** รวบรวมจากฟังก์ชันจริงใน `OneSceneCamera` (`camera_rig.js @ 3445461`), แผนกล้อง `Stage 2.5D`, และช็อตที่ผ่านการเรนเดอร์จริงใน `EP001 P3-G` (`S14`, `S19–21`, `S45–49`, และ Stair Fix `bf54b40`)

- **Branch:** `wit/library/camera` (แยกอิสระ ไม่แก้ Engine กลาง และไม่แก้บทจริง)
- **AI Camera Skill:** [SKILL.md](SKILL.md)
- **Camera Presets Catalog (`25` พรีเซ็ต — ครบทุกกลุ่ม + `CAM-AC-05` Camera Fall):** [cameras.json](cameras.json)
- **Multi-Shot Camera Recipes (`8` สูตรต่อช็อต):** [recipes.json](recipes.json)
- **Deterministic Adapters (Phase 2 — ห่อ `OneSceneCamera` เดิมโดยไม่คัดลอก Engine):** [camera_adapters.js](camera_adapters.js)
- **Central Lightweight Test Stage & Preview Runner:** [test_stage.js](test_stage.js) · [render_camera_preview.py](render_camera_preview.py)
- **CLI ค้นหาและตรวจความครบถ้วน (เทียบ `wit/library/direction @ fa1de89`):** [find.py](find.py)

---

## มาตรฐานพิกัดและเลนส์แนวตั้ง 9:16

- **พิกัดโลก:** หน่วยเมตร, `+Y` ขึ้น, ตัวละคร `yaw = 0°` หันไป `+Z` (ฉาก BTS ขบวนรถวิ่งไปทาง `-Z`)
- **เวลาและเฟรม:** `24 fps`, ช่วงเฟรมในโค้ดใช้ **`[start, end)`** (รวมเฟรมเริ่ม ตัดเฟรมจบ)
- **สัดส่วนภาพ:** `9:16` (`540×960` Preview / `1080×1920` Master), เว้นพื้นที่ซับไทย Safe-Zone ที่ **`65–74%`** จากขอบบนจอ
- **ช่วง `fovY` แนะนำสำหรับ 9:16:**
  - `54°–62°`: กว้าง / POV / ภายในรถไฟฟ้า (`WS`, `Handheld POV`, `Oblique Doorway`)
  - `44°–52°`: มาตรฐานเล่าเรื่อง / ข้างลำตัว / เดินตาม (`MS`, `Lateral Track`, `OTS`)
  - `28°–38°`: กดดัน / แอบมองผ่านช่อง / เจาะสีหน้า (`MCU`, `Peek`, `Dolly-Zoom End`)
  - `18°–26°`: มาโครพร็อพ / รายละเอียดหลักฐาน (`Macro`, `ECU`)

---

## สรุปสถานะคลังหลัง Phase 2 (`READY / ADAPT / MISSING`)

| สถานะ | พรีเซ็ต (`25`) | สูตรต่อช็อต (`8`) | หมายเหตุ |
| :--- | :---: | :---: | :--- |
| **READY** | **25** | **8** | ผ่านการทดสอบบนฉากทดสอบกลาง WebGL2 + ตรวจปรับพารามิเตอร์ (`speed`, `intensity`, `distance`, `direction`, `duration`) + ตรวจไม่ทะลุฉาก (`minObstacleClearanceM = 0.606m`, `clippedFrames = []`) + `backward-seek` deterministic |
| **ADAPT** | **0** | **0** | เปิดใช้งานครบทั้ง 4 ตัวตามลำดับแล้ว (`CAM-QA-04`, `CAM-AC-03`, `CAM-PV-04`, `CAM-AC-04`) |
| **MISSING** | **0** | **0** | ครบถ้วนทุกหมวด |

---

## ผลเรนเดอร์ Preview รวม Phase 2 (gitignored `output/`)
- **Combined Preview MP4 (`540×960`, `24fps`, `10.0s`, `240f`, silent `-an`):** `output/camera_library_phase2_preview_540x960_24fps.mp4` (`SHA-256: 9f805ea46ac9c8b4b6314006697c4acc74e8cb5c5774a7d14018d7dc00f0ac63`)
- **8-View Seam QA Sheet (`CAM-QA-04`):** `output/CAM_QA_04_8view_seam_sheet.jpg` (`8/8` มุมครบ `0°..315°`, `qa8AllInFrame = true`)
- **12-Shot Contact Sheet:** `output/camera_phase2_contact_sheet.jpg`

---

## การใช้งานเครื่องมือค้นหาและทดสอบซ้ำ

```bash
# ตรวจสอบ Schema และลิงก์ DIR-* เทียบกับ wit/library/direction @ fa1de89
python3 creative/library/camera/find.py --verify

# ค้นหาตามสถานะ / รหัสกำกับ / คำค้น
python3 creative/library/camera/find.py --status READY
python3 creative/library/camera/find.py --direction DIR-RV-02

# เรนเดอร์ Preview รวม + ตรวจ 8 มุม + ตรวจพารามิเตอร์ (อ่าน Engine จากสาขาแยกโดยไม่คัดลอกซ้ำ)
/home/antigravity/tjiravallop/wit-p2-ci/.venv/bin/python creative/library/camera/render_camera_preview.py --workers 2
```
