# 03 มูฟ • P3-C.1

เริ่มจาก [manifest](MATERIAL_MANIFEST.json) บนแกนและระยะ [P3-A](../p3/ENGINE_HANDOFF.md) ใช้ assets ตาม assetId แล้วตรวจ compatibleKitIds ก่อนโหลด path เทียบโฟลเดอร์ p3c แคชตาม SHA ของไฟล์ ไม่สร้าง texture แยกต่อช่อง atlas

|Kit|ชิ้นที่ใช้|
|---|---|
|shell, ceiling, gangway|ivory ส่วนเรียบใช้สี #E1DFD2 แทรก hatch เฉพาะจุดเปิดซ่อมและ vent บนเพดาน|
|rubber, bench|rubber ต่อเมตรตาม X/Z และ cushion ต่อที่นั่ง .46 ม. ใช้สีรองบนฐาน|
|window, slider|pane ในช่องจริง seal รอบขอบตามแนวยาว V, ivory ในรถ body เฉพาะด้านนอก จัดแถบสีต่อกัน|
|rail, grip, sill|tube รอบแกน U, grip_ribs เฉพาะด้าม, sill_ribs ให้ร่องขนาน Z|
|deck, stairs, tactile|paving 1.2 ม. ต่อสองแผ่นพลิก UV ตามพื้น ใช้ stud เตือนและ guide นำทางแนว V ตาม Z|
|canopy, barrier|post, vent เฉพาะหลังคา ใช้ pane กับขอบ post ที่บานครึ่งสูง|
|route, wayfinding, light|blank เติมข้อมูลแยกภายหลัง ปรับความกว้างด้วยการยืดเฉพาะส่วนกลาง diffuser ด้านยาว U|
|city, spill|sukhumvit ระนาบไกล ไม่วนซ้ำ สีท้องฟ้าพื้น #CCD4D6 เปลี่ยนได้ก่อนกรองภาพ spill_mask ปรับตามแสงที่ช่องเปิด|

ใช้ unlit, sRGB, สีคูณเริ่มขาว, flipY=true, local UV ล่างซ้าย ใช้ uvOffset + uvScale × localUV กับ atlas ผ่าน UV ของ mesh ระวังอย่าแก้ offset บน texture ร่วม atlasRect เป็นพิกเซลจากบนซ้าย ไม่รวมปลายขวาล่าง clamp, LinearFilter และปิด mip ทั้งสอง atlas ส่วนแผ่นเดี่ยวใช้ mip ได้ R=repeat C=clamp ตาม U,V ให้หารระยะเมตรด้วย physicalTileM เฉพาะแกน R แกน C ใช้ 0..1 ต่อชิ้น

mask ใช้ alphaTest .45 เขียน depth, straight ใช้ normal blend ไม่ premultiply ซ้ำ depthWrite=false เรียงกระจกตามกล้อง คูณ alpha ด้วย opacity ครั้งเดียว ไม่มีป้ายตัวอักษรฝัง ใช้ fallbackColor เมื่อบล็อกกิงเท่านั้น

[สี](materials/colors.json) เป็นแนวทางภาพแยกจาก base map ใช้แสงโลกทิศเดียวกันทั้งสองฝั่งประตู ห้ามซ้อน grade กับ tint ที่มีอยู่ ทดสอบตัดจาก E4 17:45 ไป E5 17:50 และค้างถึง 17:55 ตรวจรอยต่อ UV และความชัดเมื่อหันกลับก่อนล็อกงานจริง
