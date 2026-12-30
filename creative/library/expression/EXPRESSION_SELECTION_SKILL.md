# Expression Selection Skill • Phase 1 • internalOnly

อ่าน [catalog](catalog.json) เลือกหนึ่ง cue ต่อคนต่อช่วง ตรวจ [schema](schema.json) และ [ตัวอย่าง](example.json) ที่ 24 fps ห้ามส่งต้นฉบับออกนอกทีม สิทธิ์เดิมยังคงอยู่

## เลือกอารมณ์

1. ระบุสิ่งที่คนดูควรเข้าใจเมื่อปิดเสียง ล็อก pair และมุมกล้องก่อน เลือก W05/T05, 07/07A หรือ 04/04A สำหรับต้นแบบหน้าตรง ห้ามสลับหัวเพื่อเปลี่ยนสีหน้า
2. เลือก ID ตามตาราง ตั้ง intensity 0–100 เริ่ม 70–90 ที่ระยะกลาง ตรวจ B ปิด FX ก่อน แล้วเพิ่มท่าจาก Motion และเติมสัญลักษณ์เท่าที่จำเป็น ถ้า B อ่านยากให้ปรับระยะ กล้อง หรือ hold ก่อน
3. Subtle 0.62 สำหรับช็อตใกล้ Cinematic 1.0 สำหรับบทหลัก Cartoon 1.18 ขยายเส้นและระยะ Comedy 1.32 ใช้เน้นจังหวะสั้น ตรวจคิ้วชนผมเมื่อคูณเกิน 1
4. เลือก gazeTarget [x,y] ช่วง −1 ถึง 1 ในจอ +x ขวา +y ลง ให้ 03 ฉายเป้าหมายโลกเป็นทิศจอก่อนส่ง blink เป็นเลขเฟรมท้องถิ่นที่ตาปิดสุด เว้นจังหวะสำคัญ
5. อารมณ์เปลี่ยนต่อกัน ตั้ง releaseFrames ของตัวก่อนเป็น 0 และ fromEmotion ของตัวใหม่เป็นปลายตัวก่อนเมื่อปลายมีน้ำหนัก 1 หากเปลี่ยนสไตล์หรือน้ำหนักให้ปล่อยกลับ Neutral ก่อน ห้ามวาดสองหน้าซ้อน

| ID | emotion | จุดเน้นที่ควรตรวจ | สัญลักษณ์แนะนำ |
|---|---|---|---|
|01|Neutral|คิ้วพัก ปากปิด|ปิด|
|02|Happy|มุมปากขึ้น ตาแคบ|sparkle|
|03|Angry|คิ้วบีบ ฟันขบ|angerMark|
|04|Sad|หัวคิ้วสูง มุมปากลง|tears|
|05|Fear|ตาเบิก คิ้วลู่ ปากสั่น|sweatDrop|
|06|Surprise|ปากกลม คิ้วยก|surpriseLines|
|07|Suspicious|เหลือบข้าง หรี่ตา|questionMark|
|08|Confused|คิ้วต่างระดับ ปากเอียง|questionMark หรือ dizzyStars|
|09|Embarrassed|หลบตา แก้มอุ่น|blush|
|10|Shock|รูม่านตาเล็ก กรามตก|shockLines|
|11|Exhausted|เปลือกตาหนัก ปากเผยอ|stressShadow|
|12|Determined|คิ้วเข้า ปากแน่น|exclamationMark หรือ ideaBulb เมื่อคิดออก|

## Contract สำหรับ 03 และ 06

โหลด F3Rig, F3Wardrobe, angle.js ตามฐาน รอ F3Wardrobe.ready แล้วโหลด expression.js บน Canvas2D ที่มีทรานส์ฟอร์มตัวละครแล้ว

```js
const local = frame - cue.startFrame
const pose = WitExpression.sample(cue, frame)
const audit = WitExpression.draw(ctx, {pair:'W05/T05',motion:'idle',angle:0},
  cue, frame, local/24, Math.min(1,local/47), 'D')
```

03 เลือก cue ที่ active เท่านั้น ใช้ f แบบจำนวนเต็มและช่วง [startFrame, startFrame + onsetFrames + holdFrames + releaseFrames) เริ่มนับ 0 กำหนดเวลา motion แยกจาก expression ห้ามเปิด blink และ mouth overlay เดิมของ OneScene พร้อมกันเมื่อ painter นี้เป็นเจ้าของหน้า ถ้ามี lip sync ให้ตกลงเจ้าของปากเพียงตัวเดียวก่อนใช้งานจริง

