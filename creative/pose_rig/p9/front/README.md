# P9 Front R4 · ผ่านแล้ว

เพิ่มหน้าตรงสำหรับคน 90 หัวจากภาพ R3 ที่เจ้าของอนุมัติ ใช้ ImageGen เปลี่ยนอารมณ์ตามคลัง P5 แล้วจัดตำแหน่งกรอบหัวตาม R3 รวม 720 ภาพใหม่ ส่วน worry ใช้ภาพ R3 เดิม มี 810 แบบสำหรับคน 260 คู่ชุด ซอมบี้ 30 หัวใช้ infected ตามเดิม

- ชื่อไฟล์ `<face>-<กลุ่ม>.webp` เรียงซ้ายไปขวา 6 คอลัมน์ 5 แถว ช่องละ 224 × 224 พิกเซล กึ่งกลาง x = 112 คาง y = 217
- กลุ่ม 0 เรียง 01A, 01B ถึง 15B กลุ่ม 1 เรียง 16A ถึง 30B กลุ่ม 2 เรียง C01–10 แล้ว T01–20 ให้ตรงกับ F3Wardrobe.heads
- แก้เฉพาะช่องของอารมณ์ที่ต้องการ คงกรอบและจุดยึดเดิม รัน `node creative/pose_rig/build.mjs` จากราก repo แล้วตรวจตาม [คู่มือสีหน้า](../../../../.agents/skills/wit-production/references/p9.md)
- ภาพแต่ละอารมณ์เป็นคีย์แยก ตรวจความต่อเนื่องของทรงผม เครื่องประดับและแว่นเวลาตัดสลับ โดยเฉพาะช็อตใกล้

## เทียบหน้าตรงทั้ง 9 อารมณ์

แต่ละภาพมี 6 รหัส เรียงอารมณ์ตาม P5

- [01A ถึง 03B](review/front-01.jpg)
- [04A ถึง 06B](review/front-02.jpg)
- [07A ถึง 09B](review/front-03.jpg)
- [10A ถึง 12B](review/front-04.jpg)
- [13A ถึง 15B](review/front-05.jpg)
- [16A ถึง 18B](review/front-06.jpg)
- [19A ถึง 21B](review/front-07.jpg)
- [22A ถึง 24B](review/front-08.jpg)
- [25A ถึง 27B](review/front-09.jpg)
- [28A ถึง 30B](review/front-10.jpg)
- [C01 ถึง C06](review/front-11.jpg)
- [C07 ถึง T02](review/front-12.jpg)
- [T03 ถึง T08](review/front-13.jpg)
- [T09 ถึง T14](review/front-14.jpg)
- [T15 ถึง T20](review/front-15.jpg)
