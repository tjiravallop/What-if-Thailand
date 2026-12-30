# Motion Library • 03 มูฟ → 00 ต้น

[Phase 2.1 • ปลายเท้า WebGL และข้อมูลส่ง 04](PHASE21.md)

[Phase 2 • คู่มือเรียก 8 ท่าผ่าน Adapter และ Preview](PHASE2.md) • ฐาน 67805fd บน wit/library/motion • รอรีวิว

[ทะเบียน JSON](motions.json) มี 233 ID รวมรายการที่ขาด นับตามท่าและชุดคิวที่นำกลับมาใช้ได้ ไม่ได้นับทุกช็อต ทุกมุม หรือทุกคู่เสื้อผ้า

|กลุ่ม|READY|ADAPT|MISSING|
|---|---:|---:|---:|
|P9 R9–18 รวม Master F3|30|127|0|
|P9 เหลียวมองเพิ่มจากท่าฐาน|4|0|0|
|P4 คีย์และลำดับ + P6 ฉาก|0|20|0|
|P3-G รวมการเคลื่อนพร็อพ|0|15|0|
|เดโมเก่า เส้นทางโลก งานตอนและ pilot|0|25|0|
|ความต้องการ P6 ที่ไม่พบคีย์เฉพาะ|0|0|12|
|รวม|34|187|12|

## ค้นจากโฟลเดอร์นี้

```sh
python find.py --status READY
python find.py เดิน --domain human
python find.py M095 --detail
python find.py g.touch --detail
python find.py --status MISSING
```

ผลย่อเรียงสถานะ ID ประเภท คำอธิบาย token และรหัสคำค้นที่เกี่ยวข้อง ใช้ --detail ดูที่มาและการปรับความเร็ว ระยะ ทิศ ตัวละครใน adjustments ข้อมูลดิบอ้างด้วย controls[ชื่อกลุ่ม] ใช้ requests ค้น M026–100 ทั้ง 75 ข้อเป็นทางเลือกตั้งต้น สถานะเป็นของ ID เท่านั้น เช่น M070 พบ run แต่ยังต้องจัดทางหลบคน และ M098 ต้องต่อสองท่า

**READY ผ่าน Adapter** อีก 8 ท่าคน ใช้ motionTrack ตาม [คู่มือ](PHASE2.md) และดูด้วย `python find.py --route adapter`

**READY แบบ native** คน 12 ซอมบี้ 14 ผ่านการส่งคีย์จาก [OneScene](../../../.agents/skills/wit-stage-onescene/engine/toon_3d_core.js) ถึง [P9](../../../.agents/skills/wit-production/scripts/angle.js) หลังโหลด bundle F3 ทั้งสาม ใช้ type, pair, zombie ที่ actor และใช้ oneScene.motion ที่ waypoint เท่านั้น ตัวอย่าง f3.zRunChase ใช้ run หรือ chase กับ 02/Z02 ส่วน run กับคนเป็น f3.run

- at เป็นเมตร +Y ขึ้น เปลี่ยนช่วงเฟรมเพื่อเปลี่ยนความเร็วโลก ระยะขาไม่ได้ปรับตามอัตโนมัติ ท่าวนใช้เวลาโลก t และ phase การเหลียวใช้ u แยกกัน
- ท่าครั้งเดียวกำหนด u0=0 จุดต้นและ u1=1 จุดถัดไป ใส่ u=1 ที่จุดสุดท้ายหากต้องค้าง มิฉะนั้นช่วงกลางอาจวนทุกวินาที ตั้ง autoYaw=false และใส่ yaw องศาเองเมื่อจะหมุนตามบท โดยเฉพาะ turn เพราะตัวส่งตั้ง turn=0
- ไม่สลับคนกับซอมบี้โดยตรง ตรวจระยะมือ เท้า เสื้อ และพร็อพหลังเปลี่ยน pair

**ADAPT** ใช้ scene ผ่าน F3Scenes.sample และ project หรือปรับ sequence และคิวเฉพาะช็อตตาม source ก่อนใช้กับ OneScene ระวัง stop ใน P9 คนเป็นเบรกวิ่ง ส่วน p4.stop หยุดเดิน ตัวละครคู่ดู scene.cast ทั้งชุด โดย domain อิงผู้แสดงหลักของ scene เส้นทาง world.stride ใช้พื้นราบคนเดินหรือวิ่งเท่านั้น [รายการเฉพาะงาน](recipes.json) รวมแหล่งข้ามสาขา อ่านด้วย git show SHA:path

