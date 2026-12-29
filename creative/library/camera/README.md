# What If Thailand — Reusable Camera Library (`creative/library/camera/`)

คลังพรีเซ็ตกล้อง สูตรจัดเฟรมแนวตั้ง 9:16 และคู่มือเลือกใช้กล้องสำหรับทุกตอนของ **What If Thailand** รวบรวมจากฟังก์ชันจริงใน `OneSceneCamera` (`camera_rig.js @ 3445461`), แผนกล้อง `Stage 2.5D`, และช็อตที่ผ่านการเรนเดอร์จริงใน `EP001 P3-G` (`S14`, `S19–21`, `S45–49`, และ Stair Fix `bf54b40`)

- **Branch:** `wit/library/camera` (แยกอิสระ ไม่แก้ Engine กลาง และไม่แก้บทจริง)
- **AI Camera Skill:** [SKILL.md](SKILL.md)
- **Camera Presets Catalog (`24` พรีเซ็ต):** [cameras.json](cameras.json)
- **Multi-Shot Camera Recipes (`8` สูตรต่อช็อต):** [recipes.json](recipes.json)
- **CLI ค้นหาและตรวจความครบถ้วน:** [find.py](find.py)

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

## สรุปสถานะคลัง (`READY / ADAPT / MISSING`)

| สถานะ | จำนวน | ความหมาย |
| :--- | :---: | :--- |
| **READY** | **20** | มีฟังก์ชันจริงใน `camera_rig.js` หรือพิสูจน์เรนเดอร์ผ่านใน `P3-G` / OneScene แล้ว ใช้ได้ทันที |
| **ADAPT** | **4** | มีแกนคำนวณพื้นฐานแล้ว แต่ต้องทำ Adapter/Overlay เสริมเฉพาะฉาก (Fisheye/Phone UI, Whip-Cut blur, Top-Down map, Orbit 8-view seam check) |
| **MISSING** | **0** | ไม่มีรายการขาดในขอบเขตคลังมาตรฐานรอบนี้ |

---

## การใช้งานเครื่องมือค้นหา (`find.py`)

```bash
# ตรวจสอบความถูกต้องของคลังทั้งหมด
python3 creative/library/camera/find.py --verify

# ค้นหาตามหมวด / สถานะ / รหัสกำกับจาก Direction Library
python3 creative/library/camera/find.py --status READY
python3 creative/library/camera/find.py --direction DIR-RV-02
python3 creative/library/camera/find.py --query dolly
```
