# P3-C • Material QC

ฐาน dff77ea ผ่าน Architecture Review ชุดนี้รอตรวจภาพและสิทธิ์ [ส่งต่อ 03](HANDOFF_03.md) · [ที่มา](LICENSE_STATUS.md)

- 12 Material ID ครบ 20 kits มี 19 Asset ID ใน 11 PNG เดี่ยวและ atlas 2 หน้า ขนาดไม่เกิน maxMap ทุกคู่ รวม decoded RGBA8 หนึ่งสำเนา 18.875 MiB ประมาณ 24.75 MiB เมื่อเผื่อ mip 4/3 สำหรับภาพเดี่ยว ไม่รวม P9, framebuffer, สำเนา CPU หรือค่า RSS จริง
- ตรวจด้วย python materials/check.py ผ่าน SHA, path, ขนาด, sRGB, alpha mask, RGB ขอบโปร่ง, gutter 8 px และค่าพิกเซลขอบตรงกันทุกแกน R ภาพทดสอบ grip_ribs ใช้ซ้ำเฉพาะแนวตั้ง แกนนอนเป็น clamp
- สร้างซ้ำด้วย python materials/build.py ในโฟลเดอร์ปลายทางว่าง โดยส่ง path เป็น argument แรก (Pillow 13.0.0, NumPy 2.3.5) manifest รวม SHA ตรงกัน
- [Swatches](preview/swatches.jpg) ใช้สี P3-A · [Contact](preview/contact.jpg) แสดงเนื้อ UV · [Repeat](preview/repeat.jpg) ตรวจ 3×3
- ภาพต่อไปเป็น mockup 2D แยกจาก PNG จริง แสงและเงาในภาพเทียบไม่มีใน base map [ก่อนและหลัง](preview/before_after.jpg) · [สามเวลา](preview/timeline.jpg) · [ตู้](preview/interior.jpg) · [ประตู](preview/door.jpg) · [ชาน](preview/platform.jpg)
- [P9 สีและเทา](preview/p9.jpg) อ่านสองคนแยกกันได้ เสื้อเข้มลดความเด่นหน้าแนวกระจกมืด ควรหลีกเสาทับแนวหัวและตรวจแสงคั่นขอบอีกครั้งบนกล้องจริง ยังไม่ตรวจการเคลื่อนกล้อง การกรองบน SwiftShader หรือสเกลใน Geometry ของ 03
