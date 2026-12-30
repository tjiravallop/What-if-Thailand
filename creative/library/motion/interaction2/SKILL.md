---
name: wit-interaction-phase2
description: เลือก Anchor จริงและทดสอบการเดินหลบ ฝูงชน สายตา และเสียงรายคนสำหรับ OneScene
---

# Interaction 2

1. ค้นทะเบียนด้วย ../find.py และดู ../interaction/recipes.json ก่อน ใช้ฐาน I07–08 สำหรับการติดต่อ และ f3.walk, f3.run, f3.idleBreath สำหรับการเดินบนพื้นราบ
2. ตรวจ git show bf933d1:creative/library/assets/attachment/CONTRACT.md และ catalog.json ของ 02 ใช้ prop.cjs เมื่อมีมือ ไหล่ และ asset จริง หากขาดให้รายงาน FIXTURE ใช้จุดอ้างอิงแยก ห้ามแทน anchor ด้วยพิกัดโลกโดยตรง
3. เลือก layout(mode,n,seed) ใน flow.cjs ปรับพิกัดเริ่ม x,z และทิศหน่วย dx,dz เป็นเมตรก่อนเรียก plan(input,frames,listener,surface) ใน gait.cjs กำหนด radius จากขนาดคนเมื่อทราบจริง ตรวจ metrics ทุกครั้งที่เปลี่ยน seed วงทับหรือคนหยุดค้างให้ปรับคิวและทดสอบใหม่
4. ใช้ draw(track,index,context) ที่เฟรมจำนวนเต็มบน canvas 768² ใช้ history[frame] วางโลก จุดวาดใช้สะโพกกลางภาพ ระดับพื้น y=620 การวาดเป็นตัวอย่าง P9 ด้านข้าง ทดสอบระยะเท้าและการบังซ้ำในกล้องจริง
5. ใช้ gaze(body,actor,startFrame,eye,target,facing,project,extent,blink) แกนโลก +Y ขึ้น yaw องศา project คืนพิกเซลจอ +Y ลง extent คือจำนวนพิกเซลจากตาถึงขอบช่วงมองแต่ละแกน ส่ง body และ expression แยกตามผู้รับ
6. ส่ง Events ให้ 04 โดยเลือก scene กับ actor คู่กัน เฟรมรวมแยกแต่ละคลิป ส่วน anchors.json ใช้ shot เริ่ม 0 และ frame ท้องถิ่นต้นฉบับ 0–95 owner เป็นผู้ถือโทรศัพท์เท่านั้น I08 ไม่มีโทรศัพท์ ตรวจ contract.schema.json ก่อนส่ง

## ทดสอบจากโฟลเดอร์นี้

ใช้ F3 และ dependency ตาม README หลัก ต้องมี Git objects ของ assets bf933d1 และ expression 3ee4ab8 ในเครื่อง

- node regression.cjs ทดสอบเส้นทาง การทำซ้ำและสายตา
- node prop.cjs ทดสอบจุดติดต่อโดยไม่เรนเดอร์
- node bench.cjs /tmp/interaction-bench.json วัดใหม่และทดสอบ seek
- node preview.cjs DIR และ node prop.cjs DIR สร้างคลิปกับหลักฐานในโฟลเดอร์ว่างเดียวกัน
- python -B check_contract.py DIR AUDIO_DIR ใช้ไดเรกทอรีอ่านอย่างเดียวของ 04 ที่มี motion_audio_selector.py และ CATALOG.json
