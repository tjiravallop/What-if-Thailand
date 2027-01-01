# CMU walk → Rig F • ทดลองภายใน

ใช้ WORK เดียวกับ EP001 ตามคู่มือ boards ใช้ Python 3.12, SciPy, NumPy, Playwright, Chromium และ FFmpeg

    python -m unittest test_pilot
    python pilot.py /path/to/02_01.bvh /tmp/wit-walk

ใช้โฟลเดอร์ผลลัพธ์แยกที่เขียนทับได้เท่านั้น ผลคือ samples.json (ข้อต่อ 3D หลังคำนวณลำดับการหมุนและแปลงเวลา) และ walk.mp4 ไม่มีเสียง เปรียบเทียบโครงต้นทางกับ 02/02A ที่ 65° และมุมหน้า ใช้ rig_guard ตรวจชุดไฟล์เดิมก่อนวาด

ต้นทาง [CMU 02_01](https://github.com/una-dinosauria/cmu-mocap/blob/master/data/002/02_01.bvh) แปลงโดย Bruce Hahne [READMEFIRST](https://github.com/una-dinosauria/cmu-mocap/blob/master/READMEFIRST.txt) SHA256 cf56db43157acc3d200b3d4215523f54d354a8926bea67e1f6c8031bd335ba7e ไม่รวมไฟล์ BVH ใน Git

The data used in this project was obtained from mocap.cs.cmu.edu. The database was created with funding from NSF EIA-0196217.

ขอบเขตเฉพาะไฟล์ CMU 2010 ที่มีเฟรมตั้งต้น T-pose โครงสร้าง Joint แบบตัวอย่าง แกน Y ขึ้น เดินไปทาง +Z ใช้ท่ายืนนิ่งเป็นฐานและกำหนดทิศแขนขาจาก BVH ตามความยาวกระดูกของตัวละคร ปรับการเหวี่ยงขาด้านข้างสำหรับรองเท้าการ์ตูน สะโพกอยู่กับที่ตามแกนเดิน คงการส่ายด้านข้างเล็กน้อย ยังไม่แก้เท้าไถลด้วย IK และยังไม่ส่งต่อเข้า Terrain หรือไทม์ไลน์ EP001

## รอบตรวจ 2 • มือและเอว

- ต้องมี LeftHandIndex1 และ RightHandIndex1 ในไฟล์ BVH ชุดนี้ FingerBase มี OFFSET 0 จึงใช้แนว Hand → HandIndex1 กำหนดทิศฝ่ามือ จำกัดมุมเบี่ยงเบนจากท่อนแขนไม่เกิน 0.48 เรเดียน
- ใช้ช่อง p.palm ของ P9 กับ relaxedHand สำหรับมือเปล่าเฉพาะคลิปทดลอง ความงอนิ้วเป็นการประมาณจากแนวมือ ไม่ใช่ข้อมูลบันทึกนิ้วแยก ห้ามใช้แทนมือจับของ ท่า grip ของ F3Hands มีช่องว่างสำหรับพร็อพจึงไม่เลือกใช้ในการเดินครั้งนี้
- จัดความลึกของต้นขาให้ต่ำกว่าชั้นลำตัวก่อน P9.drawPart ตรวจว่าฝ่ามือวาดครบสองข้างและชั้นขาอยู่หลังเอวทุกเฟรมทั้งสองมุม เฉพาะการเดินในห้องทดลอง ยังไม่ส่งกลับไปเปลี่ยน Rig กลาง
