# Motion Library Phase 2 • 03 มูฟ → 00 ต้น

ฐาน 67805fd • 24 fps • ใช้ภายใน รอ 00 ตรวจภาพ
[Skill ค้นก่อนสร้าง](../../../.agents/skills/wit-motion-reuse/SKILL.md) · [ทะเบียน](motions.json) · [Adapter](adapter.js) · [ผลวัด](phase2-qa.json) · [ภาพจาก OneScene](proof.jpg)

READY 34 แยกเป็น native 26 และผ่าน Adapter 8 • ADAPT 187 • MISSING 12 คงเดิม
READY ในที่นี้หมายถึงเรียกได้ตามเส้นทางที่ระบุ การอนุมัติภาพรายช็อตยังเป็นของผู้กำกับ

## วิธีเลือกและเรียก

จาก creative/library/motion ลอง `python find.py stop --detail` จะพบทั้งฉาก stop ผ่าน Adapter และ token stop ของ native ที่เลือก f3.brake สำหรับคน ใช้ `python find.py --route adapter` ดูทั้งชุด ถ้าทำงานใน OneScene เดิมโดยไม่มี Adapter ใช้ `python find.py --route native`

โหลดชุด F3, Three และ OneScene เดิมก่อน [ตัวอย่าง Playwright](smoke.py) ใช้ _open_page ของโครงการ เพิ่ม adapter.js ใน page แล้วเรียก WitMotion.init ครั้งเดียวแทน initOneScene ในตัวเรียกของทีม เช่น

```js
await F3Wardrobe.ready
const actor = {
  id: 'runner', type: 'p9', pair: '02/02A', height: 1.70,
  motionTrack: {
    at: [0, 0, -2.5], yaw: 90, start: 0,
    clips: [{id: 'freeze'}, {id: 'flinch', blend: 8}, {id: 'retreat', blend: 8}]
  }
}
const shot = {...scene, actors: [...(scene.actors || []), actor]}
await WitMotion.init({scene: shot, width: 540, totalFrames: 129, fps: 24})
const image = window.frameAt(51).png
```

- ใช้ scene เดิมของผู้เรียก พร้อม textures, glbs และ voiceEnvelopes ตามฉาก ใช้ชื่อ actor ไม่ซ้ำกัน ตัวอย่างมีช่วง [0,129) ตัวละครจะถูกซ่อนนอกช่วง
- `WitMotion.compile(actor)` ให้ ranges และ waypoints สำหรับดูก่อนวางฉาก ตัวอย่าง at คือโคนสะโพกฉายลงพื้น หน่วยเมตร +Y ขึ้น yaw องศา 0 เดิน +Z และ 90 เดิน +X เท้าถอยและการกลับทิศใน escape ตามท่าต้นฉบับ ทางเดินเป็นเส้นตรงบนพื้นราบ ระยะคำนวณจากก้าวและสัดส่วน ห้ามส่ง waypoints ซ้ำกับ motionTrack
- ค่า frames ต่อ clip รวมตัวอย่างต้นและท้าย ใช้ค่าเดิมถ้าไม่กำหนด ค่า blend คือเฟรมเชื่อมที่ **เพิ่มก่อน** ท่าถัดไป ค่าเริ่มต้น 0 คำนวณผลรวมก่อนลงคิวเสียง ห้ามยืดไทม์ไลน์ที่ล็อกไว้เอง การเร่งท่ามากต้องตรวจใหม่
- Adapter ผ่อนความเร็วช่วงเข้าออก blend ยกเท้าว่างเฉพาะช่วงเปลี่ยนฐานที่เสี่ยงไถล และใช้ drawSkirt ของ P9 จัดชายกระโปรง W05 ตามต้นขาโดยไม่แก้ชุดต้นฉบับ
- รองรับคู่คนเท่านั้น ตัวละครอื่นที่ไม่ระบุ motionTrack เรียก binder เดิม กลุ่มนี้ใช้สีหน้า มือ และการหันจาก F3Scenes โดยตรง ไม่รองรับ lookAt, blink หรือ lip-sync ซ้อน และยังไม่ทดสอบการเดินต่างระดับ การชนฉาก และการตัดมุมกล้องทุกแกน
- ภายในใช้ F3Scenes.sample/project และ P9.drawPart ลง texture ของ cutout ผูกผ่าน bindActor ของ OneScene สลับตัวอ้างอิง Core เฉพาะช่วงเริ่มต้นแบบ synchronous แล้วคืนทันทีด้วย finally ใช้กับ stage_runtime.js รุ่นที่จับ Core ก่อน await แรก ทดสอบ smoke ซ้ำหากเปลี่ยนรุ่น การส่งไฟล์ฉากเข้า CLI เดิมลำพังจะไม่โหลด Adapter

