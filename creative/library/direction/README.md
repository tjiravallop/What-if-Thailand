# What If Thailand — Cinematic Direction Library (`creative/library/direction/`)

คลังหลักการกำกับภาพยนตร์แนวตั้ง HD-2D / 2.5D สำหรับใช้ซ้ำได้ทุกตอนของ **What If Thailand** รวบรวมและกลั่นจากบทจริง (`EP001–EP003`), งานทดลองกล้อง `P3-G`, เกณฑ์เทียบคลิปไทยหลักล้าน (`REF_002`), และเทคนิคกำกับที่พิสูจน์แล้ว (`REF_003`)

- **Branch:** `wit/library/direction` (แยกอิสระจากบทจริงและ Engine กลาง)
- **AI Director Skill:** [SKILL.md](SKILL.md) — คู่มือเลือกใช้รูปแบบกำกับตามสถานการณ์และอารมณ์เรื่อง
- **Machine-Readable Catalog:** [catalog.json](catalog.json) — ดัชนีรูปแบบทั้งหมดสำหรับ AI / สคริปต์คัดเลือกช็อต

---

## เอกลักษณ์การกำกับของ What If Thailand (Core DNA)

1. **9:16 แนวตั้ง 24 fps (`[start, end)`) — อ่านออกแม้ปิดเสียง:** ภาพและภาษากายต้องเล่าเหตุ-ผลได้เองก่อนพึ่งเสียงพากย์หรือซับไทย
2. **จังหวะสมจริงแบบไทย + มุกหน้าตาย (`Deadpan Thai Realism`):** ใช้พื้นที่และพฤติกรรมที่คนไทยคุ้น (BTS, รถเมล์, แท็กซี่, ออฟฟิศ, ซอยฝนตก) ผสมผู้เล่า Charon โทน **B (ชวนคุยแบบเพื่อน)** → **C (ลดเสียงเมื่อเรื่องพลิก)** → **D (หน้าตายเล่าตรรกะ)** → **F (ชิดไมค์ตอนบีบคั้น)** โดยงดคำหยาบและงดเสียงหัวเราะสำเร็จรูป
3. **Solve → Complicate → Shrink:** ทุก 15–30 วินาที ทางรอดเฉพาะหน้าหนึ่งอย่างต้องพาไปเจอปัญหาใหม่ที่แคบและกดดันกว่าเดิม
4. **ไม่เฉลยก่อนภาพ:** ซับไทยวางใน Safe-Zone `65–74%` ของความสูงจอ ตัดตามวลีจริง ห้ามให้ซับหรือคำพากย์หลุดเฉลยก่อนเฟรมภาพ
5. **2.5D Cutout ในโลก 3D อย่างซื่อสัตย์:** แยกการเคลื่อนที่ของตัวละครออกจากการสั่นกล้อง เท้าสัมผัสพื้นจริง ไม่มีตัวตกเป็นขั้นหรือเท้าไถล และรักษาทิศทางจอ (Screen Direction) ระหว่างคัตทุกครั้ง

---

## สารบัญ 11 หมวดหลัก (`patterns/`)

