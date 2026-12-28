# P3-E.1 · 03 มูฟ · รอ 00 ตรวจภาพ

ใช้ภายใน Dev เท่านั้น สาขา `wit/p3/unified-visual` จาก P3-D `9f7ba8a` ตามแผน A ใน audit `89775d5` สิทธิ์ P3-C.1 ยังรอทีม 02 ตรวจ

[ภาพเทียบ](comparison.jpg) อ่านซ้ายไปขวาทีละสามภาพต่อมุม **base** คือค่าฐานใน Stage ปัจจุบัน **depth** เปิด cutout อย่างเดียว **fx** เปิดตาม [episode](episode.json) ทั้ง 4 ช็อต 312 เฟรม 24 fps ใช้กล้องและเวลาเดียวกับ [fixture](../bts_visual_demo/episode.json) แถวสุดท้ายเป็นมุมกระจกแยกนอก Timeline

## เปิดและย้อนกลับ

ลบ `stage.visual` เพื่อใช้ภาพเดิม หรือใช้ fixture เดิมตรง ๆ หากต้องย้อนโค้ดทั้งชุดให้ใช้ฐาน P3-D ใน worktree แยก การแก้คีย์ Tea อยู่ใน Skill จาก main `864b246` ที่นำมาเฉพาะ toon_3d_core.js, glb_loader.js และข้อมูล Tea ใช้ช่วง [start,end) ใน evalActorPath ไม่โหลด Core นี้เข้า Studio

เปิดเฉพาะตัวเลือกที่ต้องการใน BTS เท่านั้น ค่าเริ่มต้นปิด ตัวอย่างกาชาสำหรับ probe แยกที่พื้น

```json
{"visual":{"version":"P3-E.1","cutout":true,"footShadow":true,"doorLight":true,"post":true,"glb":{
  "path":"creative/stage_onescene_demo/tea_room_demo/assets/thai_kettle.glb",
  "sha256":"9bddd9fa5e0db2db8e29b9ac31fba99a1a9d1ddddf35657baa49514d82aa86b8",
  "at":[0.2,0,0.4],"yaw":90
}}}
```

- อนุญาตเฉพาะ GLB และ loader ตรง SHA ใน bts_visual.py เท่านั้น กาชา unlit 536 สามเหลี่ยม สูง 0.26 ม. ฐาน y=0 จุดปากกาในโลก [0.2,0.169,0.563] หลังหมุน 90° ไม่เพิ่ม collider หรือ physics
- cutout ใช้ alphaTest 0.42 + depthWrite + customDepthMaterial โดยใช้ texture เดียวกัน Stage unlit ไม่เปิด shadow map จึงยังไม่พิสูจน์ผล shadow pass แยก ขอบผมและรองเท้ายังปรากฏที่ f81/85 เสาบังใบหน้าตามกล้องที่ f85 คานกระจกบังช่วงปากทั้งสองฝั่ง ไม่เสนอเปลี่ยน global default
- footShadow หมุนวงรีตาม yaw และยึดจังหวะเท้าสัมผัสพื้นเดิม doorLight เพิ่มแสงพื้นตามค่าต่ำสุดของ 4 บาน post เพิ่ม vignette หลัง color preset ครั้งเดียว การเปลี่ยนพิกเซลวงกว้างใน fx รวมผล vignette
- Gate 1 ใช้ 25 รังสีต่อมุมผ่านวัตถุทึบ ตรวจพบ 3 จุดบนสุดหลุดที่ f240/311 ทั้ง base และ depth จึงเปิด extendSky เฉพาะ SH04 ยืดแถบสีฟ้าเดิมฝั่ง −X จาก y=12 ถึง 14 ม. ตรวจซ้ำ fx ครบทุกจุด ไม่เติม mesh ซ่อน ผลจำกัดเฉพาะจุดตัวอย่าง
- Gate 2 วัดพื้นในตู้และชานชาลา ตรวจแนวขวางประตูและช่องจริง x=1.44 ที่ f160/193/239 พร้อมตรวจภาพและรายชื่อวัสดุที่รังสีพบ การตรวจไม่ครอบคลุมทุกพิกเซลหรือทุกเฟรม วัสดุ 18/18/19/19 ตามช็อต
- QA heads, poses และ contacts ตรงกันสามแบบในจุดตัวอย่าง ไม่มี step ที่เฟรม BTS ที่สุ่ม ชุด corridor ตรวจ step ที่ f11 และ seek ซ้ำ 7 กล้อง 14 เฟรม **ส่งต่อ 06** ตรวจค้างกลางก้าว f231–248 โดยเฉพาะรอยต่อ f239→240 ไม่แก้จังหวะเดิม
- ซับใช้ Studio ASS เดิมครั้งเดียว วัด mask ข้อความ “ได้ยินเสียงไหม” รวมขอบและวรรณยุกต์ได้ x320–576 y1106–1154 ในกรอบ x120–780 y1050–1220 ที่สเกล 1080×1920 ทดสอบแบบ mixed โดยแยก 2D ออก เดโมไม่มีบทซับจริง

