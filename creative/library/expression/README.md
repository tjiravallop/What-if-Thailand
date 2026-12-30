[Phase 2 · Adaptive Emotion FX และวิธีตรวจ](PHASE2.md)

# Universal Facial Expression & Emotion FX • Phase 1

02 อาร์ต → 00 ต้น · internalOnly · ฐาน Assets 6d97fc6 · [Drive โครงการ](https://drive.google.com/drive/folders/1GyjYGl_BuVjv6EFOrSZCjzqQo-3-N8u1)

## ให้ 00 ทดสอบก่อนเปิดแกลเลอรี

เปิด [Silent.mp4](https://drive.google.com/file/d/1n0_1_0ofXF97--HFtYGlB3a3THfApeVo/view) แนวตั้ง 432×768, 24 fps ไม่มีเสียง ไม่มีป้ายอารมณ์ ไม่มีซับ 36 ข้อ ข้อละ 6 วินาที แต่ละข้อแบ่ง 4 ช่วงเท่ากันช่วงละ 1.5 วินาที

|เวลาเริ่ม|ระยะ|ข้อ|
|---|---|---|
|00:00|Close-up|1–12|
|01:12|Medium|13–24|
|02:24|Full body|25–36|

A ภาพหน้า P9 เดิม / B เปลี่ยนหน้าอย่างเดียว / C เพิ่มท่าเดิม / D เพิ่ม FX ยกเว้น Neutral ที่ใช้เป็นตัวควบคุม หยุดหลังแต่ละช่วงแล้วจดคำตอบกับความมั่นใจก่อนเห็นช่วงต่อไป ใช้ [แบบจด](review/Responses.csv) ไม่ให้ผู้ทดสอบเห็นเฉลย การเล่นเรียงอาจทำให้จำลำดับได้ ถ้าต้องการเทียบ A–D อย่างอิสระให้แยกกลุ่มและสุ่มลำดับการดู ประเมินความถูกต้องแยกตามระยะและคู่ที่สับสน ยังไม่มีผลผู้ชม

หลังจบจึงเปิด [เฉลย](review/AnswerKey.csv) · [สีหน้า](review/Faces.jpg) · [FX](review/FX.jpg) · [มุม](review/Angles.jpg) · [ตัวอย่างต่อเนื่อง](https://drive.google.com/file/d/1eedLA3-gO2lsLbU5tyDrV_OjloAcpgpl/view) · [คู่มือ AI และ contract](EXPRESSION_SELECTION_SKILL.md) · [QA](QA.md)

## ทำซ้ำ

จาก creative/library/expression/ ใน checkout เต็ม ใช้ Node, Python 3, Playwright, Chromium ที่ /usr/bin/chromium, FFmpeg, ffprobe และ jsonschema สำหรับตรวจตัวอย่าง

```sh
python3 render.py
python3 verify.py
```

render.py อ่านเฉพาะส่วนประกอบ bundle ของ build.mjs ที่ฐานนี้เข้า memory รวมไฟล์เดิม F3 แล้วเรียก P9 ในเบราว์เซอร์ เขียนผลทับเฉพาะ review ของชุดทดลองนี้ ไฟล์วิดีโอส่งแยกใน Drive หากไม่มี MP4 ใน Git ให้ดึงจาก Drive หรือเรนเดอร์ก่อนตรวจ ตัวอย่างไม่ต้องใช้คีย์ API
