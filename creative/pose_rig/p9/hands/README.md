# F3 • P9 R6.1 • ท่ามือ 7 แบบ • ผ่านแล้ว

เปิด review.html แบบออฟไลน์ เลือกตัวละคร ท่ามือ และข้างของตัวละคร ดูภาพขยายแล้วบันทึก PNG หรือ SVG พื้นโปร่งใส ปุ่มสีใช้กับไฟล์มือที่ส่งออก ภาพตัวละครคงสีผิวของแต่ละคน

![เทียบ R6 และ R6.1](compare.webp)

![ท่ามือ](hands.webp)

| ชื่อไฟล์ | ท่า |
|---|---|
| open | แบฝ่ามือ กางห้านิ้ว |
| fist | กำมือ นิ้วโป้งอยู่ด้านนอก |
| thumbsUp | ชูนิ้วโป้งเยี่ยม |
| peace | ชูนิ้วชี้และนิ้วกลางรูป V |
| horns | คาราบาว ชูนิ้วชี้กับนิ้วก้อย พับนิ้วโป้ง |
| pinky | ยื่นนิ้วก้อยโค้ง |
| grip | กำหลวม มีช่องสอดด้าม |
| linked | สองมือเกี่ยวก้อย วาดซ้อนกันเป็นชิ้นเดียว |

## ต่อข้อมือ

ไฟล์เดี่ยวมีทั้ง left และ right ตามข้างของตัวละครที่หันฝ่ามือเข้ากล้อง มือซ้ายอยู่ขวาจอ ใช้ PNG หรือ SVG ขนาด 1152 × 1200 ตั้งจุดหมุนที่ (576, 1088) ความกว้างข้อมือ 272 พิกเซล ไฟล์ linked ขนาด 1472 × 832 จุดข้อมือที่ 0° อยู่ที่ (416, 720) กับ (1056, 720) มุมอื่นใช้ F3Hands.pairAnchors(view).map(([x,y])=>[736+8*x,720+8*y]) สำหรับมือคู่ให้วางภาพคร่อมข้อมือสองคน

ใช้ hands.js กับ Canvas 2D ได้โดยตรง โหลดเป็น script แล้วเรียก F3Hands หรือใช้ require ใน CommonJS ได้สำหรับส่งออก SVG ใช้ค่า skin กับ other เป็นสี #rrggbb และมุมเป็นเรเดียน 0 ชี้ขึ้น

```js
F3Hands.draw(ctx,'peace',{x:220,y:280,side:'left',width:48,skin:'#ffb461'})
F3Hands.attach(ctx,'open',{elbow:[70,200],hand:[95,120]},{side:'right',width:18})
F3Hands.draw(ctx,'linked',{x:320,y:230,width:44,skin:'#edaf6c',other:'#a46137'})
const vector = F3Hands.svg('horns',{side:'right'})
```

attach รองรับ elbow กับ wrist แบบ {x,y} หรือ elbow กับ hand แบบ [x,y,z] ให้แกนมือต่อจากท่อนแขนโดยอัตโนมัติ ใช้ bend เพิ่มมุมที่ข้อมือ หรือส่ง angle หากต้องการกำหนดมุมเอง

## ใช้กับ Rig โปรเจกต์

หลังสร้าง f3-rig.js รุ่นที่รองรับ handRenderer แล้ว ส่งตัวเลือกนี้ให้ F3Rig.draw หรือ actor.draw ของ P5 ข้าง near/far คือใกล้และไกลกล้อง ระบุ side ตามข้างที่ต้องการก่อนกลับภาพ ตัวอย่างนี้เปลี่ยนเฉพาะมือใกล้กล้อง

```js
const handRenderer = F3Hands.renderer({near:{pose:'thumbsUp',side:'right'}})
F3Rig.draw(ctx, pose, {x:300,y:520,handRenderer})
```

ตัวอย่าง R5.3 ทั้ง 8 มุมยกแขนโดยระบุ gestures ได้ทั้งสองข้าง

```js
const rig=bodyStudy(false,{frontShoulders:true,handLibrary:F3Hands})
rig.draw(ctx,{pair:'04/04A',motion:'idle',angle:45,gestures:{left:'grip'},handle:true})
```

![ตัวอย่างต่อแขน](cast.webp)

ส่ง view เป็นองศา 0 ถึง 315 ทีละ 45 แยกจาก angle ที่ใช้หมุนข้อมือเป็นเรเดียน ใช้ handle:true กับ grip เมื่อต้องการดูตัวอย่างด้าม หรือวาด grip สองรอบด้วยตำแหน่งเดียวกัน ใช้ layer:'base' แล้ววางพร็อพ จากนั้นวาด layer:'cover' ทับด้าม ต้องจัดแนวและตรวจจุดสัมผัสตามพร็อพจริงในช็อต เมื่อไม่ส่งตัวเลือกมือ Rig จะใช้มือเดิม

![มือซ้ายทั้งแปดมุม](left.webp)

## สร้างและตรวจจากราก repo

```sh
node creative/pose_rig/build.mjs
node creative/pose_rig/p9/hands/review.cjs
node creative/pose_rig/p9/hands/test.cjs
```

ผลอยู่ใน creative/pose_rig/output/P9-R6.1 ใช้ Playwright กับ Chromium ตัวตรวจเปรียบเทียบขอบและพื้นที่โปร่งใสของ SVG กับ PNG ทั้ง 168 คู่ (112 มือเดี่ยว 8 มือคู่ 16 พร้อมด้าม และ 32 ชั้นประกบ) ตรวจการวาดมือใน Master Rig และสลับท่าทั้งสองข้างบนตัวอย่าง 4 คนรวม 448 ครั้ง ผลทดสอบ 290 คู่ชุดกับหัวเป็นการตรวจการเรียกวาดข้อมือทั้งสองในท่ายืน ตัวละครละหนึ่งท่าเวียนกัน ยังไม่ได้ตรวจภาพทุกคู่ทุกท่าเคลื่อนไหว