| # | หมวด | ไฟล์ | รหัสรูปแบบ | ใช้เมื่อต้องการ |
| :-: | :--- | :--- | :--- | :--- |
| 01 | **Hook เปิดเรื่อง** | [01_hook.md](patterns/01_hook.md) | `DIR-HK-01` .. `03` | หยุดนิ้วใน 0–3 วิ เปิดปมและตั้งคำถามหลักใน 10 วิแรก |
| 02 | **Suspense และการสะสมความกดดัน** | [02_suspense.md](patterns/02_suspense.md) | `DIR-SP-01` .. `03` | บีบพื้นที่ ไต่แรงกด 3 ขั้น และสร้างเดดไลน์ให้คนดูหายใจไม่ทั่วท้อง |
| 03 | **การหลอกสายตาและซ่อนข้อมูล** | [03_misdirection.md](patterns/03_misdirection.md) | `DIR-MD-01` .. `03` | เก็บความลับไว้ในเฟรมอย่างซื่อสัตย์โดยไม่ให้คนดูจับได้ก่อนเวลา |
| 04 | **Reveal และ Plot Twist** | [04_reveal_twist.md](patterns/04_reveal_twist.md) | `DIR-RV-01` .. `03` | พลิกความหมายของภาพ/พร็อพเดิมจนคนดูร้องอ๋อโดยไม่ต้องอธิบายยาว |
| 05 | **Jump Scare** | [05_jump_scare.md](patterns/05_jump_scare.md) | `DIR-JS-01` .. `03` | กระชากอารมณ์เฉียบพลันด้วยจังหวะเงียบ-ปะทะอย่างมีเหตุผลในเรื่อง |
| 06 | **Chase Sequence** | [06_chase_sequence.md](patterns/06_chase_sequence.md) | `DIR-CH-01` .. `03` | ไล่ล่า/หนีตายที่คนดูรู้ระยะทาง ทิศทาง และคอขวดจริง ไม่มั่วแกน |
| 07 | **จังหวะหยุดนิ่ง ความเงียบ** | [07_stillness_silence.md](patterns/07_stillness_silence.md) | `DIR-ST-01` .. `03` | ตัดเสียงและล็อกภาพเพื่อให้ความตึงเครียดหรือคำถามทิ่มแทงคนดู |
| 08 | **Reaction และการแสดงอารมณ์** | [08_reaction_emotion.md](patterns/08_reaction_emotion.md) | `DIR-RX-01` .. `03` | สื่ออารมณ์และจุดเปลี่ยนการตัดสินใจผ่านตา มือ และผลกระทบต่อรอบข้าง |
| 09 | **การปูเบาะแสและย้อนเฉลย** | [09_foreshadowing_payoff.md](patterns/09_foreshadowing_payoff.md) | `DIR-FP-01` .. `03` | หย่อนพร็อพ/ภาพหลักฐานตั้งแต่ต้น แล้วคืนภาพเดิมให้คนดูเชื่อมเอง |
| 10 | **Ending และ Cliffhanger** | [10_ending_cliffhanger.md](patterns/10_ending_cliffhanger.md) | `DIR-EN-01` .. `03` | ปิดคำถามหลักแล้วทิ้งปมใหญ่กว่าเดิมแบบ Cold-Cut ไร้ Outro |
| 11 | **Continuity และ Screen Direction** | [11_continuity_screen_direction.md](patterns/11_continuity_screen_direction.md) | `DIR-CT-01` .. `03` | คุมแกน 180° ทิศเดิน พร็อพ-ร่างกาย และสเกลข้ามช็อต/ข้ามตอน |

---

## ความสัมพันธ์กับเอกสารอื่นในโครงการ
- **อ่านเสริม (ไม่แก้ทับ):** `.agents/skills/wit-reel-direction/SKILL.md` (กระบวนการกำกับและตรวจงานทั่วไป), `docs/references/REF_002_THAI_2D_MILLION_BENCHMARK.md`, `docs/references/REF_003_REUSABLE_DIRECTION_TECHNIQUES.md`
- **ขอบเขตคลังนี้:** เฉพาะความรู้และรูปแบบการกำกับใน `creative/library/direction/` ไม่แก้บท EP จริง ไม่แก้ Engine และไม่บังคับค่าเฉพาะตอนเก่าไปทับตอนใหม่

## AI Director • Script to Shot Plan Phase 1

**HOLD สำหรับตรวจภายใน** อ่านบทที่แบ่งฉากและบีตแล้ว สร้างคิวกำกับโดยไม่เรียกโมเดล บริการเสียง หรือ renderer ใช้กฎที่ทำซ้ำได้ ผู้กำกับยังต้องเลือกบท ตีความความหมาย และอนุมัติก่อนผลิต

