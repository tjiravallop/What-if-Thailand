# 03 / OneScene · Prop Attachment v1

ขอบเขต internalOnly ใช้เป็น adapter หลังฉายภาพ P9 ภายในเครื่อง ไม่มีการลงทะเบียนกับ Engine อัตโนมัติ

- อ่าน schema.json แล้วตรวจ pair, prop, motion, anchor กับทะเบียนต้นทางและ catalog.json ค่า world ใช้ตอน placed เท่านั้น เวลาเป็นเฟรมเต็มเริ่มที่ 0 ที่ 24 fps หนึ่ง track ต่อ instance ต่อช็อต
- โหลด attachment.js หลัง rig แล้วใช้ projected actor จาก F3Scenes.project(...).list[i] ให้ 03 ส่งท่าแต่ละเฟรมแบบอ่านอย่างเดียว กำหนด world เป็นจุดวางในพิกัด local ของ actor ที่ฉายใหม่ทุกเฟรมด้วย v.local(x,y,z) ต้องใช้จุดอ้างอิงฉากเดิม
- PropAttachment.anchors(v.p) คืน [x,y,z] ในหน่วย P9 ก่อน zoom แกน x ขวา y ลง z เข้ากล้อง บวก v.origin ครั้งเดียวเมื่อเข้าฉาก ซ้ายขวาตามตัวละคร ไม่มี flip ซ้ำ มุม 0 ด้านหน้า 90 หันขวาจอ
- เรียก resolve ทุกเฟรมล่วงหน้ารวมเฟรมเปลี่ยน state เพื่อจับ MISSING ก่อน seek ผลก่อน event แรกเป็น null จากนั้นคืน state, owner, pos, visible โดย pos เป็นจุดจับก่อนชดเชย pivot ภาพ กรณี stored ให้ซ่อนวัตถุ
- placed → pickup → held → use → held → stored → pickup ได้ หรือเริ่ม held สำหรับของสวม ใช้ transfer หลัง held/use ระบุ to อีกมือและ duration จบด้วย held/use ฝั่งรับเมื่อครบเวลา ใช้ smoothstep ระหว่างสองมือ owner เปลี่ยนครั้งเดียวตรงครึ่งเวลา ระยะเกิน limit ให้หยุดและรายงาน ห้าม teleport
- paint ใช้เฉพาะ projected pose ชั่วคราวแบบ synchronous ส่ง drawHand(context,key,skin) คืน true เมื่อวาดแทนมือเดิม และ drawBody(context,far หรือ near) รอบ torso ดู proof.js สำหรับ pivot ภาพ การวางใต้ฝ่ามือ การบังตาม yaw และการปิด phone เดิม อย่าเปิด native phone พร้อมตัวแทนใหม่ ขวดใช้ native palm โดยตรง
- ค่าตัวอย่างสำหรับ scroll ใช้ limit 18 หน่วย ค่าเริ่มต้น 16 ต้องตรวจใหม่ตามขนาดตัวละคร

```js
const A = PropAttachment
A.validate(track.events)
const binding = A.resolve(track.events, frame, v.p, world, 18)
if (binding?.visible) queueProp(track.prop, binding, v.origin)
```

queueProp เป็น callback ของ host ต้องจัดลำดับตามชั้นใน proof.js เอง ภาพ GLB ตัวอย่างอ่านเฉพาะ mesh และ base color ของสองไฟล์นี้ ห้ามสรุปว่าใช้กับ GLB ทั้งหมดได้