## ทำซ้ำจาก root

```sh
export CHROME=$(command -v chromium)
S=.agents/skills/wit-production/scripts
D=creative/bts_unified_demo
node creative/pose_rig/build.mjs
node --test "$S/test_bts_layout.cjs"
node "$D/visibility.cjs"
PYTHONPATH="$S" python -m unittest test_stage_25d test_bts_stage test_stage_motion
python creative/bts_visual_demo/test_materials.py
python "$D/test_contract.py"
python "$S/test_stage_motion.py" --pixels
python "$S/studio.py" plan "$D"
python "$D/check.py"
python "$D/report.py"
# หลังตรวจภาพ ใช้คำสั่งนี้สองรอบเพื่อเทียบ cold/warm ใน output ใหม่
python "$S/studio.py" video "$D" --start 240 --end 242
```

## ผล Dev ที่วัดจริง

Δpx นับพิกเซล RGB ที่ต่างจาก base ใน PNG 540×960 ก่อนเข้ารหัส เวลา frameAt รวมการส่ง PNG และตรวจรังสี เครื่องมีโหลดแปรผัน ลำดับรันคงที่ ใช้เปรียบเทียบความเร็วโดยตรงไม่ได้ RSS รวม process ลูกสุ่มหลังเฟรม อาจนับหน่วยความจำร่วมซ้ำ

frame | depth Δpx | fx Δpx | calls base | calls fx | heads | contacts
---|---:|---:|---:|---:|---:|---:
0 | 1779 | 342469 | 175 | 175 | 2 | 0
70 | 2992 | 340786 | 155 | 155 | 2 | 0
81 | 2399 | 340960 | 97 | 97 | 1 | 0
85 | 1299 | 341921 | 99 | 99 | 1 | 0
144 | 2505 | 335993 | 109 | 109 | 2 | 0
160 | 2515 | 337890 | 109 | 110 | 2 | 0
193 | 1343 | 341091 | 108 | 109 | 2 | 0
239 | 548 | 341286 | 109 | 110 | 2 | 0
240 | 1317 | 354231 | 127 | 128 | 2 | 0
311 | 1869 | 351614 | 127 | 128 | 2 | 0
inside | 894 | 338294 | 105 | 105 | 1 | 0
outside | 768 | 340949 | 119 | 119 | 1 | 0

```text
base median seconds 11.18 max sampled children RSS MiB 1928
depth median seconds 5.253 max sampled children RSS MiB 2015
fx median seconds 4.188 max sampled children RSS MiB 2029
ANGLE (Google, Vulkan 1.3.0 (SwiftShader Device (Subzero) (0x0000C0DE)), SwiftShader driver)
GLB [536, 0, 0.26, 0.19999999999999998, 0.169, 0.5630000000000001]
bindings [('SH01fx', 18), ('SH02fx', 18), ('SH03fx', 19), ('SH04fx', 19)]
```

Studio video 540×960 f240–241 คีย์ SH04-e8f53ac623d0618c4e71 รอบ cold 182.50 s รวมเปิด worker และเข้ารหัส รอบ warm reuse 1.01 s ยังไม่ได้ทำวิดีโอเต็ม 312f หรือวัด VM ไม่ใช้ตัวเลขช่วงสั้นคาดการณ์ต้นทุนตอนจริง

[SHA และ backend](hashes.json) แยก hashes รอบแรกกับ reverseHashes หลังแก้แถบท้องฟ้าเฉพาะ SH04 และทดสอบซ้ำเฉพาะ fx ที่ f240/311 ข้อมูลดิบอยู่ใน output/metrics.json ของ Dev ตัวเลือก GLB มีการตรวจ SHA ก่อนคำนวณคีย์และก่อนโหลด เมื่อเปลี่ยนไฟล์ทดสอบเฉพาะช็อตที่เรียกใช้ถูกปฏิเสธ ส่วนช็อตอื่นใช้คีย์เดิม
