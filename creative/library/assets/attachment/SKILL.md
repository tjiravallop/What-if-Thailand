---
name: wit-prop-attachment
description: เลือกและผูกพร็อพเดิมกับ P9 สำหรับ 03 และ OneScene ภายในโครงการ
---

1. ตรวจคู่ตัวละครและชุดตาม ../cast_collision_rules.json ใช้ pair ครบ ห้ามเดาจากเลขอย่างเดียว
2. หา prop ใน catalog.json ย้อน source ไป ../assets.jsonl หรือ P9 เลือก Motion ที่มีอยู่ ตรวจสิทธิ์ต้นทางทุกครั้ง คง internalOnly และ VERIFY_BEFORE_RELEASE
3. ใช้ example.json เป็นต้นแบบ เลือก anchor ตามฝั่งกายวิภาค ตรวจ schema.json และลำดับตาม CONTRACT.md แยก track ต่อพร็อพ
4. ตรวจทุกเฟรมก่อนอนุมัติ หากมือเอื้อมไม่ถึงหรือขาดท่าปล่อย ให้แจ้ง MISSING พร้อม pair มุม และเฟรมแก่ 03 ห้ามสร้าง Motion หรือดึงแขนชดเชย
5. ตรวจขอบหน้า แนวลำตัว การซ้อนมือและสายกระเป๋าที่ 1× และ 0.5× ใช้ QA.md เป็นขอบเขตหลักฐาน ห้ามใช้ผลทดลองแทนการอนุมัติ EP