- sample ส่ง v ตามลำดับ lift, tilt, aperture, iris, width, smile, jaw, asymmetry, heat, shake พร้อม envelope, k, blink, t คำนวณตรงจากเฟรม ไม่สะสมเวลา
- micro ควบคุม sideGlance, mouth, widen, squint, browRaise, tremble ช่วง −1..1 ค่า mouth บวกเปิด ลบปิด คูณตามน้ำหนัก cue
- draw คืน box พิกเซลจอ, placed และ painted สำหรับเลเยอร์หน้าตรง A ผ่านภาพเดิม B/C ปิด FX D เปิดตามรายการ ผู้เรียกกำหนดท่าทางให้ B/C เอง
- emotionFX รายชิ้นมี enabled, name, color, size เทียบรัศมีหัว, intensity, side, start และ duration หน่วยเฟรมภายใน cue คูณ fxIntensity ส่วนกลางอิสระจาก intensity ใบหน้า วางนอกกรอบเผื่อศีรษะ ถ้าชนขอบหรือชิ้นอื่นจะย้ายตำแหน่งหรือซ่อน ไม่สะท้อนลายคำถามตามศีรษะ
- 06 ตรวจเฟรมเริ่ม/กลาง/ท้ายและ seek ย้อน เทียบผล B เมื่อถอด FX ออก ตรวจทั้ง 8 มุมและภาพกลางทาง ห้ามตีความ painted=false ที่มุมหลังว่าต้องใส่หน้าทับ ให้ทดสอบการอ่านอารมณ์แยกจากผลตรวจทางเทคนิค

## Phase 2 • ใช้เป็นค่าเริ่มต้นสำหรับงานใหม่

เลือกอารมณ์และท่าที่ผู้ชมอ่านได้ก่อน ทดสอบปิด FX ถ้าชัดแล้วกำหนด readable หรือ bodyClear เป็น true ในบริบทช็อต หากยังขาดให้ลองรายละเอียดบนใบหน้าก่อนใช้เครื่องหมาย ดู [Contract](ONESCENE_CONTRACT.md) และ [ตัวอย่าง](adaptive.example.json) ใช้ v1 ต่อได้โดยไม่เปลี่ยนวิธีเรียก

- fxMode ค่าเริ่มต้น auto ระบบเลือกได้สูงสุดหนึ่งแบบต่อ cue จากอารมณ์ ความใกล้ มุมกล้อง พื้นที่และคำกำกับช็อต off ปิดทั้งหมด manual อ่านเฉพาะรายการ emotionFX ที่ enabled ใช้ placement รายชิ้นก่อน fxPlacement ระดับ cue ค่า None ระดับ cue ปิดทั้งหมด
- fxIntensity 0–100 เริ่ม 78 คูณ intensity รายชิ้น ระยะ fxDuration เริ่ม 24 เฟรม ปรับ start และ duration รายชิ้นได้ ระบบเริ่มหลัง onset สูงสุด 8 เฟรม และตัดจบที่ปลาย cue ค่า fxCooldown เริ่ม 48 เฟรมหลังจบลายเดิมของคนเดิม
- allowNoFX เริ่ม true เลือกงดได้แม้อารมณ์ 100 ถ้า false พยายามเลือกให้เมื่อมีแบบรองรับ ยังเคารพ off, None, มุมกล้อง, cooldown และความปลอดภัย ถ้าต้องกำกับเฉพาะเจาะจงใช้ manual
- Cinematic เป็นค่าเริ่มต้น ใช้ facial detail เมื่อหัวใหญ่พอ ในภาพไกลเปิด accent เมื่อต้องเน้นด้วยสัญลักษณ์ Subtle ใช้รายละเอียดเฉพาะ accent งดสัญลักษณ์ Suspense รักษาน้ำหนักใบหน้า 0.9 งดสัญลักษณ์ ตั้ง quiet เพื่อเว้น FX ทั้งหมดในจังหวะลุ้น Cartoon กับ Comedy ใช้ pop และเลือกเครื่องหมายได้ง่ายขึ้นเมื่อส่ง punchline
- Forehead และ Temple สำหรับเหงื่อ Cheek สำหรับหน้าแดง Eye และ Mouth ยึดข้างจุดสำคัญ ใช้เฉพาะหน้าตรงที่กำหนดจุดไว้ Beside Head และ Above Head สำหรับจังหวะเน้น Behind Character ใช้เลเยอร์หลังคน Around Body ใช้พื้นที่ข้างลำตัว Screen Space สำหรับกราฟิกระดับภาพ และ None สำหรับจังหวะพัก
- คำกำกับ readable, bodyClear, quiet, accent, punchline เป็นข้อมูลที่ผู้กำกับส่งให้ ไม่อนุมานความเข้าใจของผู้ชมจาก intensity
