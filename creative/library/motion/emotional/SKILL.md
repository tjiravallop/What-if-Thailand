---
name: wit-emotional-body
description: เลือกภาษากายจากอารมณ์และสถานการณ์บน Motion เดิมของ Signal Studio ส่งคิวให้ 02 และทดสอบแบบปิดเสียง
---

# จากบทสู่ภาษากาย

1. ค้น `python ../find.py` และ `python ../acting.py` ก่อน เลือกฐานที่เท้าและระยะตรงบท เช่น A04 วิ่งเข้าเบรก A06 หนี ใช้ idleBreath เมื่อต้องยืนกับที่ ห้ามเรียกท่าใหม่เพราะขาดเพียงอารมณ์
2. แยกการกระทำ เหตุให้เปลี่ยนใจ และจุดมอง เลือกจาก catalog.json ด้วย `python contract.py ระแวง --style Cinematic --intensity 85` ใช้ชื่ออังกฤษถ้าคำไทยกำกวม ตารางเรียงเป็น bodyAction, คำค้น, มุมลำตัว, ยกไหล่ตามแกนภาพ, ก้มศีรษะ, หันศีรษะ, เลื่อนสะโพก และมุมต้นแขนกับท่อนแขนขวาแล้วซ้าย วัดมุมเป็นองศา ระยะเป็นหน่วย Rig
3. ระบุ intensity 0–100 และ actingStyle เลือก Subtle เมื่อท่าใกล้กล้อง Cinematic เป็นฐาน Cartoon ขยายท่า Comedy เน้นแรงช่วงเข้า เลือก Surprise เมื่อผงะแล้วคืน Shock เมื่อค้าง เลือก Angry ระดับต่ำแทนหงุดหงิด ปรับจังหวะตามเหตุจริง
4. ตรวจ emotion.schema.json ใช้ gazeTarget เป็นองศาหันเพิ่มจากท่าฐาน หรือ null เพื่อใช้ค่าจากตาราง onsetFrames คือเวลาเข้าท่า holdFrames ต้องมีอย่างน้อยหนึ่งเฟรม releaseFrames คือเวลาคืนฐาน ผลรวมทุกคิวต้องตรงจำนวนเฟรมใน track รวม Blend และ recovery ที่ 24 fps ใช้ช่วงคืนก่อนเปลี่ยนอารมณ์เพื่อลดการกระโดด
5. โหลด body.js หลัง adapter.js และ acting.js ตัวอย่าง Node จากโฟลเดอร์นี้ หลัง F3Wardrobe.ready

```js
const {sets,config}=require('./trials.cjs')
const cfg=config('W05/T05',sets.Gallery[0])
cfg.motionTrack.body.cues=[{emotion:'Fear',intensity:85,actingStyle:'Cinematic',
 bodyAction:'guard',gazeTarget:null,onsetFrames:8,holdFrames:38,releaseFrames:8}]
const track=WitMotion.compile(cfg)
```

6. ใช้กับ motionTrack.acting ของคนเดี่ยว มุมข้าง พื้นราบ หลีกเลี่ยงท่าจับของที่ล็อกมือ หากจำเป็นให้ตรวจจุดสัมผัสใหม่ แยกคิวส่ง 02 ออกจากท่า ไม่แก้ใบหน้าหรือเพิ่ม FX ปิด blind เมื่อส่งต่อให้ระบบกำกับใบหน้า ตรวจ Contract จริงก่อนเชื่อม
7. ทดสอบตาม README ก่อนส่งคลิปให้ผู้ชมทาย เก็บคำตอบก่อนเปิดเฉลย บันทึกคู่ที่สับสน ช่วงเฟรมและความมั่นใจ แยกผลการรับรู้ออกจากผลเชิงตัวเลข
