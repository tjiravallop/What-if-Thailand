# Explainer Video 4.0.0 ใน Production Lab

ใช้ร่วมกับ wit-production เมื่อต้องการแผนที่ ผังตัด 3D ภาพแทรก ไฟสตูดิโอ หรือ QA ข้อความ ใช้คำสั่งจาก root ของ What-if-Thailand ตั้ง WORK ตาม [คู่มือ Lab](../../../../episodes/EP001/onescene_v1/boards/README.md) ดูแนวทางภาพใน [REF_005](../../../../docs/references/REF_005_EXPLAINER_VIDEO_TECHNIQUES.md)

## เลือกเครื่องมือ

| งาน | เรียกใช้ |
|---|---|
| ตัวละคร แอ็กติ้ง การเดิน ข้อต่อ มือ พร็อพ | Rig F / P9 และ sampler เดิม |
| ค้นหาแนวภาพหรือแม่แบบ | explainer list และ spec อ่านเฉพาะแบบที่เลือก |
| ฉากแทรกใหม่ | เขียน HTML ต้นฉบับแยกโฟลเดอร์ ใช้ ExplainerStage กับ Canvas หรือ Three.js r170 |
| กล้อง วัสดุ แผนที่และการเคลื่อนที่ | motion.js, cinema.js, cinema-fx.js, physical-world.js, shaders.js ใน core/runtime ของส่วนเสริม |
| GLB และแสง | ในฉากแทรกใช้ glb-loader.js และ registerBounds ใน Rig F ใช้ OneSceneGLB เดิมกับ WitStudio.projectBounds และ attach ตาม Room404 |
| เสียงและซับไทย | ใช้เสียงอนุมัติเดิม, tts.py, Lab timings, qc_checks.py, sound.py รวมการลดเสียงพื้นและมาสเตอร์ ห้ามมาสเตอร์ซ้ำ |
| ตรวจภาพ | Lab readcheck, wit-motion-continuity, ตรวจภาพจริง แล้วจึง post_qc |

## เตรียมครั้งแรก

ต้องมี Python พร้อม NumPy และ Pillow, Node 20 ขึ้นไป, npm, Git, FFmpeg/ffprobe, Chromium และฟอนต์ไทย Noto Sans Thai ใช้ CHROME_PATH กับส่วนเสริมและ CHROME กับ WIT หากหาเบราว์เซอร์ไม่พบ เครื่องที่ไม่มีไฟล์ EP001 ยังใช้ install, doctor, list, spec และ check สำหรับคลังทั่วไปได้

```bash
LAB=episodes/EP001/onescene_v1/boards/lab.py
python "$LAB" explainer install
python "$LAB" explainer doctor
python "$LAB" explainer list map
python "$LAB" explainer spec spotlight-map-flyover
python "$LAB" explainer check glb-3d-showcase
```