| ตัวอย่างสมมติ | เวลา | ช็อต | รายการอ่าน | ข้อมูลส่งต่อ |
|---|---:|---:|---|---|
| [ระทึกขวัญ · ช่องสัญญาณที่ปิดอยู่](examples/suspense.json) | 60 s | 15 | [Shot list](examples/suspense.md) | [Plan](examples/suspense.plan.json) · [OneScene](examples/suspense.onescene.json) |
| [ไล่ล่า · กล่องสุดท้ายก่อนฝนลง](examples/chase.json) | 90 s | 19 | [Shot list](examples/chase.md) | [Plan](examples/chase.plan.json) · [OneScene](examples/chase.onescene.json) |
| [ดราม่าหักมุม · ค่าเช่าเดือนสุดท้าย](examples/drama.json) | 135 s | 29 | [Shot list](examples/drama.md) | [Plan](examples/drama.plan.json) · [OneScene](examples/drama.onescene.json) |

### วิธีใช้

ใช้ Python 3.10+ กับ jsonschema 4 ที่รองรับ Draft 2020-12 และ Git ใน checkout ของโครงการ ถ้า clone มาเฉพาะสาขาเดียว ให้เตรียมประวัติของคลังทั้งห้าในเครื่องก่อน สคริปต์อ่าน Git objects จาก SHA ใน [catalogs.py](catalogs.py) โดยตรง ไม่มีการ checkout หรือ fetch อัตโนมัติ

```bash
# เฉพาะเครื่องที่ยังไม่มี Git objects ของทีมอื่น
git fetch --no-tags origin 'refs/heads/wit/library/*:refs/remotes/origin/wit/library/*'
cd creative/library/direction
python -B director.py plan examples/suspense.json --seconds 90 --out draft
python -B director.py check draft.plan.json
python -B test_director.py
# ทดสอบ gate คำสั่งนี้ต้องออกด้วยรหัสต่างจากศูนย์
python -B director.py check draft.plan.json --release
```

เลือกชื่อฐานไฟล์ใหม่ทุกครั้ง ไฟล์ .md, .plan.json และ .onescene.json ที่มีชื่อฐานเดียวกันจะถูกเขียนทับ ถ้า Git ขาดคลังหลักให้เตรียม SHA ให้ครบก่อนใช้ หากขาดเฉพาะ Terrain จะบันทึก MISSING และ sources.terrain เป็น null ให้สร้างแผนใหม่หลังได้ snapshot จริง

### อินพุตของผู้กำกับ

เริ่มจากตัวอย่างในตาราง ใส่ title, seconds และ cast ซึ่งจับคู่ชื่อบทบาทในเรื่องกับ actor ID จริง ทุก scene ระบุ role หลัก, stakes สิ่งที่อาจเสีย, environment, terrain, props, axis (LR หรือ RL) และ anchor ตำแหน่งที่ผู้ชมต้องจำ ใช้ surface เป็น asphalt เมื่อวิ่งบนถนนลาดยางจริงเท่านั้น

- ใส่ script เป็นสตริงหลายบรรทัด หนึ่งบรรทัดต่อบีต หรือใช้ beats เป็นรายการข้อความ/ออบเจ็กต์ที่มี text ตัวคั่น | แบ่งการกระทำในบีต เครื่องมือยังแบ่งตามจบประโยคภาษาอังกฤษที่ตามด้วยช่องว่าง
- บีตแรกมีหนึ่งหรือสองการกระทำ ใช้สูตร RCP-CAM-01 ช่วง F0–71 ถ้ามีบรรทัดเดียวจะทำภาพใกล้ก่อนคืนภาพกว้าง ต้องมีบีตถัดไปด้วย
- บีตระบุ role, motion, sound, emotion เพิ่มได้ หนึ่งตัวละครหลักต่อช็อต ใช้ problem ตรงตาม situations ใน [33 patterns](catalog.json) เพื่อเลือกเทคนิคตามอาการ เช่น long_term_payoff หรือ claim_vs_reality ค่าแรกที่ตรงใช้แทน pattern ปกติหลัง hook โดยไม่แทน intent จากคำในบท
- กรณีไม่มี problem ใช้คำในบทจับหน้าที่ช็อต เช่น วิ่ง ชะงัก เงียบ เผย แล้วเลือกมุมกับจังหวะที่เหมาะ ใช้ lockReason เมื่อต้องรักษากรอบเดิมโดยเจตนาภายในฉาก ห้ามใช้ข้ามฉาก
- คำสั่งระดับบีตมีผลทุกช็อตในบีตนั้น ให้แยกเมื่อเปลี่ยนคนหรือมีเสียงเฉพาะจุด คิวเงียบ ช็อตคำถาม และช่วงเปิดกว้างที่สองมีลำดับสูงกว่าเสียงที่ร้องขอ ใช้ roomTone เมื่อคงเสียงพื้น
- ชื่อที่ไม่มีในคลังให้ระบุความต้องการเป็นภาษาคน ID จริงจะเป็น null และบันทึก MISSING รายการที่คลังเองจัดเป็น MISSING คง ID เดิมพร้อมสถานะนั้น

