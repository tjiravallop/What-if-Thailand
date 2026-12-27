# 03 มูฟ • ข้อตกลงประกอบ BTS

[Spec](../../../../docs/STAGE_25D_SPEC.md) · [Stage](../../../../.agents/skills/wit-production/scripts/stage_25d.js) · [ชุดชิ้นส่วน](ASSET_AUDIT.json) · [วัสดุ](MATERIAL_LIBRARY.json)

ตรวจฐาน 9fd0698 ด้วย validate_stage_25d.py --capabilities ได้ corridor_v1, P9, idle/look/lookBack/walk/run/sprint, human waypoints walk/run, props=false ตัว Stage เรียก corridor() โดยตรง ไม่มี loader สำหรับ kits หรือ BTS ข้อมูลนี้เป็นแบบส่งต่อ ยังไม่ใช่ shot JSON ที่ validator รับ เก็บ corridor เดิมเป็น regression fixture

## ระบบพิกัดและการโหลด

1 หน่วย = 1 ม. +Y ขึ้น มองตามรถ −Z ขวา +X รถและชานใช้ root กลางทางเดินตรงคู่ประตู (0,0,0) พื้นบน y=0 หมุนทั้ง root พร้อมกันหากเปลี่ยนทิศ ล็อกโลกเมื่อกลับกล้อง ซ้าย/ขวาตามคนในรถหัน +X ขนาด whd_m ใน kits คือกว้างตามหน้าชิ้น สูง ลึก ตัวอย่างเบาะกว้างตาม Z, canopy ใช้ขนาดเสา และ rail ใช้ขนาดเสาหลัก แผ่น plane หนาศูนย์ใช้ offset กัน z-fight จุดต่อดู snap และแบบ A/B/C ซึ่งระบุส่วนขยาย

ค้น files ตาม id เพื่ออ่าน path จากราก repo เฉพาะตอนใช้ภาพล็อกมุม สำหรับงานใหม่หา kits ตาม id แล้ว lookup material จาก materials ของ MATERIAL_LIBRARY ค่า maxMap คือเพดานด้านยาวต่อชิ้น เลือกต่ำกว่าหรือเท่ากับขนาดที่มี ไม่โหลดไฟล์ใน source อัตโนมัติ ชื่อเหล่านั้นใช้เทียบทรง ตรวจสิทธิ์ก่อนนำเข้า ไม่ pack ภาพเข้า Skill

|ลำดับเชิงพื้นที่|วิธีและต้นทุน|
|---|---|
|SKY / FAR|sky_parallax ตามอากาศ หลังสุด city แผ่นขนานโลกหลังช่องหน้าต่าง เคลื่อนต่างระยะ ประหยัด mesh แต่เสี่ยงเห็นขอบเมื่อหันแรง จำกัดการแพนและสลับด้านตามช็อต|
|Architecture|shell, gangway, deck, canopy, stairs เป็น mesh ตัดช่องจริง ใช้ depth buffer คุม reverse วางเสาเฉพาะจุดรับแรง|
|Floor / Ceiling / Wall|rubber, tactile เป็น repeat UV ไร้มุมกล้อง ไม่มีเงาถาวร ceiling, light, window, sill ใช้ขอบมีความหนา reuse geometry ต่อช่วง ลด draw calls ด้วย instance|
|Midground|bench สันโค้งและฐานเป็น mesh, route และ wayfinding เป็นป้ายแบนเปลี่ยนข้อความได้ เผื่อระยะใกล้ ไม่ bake UI|
|Interactive|slider, barrier และ grip ใช้ local pivot แยกชนิด rail เป็น geometry แม้นิ่ง เพราะมือและหน้าอาจข้ามไปอีกด้าน|
|Actor Space|P9 standee ล็อกเท้าและความสูง ตรวจ ground กับทางเดิน ลำตัวเป็น capsule สมมติ ไม่ใช้ billboard เดียวแก้ปัญหาราวคั่นมือกับตัว|
|Near / Occlusion|ทึบเขียน depth ก่อน วงกบและเสาที่ผ่านคนใช้ geometry เท่านั้น mask แบนใช้กับคัตล็อกมุม ประเมิน endpoint ก่อนใช้|
|Atmosphere / FX|ใช้ fog ตามระยะ ชิ้น spill ผูกกับช่องและทิศแดด ปิดเมื่อตัดแสง แยกกระจกหน้า/หลังเรียงไกลไปใกล้ ทดสอบกรณีสลับฝั่ง|