อ้างอิง [doorlessai/explainer-video](https://github.com/doorlessai/explainer-video/tree/204b6bec0b8b6e8050a1fccdfd36e2de9a115537) ตาม package.json 4.0.0 (เลข root ใน package-lock ยังคง 1.0.0) ล็อก SHA และตรวจ SHA-256 รวมของ core, styles, skills, LICENSE และ package ทั้งสองก่อน npm ci --ignore-scripts ใช้ Three 0.170.0, Playwright Core 1.65.2 ใน WORK/production_lab/tools/explainer-204b6bec0b8b แยกจาก r160 ของ WIT การติดตั้งครั้งแรกใช้เครือข่าย หรือใช้ install --source ตามด้วยพาธซอร์สรุ่นตรงกันและ npm cache ในเครื่อง คำสั่งตรวจและเรนเดอร์กรอง HTTP ภายนอก ใช้เฉพาะ HTML ที่เชื่อถือได้ วางไฟล์ฉากในโฟลเดอร์ที่ไม่มีข้อมูลลับ เพราะเซิร์ฟเวอร์อ่านไฟล์ข้างเคียงได้

ไม่เปิดสกิลซ้อนหรือรันคำสั่งจากสไตล์อัตโนมัติ ใช้ explainer mcp เป็น stdio ได้หากต้องการเครื่องมือ open_explainer_studio, list_explainer_styles, get_style_spec การติดตั้งไม่เปลี่ยน config ของ Agent และไม่เรียกบริการเสียงภายนอก

## ทดสอบงานโดยไม่เขียนทับฉบับอนุมัติ

```bash
python "$LAB" readcheck
python "$LAB" readcheck --studio-light --shots 9 20 36
python "$LAB" explainer preview wit-route
python "$LAB" explainer check wit-route --aspect 16:9
# เปลี่ยน REVIEW เป็นโฟลเดอร์ผลลัพธ์ที่พิมพ์จาก preview
python "$LAB" trial --shots 36 --insert "$REVIEW"
```

- ตัวอย่าง [wit-route](../scripts/explainer/route.html) เป็นการศึกษาผัง S36 แนวตั้ง 84 เฟรม อ่าน fingerStop จาก motion-manifest.json ตรง F2206 และ F2250 เป็นภาพแทรกทดลองเต็มจอ ภาพจริงในบทเป็นมือถือข้ามไหล่ คงบท V5.1 ในสถานะเดิม
- ส่ง HTML ของตนเองแทน wit-route แล้วใช้ --shot 36 เพื่อบังคับความยาวเท่าช็อตจริง เขียนเวลาเป็นวินาทีที่ 24 fps และให้ฉาก seek ย้อนกลับได้โดยไม่พึ่งเวลาผนัง ใช้ drawText กับข้อความไทยที่แบ่งวรรคแล้ว กำหนด font และทดสอบสระ/วรรณยุกต์ ป้าย DOM ใช้ data-rc ลงทะเบียนวัตถุทุกครั้งที่ seek ด้วย registerObstacleRect หรือ registerBounds
- check และ preview ตรวจด้วย Readcheck ของต้นทาง (8 จุดทั่วไป หรือจำนวนตัวอย่างเท่าจำนวนเฟรมเมื่อเลือกช็อต) ไม่ผ่านให้หยุดตรวจสาเหตุ สำหรับภาพทดลองใช้ --aspect 9:16 หรือ 16:9 และ --full เพื่อส่งออกด้านสั้น 1080 ค่าเริ่มต้น 540 พิกเซล ไม่มีแทร็กเสียง บันทึก job.json, readcheck.json และ video.mp4 ใน production_lab/explainer/review-* เฉพาะ preview จึงมีวิดีโอ
- trial --insert รับครั้งละหนึ่งช็อต 540×960 H.264 24 fps เงียบ ผ่าน QA และ SHA-256 ตรง ไม่รับช็อตล็อก อ้างอิง S06–08 หรือช็อตที่เกี่ยวกับภาพย้อนหลัง สร้างไกด์เอฟเฟกต์จากเวลาเดิมใน production_lab/variant-* ไม่เขียน clips ของ Lab หลัก, Pass04 หรือ Master การเปลี่ยนไฟล์ซอร์สใน Lab ทำให้ visualKey เปลี่ยน ตรวจ plan ก่อนทำงานผลิตครั้งถัดไป
- trial --studio-light --shots 9 เปิด ACES และ procedural PMREM ในโฟลเดอร์ทดลองเท่านั้น เปลี่ยนเฉพาะกล่องทึบที่ไม่มี texture เป็นวัสดุรับแสง ส่วนตัวละครและพื้นผิว flat ยังใช้วิธีเดิม ผลแสงขึ้นกับวัสดุฉาก ใช้ readcheck --studio-light เพื่อทดสอบก่อนสร้างวิดีโอ
- ทดลอง Room404 ของ agy ด้วย python creative/cutaway_ibl_demo/test_studio.py ใช้ F060 ปิด HUD คงกล้อง แสงหลัก หมอก และ exposure เหมือนกัน เปลี่ยนเฉพาะ reflection ส่วน ?ibl=0 ดั้งเดิมเปลี่ยนทั้งชุดแสง ใช้เพื่อเทียบลุคเท่านั้น

## อ่านผลและตรวจขอบเขต

Lab readcheck ใช้ได้โดยไม่ต้องติดตั้ง npm ตรวจบน dry pass อัตโนมัติเมื่อ audit หรือก่อนเรนเดอร์ช็อตที่ cache เปลี่ยน ผลเป็นคำเตือนใน preflight.json คำสั่ง readcheck โดยตรงเขียน readcheck.json ต่างหาก ตรวจ coverage, skipped, labelCoverage, faceMasks และ issues ก่อนสรุป ตรวจ label ของ S22/23/24/27/35/36/37/38/40 ที่วาดผ่าน letter ใน overlay รวมพิกัดหลังหมุนและย่อจอมือถือ ตรวจขอบเฟรม ข้อความทับเกิน 32% ของกล่องเล็ก และสิ่งกีดขวางทับเกิน 25% ของกล่องข้อความ ใช้แถบย่อยประมาณแนวนิ้ว อาจพลาดการทับหลายแถบเล็ก หรือเตือนเกินจริงจากกรอบหมุน

faceMasks วัดค่า alpha ของตัวละครลำดับหน้าภายในวงกลมประมาณใบหน้าลำดับหลังก็ต่อเมื่อ faceOverlap เตือน ใช้คัดเฟรมตรวจจริงได้ ไม่มีการแก้ตำแหน่งอัตโนมัติ ตรวจ missingInsert กับ S03/S29 และภาพในจอจริงก่อนอนุมัติ ยังไม่ครอบคลุมข้อความฝังในรูปทรง 3D ทุกรายการ ซับขั้นสุดท้าย และช็อต locked/replay

เก็บ [MIT](../scripts/explainer/LICENSE) เมื่อใช้ซอร์สต้นทาง ตรวจสิทธิ์ฟอนต์ โมเดล และสื่อภายนอกแยกต่างหาก
