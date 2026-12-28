# P3-D.1 · ผลทดลองบน Dev

**วาดจริง 3 เฟรม ขนาด 360×640** ใช้ Chromium 156.0.8078.79, Three.js r160 และ WebGL2 ผ่าน SwiftShader ไม่มี WebGL error ระหว่างทดลอง ไม่มีการเรนเดอร์วิดีโอ สร้างเสียง เรียก TTS หรือเปิด VM ภาพสำหรับตรวจภายในเท่านั้น

| Tea Room f030 | Tea Room f286 | BTS f016 · prototype |
|---|---|---|
| ![กาชาและฝน](tea_030.png) | ![P9 วิ่งไปยังทางออก](tea_286.png) | ![ประตู BTS ใน OneScene](bts_016.png) |
| เห็นสายชาจากกาพร้อมตัวละครนอกหน้าต่าง | เห็นตัววิ่งจากด้านหลังและซับทับบริเวณลำตัว | ประตูทั้งสองชุดแยกออกแล้ว เห็นเงาวงกลมใหญ่ใต้เท้า |

## วิธีทำซ้ำ

ใช้ checkout ที่มีทั้งสองโฟลเดอร์จาก main พร้อม asset ที่ Tea Room อ้างถึงรวมป้าย E4 ใน creative/environments/handoff/props_library/Thai_Signs_BTS และ P3-C ใน repo ติดตั้ง dependency โครงการและ Chromium ไว้ก่อน ใช้ Python ใน virtual environment ที่ราก repo

```sh
node creative/pose_rig/build.mjs
python docs/p3_unified/spike.py
python .agents/skills/wit-production/scripts/validate_stage_25d.py creative/bts_visual_demo/episode.json
```

[สคริปต์](spike.py) ใช้ local CLI helpers และ Playwright ปิด network ในหน้า OneScene สร้าง PNG สามไฟล์ในโฟลเดอร์นี้ ใช้ frameAt โดยตรงเพราะ --stills-only มีเฟรมตรวจ seek และ contact sheet เพิ่มเอง ใช้การตรวจ metadata บาง Gate เท่านั้น ถ้าเกิด WebGL error เดิมแก้ได้ไม่เกินสองครั้งแล้วหยุด

## ผลที่วัดได้

| สิ่งที่ทดสอบ | ผล |
|---|---|
| Browser flags | Stage ใช้ --use-gl=angle --use-angle=swiftshader --enable-unsafe-swiftshader ส่วน OneScene เติม --disable-gpu ทั้งสองได้ ANGLE Vulkan SwiftShader Device (Subzero) บนเครื่องนี้ |
| Template | lint และ init สำเร็จ Gate 1, 2, 3, 4, 7 ใน metadata เป็นจริง ไม่มี actor ไม่ได้วาดเฟรมเพิ่ม |
| Tea Room | lint และ init สำเร็จ Gate ชุดเดียวกันเป็นจริง อ่าน thai_kettle.glb ได้ 1 ชิ้น 536 สามเหลี่ยม รวมซับ 3 คิว |
| P9 | ตรวจพบ P9.draw, pose, drawPart และ F3Wardrobe.bind เป็นฟังก์ชันจริง ใช้ 05/Z05 และ 01/01A จาก Tea Room |
| Waypoint visibility | ตัววิ่งกำหนด visible=true ที่ f264 แต่ evalActorPath คืน false, false, true ที่ 263, 264, 265 ตามลำดับ เพราะเลือกช่วงก่อนที่รวมเฟรมปลาย เกิดการเปิดตัวช้าหนึ่งเฟรม |
| Stage เดิม | validator ผ่าน 4 ช็อต P3-D แบบไม่มี catalog ไม่มีการเรนเดอร์เดโมเดิมซ้ำ |
| BTS ใน OneScene | 19 assets, 13 PNG, 39 bindings, canvas ตัวละคร 512, alphaTest และ customDepth 0.42, depthWrite true บานทั้งสี่มี open 0.464313 ที่เฟรม 16 |
| ข้อมูลส่งกลับ | frameAt ทั้งสามครั้งให้เฉพาะ png ไม่มี contacts หรือ qa แบบ Studio |
| Gate ของต้นแบบ | enclosure และ propAudit เป็น false ส่วน physics, facadeAudit และ subtitleAudit เป็น true ในฉากที่ไม่ได้เปิด FX, อาคารแถวหรือซับ จึงไม่ใช้สามค่านี้รับรองคุณภาพภาพ |

