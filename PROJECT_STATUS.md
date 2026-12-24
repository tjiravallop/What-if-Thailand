# What If Thailand · EP001 v1.4 · คิวผลิตปัจจุบัน

**00 ต้น · Gemini TTS** ตรวจ 2666571 บน wit/audio/gemini-tts ฐาน eb05e89 ล็อกปลายทาง Google และกัน redirect แล้ว · ทดสอบ build + dry run บน Linux ผ่าน 3 คิว ไม่มีค่า API · รอเจมส์ฟัง Charon 2 คิวและ Puck 1 คิวบน VM ก่อนรวมงานพร้อมฐาน Engine ที่ยังอยู่นอก work
**00 ต้น · EP002+** P9 + G5 เป็นแกนหลักที่ 3c6263c · รับรายงาน 03 @ 98c711f ทดสอบเดโม 3 ช็อต 1080×1920 24 fps 144 เฟรม 87.57 วินาที ผ่าน QC ด้วยเสียง guide · เจมส์ยืนยันว่ารันได้และให้ข้ามการดูคลิป 00 ตรวจจากภาพนิ่งเท่านั้น · G5 ตอนจริงปรับขนาดตัวละครให้สัมพันธ์กับฉากตามระยะลึก โดยเฉพาะในตู้รถไฟ ไม่ต้องเรนเดอร์เดโมซ้ำ · หัวซอมบี้ 90°/270° ใช้มุมทดแทน

**00 ต้น · P9 Pilot** เจมส์ยอมรับเท้าไถลและขอบ Cyan เล็กน้อย ปิดงานตัวอย่างเดิม ไม่แก้หรือเรนเดอร์ซ้ำ

**00 ต้น · [ตรวจงานรวม](PRODUCTION_COMPLIANCE.md)** 00 รีวิวได้โดยตรงใน Gate เดิม เจมส์อนุมัติการเผยแพร่

**00 ต้น · F3 Asset Factory** Batch 01 + 02 ผลิต FAR 108 ภาพ · [คัดเบื้องต้น 15 ภาพ](creative/environments/f3_reference/far_picks.csv) เทียบ key/seed กับรายงานแล้ว รอต้นฉบับ PNG และตรวจ SHA-256 ก่อนนำเข้า · ทดลอง B02_EP02_SHOPS_ALLEY_DAY S3 ฉากเดียว 02 จัด MID/NEAR จากคลังเดิม ส่ง 03 ทดสอบ P9 บนเครื่องพัฒนาแล้วส่ง 00 · พักเจน FAR และ BTS บันได รอภาพอ้างอิง

**00 ต้น · คลังภาพ T14–T48** [35 ฉาก](creative/environments/handoff/HANDOFF_INDEX.json) · [166 พร็อพ](creative/environments/handoff/props_library/manifest.json) · [เทียบต้นฉบับ](creative/environments/handoff/sources/T14-T48/files.csv) ใช้ของเดิมก่อนสร้างเพิ่ม ตรวจตำแหน่ง near ของ T34 ขนาด 824×960 ก่อนใช้ สถานะสิทธิ์ตามทะเบียน G4

ผ่าน G1–G3 และ[ภาพนิ่ง P0 R02](episodes/EP001/v1.4/g4/p0/README.md) สามช็อตกับ POV ที่ `72db23b` รวมจาก `51610bb` ล็อกเวลา [G3](episodes/EP001/v1.4/boards/timing.json) เหนือ CSV ทั้งตอน 145 วินาที 24 fps · DRAFT_ONLY / RIGHTS PENDING

**02 อาร์ต · G4** `wit/ep001/g4-art` · ปรับ [SC02 SH03](episodes/EP001/v1.4/g4/shots/SC02_SH03/frame.jpg) ให้คนรอข้ามถนนเห็นเต็มตัว เจ้าของผ่านภาพนิ่งที่ 3386d54 แล้ว · เจ้าของผ่าน [ห้าช็อตและ Camera UI](episodes/EP001/v1.4/g4/revision.jpg) ที่ 9ea9f2e และอนุมัติใช้ Asset กับภาพนิ่ง POV แล้ว ยังขาดหลักฐาน[สิทธิ์](episodes/EP001/v1.4/g4/rights.csv) รายชิ้นและคลิป POV จริง คง P0 R02 และเวลา G3

