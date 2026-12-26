# สกิลหลักสำหรับ What If Thailand

เลือกใช้ตามงาน อ่าน SKILL.md และไฟล์อ้างอิงที่เกี่ยวข้องก่อนเริ่ม ไม่จำเป็นต้องโหลดทุกสกิลทุกครั้ง

| งาน | สกิล |
| --- | --- |
| ผลิตคลิป F3 ตั้งแต่บทถึงตรวจไฟล์ พร้อมตัวอย่างรันได้ | [wit-production](wit-production/SKILL.md) · [วิธีอัปเดต](wit-production/README.md) |
| ตรวจมาสเตอร์หลัง P8 ทำซับ ปรับเสียง และส่งออก | [ffmpeg-skill](ffmpeg-skill/SKILL.md) |
| กำกับข้ามแนว บท ภาพ Motion ตัวละคร เสียงและตอนจบ มีตารางตรวจเวลาข้ามคัตและโปรไฟล์ WIT 2.5D | [wit-reel-direction](wit-reel-direction/SKILL.md) |
| วิเคราะห์คลิปอ้างอิง จังหวะฮุก เสียง และภาพ | [thai-reference-reel](thai-reference-reel/SKILL.md) |
| วางช็อตและเล่าเรื่องการ์ตูนแนวตั้ง | [night-shift-cartoon-reel](night-shift-cartoon-reel/SKILL.md) |
| เพิ่มชีวิตให้ฉากด้วยโมชั่นเฉพาะจุด | [ink-neon-cinemagraph-reel](ink-neon-cinemagraph-reel/SKILL.md) |
| เล่าสถานที่และแผนที่ประเทศไทย | [thai-geo-story-reel](thai-geo-story-reel/SKILL.md) |
| อธิบายกลไกด้วยแผนภาพเมื่อเรื่องต้องการ | [diagram-story-reel](diagram-story-reel/SKILL.md) |

## ตรวจหลังเรนเดอร์

ใช้ [kajisho5/ffmpeg-skill](https://github.com/kajisho5/ffmpeg-skill/tree/490396f2f59ad7ac89c5442260d8a4f7a6bf0acd) รุ่นที่ระบุในลิงก์ [MIT](ffmpeg-skill/LICENSE) เฉพาะสกิล สคริปต์ Python เทมเพลตและเอกสาร ใช้ Python 3.10+ และ FFmpeg/ffprobe 6.1+ ในเครื่อง

คำสั่ง `python3 production/p8.py build` ตรวจมาสเตอร์อัตโนมัติหลังประกอบงาน ดูช่อง `post_qc` ในผล CLI ใช้ `--no-post-qc` เพื่อข้ามเฉพาะส่วนเสริมนี้ สำหรับไฟล์จาก P8 Full หรือระบบอื่นเรียกแยกได้

```sh
python3 production/post_qc.py path/to/master.mp4 --frames 4308 --fps 24
```

แทนจำนวนเฟรมและ fps ด้วยค่าของงานนั้น หรือละสองตัวเลือกนี้เพื่อเช็กเฉพาะไฟล์ ดู `review.json` และ `safe_area.png` ในโฟลเดอร์ post_qc_* ข้างมาสเตอร์ สถานะ pass, review, error ตรงกับรหัสออก 0, 2, 1 ของคำสั่งแยก ส่วน build ยังคงใช้ผล QC เดิมของ P8

เกณฑ์ Reels และพื้นที่บังเป็นค่าประมาณ ตรวจภาพบนมือถือและฟังเสียงจริงก่อนตัดสิน ซับฝังภาพอาจไม่มีแทร็กแยก ใช้ audio.py, loudness.py หรือ caption.py เฉพาะเมื่อแก้ไฟล์ตามคำขอ ส่งออกเป็นไฟล์ใหม่

## สกิลเสริม

- [live-code-cozy-reel](live-code-cozy-reel/SKILL.md): ใช้ศึกษาแนวทางสร้างชั้นฉาก แสง ฝน และโมชั่นที่เรนเดอร์ซ้ำได้ ต้องปรับภาพพิกเซลและหน้าจอโค้ดให้เข้ากับ F3 ก่อนใช้
- [torn-paper-doc-reel](torn-paper-doc-reel/SKILL.md): ใช้ศึกษาโครงเรื่องยาว กราฟ ซับ และฉากแบบประกอบ สำหรับคลิปอธิบายหรือโปรเจกต์ที่เหมาะกับรูปแบบสารคดี

ทั้งสองชุดเป็นแหล่งอ้างอิงเสริม เลือกใช้เมื่อเหมาะกับงาน โดยยังคง pipeline และ gate ปัจจุบันของ EP001 และแนวเสียง B+C ของโปรเจกต์

ใช้ F3 และ master rig ที่ผ่านแล้วสำหรับตัวละครและท่าทาง รักษาสัดส่วนกับฉาก เสียงยึด B+C ที่เจ้าของเลือก ไม่บังคับใช้ Gemini TTS หรือเปลี่ยนเสียงเพราะค่าเริ่มต้นของสกิล ปรับความสว่างและความเรียบของ BG ตามฟีดแบ็กเจ้าของ ตรวจสิทธิ์ assets และข้อมูลสถานที่ก่อนใช้เชิงพาณิชย์ ห้ามถือผลตรวจจากตัวอย่างสกิลเป็นผลตรวจของงานเรา ตรวจคลิปจริงและเคารพ gate ใน PROJECT_STATUS.md

ต้นทาง [AIhubSkill](https://github.com/itchampclub/AIhubSkill) commit `5ff4562e0055340c2608aa389b7be07ac05f71ce` สกิลคัดลอกตามต้นฉบับ ใบอนุญาตและประกาศส่วนประกอบอยู่ที่ [third_party/aihubskill](../third_party/aihubskill/) ฟอนต์และ dependencies อาจมีเงื่อนไขแยก ตรวจตัวสกิลก่อนติดตั้งหรือใช้ ตัวสกิลและ dependencies ยังไม่ได้ทดสอบในโปรเจกต์นี้
