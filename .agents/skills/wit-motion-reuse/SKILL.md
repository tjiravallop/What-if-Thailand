---
name: wit-motion-reuse
description: ค้นหาและเลือกท่าที่มีอยู่ก่อนสร้าง Motion ใหม่ใน Signal Studio สำหรับทุก EP ใช้กับการวาง blocking, F3, P9, zombie, P3-G, OneScene และการจับคู่รหัส M026–100 กับ Motion ID
---

# ค้นก่อนสร้าง

ทำจากราก Git ใช้ Python 3 แบบออฟไลน์ เปิด [คู่มือ](../../../creative/library/motion/PHASE2.md) เมื่อต้องเชื่อม OneScene

1. สรุปเจตนาเป็นกริยา คนหรือซอมบี้ คู่ตัวละคร มือ พร็อพ จุดสัมผัส พื้น ระยะ ทิศ และเฟรมรวมที่ล็อกไว้ อ่านเฉพาะช็อตที่เกี่ยวข้อง
2. ค้นคำไทยสั้น ๆ ทีละคำ ชื่ออังกฤษ และรหัส M ถ้ามี ใช้ผลย่อคัดก่อนเปิดรายละเอียด

```sh
lib=creative/library/motion
python "$lib/find.py" ถอย --domain human
python "$lib/find.py" stop --detail
python "$lib/find.py" M095 --domain zombie
python "$lib/find.py" --route adapter
```

3. ตรวจ id, domain, label และ source ของผลที่ตรงเจตนา คำค้นอาจตรงชื่อบางส่วนและ M เป็นเพียงข้อเสนอฐาน เช่น M095 ต้องเอื้อม ห้ามใช้ lunge ที่เป็นกัด ถ้าเป็นท่าคู่ให้ตรวจ scene.cast ด้วย
4. เลือก READY ที่เหมาะกับงานก่อน อ่าน adjustments เสมอ
   - มี oneScene ให้ใส่ค่า oneScene.motion ใน waypoints ของ actor p9 และใช้คู่ในโดเมนเดียวกัน
   - มี adapter ให้ใช้ WitMotion.init และ motionTrack.clips[].id ตามคู่มือ ที่ 24 fps บนพื้นราบ ห้ามส่ง ID ไปเป็น waypoint.motion โดยตรง แม้ชื่อเหมือนกัน เช่น stop
   - ถ้าระยะหรือคิวสัมผัสใช้ไม่ได้ให้รายงาน ADAPT สำหรับช็อตนั้น ห้ามเปลี่ยน Timeline หรือบังคับใช้ท่าใกล้เคียงจนผิดบท
5. ถ้าไม่มี READY ที่ตรง ตรวจ ADAPT รวมท่าผสมและหลักฐานเก่า เสนอเฉพาะส่วนที่ขาด อย่าสรุป MISSING จากผลค้นว่าง ลองชื่อพ้องและตรวจทะเบียนต้นทางก่อน งานค้นหาไม่อนุมัติให้ผลิตท่าใหม่
6. ส่งผลสั้น ๆ ให้ผู้กำกับ ระบุ shot, frame, ID, route, pair, คีย์เรียก, ระยะ/ทิศ, สัมผัส, หลักฐาน และข้อจำกัด หากเลือกไม่ได้ระบุฐานที่ใกล้ที่สุดและเหตุผล

### Hardening 01
ถ้าต้องใช้ Blend หรือ Contact ของ f3.walk/run/brake/turn ให้ค้น ID เต็มในทะเบียนแล้วดู creative/library/motion/pilot-fixture.cjs ใช้กลุ่ม masterIds กับ f3.idleBreath แยกจาก 8 scene เดิม คำค้น --route adapter ครอบคลุมเฉพาะ 8 scene
ใช้ WitMotion.projectMaster แทน safeM เพราะ Blend อาจขาด cycleTravel แม้คูณศูนย์ก็เกิด NaN ใช้ระยะจาก Rig สำหรับ gait และหยุดเมื่อ joint ไม่ finite ตรวจด้วย node hardening.cjs ในโฟลเดอร์ Motion ตาม README ก่อนส่ง 04 ใช้ turn_pivot จากเท้าที่ปักจริง ห้ามล็อก F162 หรือส่ง scuff ซ้ำ