**MISSING** ในขอบเขตซอร์สที่สำรวจ ยังไม่พบการแสดงเฉพาะ M039 กอดอก M040 ดูนาฬิกา M044 ปิดปาก M051 ถอนหายใจ M052 กำหมัดโกรธ M054 กุมท้อง M055 เช็ดเหงื่อ M078 ปิดประตู M082 ประคองเด็ก M083 สะพายกระเป๋า M084 ลากกระเป๋า M085 เบียดผ่านคน ตรวจ [ชิ้นมือ](../../pose_rig/p9/hands/README.md) และสีหน้าก่อนเสนอสร้าง เช่น fist มีอยู่แล้ว ส่วน ep2.sighCue ใช้ freeze แทนจังหวะถอนหายใจ

## หลักฐานและขอบเขต Phase 1

- Master 78 คนและ 18 ซอมบี้ รวมอยู่ใน 157 ฉาก มี 5 ชื่อใช้ร่วมกัน R8 อีก 5 ท่าผูกผ่าน r8 ตรวจ [ภาพคีย์](../../pose_rig/p9/motion/poses.jpg) [ภาพรวมฉาก](../../pose_rig/p9/scenes/overview.jpg) [ซอมบี้ห้าแบบ](../../pose_rig/p9/review/zombie_5modes_0_180.gif)
- [เดินวิ่ง](../../stage_motion_demo/preview_540.mp4) [BTS](../../bts_visual_demo/preview_540.mp4) [EP001 G5](../../../episodes/EP001/v1.4/g5/G5-cut.mp4) [EP002](../../../episodes/EP002/motion/EP002_R02_SH15_SH16_preview_540p.mp4) [EP003](../../../episodes/EP003/r04/preview/EP003-R05-contact.jpg) [P3-G](../../p3g/motion/POLISH.md) ใช้ดูบริบทเดิม S47 เป็น replay จึงไม่นับท่าเพิ่ม
- ตรวจซ้ำด้วย `node inventory.cjs | cmp motions.json -` เมื่อมี creative/pose_rig/output เดิม หรือกำหนด F3 ไปที่ output ของซอร์สตรงกัน มี p6.js อยู่โฟลเดอร์แม่
- ตรวจค่าข้อต่อ 10,710 ตัวอย่างจาก 260 คู่คน × 12 token และ 30 คู่ซอมบี้ × 15 token ที่เฟรม 0/9/24 มุม 0/90/180 ตามลำดับ รวม run และ chase ซอมบี้เป็น ID เดียว ตรวจ sample/project 885 ครั้งด้วยคู่แนะนำและ W05/T05 หรือ 02/Z02 ตรวจ R8 แปดมุมและสุ่มต้นกลางท้าย P4/P6 รายการ source only ตรวจซอร์สเท่านั้น ไม่มีการเรนเดอร์หรือรับรองภาพทุกคู่

## [Skill ค้นก่อนสร้าง](../../../.agents/skills/wit-motion-reuse/SKILL.md)

1. ให้ AI แยกเจตนา ผู้แสดง คู่สัมผัส มือ พร็อพ ระยะ เฟรมและทิศจากบท ค้นด้วยคำไทย ชื่ออังกฤษ และ M ผ่าน find.py แล้วเปิดเฉพาะ ID ที่ใกล้เคียง
2. คัดตัวละครและจุดสัมผัสก่อนจัดลำดับ READY แล้ว ADAPT ตรวจหลักฐานเดิม ไม่แทนเอื้อม M095 ด้วยพุ่งกัด lunge ห้ามสรุป MISSING จากคำค้นว่าง
3. ส่ง 00 พร้อม ID, token, pair, เฟรม, จุดสัมผัส, ที่มาและสิ่งที่ต้องปรับ หากยังขาดให้ระบุส่วนที่ต่อของเดิมได้ก่อนเสนอสร้าง
4. ขั้นถัดไปเสนอให้ 00 เลือกท่าที่ใช้บ่อย เช่น call, point, giveItem เพื่อทดสอบตัวเชื่อม F3Scenes แยกจาก Engine รอบต่อไป

## Hardening 01 • INT-GAP-01 / 02 / 04

ใช้ Adapter หลังโหลด F3 ตาม PHASE2.md ที่ 24 fps บนพื้นราบ ดู [ตัวอย่าง 216 เฟรม](pilot-fixture.cjs) อิง integration-pilot 3be0a46 กำหนด at เป็นตำแหน่งสะโพกบนพื้นเฟรมแรก ตัวอย่างไม่ได้เลื่อนจุดกำเนิดให้กลางเวทีแบบ Pilot

