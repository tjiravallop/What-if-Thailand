# V2.1 • ข้อเสนอเสริม OneScene

คง [V2](../../../creative/environments/stage_25d_art/p3/MASTER_PROMPT_V2.md) และ negative เดิม ใช้ A/J เป็นแบบจัดภาพ B/C เป็นผิวและรอยต่อ D/E/H เป็นเรฟทรงหรือ decal บนชิ้นทึบ F เป็นแบบวางเมือง G เป็น mask และ I ยืนยันรูปหลายมุม เฉพาะตัวละครใช้ standee ส่วน 2d_insert จำกัด UI เอกสารหรือแผนที่

**Prefix** Signal Studio TRUE F3 Thai graphic novel, selective #0B1C29 contours, matte surfaces, controlled four-band value hierarchy, quiet behind P9. Preserve physical scale in metres and the approved camera envelope.

**Exclude** baked perspective on surfaces, fake Thai lettering, watermarks, real logos, baked directional light, floating cutouts, mirrored asymmetric details, missing backs, permanently glowing daytime windows.

|ชนิด / ตัวแปร|ตัวอย่าง brief ต่อท้าย prefix|ข้อส่งออกและ QC|
|---|---|---|
|Geometry texture · finish, pitch, size|Orthographic blue-grey rubber albedo, one metre square, sparse flecks, continuous across both axes.|sRGB RGB 1024² ตาม maxMap ทดสอบ 3×3 และ mip ห้ามวาดขอบ perspective|
|Decal · host, side, gutter|Blank station sign face for the platform lightbox, front only, retain fastener margins, editable copy layer.|RGBA straight 1024×256 ขยาย RGB 8 px รอบขอบ ตรวจ matte และติดหน้า solid มีความหนา ไม่ลอยหรือกะพริบ|
|GLB · scale, pivot, anchors|Model one Bangkok taxi with solid wheels, rear, underside and separate doors. Ground at tyre contact. Specify hinge markers and matched front, side and rear elevations.|งานโมเดลจริง binary glTF 2.0 ≤2 MB ตามสูตร demo, chunks 4-byte aligned ใช้ baseColorFactor ตรวจ parse, pivot, silhouette 8 มุม และ macro ด้วยชิ้นเดิม ระบุ anchor normalized local อ่าน world หลัง updateMatrixWorld|
|360 · ring, bays, time|Enclose E5 at 17:50 with skydome, continuous skyline ring, aligned shop floors, bay dividers and varied roofs. Keep an open readable exit axis.|ส่ง layout กับ mesh, แผ่นผิว facade แยกจาก sky ตรวจกลับกล้อง เหนือหลังคา ใต้กันสาด และมองจากในรถออกทุกช่อง|

คำสั่งภาพให้ได้เพียงแบบอ้างอิงหรือผิว ต้องขึ้นโมเดลและตรวจด้วย loader จริงต่างหาก กำหนด f3signal เฉพาะ adapter ที่รองรับ คุม seed ต่อชุด เก็บ source SHA และหลักฐานสิทธิ์ ไม่ส่ง T09 หรือไฟล์รอสิทธิ์ออกไป
