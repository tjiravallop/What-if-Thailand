# 02 อาร์ต • `prop_g03_card_yellow_tape` (EP001 P3-G • V4 `2c8d5cf`)

- **สาขา:** `wit/p3/g-art` (ต่อจาก `6f07468`, คงไฟล์เดิมและ SHA เดิมทุกไฟล์ 100%)
- **บทกำกับ:** `wit/onescene/ep001-003-revision @ 2c8d5cf:episodes/EP001/onescene_v1/EP001_DIRECTION_V4.md` (24 fps, เฟรมรวมต้น–ท้าย / โค้ด `[start, end)`)
- **สิทธิ์ใช้งาน:** `ORIGINAL_PENDING_REVIEW` • **`internalOnly: true`** (ใช้ภายในสำหรับเดโมทดลอง P3-G เท่านั้น ไม่มีโลโก้จริง ห้ามเผยแพร่ก่อนตรวจสิทธิ์ G7)

---

## 1. ผลตรวจของเดิมในคลังก่อนสร้าง

ตรวจ [`.agents/skills/wit-stage-onescene/assets/ep003/staff_lanyard_badge.glb`](../../../../.agents/skills/wit-stage-onescene/assets/ep003/staff_lanyard_badge.glb) (`9,668 B`, `156 tris`, `5 meshes`) แล้วพบว่ายังไม่ตรงสเปก [`PROP_CONTINUITY_SPEC.json`](../PROP_CONTINUITY_SPEC.json) สำหรับ S14/S45–47:
- เทปเหลืองเดิมเป็นกล่องสมมาตร ไม่มี **รอยพับสามเหลี่ยม 28° ชี้ลงซ้าย `18×12 มม.`** และไม่มีปลายพับโผล่ 3 มม. สำหรับตรวจการกลับด้าน
- ด้านหลังบัตรว่างเปล่า ไม่มีแถบแม่เหล็กและไม่มี **ลิ้นสปริงหลังคลิป** สำหรับจุดกระทบตัวล็อกสายใน **`F2940`**
- จึงสร้างพร็อพชุดใหม่แยกในโฟลเดอร์นี้โดย **ไม่แก้ไขหรือทับไฟล์ทีมอื่น**

---

## 2. ไฟล์ส่งมอบ (นำเข้าเดโมได้จริง)

| ไฟล์ | คำอธิบาย |
| :--- | :--- |
| [prop_g03_card_yellow_tape.glb](prop_g03_card_yellow_tape.glb) | Binary glTF 2.0 (`38.9 KB`, `472 tris`, `19` solid FrontSide primitives, ไม่พึ่ง `doubleSided`/`emissive`, สูง `0.420 ม.`) โหลดผ่าน `OneSceneGLB.parseGLB` และ `onescene.py resolve_asset()` ได้โดยตรง |
| [prop_g03_card_yellow_tape.json](prop_g03_card_yellow_tape.json) | Manifest สเกลจริง, พิกัด anchors 3 ชั้น (`local-to-prop`, `local-to-actor W16`, `world`), ตำแหน่งตัวล็อกสาย `W16` แทนกระดุมใน `F2940`, และ snippet นำเข้า OneScene |
| [flip_check_sheet.png](flip_check_sheet.png) | หลักฐานเรนเดอร์จาก GLB จริง 4 มุม (Front `+Z`, Back `-Z`, 3/4, และ FAIL Horizontal Flip) + แผนภาพจุดยึด `W16` กับตัวล็อกสาย `F2940` |
| [sprites/front.png](sprites/front.png) · [sprites/back.png](sprites/back.png) | สไปรต์ PNG สองด้าน (`512×1024`, straight alpha) เรนเดอร์ตรงจาก GLB จริง |
| [build_prop.py](build_prop.py) · [verify_prop.py](verify_prop.py) | สคริปต์สร้างออฟไลน์และสคริปต์ตรวจยืนยัน (รวมรัน Node + Three.js + `glb_loader.js` จริง) |

---

## 3. สเกล จุดยึดกับ `W16` และตัวล็อกสายแทนกระดุมใน `F2940` (แยกพิกัดตัวละครกับพิกัดโลก)

