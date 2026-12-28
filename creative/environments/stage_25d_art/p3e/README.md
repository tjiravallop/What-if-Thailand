# 02 อาร์ต • P3-E.2.1 • รอ 00 ตรวจ
เป้าหมายคืออ่านจังหวะออกจากรถบนมือถือ รักษา F3 และ P9 ใช้ภายในเท่านั้น ฐาน P3-D 9f7ba8a อ้าง wit-reel-direction และ wit-stage-onescene/lookdev_and_qa จาก main 864b246

1. [03 เริ่มตรงนี้](HANDOFF_03.md) · [สัญญาวัสดุ](MATERIAL_CONTRACT.json) ข้อมูลเดิมพร้อมผูกตาม P3-D แยกช่องเสนอเพิ่มไว้ใน proposedOnly
2. [Prompt V2.1](MASTER_PROMPT_V2_1.md) · [แสงและเฟรมตรวจ](LIGHTING.md)
3. [ภาพเทียบ 4 คู่](BTS_MOCKUP.jpg) · [เปิด/ปิดแนวทาง](BTS_MOCKUP.html) ใช้ [contact sheet](../../../bts_visual_demo/contact_sheet.jpg) ตามพิกัดใน review.py ภาพขวาเป็น Mockup วาดประกอบเพื่อชี้ตำแหน่ง สีและความเข้มขยายเพื่ออ่านง่าย รอ 03 ตรวจ runtime และ 00 ตรวจ E.2
4. [ทะเบียน](REGISTRY.json) คงข้อมูลจาก a211032 docs/p3_unified/art/ASSET_COMPATIBILITY.json ไม่เปิดภาพต้นทางซ้ำ path อิงราก repo

|กลุ่ม|texture|decal|reference|geometry|GLB|rebuild|
|---|---:|---:|---:|---:|---:|---:|
|sources A 239|1|31|42|69|89|7|
|materialAssets C 19|15|4|0|0|0|0|

category คือแนวทางใช้เชิงเทคนิค REUSE_AS_* ใช้ตามชนิด NEEDS_* ต้องสร้างรูปทรงก่อน REBUILD ทำใหม่ ไม่แปลว่ามีโมเดลพร้อมโหลด ดู sourceStatus และ rightsFlag แยกกัน T09 ทั้ง 12 รายการและ C ทั้ง 19 รอตรวจสิทธิ์ ห้ามเผยแพร่หรือใช้เป็น input ภายนอก อีก 227 ตรวจสิทธิ์ก่อนออกงาน แม้ sourceStatus เป็น OWNER_APPROVED

A มี 239 path และ 238 SHA ตาม audit ใช้เนื้อหาเดียวกันที่ T34.near และ prop_t34_rolling_shutter เก็บทั้งสอง ID ตามบริบท C มี 13 path โดย panel และ metal แบ่ง atlas หน้าละ 4 rect ที่เหลือ 11 ภาพเดี่ยว ห้ามตัดแถวซ้ำด้วย path

ตรวจจากราก repo ด้วย Python 3.10+ และ Git
```sh
python3 creative/environments/stage_25d_art/p3e/verify.py
```
เทียบ source path กับ Git tree และ P3-A โดยไม่ hash ภาพ A ซ้ำ ตรวจ SHA และขนาดจริงของ C, atlas UV, maxMap, bindings และจำนวนต่อช็อต ไม่วัด runtime
