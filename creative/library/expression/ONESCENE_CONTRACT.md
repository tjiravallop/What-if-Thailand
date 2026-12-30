# 02 → OneScene / 03 / 06 · Adaptive Emotion FX v2

internalOnly · opt-in Canvas2D · เวลาเฟรมจำนวนเต็ม 24 fps · ใช้ [schema](adaptive.schema.json) และ [cue](adaptive.example.json) โหลด expression.js ก่อน adaptive.js

## การเชื่อมต่อ

1. เลือก v2 ที่ระดับผู้เรียก ถ้ายังใช้ v1 ให้เรียก WitExpression.draw แบบเดิมต่อไปและใช้ schema.json เดิม ระบบ v2 ใช้ defaults ก่อนส่ง cue ให้ painter และปิดการวาดสัญลักษณ์แบบเก่าด้วยโหมด C
2. เก็บ transform จาก Canvas2D ที่วาดจริง หรือให้ OneScene ฉายตำแหน่งลงพิกเซลของ overlay สุดท้าย ต้องรวมกล้อง ขนาด viewport และการกลับด้านก่อนส่ง ห้ามใช้พิกัด texture 512² เป็นพิกัดจอโดยตรง
3. วางแผนล่วงหน้าต่อช็อตจากเฟรมทั้งหมด ประมวลผลตามเวลาเริ่ม แล้วเรียงตัวหลักก่อนตัวรองที่เริ่มพร้อมกัน เรียก reserve หลังเลือกแต่ละคน เก็บ history ข้ามช็อตในเวลาเดียวกันสำหรับ cooldown
4. ตอนเล่นหรือ seek เรียก paint ที่เฟรมโลก ตำแหน่งด้านหลังต้องวาดบนชั้นโปร่งใสเหนือฉากหลังและใต้ตัวละคร ส่วนด้านหน้าอยู่เหนือคนก่อนซับ ตรวจ depth และตัวบังใน OneScene เพิ่ม ห้ามซ้อน blink/lip sync เดิมกับ painter ที่ควบคุมจุดเดียวกัน

```js
const q = {...AdaptiveFX.defaults, ...cue}
const tracks = []
const base = q.startFrame ?? 0
const span = q.onsetFrames + q.holdFrames + q.releaseFrames
for (let i=0; i<span; i++) {
  const f = base+i
  // ผู้เรียกเตรียม canvas ชั่วคราวที่ตั้งกล้องและ transform รายเฟรมแล้ว
  const {ctx,actor,t,u,body,occluders} = sampleShot(f)
  WitExpression.draw(ctx,actor,q,f,t,u,'C',head=>{
    tracks[i] = {...head,body,blocked:occluders}
  })
  tracks.length=i+1
}
const plan = AdaptiveFX.compile(q, {
  actor:'actor-1', width:432, height:768, safe:{x:16,y:26,w:400,h:710},
  blocked:[{x:24,y:635,w:384,h:92}], reserved,
  readable:false, bodyClear:false, quiet:false, accent:false, punchline:false
},tracks,history)
AdaptiveFX.reserve(plan,reserved)
history.push(...plan)
AdaptiveFX.paint(backOverlay,plan,frame,'behind')
AdaptiveFX.paint(frontOverlay,plan,frame)
```

sampleShot เป็นจุดเชื่อมที่ 03 จัดให้ ใช้ reserved เป็น object ว่างและ history เป็น array ว่างตอนเริ่มไทม์ไลน์ใหม่ ใช้ actor ID คงที่ต่อคน แยกจาก pair

## รูปข้อมูล

- tracks[i] อ้างเฟรมภายใน cue มี box {x,y,r} ศูนย์หัวกับรัศมีเผื่อ, id รหัสหัว, yaw องศา 0–359, front boolean, transform เป็น DOMMatrix จากช่องหัว 224² ไปจอ ส่วน body, safe, blocked และ bounds ใช้ {x,y,w,h} ซ้ายบนหน่วยพิกเซล ขวาและล่างเป็นบวก ช่วงที่ไม่เห็นหัวให้เว้น track
- blocked ของ scene ใช้กับซับหรือ UI คงที่ blocked ของเฟรมใส่สิ่งบัง รวมกรอบคนอื่นทุกคน reserved เก็บกรอบ FX ตามเลขเฟรมโลก screen เป็น [x,y] จุดคงที่สำหรับ Screen Space
- ผลลัพธ์เป็น array ของ {actor,name,placement,start,end,intensity,color,style,samples} ช่วง [start,end) samples[i] มี x,y,n,bounds และข้อมูลเลเยอร์เมื่อจำเป็น หากช่วงใดชนขอบหรือของสงวนจะลองอีกด้านทั้งช่วง หรืองดทั้ง cue เพื่อไม่ให้ลายกระโดด การวางแผนใหม่ต้องสร้าง history และ reserved ใหม่จากต้นลำดับ
- การตรวจชนเป็น 2D เท่านั้น หากระบบไม่มี pose ที่ฉายแล้ว ให้ส่งไม่มี track และงด FX ห้ามสร้างหน้าทดแทน
