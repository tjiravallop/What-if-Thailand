# P3-D.1 · ข้อเสนอให้ 00 ต้นตัดสินใจ

**เสนอ A คง Stage 2.5D เป็นแกนผลิต แล้วเลือกใช้ GLB, FX และกล้องจาก OneScene ทีละความสามารถ** ให้ Studio คุมเวลา การจัดงาน Cache เสียง ซับ และผลตรวจต่อไป รอ 00 ตัดสินใจก่อนเริ่ม Production Integration

[ตารางเทียบ 23 ระบบ](COMPATIBILITY_MATRIX.md) · [ทางเลือก](ARCHITECTURE_OPTIONS.md) · [แผนย้าย](MIGRATION_PLAN.md) · [ภาพและผลทดลอง](TECHNICAL_SPIKE_REPORT.md)

| แหล่ง | SHA ที่ตรวจตรงกับ origin |
|---|---|
| main | 864b2462ae870dabcb611c5d63c72c96c6e523b0 |
| work | 9fd06980f05d78022f3402a4f2a7d7a7825cdffc |
| wit/p3/bts-integration | 9f7ba8a9dbc712c0e1f2295b8276ebf165027468 |

สาขาทดลองเริ่มจาก P3-D ซึ่งรวม work อยู่แล้ว ตรวจ diff แล้วนำเข้าเฉพาะ 58 ไฟล์ใหม่จาก main ใน [Skill](../../.agents/skills/wit-stage-onescene/) และ [Demo](../../creative/stage_onescene_demo/) ตรงตามต้นทางที่ commit 871e8d4 เก็บไฟล์ P3-D ครบ เอกสารทะเบียนทีมเพิ่มสถานะรอบนี้เท่านั้น สิทธิ์วัสดุ P3-C ยังรอตรวจ ใช้ภายใน

## สิ่งที่กระทบการตัดสินใจ