**03 มูฟ · ผนวกรวม P9 + G5 (`wit/engine/unified-p9-g5`) ผ่านทดสอบ Full 1080p + ส่งไฟล์เข้า Project Resources ครบ พร้อม 00 ต้นตรวจรวม** · คง EP001 v1.4 เดิม (`56cb1bf` / `1de5e56` บน `wit/ep001/g5-full-motion`) ไว้ไม่แก้ไข · ระบบรวม EP002+ ยึด P9 ([f3-scenes.js](creative/pose_rig/build.mjs), 54 ฉาก 8 มุม + `silhouette` 2 โหมด + Add-on พร็อพ 5 ชิ้น + Auto-fallback ซอมบี้ 270°/90°) ร่วมกับ [studio.py](.agents/skills/wit-production/scripts/studio.py) / [stage.js](.agents/skills/wit-production/scripts/stage.js) / [bundle.py](.agents/skills/wit-production/scripts/bundle.py) รองรับคลัง `T14–T48` และ [B02_EP02_SHOPS_ALLEY_DAY](creative/environments/handoff/B02_EP02_SHOPS_ALLEY_DAY/scene.json) (`pan_factor` + `parallax`), Color Preset ครบทั้ง 6 เดิม + 6 Asset Factory (`NATURAL`/`WARM`/`VIBRANT`/`DRAMA`/`NIGHT`/`THRILLER`), `scene.json` Cache Invalidation, Partial Render `contacts.json` Guard, `props_library` On-demand, Shot Template + JS Hook, Multi-series Config, `--workers` ขนาน, ซับ SRT/Burn-in และ BT.709 · ผ่านทดสอบจริงทั้ง **Full 1080p** (`unified_demo.json`, `--full --workers 3`, 87.57s, `1080×1920`, `-25.5 LUFS`, Peak `-13.4 dBFS`, `bt709`), **540p** (`63.16s`, Incremental `reuse`), `test.cjs` 78 ท่า และ Offline 5 จุดครบ · แนบรายงานและแพ็กเกจ MP4 Playable HTML (`Unified_P9_G5_Review.md`, `Unified_P9_G5_Review_1080p.html`, `Unified_P9_G5_Review_540p.html`, `unified_3shot_1080p_contact.jpg`) เข้า Project Resources แล้ว (remote mode ไม่รองรับอัปโหลด `.mp4` ตรงจึงห่อ Player + ปุ่มดาวน์โหลด MP4 ใน HTML) · ข้อค้างคงเหลือ: หัวซอมบี้ 270°/90° รอวาดใหม่ (มี Fallback อัตโนมัติ)

**05 คิว · พร้อมเริ่ม P8 Render Node** `wit/p8/node-safety` ทำการติดตั้งและความปลอดภัยแคชก่อน เมื่อผ่านให้ต่อ scheduler, Post QC และ benchmark ในสาขาเดียว ดูเกณฑ์ด้านล่าง ส่งผลจริงและคำสั่งทำซ้ำให้ 06 และ 00

**00 ต้น · รวม G5 R3 และ G6 R2 จาก ff72c2c** ตรวจ SHA256SUMS ผ่าน 6/6 ไฟล์ · 05 ใช้ Master Full HD บน VM หากประกอบแล้ว ส่งให้ 06 ตรวจ G7 และสิทธิ์เชิงพาณิชย์ หากยังไม่มีให้ประกอบด้วย finish.sh จากภาพ G5 R3 เดิม ไม่เรนเดอร์ภาพซ้ำ รอเจ้าของอนุมัติก่อนเผยแพร่

## รายละเอียด Render Node และผลสำรวจก่อนเริ่ม