- **สเกลภายในพร็อพ (`local-to-prop`, เมตร, `+Y` ขึ้น, `+Z` หน้า, `+X` ขวาเมื่อมองหน้า):**
  - สูงรวม `0.420 ม.` (`minY = 0.000`, `maxY = 0.420`) · ซอง `68×102×5 มม.` · บัตร `54×86 มม.` · คลิป `18×28×9 มม.` · แถบเทปเหลือง `22×30×11 มม.` (`+8..+38 มม.` เหนือขอบบนซอง)
  - รอยพับเทปเหลือง: **สามเหลี่ยมเฉียง `28.0°` ชี้ลงซ้าย `18.0×12.0 มม.`** ปลายขวาโผล่พ้นแนวสาย **`+3.0 มม.`** (มองหน้าอยู่ขวา, มองหลังอยู่ซ้าย)
  - Anchors ใน GLB: `cardCenter [0, 0.051, 0.0035]`, `clipContactPoint [0, 0.114, -0.0076]` (ลิ้นสปริงหลังคลิป), `foldCenter [0.0035, 0.1305, 0.0076]`, `foldTipLeft [-0.007, 0.12743, 0.0076]`, `foldOverhangRight [0.014, 0.125, 0.0058]`, `neckPivot [0, 0.42, -0.0004]`
- **พิกัดตัวละคร (`local-to-actor` บน `W16/T16`, `R02` สูง `1.680 ม.`, เท้า `[0,0,0]`, `+X` ขวา, `+Y` ขึ้น, `+Z` หน้า):**
  - **ตัวล็อกสายสะพาย `W16` ใช้แทนกระดุมในรอบทดลอง `F2940`:** `[+0.138, 1.158, +0.042] ม.` (ขนาด `26×32×9 มม.` บนสายสะพายเฉียงเดิมของ `W16`)
  - **ที่ `F2940` (S45 `F2892–2951`):** `propOrigin [+0.142, 1.044, +0.050]`, `rot [0°, +72°, -14°]` → `clipContactPoint` กระทบตัวล็อกสาย `W16` (ระยะสัมผัส `≤ 0.004 ม.`)
  - **S14 (`F708–767`, เก็บ `F742`):** `propOrigin [+0.065, 1.050, +0.105]`, `foldCenter [+0.0685, 1.1805, +0.1126]`
  - **S46 (`F2952–3023`, นิ่ง `≥ 18f`):** `propOrigin [+0.155, 1.025, +0.015]`, `foldCenter [+0.1585, 1.1555, +0.0226]`
- **พิกัดโลก (`world_pos_m`):** ใช้สูตร `world = actorWorldPos + RotY(actorYawDeg) * localToActor`
  - ตัวอย่าง **S14** บนผัง `6f07468` (`actor [2.950, 0.000, -0.950]`, `yaw +90°`): `propOrigin [3.055, 1.050, -1.015]`, `foldCenter [3.0626, 1.1805, -1.0185]`
  - **S45–47 (คิววิน E5):** ผูกจาก `local-to-actor` ตาม `e5ActorRoot` ของ `03 มูฟ` / `OneScene` (จุด `X 45%, Y 48%` ให้กล้องเป็นผู้จัด และไม่ทำช็อต `F742` เอง; V4 S47 เล่น `F736–742` 7f + ค้าง `F742` 41f)

---

## 4. วิธีนำเข้าใน OneScene (`scene.json` -> `glbProps`) และคำสั่งตรวจ

```json
{
  "id": "prop_g03_card_yellow_tape",
  "path": "creative/p3g/art/prop_g03_card_yellow_tape/prop_g03_card_yellow_tape.glb",
  "heightM": 0.420,
  "position": [0.155, 1.025, 0.015],
  "rotation": [0.0, 2.0595, 0.0698],
  "anchors": {
    "cardCenter": [0.0, 0.051, 0.0035],
    "clipContactPoint": [0.0, 0.114, -0.0076],
    "foldCenter": [0.0035, 0.1305, 0.0076],
    "foldTipLeft": [-0.007, 0.12743, 0.0076],
    "foldOverhangRight": [0.014, 0.125, 0.0058],
    "neckPivot": [0.0, 0.42, -0.0004]
  }
}
```

รันตรวจยืนยันจากราก Repo:
```sh
python3 creative/p3g/art/prop_g03_card_yellow_tape/verify_prop.py
python3 creative/p3g/art/verify.py
```