- ส่ง motionTrack ผ่าน WitMotion.init ตามเดิม เลือกกลุ่ม WitMotion.masterIds สำหรับ f3.idleBreath, f3.walk, f3.run, f3.brake, f3.turn ใช้ F3Rig.sequence โดย frames รวมทุก cycles ส่วน blend นับเพิ่มก่อนท่า แยก track จาก 8 ท่า WitMotion.ids ที่ใช้ P9
- OneScene ที่มี sequence อยู่แล้วเปลี่ยนบล็อก safeM และ project เป็น `const p = WitMotion.projectMaster(rig, s, relYaw)` โดยใช้ sample และมุมเดิม
- F024–029 ขณะ Blend ไม่มี cycleTravel ทำให้ undefined × 0 เป็น NaN แม้ root รับผิดชอบระยะแล้ว ถ้าขาดให้ใช้รอบก้าวจาก rig.sample ของ walk/run และใช้ 0 สำหรับท่าไม่วนระยะเท่านั้น ค่า NaN/Infinity ที่ส่งเข้ามาหรือพิกัดข้อต่อผิดต้องหยุดก่อนวาด
- เรียก `collect(WitMotion.compile(cfg), {actor:'G03',surface:'landing_tile'})` จาก contacts.cjs ส่งแยกต่อ actor ตรวจการลงหลังยกเท้าอย่างน้อย 2 เฟรม เว้นก้าวอย่างน้อย 4 เฟรม เบรกตรวจสัมผัสตั้งแต่ครึ่ง Blend ล็อก marker ที่รับน้ำหนักต่อเนื่องบนแกนเดิน
- [ตัวอย่างส่ง 04](events-f3.json) ใช้ frame รวม, foot R/L, part จุดสัมผัส, at_m โลก +Y ขึ้น, speed_mps ความเร็วสะโพกเฉลี่ยจาก ±2 เฟรม, pan และ surface จากผู้เรียก ส่ง turn_pivot ครั้งแรกต่อท่าเมื่อ face ต่ำกว่า 0.85 และปลายเท้าขวาปักตามคีย์ F3 นี้ ห้ามยึด F162 ตายตัว หาก 04 เลือกใช้ scuff กับ selector 81afe91 ใช้ forAudio04(data) เพียงชุดเดียว เก็บ source_type เดิมไว้
- ตั้ง F3 ไปยัง pose_rig/output ตาม setup.cjs แล้วรัน `node hardening.cjs`, `node test.cjs`, `python test_search.py` ตรวจ 3 ชุดทั้งไปและย้อน ตรวจ marker โลกที่เลือกเป็นเท้าปัก 196 ช่วงต่อชุด ค่าคลาดต่ำกว่า 1e-9 เมตร ตรวจภาพ Canvas บางเฟรมกับ OneScene binding และเทียบ JSON 32 เหตุการณ์เดิม การทดสอบนี้ไม่วัดการไถลในภาพจากกล้องจริง

## Universal Acting • Phase 1

[สกิลในคลัง](SKILL.md) · [ตาราง Motion ID, Preview และผลตรวจ](ACTING.md) · [Recipes](acting-recipes.json) · [Schema](acting.schema.json)

โหลด acting.js ต่อจาก adapter.js ก่อนใช้ WitMotion.init หรือ compile เตรียมตัวละครมนุษย์แบบเดี่ยวตาม PHASE2.md เลือกสูตรที่ตรวจจากทะเบียนแล้ว

```js
const recipe = recipes.find(r => r.id === 'A04')
const cfg = {id:'ACT1', pair:'W05/T05', type:'p9', height:1.68,
  motionTrack:{at:[0,0,0], start:305, acting:{recipe, controls:{
    transition:'f3', direction:90, speed:1, intensity:1
  }}}}
const track = WitMotion.compile(cfg)
const data = require('./contacts.cjs').collect(track, {
  actor:cfg.id, surface:'landing_tile',
  terrain:e=>({ground_height:e.at_m[1],step_index:null,slope_angle:0,terrain_segment:'landing'})
})
```