**Render Node** Codex พัฒนาและตรวจช่วงสั้น ส่วนงานเต็มส่งไปรันบน Ubuntu 24.04 LTS x86_64 CPU 32 vCPU / RAM 64 GB ใช้ Python 3.12 ใน .venv ที่ราก repo และ Playwright Chromium แบบ headless ปิด GPU พร้อม FFmpeg ดู [ติดตั้งและแบ่งช่วง EP001 V2](creative/ep001/README.md#render-node) ความยาว 135 วินาที แยกจาก [v1.4](episodes/EP001/v1.4/README.md) ความยาว 145 วินาทีและ P8 Full

**ผลทดสอบ Dev** V2 รันขนาน 6 ช่วงสั้นครบ 144 เฟรม SHA-256 ของช่วง 0–1 วินาที, EP001.srt และ contacts.json ตรงกับก่อนแก้ ทดสอบ encoder ล้มเหลวแล้วเก็บ part เดิมไว้ รอทดสอบบน Ubuntu และประกอบเสียงด้วยเทคเดิม

**P8-RENDER-NODE · เกณฑ์หลัง A01** ติดตั้ง Node.js 20+, npm และ Canvas ตาม lockfile B01 ผ่าน setup.sh แยก build/worker และ F3 harness ล็อกต่อ cache key เขียนไฟล์แบบ atomic ทดสอบสอง build ชนกันและ worker ล้มโดยไม่เสียแคช ตรวจผลภาพเสียงเทียบแบบลำดับก่อนเปิด parallel ระดับช็อต คงโหมด 1 worker ได้

**Benchmark หลังผ่านการทดสอบแคช** แผน P8_NODE_BENCH_10S_R01 แยกจาก EP001 ใช้ 8 ช็อต 240 เฟรม 24 fps 1080×1920 FFV1 เทียบ 1/2/4/6/8 workers บน VM ตรวจแคชว่าง/อุ่น แก้ซับอย่างเดียว แก้ช็อตเดียว งานล้มเหลว และหลาย build พร้อมกัน ยังไม่มีผลความเร็วหรืออัตราใช้แคชซ้ำ

**P8-QC-A01 · รายงาน 06 เช็ก** MINOR ภาพเปลี่ยนเร็ว 74 เฟรมใน S05–06 อาจเกิดจากกล้องและรอยตัด ยังไม่ยืนยัน flicker รอ Master R02 หรือ P8_CP2.zip เพื่อตรวจภาพ ไม่ขวาง G4 ยืนยันจุดเรียก Post QC อยู่ที่ CLI ของ p8.py ส่วน full/master.py เรียก build_episode โดยตรง และ post_qc.py ยังไม่ส่ง `--content` ให้ 05 เพิ่มตัวเลือกเรียกหลัง Master สำเร็จครั้งเดียว แยกคำเตือนออกจากข้อผิดพลาด

**EP001-G4-A01 · รับผลสำรวจจาก 02 อาร์ตแล้ว (work @ 86bca7a)** ครบ 38 ช็อต พร้อมทั้งช็อต 0 ปรับของเดิม 15 ขาดองค์ประกอบสำคัญ 23 มีฐานใช้ซ้ำ 22 หน่วย (6 ฉาก 11 บท 5 ฟังก์ชันพร็อพ) ประเมินภาพใหม่ 7–9 ภาพหลักและพร็อพ/เลเยอร์ 10 ชุด สิทธิ์ยังต้องตรวจ อาร์ตรายงานเวลาแตกต่างจาก CSV 7 ช็อต ใช้ [เวลา G3](episodes/EP001/v1.4/boards/timing.json)

**EP001-AUDIO-A01 · รับผลประเมินจาก 04 โทนแล้ว (work @ 86bca7a)** ตรวจข้อมูล 35 คิวและเซนเซอร์ 4 จุด ไม่มีคิวเกินช็อต ยังคง G4 ตามเดิม วางแผน G6 ด้วย B+C V2 ออฟไลน์ คาดว่าไม่ต้องจ่าย API เพิ่ม เงินสำรองเสนอ 0–300 บาทต่อตอน ยังไม่อนุมัติจ่าย งานประมาณ 6.5–13 ชม. สำหรับ EP001

เมื่อถึง G6 ให้เทียบเสียงจริง V2 กับไกด์ G3 ที่ pitch ต่างกัน ทดสอบ SC08 SH04 (เหลือ 110 ms), SC09 SH03 (129 ms), SC08 SH03 (140 ms) ตาม boards/timing.json ก่อนทำเต็มตอน เตรียมเสียงรถ ประตู เบรก ฝน ฝูงชน การเคลื่อนไหว ลมหายใจและประกาศสมมติ ยังไม่ได้ฟังหรือวัด loudness ต้องตรวจสิทธิ์เสียงสุดท้ายก่อนหารายได้

**EP001 · 17 ธ.ค. 2026 · work ฐาน e961ab8** เจ้าของเลือกให้ตัดคำหยาบชัดเจน ใช้เสียงเซนเซอร์กับซับ [ติ๊ด!] เพิ่มใน [Bible หลัก](MASTER_PROJECT_BIBLE.md) แล้ว [บท v1.4](episodes/EP001/v1.4/WIT_S01_EP001_STORYBOARD_v1.4.md) 12 ฉาก 38 ช็อต เป้า 02:25 พร้อม [แผนผลิต](episodes/EP001/v1.4/README.md) และ [คิวภาพ เสียง ซับ](episodes/EP001/v1.4/EP001_shot_plan_v1.4.csv) เจ้าของอนุมัติบท G1 แล้ว

**EP001 · G2/G3 ผ่านโดย Codex ตามที่เจ้าของมอบหมาย** [ภาพลำดับเรื่องและแอนิเมติก F3](episodes/EP001/v1.4/boards/README.md) ฐาน 921048a ครบ 38 ช็อต 3,480 เฟรม 35 คิวเสียงและซับ 4 จุดเซนเซอร์ ตรวจไฟล์แล้ว ตัวตรวจ Reels เตือนเฉพาะความยาว 145 วินาทีเทียบเกณฑ์ในเครื่อง 90 วินาที ขั้นถัดไป G4 เตรียมภาพจริงและตรวจสิทธิ์ ยังไม่เผยแพร่

**การใช้สกิล** นำทั้ง 7 ชุดมาวางช็อตและเกณฑ์ตรวจ ลองตัวตรวจภาพกะพริบร่วมบน P8 Full R02 พบ 74 เฟรมที่ภาพเปลี่ยนเร็วใน S05–06 ต้องแยกผลของกล้องออกจากแสงด้วยตา ยังไม่ได้รันทุก pipeline

## ชุดอ้างอิงและสถานะงานก่อนหน้า

**Post-production** เพิ่ม [FFmpeg Skill และการตรวจ Reels](.agents/skills/README.md) หลัง CLI build บนฐาน work e961ab8 ทดสอบกับไฟล์ storyboard แล้ว รอทดสอบกับมาสเตอร์ P8 Full เมื่อเข้าถึงได้

**Story Bible / EP001 ทดลอง** เก็บไฟล์ทั้งห้าที่เจ้าของส่งไว้ใน [ชุดทดสอบ](episodes/EP001/story_bible_test/README.md) เพื่อทบทวน ยังไม่ถือเป็นฉบับอนุมัติหรือแทนแผนเดิม

**สกิลผลิต** เพิ่มสกิล AIhubSkill ห้าชุดและสกิลเสริม Live Code Cozy กับ Torn Paper พร้อมเครดิตและ [แนวทางใช้กับ F3](.agents/skills/README.md) ยังไม่ได้ทดสอบ pipeline หรือเปลี่ยนเสียงที่เจ้าของเลือก

**P8 Full · 17 ธ.ค. 2026 · ผ่านทั้งสอง Checkpoint** เจ้าของให้ผ่าน [R01 การจัดฉาก](production/full/README.md) และ [R02 ภาพและเสียง](production/full/CP2.md) ของชุดทดลอง `P8_FULL_TEST_01` บน work ฐาน `429c3eb` แล้ว รวม 8 ช็อต 48 วินาที 1,152 เฟรม มีเสียงไกด์ไทย ซับฝังภาพ SRT และหน้ารีวิวออฟไลน์ ผ่าน AT01–AT12 และ QC มาสเตอร์ ใช้ R02 เป็นฐานอ้างอิงของระบบ ยังคง DRAFT_ONLY และแยกการอนุมัติ EP001 ของ AGY

**P8 Hybrid & EP001 Trial ของ AGY · 29 ช็อตเดิม · 17 ธ.ค. 2026** ติดตั้ง [Minimal P8 Hybrid Master Timeline Assembler](production/p8.py) (`f3_rig` + `custom_html` + `media_asset`) แบบ Additive โดย **ไม่แตะ Core Engine** (`core_engine_touched: false` จากฐาน `2763fd1`) ผ่าน Acceptance Tests **AT01–AT12 ครบ 12/12** (ล็อกแคชเริ่มต้นเป็น `ffv1` lossless หลังเทียบ `AT10` กับ `h264_444_crf12`/`h264_420_crf14`, ตรวจ `AT12` ฝูงชน P7 21 ตัวละครผ่าน) จัดทำ [ผังจับคู่ 29 ช็อต EP001](episodes/EP001/mapping/EP001_asset_mapping.csv), [ทะเบียน Asset/สิทธิ์ที่ขาด](episodes/EP001/mapping/EP001_missing_register.md), [ผัง Blocking ในขบวน](episodes/EP001/mapping/BTS_Train_Blocking.md), เสียงไกด์ออฟไลน์ 30 คิว (`espeak-ng`, ไม่ใช้ Paid API) พร้อม [Manifest แบบ Retime](episodes/EP001/manifest/episode_draft.json) (`4,308` เฟรม / `179.50` วินาที) และเรนเดอร์ **EP001 Draft Animatic** (`1080×1920`, `24 fps`, BT.709, `qc_passed: true`, 0 defects) เสร็จสมบูรณ์ — **หยุดรอ Owner ตรวจอนุมัติ Checkpoint 2 ก่อนเข้าสู่ Full Production / จัดซื้อสิทธิ์**

**Rig · 17 ธ.ค. 2026** เจ้าของให้ผ่าน [P4 ผสมและต่อท่า](creative/pose_rig/P4.md) (`3d55b93`) และ [P5 คลังตัวละคร V3](creative/pose_rig/P5.md) (`2082e7f`, ผูกครบ 50 ชุด × 90 หัว × 9 สีหน้า + `Z01–Z30` และตำแหน่งหัว T13) แล้ว และรับ [P6 V2](creative/pose_rig/P6.md) ที่ `7a93465` แล้ว ใช้รุ่นนี้เป็นฐานสำหรับ P7 Crowd และ P8 Hybrid Master Timeline ตรวจงานของ Agy ก่อนเริ่มเพิ่ม ดู [บันทึกส่งต่อ](RIG_ROADMAP.md) ยังพัก EP001

งาน Rig ทุกเฟสต้องอ่านและเพิ่มบันทึกส่งต่อใน [RIG_ROADMAP.md](RIG_ROADMAP.md) ก่อนส่งงาน

**BG Library · 16 ธ.ค. 2026** [คลัง T09–T24 และวิธีสร้าง](creative/environments/handoff/library/README.md) รวมภาพนิ่ง 16 มุมในหน้าเดียว ตรวจ 183 รูปแบบทั้งภาพเปล่าและคนเทียบระยะ ยังคง DRAFT_ONLY รอตรวจหลักฐานสถานที่ ปีถ่ายและสิทธิ์ เจ้าของให้ผ่านแบบมีคอมเมนต์ 9 มุม B01 (T16, T14) และ B02 (T18–T24) ยังไม่ได้ระบุคอมเมนต์รายฉาก คิวถัดไป B03 T25–T32

**ผ่านตัวอย่างสองมุม** [T15 ชานชาลาและ T17 ในตู้](creative/environments/handoff/pilots/README.md) เก็บซอร์สขึ้น work ที่ `093cdf9` แล้ว คลิปเงียบ 4 ไฟล์ใช้ตรวจการเคลื่อนที่ของฉาก เจ้าของรับตัวอย่างคลังฉากทั้งสองมุม วิดีโอ EP001 ยังพักอยู่ P4 ให้ AGY ดูแล

**ฉาก F3 · B01 · 16 ธ.ค. 2026** [ร่างแก้รอบ 3 และวิธีสร้าง](creative/environments/handoff/b01/revision3/README.md) ต่อจาก [ผลตรวจรอบสอง](creative/environments/handoff/b01/audit/F3_B01_R2.md) บนฐาน `3634b2b` แก้ T09 v08 ทางเดินผ่านเสา, T10 v07 คิววิน, T11 v08 เรือจอด, T12 v07 ป้ายและรถ, T13 v05 ป้ายกับรถเข็น ตรวจแนวเดินและ Rig P3 รวม 3,030 ตัวอย่าง เจ้าของรับภาพรอบนี้สำหรับทำงานต่อ ยังรอตรวจปีถ่าย/สิทธิ์ ทั้งห้าเป็น `DRAFT_ONLY` ไม่รวม T14–T16 ยังพักวิดีโอ

**คลัง AGY · Background Library v2 ใน Drive** เจ้าของยืนยันว่า AGY ทำ T09–T104 และให้ใช้เทียบเท่านั้น ภาพสมจริงเกินแนว F3 แม้ผ่านการตรวจโครงสร้างไฟล์ทั้ง 96 ฉาก ยึด [ภาพอโศก F3](creative/phase_05/Asok_Triptych.png) ตามคู่มือกลาง ดูเส้นหมึกเข้ม รูปทรงเหลี่ยม ผิวกระดาษ และแสงฟ้าอมเขียวตัดส้มอุ่น

**แผนคลังฉาก** [คิว 96 มุม T09–T104](creative/environments/handoff/bulk/README.md) แบ่ง 12 ชุด ส่วน [Bangkok 02](creative/environments/transit/README.md) มี T01–08 พร้อมตัวเทียบสเกลโดยประมาณ แยกมุมจำลองออกจากสถานที่ที่ยืนยันแล้ว EP002–003 ใช้เค้าโครง series_v2 เป็นข้อเสนอ

**กรุงเทพฯ ชุด 01** [คลัง 8 ฉาก](creative/environments/bangkok/README.md) ใช้ภาพถ่ายปี 2026 ทั้งหมด ทดลองแสง V3 และคงชื่อสถานที่จริงไว้ แยก 3 ชั้น เปิดเทียบคนเสื้อส้มได้ ตรวจภาพและคลิปแพนแล้ว รอเจ้าของประเมินก่อนขยายชุด ตรวจ [เครดิตและสัญญาอนุญาต](creative/environments/bangkok/CREDITS.md) ก่อนใช้จริง

**คลังฉาก F3** [อโศกหลังฝน](creative/environments/README.md) ทดลอง 5 มุม 3 ชั้น เพิ่ม[ภาพเทียบชานชาลา V1–V3](creative/environments/studies/platform.html) กับคนเสื้อส้ม เทียบภาพจาก Wikimedia ครบ 5 จุดแล้ว รอเลือกสไตล์และปรับแบบตามสถานที่ ยังแยกจาก Rig กับ EP001

**เจ้าของกำหนด** ซีรีส์แรก ถ้าประเทศไทยเกิดซอมบี้ 30 ตอน ตอนละ 120–150 วินาที ใช้ผู้บรรยายเล่าผลกระทบเป็นหลัก ไม่ตามตัวเอก ทำลง Facebook เพื่อยอดวิวและรายได้

**Rig การเคลื่อนไหว (P1 และ P2 ผ่านแล้ว · P3 การก้าว + Pre-P6 Extra คน 78 ท่า [แก้ 5 ท่าอาวุธแล้ว] + Zombie Pack แยกขาด 18 ท่า · ระยะไกลผ่าน 8 ท่า)** เจ้าของให้ผ่านชุดซอมบี้จู่โจมใน [Rig F3 รุ่น 5](creative/pose_rig/README.md) (`91c140e`), 5 ท่าของ V3 (`c6c9b11`), **เฟส P1 (`01`, `02`, `05`)** (`90318ad`) และ **เฟส P2 Master Rig (`R01–R08` + `03`/`04`)** (`95b4440`) บน branch `work` แล้ว — ตาม [แผนระยะยาว Rig](RIG_ROADMAP.md) เฟส **P3 การก้าว** (`777b267`) ได้ย้ายกลไกวิ่ง V2 (`4fa9c61`) และหัน 180° หัวหันนำลำตัว พร้อมปรับจูนตามภาพเรฟ 6 แผ่นใน `locomotion.js` (`walk`, `run V2`, `brake`, `turn`, `stairUp/Down` + บันได 3 ขนาด) ต่อด้วยชุด **Pre-P6 Extra Motion Pack (`47 ท่าเสริม` รวม `78 ท่าคน` บน 11 หมวดแอคชัน + 1 แท็บ `ชุดเดิม` = 12 แท็บ UI)** (`630cb76`) ใน `extra-motions.js` ล่าสุดรื้อและปรับแก้ **5 ท่าอาวุธระยะประชิด** (`heavyCleave`, `spearThrust`, `spearThrow`, `swordSlash`, `knifeStab`) ให้จับด้ามสองมือแนบแกนผ่าน `fistGrip`, เหวี่ยง `spearThrow` ข้ามหัวแท้จริง, เท้าปักพื้นไม่ไถลผ่าน `stepTrack`, และเพิ่มแสงฟันโค้ง `slashCrescent` / เส้นพุ่ง `thrustStreaks` / `poleFx` ใน `draw.js` (`d7d89ce`) พร้อมเพิ่มชุด **Zombie Motion Pack (`18 ท่าเฉพาะซอมบี้` / 4 หมวด / `Z01–Z05 + zbase`)** (`f640e24`) โดยแยกคลังท่า (`R.zombieActions`, `R.sampleZombie`), ตัวละคร และหน้ารีวิวออกจากชุดคน 78 ท่าโดยสมบูรณ์ ผ่านการตรวจครบทั้งฝั่งคน (`test.cjs`, `test_p2.cjs`, `test_p3.cjs`, `test_extra.cjs`, `review_cast.py` + `F3_Melee_Weapons_Fix.png`) และฝั่งซอมบี้ (`test_zombie.cjs`, `review_zombie.py`) **หมายเหตุ: หมวด Motion ปืน-ระยะไกล (8 ท่า: `pistolAim`, `pistolCrouch`, `pistolWalk`, `rifleFire`, `proneSnipe`, `rpgFire`, `bowShoot`, `grenadeThrow`) ผ่านแล้วที่ `a6673a8`**

**วิดีโอ EP001 (พักงานไว้)** พักการผลิตวิดีโอไว้ตามเดิม ยังไม่ได้ใส่ Rig ใน EP001 หรือเริ่มผลิต EP002 ฐานเดิมคือ [EP001 V2](creative/ep001/README.md) ใช้ครบสิบชุด 01–10 ตาม [บท V3](creative/g1/EP001_v3.md) คงเสื้อส้มและซอมบี้ V3 ตรวจ 3,240 เฟรม 135 วินาที 24 fps และภาพกลางซับ 49 ช่วง แทร็กเสียงมาสเตอร์และ SRT ตรงกับ V1 (`65e3974`) การจับคู่ตัวละคร 01–10 ใน V2 เป็นฉบับเสนอ รอประเมินการเคลื่อนไหวบนบันไดและคิววิน

**ก่อนเผยแพร่** ตรวจบนมือถือจริงและตรวจสิทธิ์ภาพและเสียงก่อนหารายได้ [แผน 30 ตอน](creative/g1/series_v2.md) ยังเป็นข้อเสนอ ยังไม่ได้อนุมัติผลิตต่อหรือเผยแพร่ EP001

## คลังตัวละครและสีหน้า F3 (ชุดขยายรอประเมิน)

- [คลังสีหน้า F3](creative/phase_05/cast_f3/expressions/plus/README.md) เพิ่มยิ้มเจ้าเล่ห์ ยิ้มมีความสุข หัวเราะ และฝืนกลั้น ทั้ง A/B, C และ T รวม 90 ลุค × 9 อารมณ์ รอประเมินความต่อเนื่องในภาพใกล้ โดยเฉพาะทรงผมและรอยต่อคอ
- [นักท่องเที่ยว T01–T20](creative/phase_05/cast_f3/expressions/tourists/README.md) เพิ่ม 20 คน 100 หัวและชุดเดินทาง W01–W20 สลับได้คนละ 5 ชุด รอประเมินภาพนิ่งฝูงชนสองกลุ่มและรอยต่อคอเมื่อใช้ระยะใกล้
- [ตัวประกอบ C01–C10](creative/phase_05/cast_f3/expressions/extras/README.md) หัวใหม่ 50 ภาพ สลับกับ 10 ชุดทั่วไปและชุดทำงานได้ 500 แบบ รอประเมินภาพนิ่งฝูงชน 9∶16 และ 16∶9
- [หัวคน F3 ห้าอารมณ์](creative/phase_05/cast_f3/expressions/README.md) ครบ 60 ลุค A/B รวม 300 หัว ใช้กับตัวเปล่า 30 ชุด รอประเมินสีหน้าและรอยต่อคอในช็อตใกล้
- [คลังตัวละครอโศก](creative/phase_05/cast_f3/README.md) เจ้าของเลือกเก็บ 01–05 ทั้ง A/B แล้ว และอนุญาตให้ใช้ชุด 01–10 ใน EP001 V2 ตามความเหมาะสม คลังขยายเป็นคน 60 ลุคที่ `5330591` และซอมบี้ Z ใหม่ 30 แบบตามชุด A ทดลองก้มคางหัว B และสลับฝูงชน 3 สถานะที่อโศก รอประเมิน 06–30 A/B กับ 01–30 Z และคัดรหัสทดลองขยับ ทั้งหมดยังเป็นภาพนิ่ง

## ฐานจาก Phase 0.5

| ส่วน | สถานะและสิ่งที่ต้องรักษา |
| --- | --- |
| การเล่าเรื่อง | เลือกผู้บรรยายชายเล่าผ่านหลายมุมมอง B เป็นกันเอง ผสม C ระทึก งด A แบบสารคดี |
| ภาพ | เลือก F3 คอลัมน์ซ้ายของ [ภาพศึกษา](creative/phase_05/Character_Study.png) ใช้คนเสื้อส้มและซอมบี้ รปภ. V3 ต่อ |
| การวิ่ง | เจ้าของชมว่า V2 เป็นธรรมชาติ ใช้ `4fa9c61` เป็นฐาน เก็บ V1 `8ff78c5` ไว้เทียบ |
| ยังรอประเมิน | ขนาดหัวคน V3.1 ที่ 93% เทียบของเดิม 100% และท่าเดิน หัน เซ ถอย |
| เสียง | **B+C V2 ผ่านแบบมีคอมเมนต์** ใช้เทค `28be6a0` ตามบันทึก `ed62ce2` ปรับความลื่นไหลของมุกกับน้ำหนักคำว่า “หกสถานี” ในรอบต่อไป ตรวจสิทธิ์ก่อนหารายได้ |

**เลือกอ่านตามงาน** [คู่มือกลาง](MASTER_PROJECT_BIBLE.md) §1 ช่องและผู้ชม · §2 บทและแผนซีรีส์ · §3 ภาพและเสียง · §4 ซอร์สและวิธีสร้างซ้ำ · §5 ขั้นอนุมัติและการส่งต่อ

ลงมือแก้เฉพาะส่วนได้ที่ [คลังตัวละคร](creative/phase_05/cast_f3/README.md) · [Rig ท่าทาง](creative/pose_rig/README.md) · [EP001](creative/ep001/README.md) · [ใบหน้า](creative/phase_05/f3_v3/README.md) · [การเคลื่อนไหว](creative/phase_05/motion_15/README.md) · [เสียงและบททดลอง](creative/phase_05/voice_bc/README.md)
