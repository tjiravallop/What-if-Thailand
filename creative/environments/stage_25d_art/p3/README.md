# SIGNAL STUDIO • P3-A | ทางออกจากขบวน

**ข้อเสนอให้ 00 ตรวจ** ฐาน work 9fd0698 เทียบ main 87fa475 • [EP001 Director’s Cut V2](../../../../episodes/S01-story/directors-cut-v2/EP001.md) ยังรอรีวิว G1

เริ่มจากช่องประตูหนึ่งคู่ก่อนทำทั้งขบวน ความสูงคน แนวพื้น การเปิดรับคน และภาพกลับฝั่งล้วนตรวจได้ที่จุดนี้ กำหนดรอยต่อเดียวสำหรับอโศก E4 และพร้อมพงษ์ E5 สลับเสา แสง ป้าย และเมืองตามสถานีจริง

![สามมุมบน P9 ล่างฉากเปล่า](preview/compare.jpg)

|Composition mockup • 810×1440|P9 01/01A + 02/02A|Empty|
|---|---|---|
|01 ทางยาว T17|[มีคน](preview/01_wide_p9.jpg)|[ฉาก](preview/01_wide_empty.jpg)|
|02 เฉียงผ่านราว T09|[มีคน](preview/02_medium_p9.jpg)|[ฉาก](preview/02_medium_empty.jpg)|
|03 มองผ่านช่องเปิด T18|[มีคน](preview/03_door_p9.jpg)|[ฉาก](preview/03_door_empty.jpg)|

ภาพนิ่งประกอบจาก PNG ในคลังกับ P9.draw จริง ปรับสีและเงาสัมผัสเฉพาะ mockup ภาพ 03 มีชิ้นกั้นครึ่งสูงจำลองที่ขอบช่อง กรอบ T18 ยังติดลายตัวรถด้านนอกและวิวไม่ได้ยืนยันว่าเป็น E5 ภาพ 02 ใช้ T09 ภายในเพื่อรีวิวเท่านั้น ทั้งสามเป็นภาพศึกษามุมต่างกัน ไม่ใช่กล้องเดียววิ่งผ่านโมเดลสำเร็จ ยังไม่เรนเดอร์ BTS บน Stage ไม่เปลี่ยน Rig หรือตอนเดิม

## หยิบตามงาน

- **00** [ยอดและลำดับผลิต](ASSET_PRIORITY.md) · [ข้อกำกับภาพและสี](ART_DIRECTION_V2.md)
- **02** [Master Prompt V2](MASTER_PROMPT_V2.md) · [แยก A–J](prompts/) · [วัสดุ 12 ID](MATERIAL_LIBRARY.json)
- **03** [ผังเมตร](preview/plan.png) · [ข้อต่อและงบ](ENGINE_HANDOFF.md) · [เทียบคน](SCALE_REFERENCE.md) · [ทะเบียน files / kits](ASSET_AUDIT.json)
- **แบบเชื่อมกัน** [ตู้โดยสาร](BTS_INTERIOR_V1.md) · [ประตู](BTS_DOOR_V1.md) · [ชานชาลา](BTS_PLATFORM_V1.md)

ตัวอย่างโหลดเฉพาะข้อมูลที่ต้องใช้เมื่ออยู่ในโฟลเดอร์นี้

~~~python
from pathlib import Path
import json
audit = json.loads(Path("ASSET_AUDIT.json").read_text())
slider = next(x for x in audit["kits"] if x["id"] == "slider")
panel = json.loads(Path("MATERIAL_LIBRARY.json").read_text())["materials"][slider["material"]]
prompt = json.loads(Path("prompts/C.json").read_text())
~~~

ไม่มีไฟล์ต้นฉบับย้ายเข้าชุดนี้หรือ Skill ขนาดทั้งหมดเป็นข้อเสนอทางศิลป์ ยังไม่อนุมัติผลิตจำนวนมากหรือเผยแพร่
