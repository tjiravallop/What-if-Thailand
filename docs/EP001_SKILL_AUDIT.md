# EP001 V5.1 • ตรวจเทียบ 7 โครงการกับ 5 Skill ของ What If Thailand

**รายงานภายในของ 00 ต้น สำหรับเจมส์** · ฐาน [wit/rig/approved-f @ c11a857](https://github.com/tjiravallop/What-if-Thailand/tree/c11a857954a0bc39f4dda33c285ef19bb49b113d) · บท [EP001 V5.1](../episodes/EP001/onescene_v1/production/EP001_V5_1.json) · [กติกาส่งต่อ](../NEXT_CHAT.md)

**ข้อสรุป** คง 5 Skill และใช้ Production Lab เดิม งานที่ช่วยปิดตอนมากที่สุดคือเตรียมอินพุตให้ครบ ตรวจการส่งไม้และขึ้นรถที่มุมกล้องจริง แล้วเชื่อมเสียง V5.1 กับภาพที่ผ่านการตรวจ มีตัวตรวจและมิกเซอร์ให้ใช้ซ้ำได้แล้ว ยังไม่มีเหตุให้เปลี่ยน Rig หรือย้ายเอนจิน

**ขอบเขต** ตรวจซอร์สและทดสอบออฟไลน์ในพื้นที่แยก ไม่มีภาพตอนใหม่ ไม่มีเสียงพากย์จริง และไม่มีการรับรองมาสเตอร์ คง HOLD, internalOnly และ VERIFY_BEFORE_RELEASE ตามเดิม เลขเฟรมเริ่มจาก 0 ช่วง Fต้น–ปลายรวมทั้งสองข้าง เว้นแต่เขียน [ต้น, ปลาย)

## 1. ผลตรวจเทียบสี่กลุ่ม

### 🟢 มีแล้ว ให้รักษาและใช้ซ้ำ

| แหล่งที่ศึกษา | หลักฐานที่พบใน WIT | ตัดสินใจ |
|---|---|---|
| iart-ai • เตรียมท่า ถ่ายน้ำหนัก และเคลื่อนต่อหลังหยุด | [performance.md บรรทัด 11–27](../.agents/skills/wit-reel-direction/references/performance.md#L11-L27) สอนผู้ให้และผู้รับถือร่วมก่อนปล่อย ตรวจเท้ากับพื้นและชายเสื้อ [opening.js](../episodes/EP001/onescene_v1/boards/opening.js#L67-L113) มีช่วงเอื้อม ถอน กัด หัน และตำแหน่งไม้ | ใช้คิวที่มี ตรวจการแสดงแบบปิดเสียงก่อนปรับ ห้ามบวกดีเลย์ตามสูตรทุกท่า |
| Hmzbo • ภาพเทียบก่อนและหลังเฟรมสำคัญ | [check_delivery.py](../.agents/skills/wit-production/scripts/check_delivery.py#L80-L144) มี joins.jpg และ poses.jpg แบบ f−1, f, f+1 พร้อมเทียบภาพที่ถอดรหัส | ใช้ joins ตรวจรอยตัด และเรียก inspect_delivery(..., inspect=[246,270,289]) เมื่อต้องการภาพท่าระหว่างช็อต พารามิเตอร์ inspect มีใน Python API เท่านั้น |
| HyperFrames • ตรวจการเคลื่อนไหวตามเงื่อนไข | [lab.js](../episodes/EP001/onescene_v1/boards/lab.js#L10-L44) ตรวจ reach, fold, faceOverlap, ownership และ handoff ส่วน [check.py](../.agents/skills/wit-motion-continuity/check.py#L32-L135) ตรวจที่มาคลิป ตัวละคร รอยตัด รถไฟ ภาพย้อนและจบดำเงียบ | ใช้ตัวตรวจเฉพาะของเราและดู MP4 จริง ตัวตรวจ DOM ทั่วไปมองไม่เห็นข้อต่อภายใน Canvas |
| Rea Video • อ่านหลักฐานอ้างอิงตามเวลา | [REF_003](references/REF_003_REUSABLE_DIRECTION_TECHNIQUES.md#L43-L55) มีแบบบันทึกที่มาและ A/B ทีละตัวแปร [wit-reel-direction](../.agents/skills/wit-reel-direction/SKILL.md#L12-L25) และ [wit-handoff](../.agents/skills/wit-handoff/SKILL.md) กำหนดขอบเขตการอ่าน | ใช้รหัสช็อตเดิม เชื่อมหลักฐานกับข้อสันนิษฐาน ไม่สร้างทะเบียน VIDEO.md อีกชุด |
| Remotion • แบ่งงานและใช้ภาพซ้ำ | [lab.py](../episodes/EP001/onescene_v1/boards/lab.py#L116-L178) มี visualKey, SHA-256, การตามช็อตต้นทาง และ Worker 1–8 ตัว ข้อมูลเสียงพูดแยกจากคีย์ภาพ | ใช้ plan ดู Pending ก่อนลงมือ ถ้าเปลี่ยนเสียงอย่างเดียวและภาพไม่ขึ้นกับเสียง ให้ตรวจว่างานภาพที่ผ่านแล้วยังคงใช้ซ้ำได้ |
| Cinecode • กล้องมีเจตนาและตรวจภาพบนจอเล็ก | [camera.md](../.agents/skills/wit-reel-direction/references/camera.md) และ [wit-motion-continuity](../.agents/skills/wit-motion-continuity/SKILL.md) กำหนดมุมจริง การบัง และจังหวะสัมผัส [post_qc.py](../production/post_qc.py#L26-L59) เรียก ffmpeg-skill ทำภาพ safe area และตรวจสเปก | คง S06 ภาพกว้าง S07 มุมเดิมแน่นขึ้น S08 เงยตามเสาไป BTS ใช้ภาพย่อคัดกรองแล้วดูบนมือถือจริง |
| Line Art • ล็อกเท้าและถ่ายน้ำหนัก | [world_motion.js](../.agents/skills/wit-production/scripts/world_motion.js#L92-L137) มีเป้าหมายเท้าในพิกัดโลก [test_world_motion.cjs](../.agents/skills/wit-production/scripts/test_world_motion.cjs#L23-L62) ตรวจจุดรับน้ำหนักและการหยุด | ใช้ระบบล็อกเท้าเดิมเป็นจุดอ้างอิง ตรวจเส้นทางเฉพาะ EP001 ก่อน เพราะ S07 ขับด้วย stopPose แยกจากแบบทดสอบ Stage |

### 🔵 มีบางส่วน ให้ปิดช่องว่างในงานเดิม

| ลำดับ | จุดที่ตรวจพบ | วิธีใช้ของเดิมและเกณฑ์ตรวจ |
|---|---|---|
| P0 • มือ S06 | [lab.js บรรทัด 35–41](../episodes/EP001/onescene_v1/boards/lab.js#L35-L41) นับเฉพาะไม้ของผู้ถือที่คาดไว้ ผู้ถือถูกคนแต่มีไม้ซ้ำอีกคนอาจไม่เตือน | ดู F244–249 โดยเฉพาะ F245→246 ขยายภาพมือทั้งสองและโคนไม้ลูกชิ้น ตรวจไม้ส่งต่อเพียงชิ้นเดียวอยู่ตำแหน่งต่อเนื่อง นิ้วบังถูกชั้นและมือผู้ให้คลาย แยกไม้ทำอาหารอีกชิ้นของแม่ค้าตั้งแต่ F276 ตาม [opening.js](../episodes/EP001/onescene_v1/boards/opening.js#L101-L113) ห้ามบังคับให้ทั้งฉากมีไม้เดียวตลอด |
| P0 • แขนและเท้า S06–07 | fold มาจากมุมข้อศอกที่ฉายแล้ว ขาทดสอบเพียงพิกัดมีค่าจำกัด [motion.js](../episodes/EP001/onescene_v1/boards/motion.js#L70-L104) เรียก stopPose และ stopHands | เล่น F264–287 และ F288–309 ที่ 1× และช้า ดูข้อมือ ปาก ไม้ ช่วงหันและบัง ตรวจ F306–353 โดยเทียบเท้าขณะรับแรงกับพื้นหรือขั้นเดียวกัน ชดเชยกล้อง ห้ามสรุปจากพิกัดจออย่างเดียว ถ้าบังจนดูไม่ได้ ให้ระบุว่าไม่เห็น |
| P0 • เสียงจริง | [lab.py](../episodes/EP001/onescene_v1/boards/lab.py#L67-L114) ประเมินคำจากพลังงานและสัดส่วนข้อความ [assemble.py](../episodes/EP001/onescene_v1/boards/assemble.py#L21-L34) ใส่ effects.wav อย่างเดียวและเข้ารหัสภาพใหม่ ส่วน -c:v copy อยู่ใน trial | ใช้ [เครื่องประกอบเทคเดิม](https://github.com/tjiravallop/What-if-Thailand/blob/d7eae10/episodes/EP001/onescene_v1/production/V51/run_voice.py#L62-L105) หรือ WAV รายเทคที่ตรวจแล้วกับ [มิกเซอร์ P8](../production/lib/audio.py#L111-L225) เตรียมข้อมูลคิวให้ตรงรูปแบบก่อน ห้ามซ้อนทั้งเทครวมและรายคิว สคริปต์เสียงเผื่อท้าย 0.1 วินาทีและอาจยาวกว่านั้นเมื่อเทคล้น ต้องตรวจปลายคำและแก้เทคล้นก่อนจำกัดที่ 135 วินาที |
| P0 • ช่วงเงียบ | [guide.py](../episodes/EP001/onescene_v1/boards/guide.py#L14-L26) สร้างเสียงพื้นต่อเนื่อง ส่วน pauseClear ตรวจ WAV พูดเท่านั้น การผ่าน review ของ Lab ไม่รับรองช่วงเงียบ S48 ทั้งมิกซ์ | ตรวจ VO ก่อน F204, “บางจาก” F2064, พัก F3120–3131, “คุณ” F3132 ตามบท ตรวจแยกทั้งแทร็กพูดและเสียงรวม เก็บช่วงเงียบตาม NEXT_CHAT ใช้ --quiet 3120 3132 และ --quiet 3239 3240 กับมาสเตอร์ที่ถอดรหัส ค่าตรวจ peak ≤ 0.001 ไม่ใช้ผลวัดแทนการฟัง |
| P0 • ตรวจส่งมอบ | [motion.py](../episodes/EP001/onescene_v1/boards/motion.py#L24-L39) รอบ dry ข้ามภาพรับมา 6 ช็อต S02, S47 และ 12 เฟรมท้าย S01 รวมตรวจได้ 2,712 จาก 3,240 ตามโค้ด | เอา MP4 เต็ม 540×960, 24 fps, 135 วินาที, stereo 48 kHz ที่ตรงสเปกเข้า review เท่านั้น ตรวจภาพย้อน S13 F684–695 → S02 และ S14 → S47 พร้อม F3239 ดำเงียบ อย่าใช้เลขเฟรมเต็มตอนตรง ๆ กับคลิปสั้น |
| P1 • จังหวะ | Cinecode ให้สัญญาณเตือน CV ต่ำกว่า 0.30 และระยะใกล้กัน ≥ 5 ช็อต [บท 49 ช็อต](../episodes/EP001/onescene_v1/production/EP001_V5_1.json) ได้ CV 0.2795 | ดู S27–31 ว่าคนดูตามป้ายเวลา รอยพันและวิทยุทันหรือไม่ ดู S35–39 ว่านับถึงจุดหกและเข้าใจสีหน้าได้หรือไม่ ลองทั้งปิดและเปิดเสียงจริง คง 3,240 เฟรม ค่า CV ไม่ใช่เกณฑ์ตัดตก |
| P2 • ตรวจลิงก์ | [test_skill.py](../.agents/skills/wit-reel-direction/scripts/test_skill.py#L101-L105) เรียก is_file กับชื่อไฟล์รวม #p2-i | แยกส่วนหลัง # ก่อนตรวจไฟล์ แล้วตรวจหัวข้อแยกหากปรับชุดทดสอบในภายหลัง [ปลายทางมีอยู่](../.agents/skills/wit-production/references/run.md#p2-i) ไม่ใช่เหตุให้แก้บทหรือ Rig |

### 🟡 ยังไม่พบผลยืนยันกับ EP001 ให้ทดลองเมื่อจำเป็น

1. **ความคงที่ของภาพเมื่อเปิดข้ามเฟรม** เปรียบเทียบ F246 ที่เข้าตรงกับเมื่อเล่นจาก F216 ภายใต้เครื่องและตัวเรนเดอร์เดียวกัน ตรวจ F624 อีกจุดเพราะ [movieFrame](../episodes/EP001/onescene_v1/boards/motion.js#L180-L198) โหลด S12 ใหม่ที่จุดนี้ ตรวจภาพก่อนบีบอัด มี [ชุดทดสอบ seek ระดับ Stage](../.agents/skills/wit-production/scripts/test_stage_motion.py#L79-L102) อยู่แล้ว ยังไม่ยืนยันเส้นทาง boards
2. **A/B การแสดง** เฉพาะเมื่อเห็นท่าแข็งจากคลิปจริง ลองเปลี่ยนเพียงจังหวะคืนศีรษะหลังการกัดหนึ่งครั้ง เทียบปากกับไม้ก่อนและหลัง คง F246, F270, F289 กล้องและเวลา ถ้าไม่ดีขึ้นคงภาพเดิม
3. **ต้นทุน VM** ทดสอบ 1 และ 2 workers ด้วยช็อตและสภาพ cache เดียวกัน วัดเวลารวม RAM และความถูกต้องก่อนเพิ่มจำนวน ไม่อ้างว่าประหยัดจากสัดส่วนเฟรมเพียงอย่างเดียว ยังไม่ลดขอบเขต common hash ของ Asset หรือ opening.js ซึ่งใช้ร่วม S01/06/07/08 จนกว่าจะพิสูจน์การอ้างอิงได้

### 🔴 ซ้ำหรือเสี่ยงกระทบของเดิม ให้ตัดออกจากคิว EP001

- ไม่ติดตั้ง 7 ชุด ไม่เพิ่ม Skill ใหม่ ไม่ย้ายไป React, SVG, HyperFrames Studio หรือเพิ่ม renderer และระบบแบ่งทีมอีกชุด
- ไม่ใช้สคริปต์ Hmzbo ที่ล้างโฟลเดอร์ frames ในพื้นที่ผลิต ไม่ใช้ assemble.py ตรง ๆ กับปลายทางเริ่มต้นของ Pass04
- ไม่เปลี่ยนสัดส่วน สีผิว หัว ชุด หรือคู่ angle.js กับ motion.js ของ Rig F ไม่ใส่สปริงสะสมสถานะหรือสุ่มการเคลื่อนไหวโดยไม่มีผลทดสอบเปิดข้ามเฟรม
- ไม่ใช้ตัวแบ่งช็อตอัตโนมัติแทนตาราง V5.1 ไม่ใช้ ASR ของ Rea Video มาตัดสินภาษาไทย ไม่ส่งไฟล์ภายในให้โมเดลภายนอก ไม่ใช้ไกด์ 145 วินาที
- ไม่เปลี่ยนบท cast.csv หรือช่วงเงียบเพื่อให้ตัววัดผ่าน ไม่ใช้ --same-picture เทียบ F กับ Pass04 ที่ใช้ Rig ต่างกันโดยคาดหวังภาพตรงทุกพิกเซล ใช้เฉพาะงานเปลี่ยนเสียงที่ต้องคงภาพเดิม

## 2. ลำดับปิดงานที่เสนอ

1. **เตรียมเครื่อง** ตาม [NEXT_CHAT](../NEXT_CHAT.md) ตรวจ source และ WORK ให้ preflight --ep001 ผ่านก่อนทำภาพ ทดสอบ Rig ใน checkout ที่ build ครบ รักษา Pass04 ที่รับ S01 และ S06–08 ก่อนเปลี่ยน Rig แยกจากภาพใหม่ รักษา S19/21/45/46/48/49 จากต้นฉบับเดิม
2. **ตรวจ S06–07 ก่อนแก้** ใช้ plan และ audit กับ 1 6 7 8 13 แล้วทำ trial 6 7 8 ในพื้นที่แยก เมื่อพร้อมผลิต ส่งคลิปสั้นเทียบ Pass04 ให้เจมส์ดู ตรวจคัต F287→288 และ F359→360 ตามด้วยรถไฟ F406–419 รวมถึง S01 จับราว อย่าใช้ preview ชื่อ contact ของ Lab แทน S06 เพราะตัดช่วง F480–767
3. **เสียง** ตรวจ VM, cache, สิทธิ์, รายการเทคและงบจริงก่อนใช้บริการ ฐาน V5.1 ยังระบุรอยืนยัน S02/S34 ตรวจ preset กับสาขาเสียงตามคู่มืออีกครั้ง ห้ามถือว่าไฟล์ตั้งค่าคือเสียงผ่านแล้ว ตรวจ WAV ครบและฟังกับภาพ ป้องกันคิวเหลื่อมก่อนมิกซ์
4. **ตรวจไฟล์ส่งจริง** ตรวจ SHA และแหล่งที่มาช็อตลูกทั้ง 6 คู่ รวมภาพย้อน เงียบและเสียงกระแทก ใช้ check_delivery และ post_qc ร่วมกัน ฟังก์ชัน post_qc ไม่เปิด --content ของ ffmpeg-skill โดยอัตโนมัติ จึงแยกตรวจภาพดำหรือค้างตามเจตนา ดูมือถือจริงทั้งเปิดและปิดเสียง รอสิทธิ์เสียงและ CAST-01 G03/YUM รวมถึงอนุมัติเผยแพร่ของเจมส์

## 3. หลักฐานการตรวจรอบนี้

ทดสอบใน sparse checkout แยกที่ฐาน c11a857 ใช้ Python, Node, FFmpeg และอินพุตชั่วคราว ไม่มีการทดสอบภาพจริงของตอนบน Rig F

| รายการ | ผลและข้อจำกัด |
|---|---|
| wit-handoff/preflight.py | ผ่านเส้นทาง Skill ทั้ง 5 ตัว ส่วน --ep001 ใน WORK เริ่มต้นแจ้ง 11 รายการ ได้แก่ โฟลเดอร์ scratch/f และ 4 ไฟล์ในนั้น, Art/Motion/Library 4 revision, terrain และ orig.mp4 ยังไม่พร้อมผลิต |
| Timeline และเทค | timeline() ผ่าน 49 ช็อต 24 fps F0–3239 มี 31 เทค พูด 22 เงียบ 9 เทียบ f0, f1, spokenText ตรง Motion Manifest @51a818e ทุกเทค เทียบ [episode.json @d7eae10](https://github.com/tjiravallop/What-if-Thailand/blob/d7eae10/episodes/EP001/onescene_v1/production/V51/episode.json) ข้อความและเฟรมเริ่มตรงทั้ง 22 เทคพูด |
| wit-motion-continuity/test_check.py | ผ่าน 6/6 ด้วย manifest จำลอง ตรวจการอ้างอิงและความผิดปกติของข้อมูล ไม่ได้ตรวจ MP4 ตอนจริง |
| boards/test_lab.py | ครั้งแรกติด motion-manifest.json จึงดึงเฉพาะไฟล์ @51a818e ตรวจ Git blob 37adaaae4e9a938b5946b686aff074ff83189e4d ใน WORK ชั่วคราว ทดสอบผ่านด้วย WAV จำลอง offset S34/S48 = 0, pauseClear, closure และ partition |
| wit-production/scripts | test_camera_motion.cjs 12/12 ผ่าน, test_world_motion.cjs 6 กรณีผ่าน ยกเว้นกรณีชุดจริงที่ต้องมี f3-wardrobe.js ซึ่งไม่ได้รัน, test_stage_motion.py 3 ผ่าน ข้าม 1 กรณี --pixels, test_delivery.py 2/2 ผ่านด้วยคลิปทดสอบ |
| wit-reel-direction/scripts/test_skill.py | 7 ผ่าน 1 ล้มเหลวจาก #p2-i หลังเติม fixture EP003 แล้ว ตรวจ Git tree พบคลิปอ้างอิงทั้ง 7 ที่ไม่โหลดใน sparse checkout |
| ทดสอบ inspectFrame() จาก lab.js ด้วยมือจำลอง | F245 และ F246 ถูกผู้ถือที่ระยะ 28 px ไม่เตือน สลับผิดที่ F246 เตือน ownership ระยะ 29 px เตือน handoff กรณีทั้งสองถือไม้ที่ F246 ระยะ 28 px ไม่เตือน เป็นข้อจำกัดตัวตรวจ ไม่ใช่หลักฐานว่าภาพจริงมีไม้ซ้ำ |
| ทดสอบ mix_master_audio() | ใช้พัลส์ PCM 48 ตัวอย่างต่อจุดที่ F2064 และ F3132 ได้ตำแหน่ง 4,128,000 และ 6,264,000 ตามลำดับ ผล 6,480,000 ตัวอย่างต่อช่อง 48 kHz stereo เว้น [3120,3132) และเฟรมท้ายตรงตามข้อมูลทดสอบ ไม่ยืนยันเสียงพูดหรือการเข้ารหัส AAC |
| ทดสอบ guide() แยกในโฟลเดอร์ชั่วคราว | สร้างเฉพาะ effects.wav จากแผน 51a818e วัด peak เต็มสเกลช่วง F3120–3131 ได้ 0.090149 ส่วน F3239 ได้ 0.0 จึงต้องตรวจช่วงพักใหม่หลังมิกซ์ ไม่ใช่การวัดไฟล์ Pass04 หรือมาสเตอร์ |
| เกณฑ์จังหวะ Cinecode | คำนวณส่วนเบี่ยงเบนมาตรฐานประชากรหารค่าเฉลี่ยเฟรม ตรวจช็อตติดกันต่างกันไม่เกิน 15% ของช็อตที่ยาวกว่า พบ S27–31 และ S35–39 ไม่ได้รันชุดผลิต Cinecode |

## 4. ต้นทางที่ใช้เทียบ

ลิงก์ภายนอกอ้างสาขาขณะตรวจ เลขท้ายคือ Git blob แบบย่อของไฟล์ตัวอย่าง ไม่ได้นำโค้ดมาใส่ในโครงการ

- [iart-ai · animation-principles](https://github.com/iart-ai/motion-skills/blob/master/skills/animation-principles/SKILL.md) · 7234e0e
- [Hmzbo · Three.js capture](https://github.com/Hmzbo/animation-skills/blob/main/skills/oss/threejs/scripts/render.mjs) · 30d0a95
- [HyperFrames · layout](https://github.com/heygen-com/hyperframes/blob/main/packages/cli/src/commands/layout.ts) · c8363d4
- [Rea Video · SKILL](https://github.com/JuneYaooo/rea-video/blob/main/skills/rea-video/SKILL.md) · fd85b24
- [Remotion · render-frames](https://github.com/remotion-dev/remotion/blob/main/packages/renderer/src/render-frames.ts) · 40c6287
- [Cinecode · validate_shots](https://github.com/sarpstar/cinecode/blob/main/scripts/validate_shots.py) · 78f1f83
- [Line Art · gait](https://github.com/JDhruv14/line-art-animation/blob/main/lib/gait.ts) · 96cdccc
