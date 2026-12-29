# Motion Library 2.1 • 03 มูฟ → 00 ต้น

ฐาน 0cf9c3d • ใช้เฟรมรวมของ Preview Phase 2 ที่ 24 fps เท่านั้น • สาขา wit/library/motion
สถานะทะเบียนคงเดิม READY 34 / ADAPT 187 / MISSING 12

## การวิ่ง

[ภาพเทียบ](phase21-compare.jpg) • [ตัวเลข 3 ชุด](phase21-qa.json) • คลิป phase21.mp4 ส่งแยก เล่น 0.25× เฉพาะ F154–164 และ F511–521

Adapter ใช้ตัวกรอง 5 เฟรมกับปลายเท้า runPanic ระหว่างลอยเท่านั้น เลื่อนรองเท้าทั้งชิ้นและให้เข่าตามบางส่วน คำนวณหลังล็อกเส้นทางโลกแล้ว ตรวจ W05/T05 เทียบกับ 0cf9c3d ได้ waypoint เหมือนเดิมทุกเฟรม สะโพกและเท้าที่แตะพื้นคงเดิมในช่วงภาพเทียบ

|จุดวัด W05/T05|ก่อน|หลัง|สูงสุดทุกจุดในช่วง ±4 เฟรมหลังแก้|
|---|---:|---:|---:|
|flee F160 ปลายเท้าซ้าย|0.271644|0.166030|0.209956|
|escape F517 ปลายเท้าขวา|0.269334|0.160005|0.210424|

หน่วย ม./เฟรม² ใช้ขนาดผลต่างอันดับสองของตำแหน่งในภาพฉายด้านข้างตามวิธี Phase 2 ผลทั้งสามชุดลดลง 38–41% ที่สองเฟรมเป้าหมาย ค่าการเลื่อนของจุดรับน้ำหนักในหน้าต่างทดสอบต่ำกว่า 0.001 มม. ไม่ได้วัดแรงจากพื้นจริง

## OneScene

[ภาพ WebGL จากซ้ายไปขวา](phase21-webgl.jpg) retreat F95, flee F160, glance F201, stop F241, escape F517 ใช้ W05/T05 ใน prop_turntable เลื่อนจุดเริ่มทั้ง track เฉพาะการตรวจ stop เพื่อให้พ้นผนังห้อง ใช้ [หลักฐานเดิมอีกสามท่า](proof.jpg) รวมครบ 8 ท่าที่เฟรมตัวอย่าง ไม่ได้เรนเดอร์ทั้งตอน

## เดิน → วิ่ง → หยุด → หัน

[ทดสอบเชิงตัวเลข](transitions.json) บนคิวแยก 138 เฟรม เริ่ม walk F0, run F26, stop F68, turn F102 หัน 90° ไป 270° ใช้ stop แบบ native ที่เรียก brake เทียบกับการต่อท่าเดิม F3Rig.sequence โดยใช้ blend 9/8/8 เฟรมตามลำดับ

ระยะเปลี่ยนสูงสุดต่อเฟรมของหู ข้อมือ และข้อเท้าเทียบสะโพกในแกน Rig ช่วงรอยต่อ รวมสามชุดตัวละคร

|ช่วง|สลับคีย์ native ตรง ๆ|F3 ต่อท่า|
|---|---:|---:|
|เดิน → วิ่ง|372 มม.|152 มม.|
|วิ่ง → เบรก|984 มม.|225 มม.|
|เบรก → หัน|218 มม.|132 มม.|

จุดหมุนปลายเท้า F110–137 ของ F3 เคลื่อนต่ำกว่า 0.001 มม. การสลับ native ตรง ๆ ยังสะดุด โดยเฉพาะเข้าเบรก เพราะจังหวะขาและท่าเริ่มต่างกัน แนะนำใช้ F3 sequence เมื่อต้องต่อเนื่อง ตัวเลขเป็นการเทียบสองวิธีที่มีอยู่และคิวนี้เท่านั้น ยังไม่ได้เชื่อม bridge นี้เข้า Engine

## ส่งต่อ 04

[events-04.json](events-04.json) ใช้ G03 ชุด W05/T05 สูงทดสอบ 1.70 ม. บนพื้นสมมติ landing_tile, pan กลาง ค่า at_m เป็นจุดฉายบนพื้นตามแกนการเคลื่อนที่ หน่วยเมตร +Y ขึ้น ไม่รวมระยะกางขาด้านข้าง speed_mps ใช้ระยะ root ในหน้าต่าง ±2 เฟรม ภายในท่าเดียวกัน

- [contacts.cjs](contacts.cjs) ส่ง foot_contact เมื่อเท้ากลับถึงพื้นหลังยกอย่างน้อยสองเฟรมและมีความเร็วเกิน 0.25 ม./วินาที เว้นช่วงเชื่อมและท่านิ่ง ใช้ brake_stop แทนก้าวซ้ำตอนเบรก และ fall_impact เมื่อมือทั้งสองยันพื้นตอนล้ม
- เรียก resolve_timeline(events, hold_windows) ของ wit/library/audio @ 2a5ff55 แบบอ่านอย่างเดียว รับ 32 ปฏิเสธ 0 แบ่งเป็น 30 ก้าว เบรกส้นขวา F243 และมือกระแทก F465 ไม่มีการสร้างเสียง
- ขอ 00 กับ 04 ตรวจการเลือกวัสดุ 21 ก้าวเร็วตั้งแต่ 2.2 ม./วินาทีถูกเลือกเป็น FT_STREET_RUN_ASPHALT ก่อนดูพื้น และ F465 ใช้ IMP_CAMERA_BUMP แทนเสียงล้มตาม selector รุ่นทดสอบ

## ตรวจซ้ำเฉพาะส่วน

ใช้สภาพแวดล้อมตาม PHASE2.md และ F3 ชุดเดิม ใน creative/library/motion

```sh
out=$(mktemp -d)
node phase21.cjs "$out/events.json" > "$out/qa.json"
node transition.cjs > "$out/transitions.json"
git show 2a5ff55:creative/library/audio/motion_audio_selector.py > "$out/motion_audio_selector.py"
git show 2a5ff55:creative/library/audio/CATALOG.json > "$out/CATALOG.json"
python -B check_audio.py "$out" "$out/events.json"
CHROME=/usr/bin/chromium python -B smoke.py "$out" --phase21
CHROME=/usr/bin/chromium python -B smoke.py "$out" --phase21 --stop-only
git show 0cf9c3d:creative/library/motion/adapter.js > "$out/base.js"
node compare.cjs "$out/base.js" "$out"
ffmpeg -n -framerate 6 -i "$out/cmp%d.png" -r 24 -c:v libx264 -pix_fmt yuv420p "$out/phase21.mp4"
```
