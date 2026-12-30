# 03 มูฟ · EP001 V5.1 → OneScene

[แผนรายช็อตและที่มาของ ID](PLAN.md) · [Manifest](motion-manifest.json) · [Sampler](onescene.mjs)

ใช้ Shot List `47b18b5` กับ Motion `8cd2269` และ Expression `3ee4ab8` แบบอ่านอย่างเดียว เก็บ gate จากต้นฉบับไว้ ไฟล์ runtime ต้องใช้เพียง manifest กับ sampler

```js
import {prepare} from './onescene.mjs'
const url = new URL('./motion-manifest.json', import.meta.url)
const plan = await (await fetch(url)).json()
const timing = {} // ใส่เฉพาะ take ที่ 04 วัดเวลาแล้ว
const {sample, shots, routeSegments} = prepare(plan, timing)
const cue = sample(1126) // cue.g03.leftTouch === 1
const shot = shots.find(s => s.id === cue.shotId)
```

## การประกอบ
- เฟรมรวม 24 fps เริ่ม 0 ช่วง runtime [start,end) ส่วน f1 ของ take รวมเฟรมท้าย อ่าน sample ใหม่เมื่อ seek และยิง audioEvents ครั้งเดียวเมื่อเล่นผ่านเฟรมนั้น sampleRef ชี้เสียงต้นทางให้ 04 เลือก
- ผูก actorId ผ่าน castAliases กับตัวละครจริง pair ที่เป็น null รอฝ่ายจัดฉากกำหนด ใช้ motionIds ตัวแรกเป็นฐาน ตัวถัดไปเป็นท่าเสริม อ่าน bindings เพื่อเลือก waypoint หรือ adapter ตามที่มี ADAPT เป็นแหล่งท่าเดิมที่ต้องผูกกับ rig และจุดสัมผัสในฉาก เช่น S13 ใช้แขนซอมบี้ร่วมกับคิวจับแขน และ S25 ต้องผูกบัตรเข้ามือ g.split อ้างไฟล์คนละ commit
- อ่าน channels เป็นคีย์เฉพาะตอน ค่าแบบน้ำหนักใช้ 0–1 ส่วนมุมและดัชนีใช้ค่าตามชื่อช่อง ดู channels.json สำหรับจุดเปลี่ยน ใช้ phase เป็นเวลาสัมพัทธ์ในช็อต ห้ามเริ่มวงก้าวใหม่เมื่อข้ามคัตบนทางเดิม
- ส่ง body ให้ Motion และ facialExpression เมื่อ applyFace เป็นจริง ใช้ faceNote กำกับ อ่าน gazeTarget ตามลำดับเป้าในฉาก แปลงเป็นมุมและพิกัดสายตาสองแกนด้วย interaction2/gaze.cjs ก่อนแทนค่าเริ่มต้น ปิด FX และ lip sync ผู้บรรยาย
- S19–21 ใช้เส้นทางเดิมเป็นเมตร +Y ขึ้น yaw องศา แยก routeSegments ที่ F1164 ห้ามเชื่อมตำแหน่งข้ามเวลา G03.csv ให้ตำแหน่งและ rootSupport ส่วน support ใช้เท้าจาก polish.cjs ระหว่างขึ้นรถ โดยเฉพาะ F1208–1215 ขวา และ F1216–1221 ซ้าย ใช้ steps.cjs บนบันได คงแตะ F1126–1128 พิกัด Local_m ผูกกับ G03 เท่านั้น
- เมื่อ source มีค่า ให้อ่านภาพจริงจากช็อตต้นทางก่อนครอป งดเล่นท่าซ้ำ S02 ใช้ S13 และ S47 ใช้ S14 รวม F742 จริง ห้ามกลับภาพ S45 ใช้ W05/T05 คลิปแตะกระดุม F2940 คุมแนวตา S49 ในกล้องจริง

## เวลาเสียง
ตัวอย่างจำลองสำหรับ prepare(plan, timing) ใช้เฟรมรวม end ไม่รวมปลาย
```json
{
  "V51_S06":{"start":216,"end":350},
  "V51_S35":{"start":2112,"end":2260,"marks":{"2206":2210}},
  "V51_S48":{"start":3072,"end":3190,"pauseStart":3120,"resume":3132}
}
```
start/end ใช้ตรวจงบเสียง ส่วน marks เลื่อนคิว * และคีย์ร่วมแบบเชิงเส้นระหว่างจุดล็อก S06 เลื่อนประตูตาม end อัตโนมัติ คงช่องว่าง S05 และ S48 S34 ต้องส่ง bangChak เท่ากับ 2064 หากชนคิวให้ส่งกลับ 04 ปรับเสียง รอเสียงจริงโดยเฉพาะ S02 และ S34 ตาม ttsPending

## ตรวจซ้ำเมื่อเปลี่ยนข้อมูล
รัน `python build.py && node test.mjs` ในโฟลเดอร์นี้ ใช้ Python พร้อม jsonschema และ Git ที่มีทั้งสาม commit ตัวสร้างอ่าน cues.txt และ channels.json แล้วเขียน PLAN.md กับ manifest ทดสอบข้อมูล เฟรม และ seek การสัมผัสบน rig จริง การบังในกล้อง และเสียงสุดท้ายรอตรวจใน OneScene