P9 ใน Stage ปัจจุบัน transparent และ depthWrite=false การเรียงกระจกต้องแยกคนหน้า/หลังตามกล้อง ทดสอบ SEAM ระหว่างนิ้วกับราวเป็นกรณีพิเศษ ถ้าแยกลำดับไม่ได้ให้ใช้คัตแทรก แยก mask รูจับจาก alpha กระจก Source straight alpha ขยาย RGB ในขอบโปร่ง 8 px (2K ใช้ 16) ไม่ขยาย opacity ตรวจทั้ง matte ขาว/ดำและ mip 25% ให้ premultiply เพียงครั้งเดียวตามเส้นทางอัปโหลด

## งบเสนอสำหรับ SwiftShader CPU

RGBA8 รวม mip เต็ม ≈ W×H×4×4/3 ไบต์ 512² = 1.33 MiB, 1024² = 5.33, 2048×1024 = 10.67 วัสดุ 12 ชุดตาม JSON หนึ่งสำเนารวม 33.33 MiB ตั้งเพดาน environment 48 MiB ต่อช็อต รวม sky ที่ย่อลง 2048×1024 แล้วประมาณ 44 MiB ห้ามโหลด plate เต็มหลายใบพร้อมวัสดุทั้งชุด แผ่นสีเรียบใช้ uniform ก่อน texture

P9 canvas 1024² ไม่มี mip ประมาณ 4 MiB/คนต่อ texture สองคนเพิ่ม 8 MiB ภาพสี 1080×1920 อีก 7.91 MiB ต่อ buffer ยังไม่รวม depth, MSAA, JS heap, decoded source, canvas ซ้ำและ cache ของ CPU ตัวเลขไม่ใช่ peak RSS จำกัด transparent เต็มจอไม่เกิน 2 ชั้นเป็นเป้าทดลอง เริ่มที่ 540×960 เทียบ 1080×1920 จดเวลาเฟรมกลางและ p95, RSS และ draw calls ก่อนเพิ่มรายละเอียด ปล่อย resource เมื่อจบช็อต เก็บเฉพาะ material ที่ใช้ต่อ ไม่ได้ benchmark รอบนี้

## ขั้นทดลองถัดไป

03 เริ่มผังและตรวจช่องแบบไม่ใช้ texture ได้เมื่อเปิดงานพัฒนา เลือก 3 ช่วง ตั้งกล้องตัวอย่าง eye (0,1.52,4.2) ไป (0,1.40,0) FOVy 48°, เฉียง (.20,1.48,3.2) ไป (−.48,1.32,0) 42°, ข้ามประตู (−.92,1.40,0) ไป (2.6,1.22,0) 62° มุมสุดท้ายเน้นกรอบข้าง อาจครอปขอบช่อง ใช้ 64° หากจำเป็น ตรวจระยะจากผิวกล้องถึงของแข็ง ≥.18 ม. ตลอดเส้นทาง ไม่ใช้ near clip เป็นตัวหลบเสา ทดสอบด้านกลับจาก (3.2,1.40,0) มองกลับ −X

ตรวจคู่ empty/P9, แรงบังเสา, หัวไม่ชน, ขาไม่ลอย, ไม่มี gap สีพื้นหลัง, ป้ายกลับถูกด้าน, ไม่มีมือทะลุ และตรวจ T17 ตัด T09 และ E4→E5 ด้วย scale เดียวกัน ต้องขยาย runtime/validator และทดสอบแยกก่อนเปิดใช้ BTS ห้ามเรียกชื่อ preset เหล่านี้ในตอนจริงตอนนี้