## Preview และผลตรวจ

[ภาพรวมทั้ง 8 ท่า](contact.jpg) จาก preview.mp4 ยาว 22.25 วินาทีที่ส่งแยกจาก Git ดูสามชุด W05/T05, 02/02A, 07/07A เทียบกันที่ความสูงทดสอบ 1.70 ม. เท่ากัน ภาพถอดจาก texture ของ binder ด้านข้าง กริดเลื่อนทุกครึ่งเมตร ค่าล่างขวาเป็น x โลก ใช้ 8 เฟรมเชื่อมแต่ละคู่ ตัวเลขด้านล่างเริ่มหลังช่วงเชื่อมและรวมเฟรมท้าย

|ท่า|เฟรมใน Preview|ช่วงล็อกเท้ารวมสามชุด|เท้าอีกข้างเลื่อนสูงสุดใกล้พื้น มม./เฟรม|
|---|---|---:|---:|
|freeze|0–35|105|0.21|
|flinch|44–73|114|0|
|retreat|82–128|165|2.90|
|flee|137–172|63|0|
|glance|181–225|96|0|
|stop|234–263|71|1.15|
|cover|272–309|138|0|
|escape|318–533|540|16.24|

- วัดครบ 1,602 เฟรมตัวละคร รวมช่วงเชื่อม 21 ครั้ง ตัวเลขในตารางรวมรอยต่อก่อนเข้าท่า ตรวจ replay ย้อนเฟรม และสุ่มอีก 7 มุมที่กลางท่า ตัวอย่าง WebGL ใน proof.jpg เป็นการทดสอบแยก W05/T05 ที่ F18, F51, F106 ของ freeze → flinch → cover บน prop_turntable
- ช่วงต่อเนื่องที่ส้นหรือปลายเท้าอยู่ใกล้พื้นทั้งสองเฟรม (±1.5 หน่วยภาพ P9) เลือกจุดรับน้ำหนักหนึ่งจุดแล้วชดเชยระยะ root ตามจุดนั้น ตรวจซ้ำจาก waypoint ที่ OneScene อ่านจริง 1,292 ช่วง คลาดต่ำกว่า 0.001 มม. ตามข้อจำกัดทางคณิตศาสตร์ของตัวล็อก วัดจากจุด Rig ด้านข้าง ยังไม่วัดขอบรองเท้าในภาพทุกมุม
- [test.cjs](test.cjs) เก็บ slip, rawSlip ก่อนล็อก และ otherSlip แยกเท้าอีกข้างในหน่วยเมตรต่อเฟรม ค่า acc เป็นผลต่างอันดับสองสูงสุดของตำแหน่งข้อต่อและจุดรองเท้าในระนาบด้านข้าง (ม./เฟรม²) ค่า seam ตรวจตั้งแต่เฟรมเชื่อมแรกจนถึงท่าถัดไปเฟรมที่สอง ค่าสูงสุดที่รอยต่อ 0.092385 ตอนเข้า flee จากรอบก่อนผ่อนจังหวะ 0.215521 ตอนเข้า glance
- จุดให้ 00 ดูก่อนใช้งานจริง ได้แก่ ปลายรองเท้าใน flee F160 (acc 0.272) และ escape F517 (0.269) มีการเปลี่ยนความเร็วสูงขณะวิ่ง รวมถึงการเลื่อนเท้าอีกข้างใน escape ห้ามตีความค่าล็อกเท้าว่าทุกจุดนิ่งหรือทุกท่าผ่านภาพแล้ว

## ทำซ้ำแบบออฟไลน์

ผลด้านล่างอ้างอิง 0cf9c3d ใช้ SHA นั้นเมื่อเทียบ phase2-qa.json ดูผลหลังแก้ที่ [Phase 2.1](PHASE21.md)

ใช้ Node, @napi-rs/canvas, FFmpeg และ F3 ที่ build ไว้ใน creative/pose_rig/output หรือตั้ง F3 เป็นพาธเต็มไปยัง output ของรุ่นเดียวกัน สำหรับ smoke ใช้ Playwright และ Chromium

```sh
out=$(mktemp -d)
node test.cjs > "$out/qa.json"
cmp "$out/qa.json" phase2-qa.json
python test_search.py
node preview.cjs "$out/preview.mp4"
CHROME=/usr/bin/chromium python -B smoke.py "$out"
node inventory.cjs | cmp motions.json -
```
