# 02 • P3-D.2 | รับระบบแสงและความลึกโดยรักษาภาษาเส้น F3

**เสนอให้ทดสอบบน BTS หนึ่งช่วงก่อนย้ายระบบ** รับกฎของแข็ง การบัง เงารูปร่างและฉากรอบทิศ คง P9 เบาะส้ม หมึก และตำแหน่งกล้อง P3-D ไว้เป็นตัวควบคุม ความต่างในภาพนี้รวมความต่างของฉาก เวลา และเลนส์ จึงใช้ชี้ปัญหา ไม่ใช้ตัดสินความเร็วหรือความสวยของ engine จากภาพคนละช็อต

![หลักฐานเปรียบเทียบ](comparison.jpg)

## หลักฐาน

- [P3-A dff77ea](../../../creative/environments/stage_25d_art/p3/README.md) เป็นภาพจัดองค์ประกอบ [P3-C 4f0c74b](../../../creative/environments/stage_25d_art/p3c/MATERIAL_QC.md) เป็นวัสดุและการศึกษาสี [P3-D 9f7ba8a](../../../creative/bts_visual_demo/REPORT.md) มีภาพ Stage จริง แถวบนตัดจาก contact_sheet.jpg ตามเลขเฟรมในช็อต และตรวจ [ภาพกระจก](../../../creative/bts_visual_demo/glass.jpg) ประกอบ
- [main 864b246](https://github.com/tjiravallop/What-if-Thailand/tree/864b246/.agents/skills/wit-stage-onescene) ตรวจ SKILL.md, references/lookdev_and_qa.md, engine/{toon_3d_core,hd2d_post,glb_loader}.js และ packs สามชุด แถวล่างใช้เดโมที่ checkout แยก รันออฟไลน์ Chromium SwiftShader 360 px กับ bundle F3 ท้องถิ่น ดู Mart 74/158, Soi 8/206/316 ผ่าน frameAt ของเดโมเอง ใช้ Tea ผ่าน onescene.py --stills-only เท่านั้น ผ่าน Gates 1–5 และ 7 รวม seek ซ้ำ ไม่ทดสอบ Gate 6 หรือยกผลไปอ้างกับ BTS
- ตรวจ PNG จริง 10 ภาพใน textures ของ Mart และ Soi เช่น cooler, snacks, wet_asphalt, shophouse_right และ taxi_side ภาพหน้าตู้ให้รายละเอียดแน่น แต่ขวดและชั้นติดภาพไม่มี parallax จึงใช้กับหน้าทึบระยะรองเท่านั้น ภาพรถด้านข้างไม่ใช่รถครบคัน pack_thai_mart มีโครงชั้น, pack_indoor_room ใช้ห้องปิดมีช่องมองออก, pack_bkk_street คุมแนวชั้นตึกและเสาคั่น

## ผลเทียบและคำตัดสิน

|แกน|หลักฐานและสิ่งที่เสนอ|
|---|---|
|Line Weight|SH01 เส้นเพดานหลายแนวเข้าหาหัว ลดเส้นซ้ำไกล ใช้ EdgesGeometry 28–35° คัดขอบเฉพาะรูปหลัก ค่านี้เป็นมุม ไม่ใช่ความหนาพิกเซล|
|Ink Color|ใช้ #0B1C29 ร่วมกัน คง P9 ตรวจ opacity .88 ของขอบใหม่บนพื้นมืดก่อนเพิ่มเส้น|
|Cel Shading|ลอง ramp 82/152/218/255 แบบ nearest เฉพาะ mesh ใหม่ สีเป็นขั้นของ tube และ cushion อาจโดนบีบซ้ำ|
|Material Detail|SH02 เห็นช่องฝาครอบ แต่ผนังช่วงกว้างยังเรียบ คง atlas เพิ่มรอยต่อเฉพาะจุดยึด ไม่เอาความแน่นหน้าร้าน Mart มาใส่ทุกแผง|
|Lighting|SH03 ฟ้าอุ่นแต่พื้นตู้ยังเย็นเกือบเท่าเดิม ให้แสงผ่านตามระยะเปิดบาน จำกัดไฟสร้างเงา|
|Atmospheric Depth|Soi 8 แยกสายไฟ เสา ชั้นตึกได้ SH04 ฟ้าเป็นแถบใหญ่ ใช้หมอกระยะกับ ring เมือง แยก silhouette ใกล้|
|Color Grading|ใช้สี P3-C ตามเวลา แยก grade/vignette ของ post ออกเพื่อทดสอบ ไม่ tint ซ้ำ DoF เป็น mask บน canvas ระวังหน้าหลุดชัด|
|Character Separation|Tea 186 อ่านหน้าได้ดีกว่า Soi 316 ที่เครื่องแบบจมเงา รักษาค่าผิว P9 และตรวจขาวดำก่อนลดแสง|
|Shadow|P3-D มีเงาใต้เท้าแบบวง ทดลอง silhouette shadow จาก key 1024² แบบ PCFSoft ลดวงเมื่อซ้อน ตรวจเท้าขยับ|
|Glass|คงกระจกแบบ blend ของ P3-C ห้ามใช้ cutoff ของคนกับบานใส ทดสอบราวทึบและสองชั้นกระจกทั้งสองทิศ|
|Background Density|Soi มีจังหวะสลับทึบกับช่องเปิด ส่วน SH01 พื้นกินพื้นที่มาก เพิ่มความต่างค่าวัสดุเฉพาะระยะใกล้|
|Bangkok Identity|ยืมตึกแถว เสาคั่น และถังน้ำดาดฟ้า เก็บแถบสัมผัสและ E5 ห้ามใช้ป้ายอโศกใน Tea แทนพร้อมพงษ์|
|360 World Enclosure|bts_stage.js ใช้แผ่นเมืองด้านข้างและกล่องไกล ยังไม่พิสูจน์รอบทิศ เพิ่ม dome, ring, rooftop และตรวจปลายตู้ทั้งสอง พร้อมผนังครบ เพดาน พื้นและวิวภายนอก|
|Visual Storytelling|SH02 f13 เสาบังคนชั่วคราว เก็บจังหวะเผยตัว f17 แล้วให้ประตู SH03 เปิดเผยเมือง ตัด lens effects ที่กลบมือหรือป้าย|

**ข้อขัดกันสำคัญ** stage_25d.js ใช้ alphaTest .001, depthWrite false ขณะที่ OneScene ใช้ .42 ทั้ง standee และ customDepthMaterial, depthTest/write true, renderOrder 3 ทดลองคู่กับฝนและผมเส้นบางก่อนรับ ห้ามเปลี่ยนทุก material พร้อมกัน glb_loader อ่าน baseColorFactor ใส่ MeshToonMaterial จึงอย่าคาดว่า PBR, alpha หรือแผนที่ใน GLB จะตามมาครบ

## [ทะเบียน](ASSET_COMPATIBILITY.json)

ตรวจไฟล์ด้วยการ decode เทียบขนาดและบันทึก SHA ทุกแถว รวมประวัติการตรวจภาพ P3-A และรัน check.py ของ C ซ้ำ การจัดกลุ่มเป็นข้อเสนอจากภาพและบทบาท ไม่ได้ทดลองวางทุกชิ้นใน OneScene

|กลุ่ม|A 239 ไฟล์|C 19 ID / 13 PNG|
|---|---:|---:|
|REUSE_AS_TEXTURE|1|15|
|REUSE_AS_DECAL|31|4|
|REUSE_AS_REFERENCE|42|0|
|NEEDS_GEOMETRY|69|0|
|NEEDS_GLB|89|0|
|REBUILD|7|0|

NEEDS_GLB เป็นข้อเสนอสำหรับชิ้นเด่นหลายมุม ใช้โมเดลเดียวต่อรถหนึ่งแบบข้ามไฟล์แต่ละมุม ไม่ใช่คำสั่งผลิต 89 โมเดล ใช้ mesh ธรรมดาได้เมื่อเหมาะสม RIGHTS_PENDING เป็นธงแยก 12 รายการ A และ 19 รายการ C ที่ต้นทางยังรอ สิทธิ์อีก 227 ต้องยืนยันก่อนเผยแพร่ ไม่มีการอนุมัติสิทธิ์เพิ่ม
