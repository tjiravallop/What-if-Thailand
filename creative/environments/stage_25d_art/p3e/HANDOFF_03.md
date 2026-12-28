# 02 → 03 • P3-E.2.1 • ภายในเท่านั้น
ใช้ [สัญญา](MATERIAL_CONTRACT.json) เป็นข้อมูลอ้างอิงสำหรับ loader P3-D 9f7ba8a ไฟล์ที่โหลดจริงยังเป็น [P3-C.1](../p3c/MATERIAL_MANIFEST.json) ทุก path และ provenance อิงโฟลเดอร์ p3c ตรวจ SHA-256 ก่อน decode/cache ใช้หน้า PNG ร่วมตาม SHA

1. กรอง bindings ตาม shots แล้วใช้ (kitId, part, assetId) ตรวจ materialId และ compatibleKitIds ด้วย เช่น shell/pocket ใช้ทั้ง body และ ivory เก็บทั้งคู่ตามด้านเดิม ห้ามทับกันด้วย key สองช่องหรือ panel อย่างเดียว ดู [แถวต้นทาง](../../../bts_visual_demo/BINDINGS.md)
2. maxMap เป็นเพดานด้านยาว px ต่อ kit มี 20 kits แต่ใช้งานจริง 19 kits ใน 39 แถว (stairs ไม่มี binding) SH01/02 = 38 แถว 18 assets 12 หน้า และ SH03/04 = 39/19/13 ตรวจ missing/fallback เป็นศูนย์ fallbackColor สำหรับ blocking เท่านั้น
3. unlit sRGB, tint #FFFFFF, +Y ขึ้น รถไป −Z, flipY=true. UV ล่างซ้าย R = ระยะเมตร / physicalTileM รายแกน C = clamp 0..1 แล้วใช้ uvOffset + localUV × uvScale บน mesh เท่านั้น atlasRect = [ซ้าย,บน,ขวา,ล่าง) px ต้นทางบนซ้าย ขอบ RGB 8 px, linear min/mag ปิด mip และ repeat ทั้งสอง atlas ส่วน PNG เดี่ยวใช้ mip ได้
4. opaque เขียน depth, blank mask cutoff 0.45 เขียน depth, pane 0.14 กับ spill_mask 0.10 ใช้ straight alpha × opacity ครั้งเดียว normal blend ไม่ premultiply ซ้ำ ปิด depthWrite เปิด depthTest เรียงโปร่งใสไกลไปใกล้ใหม่ทุกกล้อง
5. proposedOnly ไม่มีไฟล์ให้โหลด ห้ามร้องขอ map เพิ่ม ทดลอง [แสง](LIGHTING.md) ทีละอย่าง แล้วส่ง 00 ภาพ A/B พร้อมเฟรมและค่าใช้จ่ายจริง ยังรอตรวจ runtime และสิทธิ์