### สัญญาข้อมูลและเกณฑ์ตรวจ

[Shot Plan Schema](shot-plan.schema.json) เก็บ scenes → beats → shots → actions → events พร้อมแกน พร็อพ และที่มาของ ID ทุกช่วงเป็น [startFrame,endFrame) ที่ 24 fps คิว event ใช้เฟรมสัมบูรณ์ สร้าง schema ซ้ำได้ด้วย python -B schema_builder.py

- จัดเฟรมให้สอดคล้องกับ frames24 ของ pattern ก่อน กระจายตามน้ำหนัก rush/normal/rest ภายในงบ หากเกินช่วงแนะนำให้ตรวจหมายเหตุรายช็อต สามารถเพิ่มบีตหรือเปลี่ยนเทคนิคแทนการยืดท่าจริง
- check คืน 0 เมื่อโครงสร้างผ่าน แม้มี MISSING หรือ ADAPT ที่เปิดเผยครบ ตรวจ gap/overlap คิวหลุดช็อต ID ผิดคลัง metadata สิทธิ์ที่ถูกแก้ การสลับคู่ตัวละคร การชนหัว ชุด คู่จอง และเลขช็อตซ้ำ ตรวจแกนกับพร็อพภายในฉาก การเปลี่ยนแกนต้องเปิดฉากใหม่แบบ establish ตรวจสีชนเบาะแส การวางเท้าและเวลาเสียงจริงด้วยคน
- คลังอ้างอิง Assets 6d97fc6 (assets.jsonl, search_index, cast_collision_rules), Motion f73f74d, Camera 5390d9b, Audio 13e8666, Terrain 27b1d12 และ Direction catalog ใน checkout นี้ Terrain ใช้เฉพาะชื่อเคส matrixResults จึงเป็น ADAPT เสมอ ยังไม่ได้ยืนยัน geometry หรือ contact ของฉากนั้น
- BLOCKED ถูกปฏิเสธแม้โหมดร่าง READY ทางเทคนิคยังต้องตรวจสิทธิ์ ทั้งแผนอยู่ใน HOLD เสมอและ --release ปฏิเสธทุกแผนใน Phase 1
- .onescene.json เป็นแผนคิวสำหรับประกอบ OneScene ให้จับคู่ id กับ plan เพื่ออ่านงานค้าง ใช้ f0=startFrame และ f1=endFrame−1 ตาม stage_runtime.js ที่ a4dd473 บรรทัด 341 เฉพาะ beats อย่านำไปใช้กับ speakCues ซึ่งใช้ปลายเปิด ยังต้องผูก pack, waypoint, พารามิเตอร์กล้องและเสียงจริงก่อนสร้าง scene.json ผลิต ไม่มีการสมมติพิกัดหรือส่งเข้า Engine
- ชุดทดสอบไขว้สามเรื่องกับ 60/90/135 วินาทีและตรวจว่าเฟรมทุกตัวใน OneScene อยู่ในช็อตเดียว รวมถึงเทียบไฟล์ตัวอย่างที่เก็บใน Git กับผลสร้างใหม่
