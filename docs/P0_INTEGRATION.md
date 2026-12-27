# P0 · ตรวจการทำงานร่วมกันก่อนเริ่มผลิต

**wit/integration/p0** รวมจาก work a455418 และทดสอบแยกจากสาขาทีม บันทึกฐานรวมที่ 9be4a65 ตรวจรุ่นที่ใช้งานด้วย `git rev-parse --short HEAD` สถานะ G1 ของ Director’s Cut V2 ยังรอเจ้าของตรวจ

| ฐาน | สิ่งที่ใช้ร่วมกัน |
|---|---|
| wit/docs/direction-bible 725662b | [Bible §2](../MASTER_PROJECT_BIBLE.md) กำหนดหลักช่อง เปิดภาพเคลื่อนไหวตั้งแต่ f0 ใช้ “ถ้าเกิดว่า…” พร้อมชื่อ WHAT IF THAILAND ที่ f72–239 ในงานใหม่ เก็บเสียง EP001 Signature R2 เดิม |
| wit/s01/directors-cut-v2 061e3a5 | [EP002 DC](../episodes/S01-story/directors-cut-v2/README.md) ใช้รหัสช็อตและโปรไฟล์ R03 ประกอบซับจากช่วงวรรคเดียวกับ SRT |
| wit/audio/narrative-v2 e3f5d77 | [Narrative V2](../production/audio/narrative_v2/README.md) กำกับผู้เล่า Pilot แยกจากนักพากย์หลายคนของ EP002 |
| wit/assets/stage-25d-art 7afdd5d | [ทะเบียนภาพ](../creative/environments/stage_25d_art/README.md) ใช้ T37 และ corridor_v1 ใน [Pilot คิวถัดไป](../production/pilots/hospital_queue/README.md) |
| wit/engine/stage-motion-integration fa502a1 | [ขอบเขต Stage](STAGE_25D_SPEC.md) ตรวจความสามารถตอนวางช็อต เก็บการจับพร็อพและท่าเฉพาะซอมบี้ใน F3 |

**หลักส่งต่อ** ใช้ wit-reel-direction วิเคราะห์การเล่าและเลือกมุม ใช้ wit-production ตรวจและสร้างงานตามไฟล์จริง คำตัดสินรายรุ่นอยู่ที่ [สถานะโครงการ](../PROJECT_STATUS.md) แก้กติกาช่องที่ Bible แล้วตรวจตัวอย่างในคู่มือให้ตรงกัน

## ผลตรวจ

- EP002 39 ช็อต 140 วินาที ตรงกับ 40 แถวกำกับ Studio สร้าง SRT กลับได้ตรงทุกไบต์ทั้ง 41 วรรค SH08 สองเสียงแยกซับ คำตอบ f585 เสียงขู่ f2246 ไม่มีติ๊ด SH28 คงเครื่องอ่านบัตร SH36
- ซ้อมกรณีแคชว่าง มี 2 คิวที่อนุญาตให้สร้างคือ SH01 และ SH04 อีก 34 คิวต้องกู้จากต้นทาง ถ้าเลือกครบทั้งตอนระบบหยุดก่อนเรียก API ทดสอบโปรไฟล์ผิดคน เปลี่ยนคำอ่าน และบังคับสร้างคิวล็อกแล้ว ยังไม่ได้เทียบ WAV บน VM
- Pilot 24 วินาที 7 คิวเสียง 14 วรรค ทดสอบ HQ02 เฉพาะช่วง f72–143 ผ่านการตรวจภาพ 72 เฟรม เสียงฝีเท้าอย่างเดียวมีคำเตือน −18.2 LUFS ไม่มีเสียงพากย์จริง ยังขาดภาพ F3 หกช็อตและเสียงสี่รายการตามคู่มือ Pilot
- ทดสอบกล้องเจ็ดแบบบน fixture ของ Engine ตรวจทางเดินตัดเก้าอี้และออกนอกพื้นเฉพาะแนวเคลื่อนของจุดวางตัวละคร ต้องดูแขนขาและการบังกันจากภาพจริงอีกครั้ง

## ตรวจซ้ำหลังติดตั้งตาม setup.sh

```bash
S=.agents/skills/wit-production/scripts
node creative/pose_rig/build.mjs
python3 -B tools/test_p0_integration.py
python3 -B production/audio/narrative_v2/offline_mock.py
python3 -B "$S/test_tts.py"
python3 -B "$S/validate_stage_25d.py" --self-test
python3 -B "$S/test_stage_25d.py"
python3 -B "$S/test_stage_motion.py" --pixels
node --test "$S/test_camera_motion.cjs" "$S/test_world_motion.cjs"
python3 -B .agents/skills/wit-reel-direction/scripts/test_skill.py
```

คำสั่งทั้งหมดเป็นการตรวจในเครื่อง ใช้แผนเสียงและข้อมูลจำลอง ไม่มีการสั่งสร้างเทคจริงหรือตัดสินอนุมัติข้ามขั้น
