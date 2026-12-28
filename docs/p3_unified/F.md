# P3-F · 00 ต้น → 06 คิว · ตรวจอิสระภายใน

สาขา wit/p3/unified-integration จาก work b67b683 รวม P3-D 9f7ba8a และ E.1 ff4cbd3, E.2 09de684, E.3 a3e2e4f ตามส่วนต่างจากฐานของแต่ละทีม คง REF_002/003 และ P2-I ไว้ ดึงเฉพาะ .agents/skills/wit-stage-onescene และ creative/stage_onescene_demo จาก 0aee49e

Studio ใช้ Stage 2.5D เดิม เปิดภาพผ่าน stage.visual ใน BTS เท่านั้น อัปเดต LOADER_PIN ให้ตรงกับ glb_loader.js ของ OneScene คง SHA กาชาเดิมไว้ ตรวจทั้งคู่ก่อนใช้ การเปิด GLB ยังจำกัดเฉพาะกาชาและใช้วัสดุ unlit ของ Stage จึงยังไม่รับรอง emissive/doubleSided ของพร็อพใหม่ใน BTS เอฟเฟกต์ Cinematic อยู่ฝั่ง OneScene เท่านั้น เสียงใช้ [E.3](audio/E3.md) แบบเลือกเปิดแยกตามเดิม

## คิวตัดสิน

- P0 หากพบไฟล์หาย วัสดุผิด ตัวละครหายผิดเฟรม เสียงซ้ำ หรืองานเก่าเสีย ให้หยุดส่งต่อพร้อมชื่อช็อตและวิธีทำซ้ำ
- P1 ตรวจจังหวะ A ที่ f231–248 แบบ 1× ก่อนดูทีละเฟรม จุดอ้างอิงอยู่ [2.95,0,-0.12] ตลอด 18 เฟรม ท่าขาขยับเล็กน้อย คัต f239→240 คง phase 0.125 เริ่มเคลื่อนต่อ f249 ไม่มี contact ใหม่ช่วงหยุด ให้ตัดสินว่าอ่านเป็นหยุดตั้งใจหรือค้างกลางก้าว คงเวลาเดิมไว้ระหว่างตรวจ
- P1 ดูเสาบังหน้าที่ f85 ประตู f144/160 เท้า f193 ขอบฟ้า f240/311 เงาและซับไทย ตรวจการใช้สีเพียงครั้งเดียว เทียบ P3-D แยก Tea f263/264/265 ออกจาก BTS
- P1 ฟัง A/B ระดับเดียวกัน ตรวจฝน เสียงเซนเซอร์และช่วงเงียบ ชุดอ้างอิงเสียงเป็น Pilot 192 เฟรม แยกจาก BTS 312 เฟรม ค่าเริ่มต้น AAC −16.58 LUFS ตกเกณฑ์ ต้องวัดหลังปรับขาเข้าแต่ละงาน ห้ามใช้ผลชุดทดสอบเพื่อปล่อยงานจริง
- P2 เก็บข้อเสนอด้านภาพที่ไม่ขวางการผลิต รายงาน P0/P1/P2 รอบเดียวให้ 00 พร้อม SHA เฟรมและหลักฐาน ห้ามแก้ทับสาขานี้

## ผลของ 00 และวิธีทำซ้ำจากราก Repo

ใช้ Chromium/SwiftShader แบบออฟไลน์ตาม [E.1](../../creative/bts_unified_demo/README.md) รันคำสั่งต่อไปนี้ใน worktree แยก

```sh
export CHROME=$(command -v chromium)
S=.agents/skills/wit-production/scripts
D=creative/bts_unified_demo
node creative/pose_rig/build.mjs
node --test "$S/test_bts_layout.cjs"
node "$D/visibility.cjs"
PYTHONPATH="$S" python3 -m unittest test_stage_25d
python3 "$S/test_bts_stage.py" --pixels
python3 "$S/test_stage_motion.py" --pixels
python3 creative/bts_visual_demo/test_materials.py
python3 creative/environments/stage_25d_art/p3e/verify.py
python3 "$D/test_contract.py"
python3 docs/p3_unified/check_f.py
python3 "$S/studio.py" plan "$D"
python3 "$S/test_unified_audio.py"
python3 "$S/test_trial_25d.py"
python3 production/audio/signature/test_signature.py
```

- แผน 4 ช็อต 312 เฟรม 24 fps ตรวจภาพตัวอย่างจริง 540×960 รวม 23 เฟรมด้วย frameAt ตาม E.1 รวมช่วงคัตครบ 18 เฟรม ตรวจเฉพาะจุดตัวอย่าง กาชา 536 สามเหลี่ยม ฐาน 0 สูง 0.26 ม. spoutTip [0.2,0.169,0.563] ตรวจ seek BTS 9 มุมและ corridor 7 มุมผ่าน Tea 29 จุดสอง worker ผ่าน
- ทะเบียน 239 sources, 12 materials, 19 assets, 13 PNG, 20 kits, 39 bindings ผ่าน check_f.py ใช้เส้นทาง A ของ SH03/04 ตรวจจุดสัมผัสส่งเข้า E.3 โดยป้อนซ้ำสองครั้ง ได้ก้าวที่ f182/197/212/228/277 ครั้งเดียวต่อเฟรม
- ทดสอบเสียง 16 ข้อผ่าน ทำซ้ำ review_e3.py ตาม E.3 ด้วย reference จาก 64bc181 ได้ AAC A/B −14.09 LUFS ทั้งคู่ TP −1.83/−1.87 dBTP ตามลำดับ lag 0 samples ภาพตรง 192/192
- สำหรับ 06 สร้างคลิปช่วงคัตจาก Studio ด้วยคำสั่งด้านล่างใน output แยกของตน 00 ใช้ภาพจาก frameAt โดยตรงสำหรับคลิปตรวจ ไม่มีเสียง

```sh
python3 "$S/studio.py" video "$D" --start 231 --end 249
```

ยังไม่เรนเดอร์เต็ม 312 เฟรม ไม่ได้ตรวจบน VM หรืออนุมัติสิทธิ์วัสดุ ยังไม่เปิด G/H หรือเผยแพร่
