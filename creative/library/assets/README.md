# Universal Asset Library · Signal Studio

02 อาร์ต · สาขา `wit/library/assets` · ฐาน [P3-G Art c7f4723](https://github.com/tjiravallop/What-if-Thailand/tree/c7f4723b386882e18ddc7b3d8f88ebb9d271d8da) ซึ่งรวม P3-F และแยกบัตร G03 รุ่น W05/T05 แล้ว ใช้ภายในทุก EP

[Skill สำหรับ AI](SKILL.md) · [ทะเบียน JSONL](assets.jsonl) · [จำนวนแยกหมวด](summary.json) · [กลุ่มไฟล์ซ้ำ](duplicates.json)

## เปิดคลัง

จากราก repo ใช้ Python 3.10+ ค้นได้โดยไม่ต้องเปิดภาพทั้งหมด

```sh
python3 creative/library/assets/library.py --kind scene อโศก
python3 creative/library/assets/library.py --kind head มวยสูง
python3 creative/library/assets/library.py --id actor:W05/T05
python3 creative/library/assets/library.py --id map:ivory
python3 creative/library/assets/library.py --serve 8793
```

เปิด [แกลเลอรีในเครื่อง](http://127.0.0.1:8793/) ระหว่างรันคำสั่งสุดท้าย คลิกการ์ดดูข้อมูล กด Esc ปิด กด Ctrl+C ปิดเซิร์ฟเวอร์ อ่านเฉพาะไฟล์ภาพที่อยู่ในทะเบียนและตรง Git blob ID กรณี sparse checkout ต้องมีต้นฉบับในเครื่อง การค้น CLI ใช้ได้จาก JSONL อย่างเดียว

| ตัวอย่างจากไฟล์จริง | การใช้งาน |
|---|---|
| ![ป้ายอโศก](../../environments/handoff/props_library/Thai_Signs_BTS/bts_sign_e4_asok.png) | `source:bts_sign_e4_asok` ตรวจการติดบน `kit:wayfinding` กับตำแหน่ง `asok:sign_e4_asok_platform` |
| ![พื้นยาง](../../environments/stage_25d_art/p3c/textures/rubber.png) | `map:rubber` ใช้ physical tile ตามแผนที่และ repeat ตามแกน |
| ![บัตรหน้าจริง](../../p3g/art/prop_g03_card_yellow_tape/sprites/front.png) | `glb:prop_g03_card_yellow_tape` ภาพนี้เป็น sprite ด้านหน้า ตรวจโมเดลเต็มในแกลเลอรี |

## วิธีอ่านผล

2,195 ID รวมรูปแบบการใช้งานและรายการที่ต้องหาเพิ่ม จากภาพและ GLB 1,584 พาธใน Git tree ฐานเดียวกัน รวมทุก EP ที่อยู่ในฐานนี้ ไฟล์ภาพ PNG, JPEG, SVG, WebP, GIF และ GLB ใช้ 1,359 blob มี 129 กลุ่มซ้ำแบบไบต์ตรงกัน รวม 225 พาธเกินจากชุดเนื้อหาไม่ซ้ำ เก็บพาธทั้งหมด ไม่ตัดสินภาพคล้ายด้วยสายตา ไม่ดึง ZIP จาก Drive หรือประวัติสาขาอื่น

|สถานะ|จำนวน|เกณฑ์|
|---|---:|---|
|READY|500|มีคู่ในทะเบียน P9 หรือมีทางเรียกใน OneScene โดยตรงตามชนิดที่ระบุ เช่น JS builder ต้องโหลดโมดูลเอง|
|ADAPT|1,688|ต้องปรับ ตรวจเพิ่ม หรือเป็นภาพอ้างอิงเท่านั้น รวมไฟล์ประกอบ QA และชั้นภาพเก่า|
|MISSING|7|ไม่มีชิ้นตรงสเปกที่ยืนยันได้ในฐาน มีตัวเลือกตั้งต้นใน adaptFrom|

- `actor` 290 คู่จาก p5_pairs.csv, `outfit` 50 ชุด, `head` 90 คนและ 30 ผู้ติดเชื้อ แสดงภาพจาก atlas P9 ด้านหน้ากับแถบสีชุด คำค้นใน [hair.txt](hair.txt) อ่านจากภาพ รวมหมวกและเครื่องประดับ ภาพตัวอย่างชุดใช้แผ่นเทียบรวม การ์ดตัวละครแสดงเฉพาะใบหน้ากับสีชุด
- `scene:T01`–`T48` และ `bangkok` 8 สถานที่ เชื่อม transit, B01 work และ HANDOFF_INDEX ตามลำดับ เก็บชื่อซ้ำคนละบริบทแยก prefix เช่น `head:T05` กับ `scene:T05` ภาพเก่าใช้ตามกล้องที่ล็อกไว้ T08 ห้ามวางตัวละครจาก marks ศูนย์
- `pack` 6, `module` 19, `procedural` 4, `glb` 11, `corridor` 9, `kit` 20, `asok` 10 ตรวจวิธีเรียกใน use โมเดลแสดงภาพฉายจากสามเหลี่ยม GLB เดิม ภาพที่เขียน context reference ใช้แสดงบริบทเท่านั้น
- `source` 239 จาก P3-E รวมพร็อพ 166 ชิ้น, `prop` รายการวางชิ้นงานเพิ่มเติม, `vehicle` 36, `texture`, `material` 12, `map` 19 จาก 13 PNG ตาม [สัญญา](../../environments/stage_25d_art/p3e/HANDOFF_03.md) ตรวจ shell/pocket ทั้ง ivory และ body แยกกัน เก็บภาพ T34.near กับ prop_t34_rolling_shutter คนละ ID แม้ blob เดียวกัน
- `layout`, `style`, `palette`, `light` แยก F3 เดิมหมึก #141724 ออกจาก P3 หมึก #0B1C29 ใช้แสงโลกคงทิศเมื่อกลับกล้อง ค่าชุดสีตามเวลาเป็นแนวทางภาพ คงผิว P9 เดิม
- `file` ดัชนีภาพที่เหลือรวมต้นฉบับรายช็อตและภาพทดสอบ บางไฟล์ใช้เทียบได้เท่านั้น ดู `frame` และ `nominalFrames` สำหรับสเกล H01 และ EP002

## พิกัด ขนาดและสิทธิ์

พาธเริ่มที่ราก repo ส่วน `use.path` ของ GLB เป็นคีย์เรียกผ่านตัวค้นหาของ OneScene ตาม [catalog](../../../.agents/skills/wit-stage-onescene/assets/catalog.json) พิกัดตัวอย่างใน use ต้องปรับตามฉาก ใช้ขนาด W/H/D เมตรหลัง normalize ด้วย heightM จากโมเดล จุดยึด local เทียบฐานกึ่งกลาง XZ ด้านล่าง +Y ขึ้น พิกัดโลกใน asok มีรถไป −Z ชานทาง +X ค่าจาก blockout เป็นสเปกฉากจำลอง

P9 ใช้เท้าที่ waypoint หน่วยเมตร จุดวาด 256,455 บน canvas 512² ค่าเริ่มต้น 1.72 ม. ของ binder เป็นค่า fallback ส่วน G03 สูง 1.68 ม. ตามสเปกเฉพาะบท ขนาด px และ crop [x,y,w,h] เริ่มบนซ้าย UV ของ H01 เริ่มบนซ้าย ส่วน UV แผนที่ BTS เริ่มล่างซ้าย ค่าที่ไม่มีหลักฐานเป็น null หรือขาดฟิลด์ ห้ามแปลงขนาดภาพเป็นเมตรโดยไม่มีตัวเทียบ

ทุกสถานะใช้ตรวจภายในเท่านั้น `rights` แยกจากความพร้อมทางเทคนิค ตรวจสิทธิ์เผยแพร่กับ 00 ก่อนเสมอ photoCredit และ photoCredits กล่าวถึงภาพต้นทางเท่านั้น ดู [Bangkok](../../environments/bangkok/CREDITS.md), [Transit](../../environments/transit/CREDITS.md) และ [วัสดุ P3-C](../../environments/stage_25d_art/p3c/LICENSE_STATUS.md) ห้ามส่ง T09 หรือวัสดุรอตรวจออกนอกทีม

## รายการเสนอเพิ่มตามลำดับ

1. P0 วิทยุ รปภ. เทปชมพู ตรวจขนาดและจุดถือจาก [สเปก](../../p3g/art/PROP_CONTINUITY_SPEC.json) ก่อนปรับ walkie_talkie และบันไดอโศกที่เดินกล้องผ่านได้จาก kit:stairs กับผัง asok
2. ตามคิวช็อต ทำป้ายเส้นทาง E4–E5 ป้ายกลับเคหะ ป้าย E5 พร้อมพงษ์ จากแม่แบบ route/wayfinding และหน้าฟีดโทรศัพท์แยก UI จากตัวเครื่อง ดู priority และ shots เดิมในกลุ่ม gap
3. เสริมผมแยกชิ้นเมื่อบทต้องเปลี่ยนผมแต่คงหน้าเดิม เลือกจากหัวที่มีอยู่ก่อน บัตร G03 มีโมเดลแล้ว จึงเหลืองานตรวจจุดยึดและรอยพับใน runtime

## Phase 2 · ค้นหา 5 แกน, Top 20 ADAPT, Canonical ID 129 กลุ่ม และกฎป้องกันตัวละครชนกัน

สร้างต่อจาก `wit/library/assets @ daf1094` โดย **ไม่ลบไฟล์ต้นฉบับ, ไม่เปลี่ยนทะเบียนนักแสดงจริง (`episodes/S01-story/r02/cast.csv`), ไม่สร้างของขาดเพิ่ม, และคง `internalOnly: true` สำหรับทุกสิทธิ์ที่ยังไม่ผ่าน G7**

- **ไฟล์ Phase 2:** [search_index.json](search_index.json) · [adapt_top20.json](adapt_top20.json) · [canonical_duplicates.json](canonical_duplicates.json) · [cast_collision_rules.json](cast_collision_rules.json) · [build_phase2.py](build_phase2.py)

### 1) ค้นหาและเลือก Asset เดิมตาม 5 แกน (ประเภท / เหตุการณ์ / สี / ตัวละคร / สิทธิ์)
```sh
python3 creative/library/assets/library.py --category character --color ฟ้า --character G03
python3 creative/library/assets/library.py --category environment_3d --event asok_bts --rights safe-internal
python3 creative/library/assets/library.py --color เหลือง --event evidence_clue --canonical-only
python3 creative/library/assets/library.py --rights blocked --limit 10
python3 creative/library/assets/library.py --top-adapt 20
python3 creative/library/assets/library.py --canonical-of source:prop_t34_rolling_shutter
python3 creative/library/assets/library.py --check-cast W05/T05 --role YUM --episode EP027
```

### 2) ลำดับ ADAPT ที่ใช้ซ้ำบ่อยที่สุด 20 รายการ ([adapt_top20.json](adapt_top20.json))
คัดจากคลัง `ADAPT` ทั้งหมด 1,688 รายการด้วยหลักฐานการอ้างอิงข้ามตอน (`episodes/`), จำนวนช็อต P3-G, จำนวน material bindings (`MATERIAL_CONTRACT.json`) และลดคะแนนรายการที่ติดสิทธิ์ `DRAFT_ONLY` (`T09`/`T10`):
1. `glb:prop_g03_card_yellow_tape` (ตรวจ runtime attachment กระดุมหน้าเม็ด 3 ของ `W05/T05` ใน OneScene)
2–5. `kit:shell`, `kit:rail`, `kit:light`, `kit:barrier` (ชุดโครงตู้/ราว/ไฟ/PSD ที่ใช้ซ้ำสูงสุดในฉาก BTS)
6–10. `map:ivory` (6 bindings), `kit:canopy`, `kit:ceiling`, `kit:wayfinding`, `map:blank`
11–15. `kit:route`, `kit:slider`, `map:pane`, `map:post`, `kit:stairs`
16–20. `kit:tactile`, `kit:window`, `map:hatch`, `kit:city`, `kit:deck`

### 3) ข้อเสนอ Canonical ID สำหรับกลุ่มไฟล์ซ้ำ 129 กลุ่ม ([canonical_duplicates.json](canonical_duplicates.json))
- ครอบคลุมครบ **129 กลุ่ม (354 พาธ · 225 พาธเกิน · `originalsDeleted: false`)** — **ห้ามลบไฟล์ต้นฉบับ**
- แยกตามรูปแบบ: `EP001/v1.4` คัดลอกข้ามช็อต 56 กลุ่ม, `vehicles_v02` vs `T12` 36 กลุ่ม, `b01/work` vs `revision3/presets` 35 กลุ่ม (`prop:` 17 + `file:` 18), `f3_v2` vs `f3_v3` 1 กลุ่ม, และ **`distinct_semantic_roles_same_blob` 1 กลุ่ม (`source:T34.near` กับ `source:prop_t34_rolling_shutter`) ซึ่งคงแยกทั้ง 2 ID ตามกฎ `SKILL.md`**

### 4) กฎป้องกันตัวละคร ID ชนกัน ([cast_collision_rules.json](cast_collision_rules.json))
- บังคับ 6 กฎ (`CAST-01..CAST-03` ระดับ `P0_BLOCK`, `CAST-04..CAST-06` ระดับ `P1_WARN`) ตรวจกับ `episodes/S01-story/r02/cast.csv` (168 แถว, **ไม่แก้ไฟล์จริง**)
- **เคสชนระดับ P0 ที่ตรวจพบ:** `COL-G03-YUM-W05-T05` — ล็อก `G03 = W05/T05` แล้ว แต่ใน `cast.csv` เดิม `YUM` (ยูมิ) ยังใช้ `W05/T05` ใน `EP025, EP026, EP027, EP030` (ชนตรงตอนเดียวกันใน **EP027**, ไม่ได้ชนใน **EP001**) · เสนอ 3 ตัวเลือกหญิง `R02` ว่าง 100% ทั้งซีซันสำหรับรีแคสต์ `YUM` (`W18/T18`, `W07/T07`, `W11/T11`) ให้ `00 ต้น` ตัดสินใจ โดยเก็บ `W16/T16` ไว้ในคลังเดิม
- **แจ้งเตือนระดับ P1 ที่มีอยู่ใน `cast.csv`:** พบ `CAST-04` (คนละบทบาทใส่ชุดเดียวกันในตอนเดียวกัน) 10 คู่ และ `CAST-05` (ตัวละครปกติกับซอมบี้ชุดเดียวกันใน EP020: `25/25A` vs `25/Z25`) 1 คู่

### 5) Hardening 01 · ปิดช่องว่าง `INT-GAP-03` ([test_hardening.py](test_hardening.py))
- **สาเหตุที่พบใน Pilot 01 (`3be0a46`):** รุ่นก่อนหน้าเก็บเฉพาะลิสต์รวม `episodes` ของทุกบทบาทใน `reservedPairs` เมื่อ `W05/T05` มีทั้ง `G03` และ `YUM` ระบบจึงนำตอนของ `G03` (`EP001`) ไปรวมกับ `YUM` และรายงานผิดว่า `YUM` ชนใน `EP001`
- **วิธีแก้ไขและป้องกันไม่ให้เกิดซ้ำ:**
  1. เก็บ `episodesByActor` และ `sourceByActor` แยกตาม `actor_code` ทุกคู่ใน [cast_collision_rules.json](cast_collision_rules.json) (`YUM` อ่านตรงจาก `cast.csv` = `['EP025', 'EP026', 'EP027', 'EP030']` ไม่มี `EP001`; `G03` ล็อกเป็น `W05/T05`)
  2. แก้ `CAST-01/02/04/05` ใน [library.py](library.py) ให้ตรวจเฉพาะตอนจริงของบทบาทอื่นทีละบทบาท และแยก `collisionScope` เป็น **`SAME_EPISODE_COLLISION`** (ชนจริงในตอนเดียว เช่น `EP027`) vs **`CROSS_EPISODE_RESERVATION`** (จองคู่ข้ามตอน เช่น `G03@EP001` vs `YUM@EP025,26,27,30`) โดยยังคง **`P0_BLOCK`** ทั้งสองกรณี
  3. ล็อกด้วยชุด Regression Test [test_hardening.py](test_hardening.py) ครบ 5 เงื่อนไข (`G03@EP001`, ชนจริง `EP027`, บทบาทเดิมใช้ซ้ำ `PASS`, ห้าม `T09`/`T10` ใน `safe-internal`, และคง `internalOnly: true` + ไม่แก้ `cast.csv`)

## ตรวจซ้ำ

```sh
python3 creative/library/assets/build_phase2.py
python3 creative/library/assets/library.py --check
python3 creative/library/assets/test_hardening.py
git diff -- creative/library/assets/
```

คำสั่งแรกสร้างไฟล์ดัชนี Phase 2 ทั้ง 4 ชุด คำสั่งที่สองตรวจทั้ง Phase 1 (2,195 ID, คู่ P9, 129 กลุ่มซ้ำ, Git blob 1,359 ภาพ) และ Phase 2 + Hardening 01 คำสั่งที่สามรัน Regression Test ครบทั้ง 5 กรณีของ `INT-GAP-03` ผลตรวจข้อมูลและภาพฉายยังไม่ยืนยันการเรนเดอร์ OneScene จริง Skill อยู่ในโฟลเดอร์นี้เพื่อเปิดอ่านตามพาธโดยตรง
