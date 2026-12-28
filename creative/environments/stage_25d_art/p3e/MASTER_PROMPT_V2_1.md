# Master Prompt V2.1 · ภาคเสริมกล้องเคลื่อนที่
ใช้ [V2](../p3/MASTER_PROMPT_V2.md) และ negative เดิม เลือก A/J สำหรับจัดภาพ B/C ผิว D/E/H ชิ้นส่วน F เมือง G mask I ตรวจหลายมุม เติมค่าตัวอย่างในวงเล็บปีกกาได้โดยตรง บันทึก seed, model, adapter, SHA และสิทธิ์เรฟต่อชุด ใช้เฉพาะเรฟที่อนุมัติ ห้ามนำ T09 หรือวัสดุรอตรวจเข้าเครื่องมือภายนอก

**Prefix** Signal Studio F3 Thai graphic novel, Bangkok elevated transit, selective #0B1C29 ink, matte finish, three to four graphic values, quiet behind P9, clear exit silhouette at 270×480. Metres, +Y up, train −Z. Preserve P9 skin and wardrobe with one grade only.

**Negative ร่วม** Photorealism, noisy gradients, fake Thai, logos, watermark, baked direction or cast shadow, duplicated tint, floating cards, mirrored hardware, missing rear faces, luminous daytime windows. ต่อท้าย Exclude เมื่อไม่มีช่อง negative

### Geometry · กล้องเดินผ่าน
Build a solid {slider} doorway around the measured opening in {SH03}, retain a recessed track, raised seal, separate moving leaves and an exterior pocket. Show {front, side, reverse} with matching sill.
- Negative เพิ่ม painted gap, false thickness, fused leaves
- ส่งแบบ orthographic 3 × 1024² px และ mesh หน่วยเมตรตามช่องจริงใน P3-D แยก pivot บาน ตรวจช่องปิดสนิทและกล้องลอดเมื่อเปิด ไม่มีหน้าโหว่จาก SH04

### Texture · มุมก้มเห็นพื้น
Orthographic seamless {blue grey rubber} albedo, {1 × 1 m}, sparse low contrast flecks, repeat {U,V}, flat neutral illumination.
- Negative เพิ่ม perspective, tile border, specular stripe, vignette
- ส่ง RGB sRGB 1024² px ไม่เกิน maxMap ของ rubber ตรวจต่อ 3×3 ระยะจริงและ mip ขณะ dolly เส้นต้องไม่วิ่ง

### Decal · อ่านป้ายระหว่างเคลื่อน
Front-on {E5 lightbox} blank face, {front} mounting margins, {8 px} RGB bleed, reserve editable station code layer.
- Negative เพิ่ม baked text, checkerboard, white fringe
- ส่ง straight RGBA sRGB 1024×256 px สำหรับ wayfinding ทดสอบบนพื้นขาว/ดำและ solid เอียง 45° ตรวจ z-fighting เติม E5 แยกหลังจัดวาง

### GLB · วัตถุเห็นรอบด้าน
Model a {Bangkok taxi} at {4.5 m} length with solid wheels, underside and rear, origin {tyre contact centre}, separate door and local hinge anchor. Preserve this rig for macro.
- Negative เพิ่ม billboard wheels, world-space hinge, close-up swap
- ส่ง binary glTF 2.0 เป้า ≤2 MB, chunks align 4 bytes, baseColorFactor ตรวจ parse ด้วย loader, สเกล, เงาร่าง 8 ด้านและ macro อ่าน anchor หลัง updateMatrixWorld(true) ขนาดนี้เป็นตัวอย่าง

### ภาพประกอบ 360° · มองย้อน
Illustrate a continuous {E5} world at {17:50}, {8 azimuths}, clear exit axis, aligned shop floors, concrete bay dividers, roof tanks, viaduct and a quiet horizon.
- Negative เพิ่ม panorama seam, flat street wall, stepped window rows, doubled sun
- ส่งแบบ equirectangular 4096×2048 px สำหรับอ้างอิงและ facade 512×1024 px แยก sky สร้าง dome กับวงตึกจริงตาม LIGHTING ตรวจรอยต่อ 0/360°, pitch และ parallax ทั้งสองฝั่ง

ภาพแบบใช้กำหนดงานเท่านั้น Geometry/GLB ต้องสร้างและตรวจชิ้นจริง จำกัด standee เฉพาะคนและ insert เฉพาะกราฟิก เช่น UI หรือแผนที่