1. **โหลดฉากได้ แต่ยังส่งเข้าตอนจริงไม่ได้** [onescene.py](../../.agents/skills/wit-stage-onescene/scripts/onescene.py) สร้าง MP4 ที่มี AAC, WAV ที่มาสเตอร์แล้วและ manifest แบบหนึ่งช็อต [studio.py](../../.agents/skills/wit-production/scripts/studio.py) อ่าน episode.json และแยกเส้นทางด้วย stage_25d.enabled เท่านั้น เมื่อห่อ manifest เป็น shots การตรวจแผนยอมรับ แต่ไปทาง 2D ที่ไม่มีตัวอ่าน video/audio คู่นี้ เสี่ยงได้ภาพผิดและเสียงหายโดยแผนไม่เตือน ต้องปฏิเสธ mode ที่ไม่รู้จักก่อนรับงาน
2. **P9 ใช้ชุดเดียวกัน แต่เคลื่อนต่างกัน** [build.mjs](../../creative/pose_rig/build.mjs#L94) ใส่ [angle.js](../../.agents/skills/wit-production/scripts/angle.js#L13) ใน f3-scenes.js ซึ่งสร้าง global P9 จากนั้น P9.draw เรียก pose และ F3Wardrobe.bind ตาม pair จริง มีทางวาด profile โดย rig และทาง paint มุมอื่น OneScene โหลด rig → wardrobe → scenes เฉพาะไฟล์ที่มีใน output แล้วรอ wardrobe พร้อม จึงต้องตรวจ bundle ก่อนเปิดฉากบนเครื่องใหม่ ไฟล์ output ไม่ได้ติดตามใน Git และ Studio ยังมีทางอ่าน assets ที่จัดแพ็กไว้
3. **ต้องแยกนโยบายความลึก** [OneScene binder](../../.agents/skills/wit-stage-onescene/engine/toon_3d_core.js#L378) ใช้ transparent, alphaTest 0.42, depthWrite true, renderOrder 3 และ customDepthMaterial ตัดเงาที่ 0.42 เพื่อให้ฝนลำดับ 4–5 ถูกบัง ส่วน [Stage](../../.agents/skills/wit-production/scripts/stage_25d.js#L216) ใช้ alphaTest 0.001 และไม่เขียน depth ของตัวละคร กระจก P3-D ก็ไม่เขียน depth และเรียงตามระยะ การบังคับลำดับตัวละคร 3 อาจวาดทับกระจกที่อยู่ข้างหน้า การย้ายค่า 0.42 ทั้งระบบเสี่ยงเสียเส้นผมและขอบบาง ส่วนการคง Stage เดิมแล้ววาดฝนทีหลังเสี่ยงฝนทะลุตัว ต้องทดสอบแยกสี เงา และการบัง FX
4. **Geometry และประตูใช้ต่อได้** [bts_stage.js](../../.agents/skills/wit-production/scripts/bts_stage.js) รับ Three, world, material factory, stage, library และ art แล้วคืนฟังก์ชันอัปเดตประตูตามเฟรม ตัวทดลองเรียกของเดิมสำเร็จทั้งสี่บาน แต่การเรียกวาดอย่างเดียวไม่ได้เรียก F3BtsLayout.check หรือสร้างข้อมูลเท้า ต้องคง preflight และ world_motion ฝั่ง Stage ผล Gate 1–2 ของต้นแบบยังไม่ผ่าน
5. **นาฬิกาต้องมีเจ้าของเดียว** OneScene ใช้ beat รวมปลายทั้งสองด้าน, FX ใช้ fps ที่รับเข้า แต่ P9 ใช้ f/24 และ Foley ตั้ง 24 ตายตัว โหมด draft ข้ามเฟรม ส่วน --frames และ --beats ไม่ข้ามแบบเดียวกัน ตัวเข้ารหัสอ่านทุก f*.png ในโฟลเดอร์ tag และใช้เสียงเต็มพร้อม -shortest จึงเสี่ยงไฟล์ค้าง เสียงเริ่มผิดช่วง และจำนวนเฟรมใน manifest ต่างจากไฟล์จริง ควรยึด 24 fps กับช่วง [lo,hi) ของ Studio
6. **ยังไม่มีหลักฐานให้เปลี่ยน CI** Gate 5 ของ OneScene เปรียบเทียบ SHA-256 ตัดเหลือ 12 ตัวอักษรสองคู่ในหน้าเดียว มีตำแหน่ง 30 กับ 12 ที่ไม่จำกัดด้วยความยาวช็อต Gate 3 มีเงื่อนไข pour ที่เป็นจริงเสมอ Gate 4 ผ่านได้เมื่อไม่มีแถวอาคาร และ Gate 2 ตรวจ PlaneGeometry กับป้ายกำกับบางชนิด จึงไม่พิสูจน์ความถูกต้องของทุกพื้นผิวหรือการชน ดู [runtime](../../.agents/skills/wit-stage-onescene/engine/stage_runtime.js) และ [auditor](../../.agents/skills/wit-stage-onescene/engine/toon_3d_core.js#L509)

## ต้นทางโค้ดที่ซ้ำกัน

| เส้นทางเริ่มงาน | โค้ดที่ทำงานจริง | ขอบเขตการนำกลับใช้ |
|---|---|---|
| Tea Room และ template | Skill/scripts/onescene.py โหลด engine 6 JS และ packs 3 JS | ใช้ Skill เป็นแหล่งโมดูลใหม่ |
| ร้านสะดวกซื้อ | Demo/render_demo.py ประเมิน stage_onescene.js แบบฉากเฉพาะ และใช้ sound_demo.py | เก็บเป็นภาพอ้างอิง |
| ซอย | Demo/soi_demo/render_soi.py โหลด Demo/engine แล้ว stage_soi.js และ sound_soi.py | เก็บตัวอย่างที่ยังพึ่ง props_3d.js และ Foley รุ่น demo |

camera_rig.js, physics_fx.js, hd2d_post.js และ foley_synth.py ของ Skill กับ Demo ชื่อซ้ำแต่เนื้อหาต่างกัน สาม JS เขียน global OneSceneCamera, OneScenePhysics, OneScenePost ซ้ำ การโหลดร่วมหน้าจะทำให้ชุดหลังแทนชุดแรก Python import foley_synth ก็ขึ้นกับ path ห้ามผสมสองชุดใน worker เดียว ฝั่ง Skill มี GLB loader แยก, ตัวสร้างห้องชา, ถนนและชั้นร้าน แต่ runtime เรียกห้องชาและถนนในทาง indoor เท่านั้น การตั้ง outdoor ไม่ได้ประกอบซอยฉบับ demo และ pack_thai_mart ไม่ได้ถูกเลือกอัตโนมัติ ตัวเตรียมภาพ demo กับ make_sample_glb.py เป็นเครื่องมือสร้างสินทรัพย์แยกจากการโหลดเฟรม

เกณฑ์ภาพยึด [Master Bible](../../MASTER_PROJECT_BIBLE.md) และ [แนวกำกับ](../../.agents/skills/wit-reel-direction/SKILL.md) ให้คนดูอ่านท่าทาง น้ำหนัก เท้าสัมผัสพื้น และจุดเปลี่ยนในช็อตได้ เกณฑ์ผลิตยึด [Stage spec](../STAGE_25D_SPEC.md), [Render Node](../RENDER_NODE.md) และ [P3-D](../../creative/bts_visual_demo/README.md) ข้อเสนอทั้งหมดด้านล่างยังไม่เปลี่ยนระบบที่ใช้งานอยู่