สาเหตุ Gate ของต้นแบบดูจากเงื่อนไข auditScene ทาง outdoor ต้องมี rooftop_3d อย่างน้อย 4 แห่งและกลุ่ม 3d_solid อย่างน้อย 8 กลุ่มสำหรับ propAudit ตามลำดับ ต้นแบบใช้ BTS ของจริงซึ่งไม่ได้ติดป้ายกลุ่มตาม OneScene และไม่ได้สร้างหลังคาของ pack ถนน ตัวตรวจเดินผ่าน scene graph รวมกลุ่มที่ซ่อนอยู่ด้วย จึงต้องนิยามเกณฑ์สำหรับตู้รถและชานชาลาโดยเฉพาะ

**ขอบเขตต้นแบบ** สคริปต์ใช้สำเนา stage_runtime.js ในหน่วยความจำที่เพิ่มจุดติดตั้ง world ก่อน GLB และเรียก drive(f) ก่อน render ซ่อน sky และ skyline ของ OneScene ใช้เส้นทาง outdoor เพื่อข้ามห้องชาและตั้ง fog ของ BTS รับ camera แรกของ SH03 เป็น push คงที่ นำ A มายืน idle ที่จุดตั้งต้นเท่านั้น ใช้ binder และ post ของ OneScene จึงไม่ใช่การเปรียบเทียบภาพแบบกล้องและท่าล็อกทั้งช็อต ไม่มีการติดตั้งจุดเชื่อมนี้ลงใน Engine ไม่ได้รันการเดินข้ามช่องว่าง การตรวจการชนตลอดช็อต หรือทดสอบกระจกทุกมุม

## ผลทดสอบ Bridge และเวลา

เรียก export_wit_shot โดยใช้ไฟล์เปล่าชั่วคราวแทนสื่อ เพื่อทดสอบเฉพาะโครงสร้างไฟล์กับ studio.load_episode และ validate ไม่ได้ทดสอบ codec, mux หรือเสียง

| วิธีส่ง | สิ่งที่เกิด |
|---|---|
| ใช้โฟลเดอร์ export ตรง ๆ | ไม่มี episode.json |
| คัดลอก manifest เป็น episode.json | 24 fps, non-empty shots required |
| วาง manifest ใน shots | แผนผ่าน แต่ stage_25d.enabled เป็น false และ worker ปกติไม่มีตัวนำเข้า MP4 ดังกล่าว |

ซับ Tea คิวแรกที่ Gate 7 ยอมรับมีขอบบน 0.688 ล่าง 0.770 หรือประมาณ y=1321–1478 ที่ความสูง 1920 เกิน Safe Box ของ Stage y=1050–1220 จึงต้องแปลงเป็น captions แล้ววาดครั้งเดียว ตรวจตัวอักษรไทย วรรณยุกต์และเส้นขอบอีกครั้ง

ยังไม่ได้ยืนยัน Gate 5 การย้อนเฟรม, Gate 6 ความดัง, ประสิทธิภาพหลาย worker หรือเทียบความเร็วระหว่าง engine ผลว่า flags ทั้งสองชุดทำงานได้จำกัดเฉพาะ browser ที่ตรวจ [CI](../../tools/ci/run_ci.py#L235) ใช้ flags ผสมเช่นกัน ส่วน Studio ใช้ --disable-gpu เฉพาะงาน 2D คงค่าฝั่ง Studio ตามสเปก และตรวจ renderer string ทุกครั้ง

## วัสดุที่ใช้

[รายการครบตามชิ้น](../../creative/bts_visual_demo/BINDINGS.md) ทุกกลุ่มใช้ผ่าน btsMaps และ art_bundle ของ P3-D เท่านั้น ไม่มี importer ของ P3-C ใน OneScene โดยตรง

| กลุ่ม | Asset ID | จุดที่ต้องรักษา |
|---|---|---|
| Panel | ivory, vent, hatch, body | หนึ่ง atlas แยกช่องตามผิวด้านใน ด้านนอกและช่องลม |
| Metal | tube, seal, sill_ribs, post | หนึ่ง atlas ใช้ UV ของ mesh ห้ามเปลี่ยน offset ที่ texture ร่วม |
| พื้นและจุดสัมผัส | rubber, paving, stud, guide, cushion, grip_ribs | ระยะเมตร ลายเตือนกับนำทางแยกกัน ด้ามจับ clamp U, repeat V |
| แสงและป้าย | diffuser, blank | ด้านยาวของแผงไฟ ป้ายตัด alpha .45 |
| กระจก เมือง และแสงประตู | pane, sukhumvit, spill_mask | straight alpha .14, skyline ไม่วน, spill สูงสุด .10 ตามสัดส่วนการเปิด |

จำนวน binding เป็นการตรวจว่าวัสดุประกอบเข้าฉากได้ ไม่ได้แปลว่ากล้องเฟรมเดียวเห็นทุกชิ้นชัด