- direction คือ yaw องศา speed 0.5–2 ใช้ย่อขยายเวลาท่า intensity 0–1.25 ปรับมุมมองและความเอียงศีรษะ โดยเว้นท่าพร็อพจากการปรับเอียง
- anticipation ระบุเฟรมเตรียมเข้าท่าถัดไปทั้งสองรอยต่อ recovery ค้างหลังจังหวะสุดท้าย ทั้งคู่ 0–48 เฟรม ระบุ duration เป็นจำนวนเฟรมรวมเมื่อล็อกเวลา ระบบกันช่วงเปลี่ยนและค้างก่อนแบ่งส่วนที่เหลือตามสัดส่วน ห้ามใช้ duration ต่ำกว่าผลรวมดังกล่าวบวก 6 เฟรม
- pose ผสมข้อต่อ P9 ส่วน f3 ใช้ F3Rig.sequence วิ่งเข้าเบรกของ A04 ก่อนต่อ pant ด้วย pose เสมอ ใช้ cycles เฉพาะ gait การปรับเวลาใหม่ต้องตรวจ Contact ทุกครั้ง
- terrain รับ object หรือ callback ต่อ Event ตาม contract_proposal.json ที่ 27b1d12 ใช้เพื่อแนบข้อมูลเท่านั้น ตำแหน่งพื้นและทางเดินเป็นของ OneScene ละ terrain เพื่อคงสัญญาเดิม
- ผล QA ใช้หน่วย มม. slip กับ other วัดต่อเฟรม peak กับ seam วัดผลต่างอันดับสอง peakAt คือ [เฟรมท้องถิ่น, index ใน WitMotion.joints] ส่วน cross เก็บ [เฟรมท้องถิ่น, ข้างแขน]
- เรียกจากโฟลเดอร์นี้ โดยตั้ง F3 ตาม setup.cjs ใช้ Node พร้อม @napi-rs/canvas, FFmpeg และ Python พร้อม jsonschema

```sh
python acting.py เดิน --emotion ระแวง
python -B test_acting.py
node acting-test.cjs
node acting-qa.cjs
node hardening.cjs
node test.cjs
mkdir -p /tmp/acting-output
node acting-preview.cjs /tmp/acting-output
```

ตัวเลือก `node acting-qa.cjs /tmp/acting-output` เขียนรายงานและ Events ใหม่ไว้เปรียบเทียบ ก่อนเรนเดอร์ให้ใช้โฟลเดอร์ที่ยังไม่มีคลิปชื่อเดียวกัน

## Universal Emotional Acting • Phase 2

[สกิลและตัวอย่าง](emotional/SKILL.md) · [สัญญาสำหรับ 02](emotional/emotion.schema.json) · [Drive ภายใน](https://drive.google.com/drive/folders/1ik12ggr0t_q1TKwXKSl8iUR5TkJ0_CgC)

- ทดสอบแบบปิดเสียงด้วย Gallery 12 ชุด Stride 6 ชุด และ Sequence 3 ชุด ที่ 24 fps ตัวเลขบนจอเป็นข้อทดสอบ มีเฉลยแยกใน Answer_Key.csv สลับ W05/T05, 02/02A และ 07/07A ตามหมายเลข ไม่ได้เทียบทุกท่ากับทุกชุด
- โหมด blind ใช้ภาพศีรษะพื้นฐานที่ไม่เรียก expression ตามอารมณ์ เนื่องจาก Rig รุ่นนี้ไม่มี neutral ในแผ่นหน้าด้านข้าง จึงใช้มุม 45° แทนช่วงที่ต้องเรียกแผ่นนั้น ความละเอียดของทิศมองจึงลดลง สัญญา 02 ยังรอเทียบกับไฟล์จริง ตรวจ assets 6d97fc6 แล้ว
- ทดสอบจากโฟลเดอร์ motion ด้วย node emotional/test.cjs และ node emotional/trials.cjs แบบไม่เรนเดอร์ หากต้องสร้างใหม่ให้ส่ง path โฟลเดอร์ว่างต่อท้าย trials.cjs ผลอยู่ใน emotional/qa.json หน่วยเดียวกับ Phase 1 โดย peakAt นับจากต้นข้อ ทดสอบ seek กลับจากปลายข้อไปกึ่งกลาง
- รวม 1,505 เฟรม ล็อกเท้า 1,426 ช่วง คลาดต่ำกว่า 0.001 มม. เท้าอิสระใกล้พื้นขยับสูงสุด 9.1 มม./เฟรม ไม่พบแขนผ่านแกนลำตัวตามเกณฑ์ประมาณใน ACTING.md การขยับปลายเท้าซ้ายใน Sequence 1 F159 มีผลต่างอันดับสองสูงสุด 214.7 มม./เฟรม² จากท่าวิ่งเดิม ตรวจด้วยสายตาก่อนใช้จริง การทายอารมณ์ยังต้องทดสอบกับผู้ชม

## Multi-Actor Interaction Phase 1

[สกิล](interaction/SKILL.md) · [สูตร](interaction/recipes.json) · [สัญญาและผลตรวจ](interaction/README.md) · [JSON Schema](interaction/interaction.schema.json)

## Multi-Actor Interaction Phase 2

[Skill](interaction2/SKILL.md) · [QA และ Performance](interaction2/REPORT.md) · [สัญญา Anchor และ Audio](interaction2/contract.schema.json) · [ข้อมูลวัด](interaction2/performance.json)
