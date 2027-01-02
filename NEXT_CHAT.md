# 00 ต้น • รับงาน What If Thailand ต่อจากเจมส์

**Motion C × Terrain P01–P05 รอรีวิว** [วิธีใช้](tools/bvh_lab/README.md#terrain-c) ค้น 4 ท่าผ่าน `python creative/library/motion/motion_c.py motionC.` เมื่อมี WORK ชุด 02/02A ภายใน 768 เฟรม 17 รอยต่อ ผ่านการตรวจ Terrain เฉพาะฉากทดลอง ไม่ใช่การอนุมัติ EP001 หรืออีก 26 ท่า ลอง S26 แบบแยกหลังยืนยันคู่ตัวละคร HERO เพราะ film.json ระบุ f3.walk แต่ pair ยังว่าง ห้ามแทน S01 หรือช็อตล็อก

**เจมส์อนุมัติช่อง C ของ RigF_ABC.mp4** 02_02, 07_04, 09_01, 16_33 ใช้ขา BVH กับแขนและมือ F3 เดิมทั้งสองมุม ขยายเป็น [Batch 01 C](https://drive.google.com/file/d/1t_W6wWcul0KTKmbTBGnh27acpeqsmRKq/view?usp=drivesdk) ครบ 30 คลิป อีก 26 คลิปรอตรวจ เน้นหยุดและเลี้ยว 16_51, 16_54 ดู tools/bvh_lab/README.md ห้ามถือว่าอนุมัติทั้งชุด ยังไม่ใช้ใน EP001

**เจมส์อนุมัติท่าเดิน BVH 02_01 ครบทั้งสองมุม** ตัวละคร 02/02A มุมหน้า 0° ใช้ R3 มุมข้าง 65° ใช้ R2 ตามคลิปรวม RigF_Walk_R3.mp4 (70a6caa) 69 เฟรม 24 fps ใช้เป็นภาพอ้างอิงท่าเดินอยู่กับที่ ยังไม่รวมเข้า EP001

**พักตามเจมส์ • ข้อมือยืดไม่ผ่าน** ยังไม่ระบุช็อตหรือเฟรม ห้ามถือว่าผ่านจากผล QA อัตโนมัติ ข้ามไปทำระบบตรวจ Rig ก่อน เก็บภาพเดิมไว้จนกว่าจะกลับมาแก้

**พรีวิวภาพ EP001** ใช้ python lab.py live ใน [boards](episodes/EP001/onescene_v1/boards/README.md) กับ WORK เดิม เมื่อต้องการดูเฟรมใช้ ?f=244 เลือกช็อตหรือกดวนได้ คงสถานะ HOLD และภาพอนุมัติเดิม ห้ามใช้ความเร็วพรีวิวตัดสินเสียง

**รอบล่าสุด** ดึงปลายสาขา wit/ep001/rig-f-review ก่อนเริ่ม ใช้เวอร์ชันที่แก้ภาพบังต่อจาก 876104b แล้ว จัดวาง S20/24/36/38/41–43 และตรวจ S22/23/27 ด้วย S03/S29 รุ่นเดียวกันเรียบร้อย รอเจมส์รีวิว อย่าใช้รายงานคำเตือนรอบแรกแทนผลใหม่ ดู PROJECT_STATUS.md และคำสั่ง --layout

**ส่วนเสริมล่าสุดบน wit/ep001/rig-f-review** ใช้คู่มือ [Explainer Video 4.0.0](.agents/skills/wit-production/references/explainer.md) และ REF_005 จาก agy ก่อนเปิดงานแสง ภาพแทรก หรือ QA มือถือ คงคอมมิตแก้แขน 4a7cfa7 ไว้ด้วย ฐาน approved-f เดี่ยวไม่มีส่วนเสริมนี้

## ข้อความเปิดแชท คัดลอกได้เลย

> ต้น ทำงานต่อใน repo tjiravallop/What-if-Thailand ใช้ branch wit/ep001/rig-f-review สำหรับส่วนเสริมและเทียบกับฐาน wit/rig/approved-f ตรวจ Git และอ่าน PROJECT_STATUS.md กับ NEXT_CHAT.md บน branch นี้ก่อน ดูคำสั่งล่าสุดของเจมส์เป็นหลัก ใช้ Rig F ที่ผ่านแล้วและบท EP001 V5.1 ทำงานในพื้นที่แยก รักษา Pass04 ไว้ ต้นรับผิดชอบภาพรวมคนเดียว เว้นแต่เจมส์สั่งให้แบ่งทีม ถ้าเริ่มทำภาพต่อ ให้ตรวจ S06–07 ในกล้องจริงก่อน แล้วส่งคลิปสั้นให้ดู อย่าเปิดงานระบบใหม่เอง

[เปิดสาขาทำงานบน GitHub](https://github.com/tjiravallop/What-if-Thailand/tree/wit/rig/approved-f) · [สรุปฉบับใน repo](https://github.com/tjiravallop/What-if-Thailand/blob/wit/rig/approved-f/NEXT_CHAT.md)

## ตรวจของเดิมก่อนเริ่มรอบถัดไป

อ่านเฉพาะรายการที่ตรงงานใน [ASSET_INDEX](ASSET_INDEX.md) และ [ผลเทียบ 5 Skill กับ 7 แหล่ง](docs/EP001_SKILL_AUDIT.md) ก่อนเสนอเครื่องมือใหม่ ระบุสั้น ๆ ว่าจะใช้ไฟล์หรือฟังก์ชันใดซ้ำ รุ่นไหน ตรวจแล้วอย่างไร และขาดอะไร แยก “ไม่พบในเครื่องนี้” จาก “ยังไม่ได้ตรวจ VM หรือ Drive” เสมอ

- ภาพ • ใช้ตาราง Skill ด้านล่าง ตรวจ preflight --ep001 และ lab.py plan กับตัวเลือกเดิมก่อนสร้างซ้ำ ตรวจคีย์และแฮชของคลิปจริงก่อนนับเป็น cache hit
- เสียง • ตรวจ WAV รายเทคและ WIT_TTS_CACHE_DIR ที่เครื่องผลิต ใช้ studio.py tts กับโฟลเดอร์ V51 @ d7eae10 แบบ --dry-run ก่อนส่งค่าใช้จ่ายให้เจมส์ตรวจ ห้ามส่งคีย์ผ่านแชทหรือเก็บใน Git
- รอบตรวจ Rig F บนฐาน c11a857 ทำคลิปทดลอง S06–08 แล้ว ดู [รายการไฟล์](ASSET_INDEX.md) และ [ผลตรวจ](PROJECT_STATUS.md) ก่อนทำซ้ำ ค้างเจมส์ตรวจช่วงกัด F269–270 และ F287–289 ห้ามถือว่าภาพที่ผ่านบน Pass04 คือการอนุมัติคลิปใหม่นี้

## เริ่มให้ถูกสาขา

ถ้ามีงานค้างใน checkout เดิม ให้เก็บไว้ ใช้ worktree ใหม่เมื่อจำเป็น เลือกชื่อโฟลเดอร์ที่ยังไม่มี
หากอยู่สาขาที่ถูกต้องแล้วให้เทียบ SHA ก่อนใช้ต่อ คำสั่งต่อไปนี้ใช้กับ repo ที่มี origin ครบ

```bash
git status -sb
git fetch origin refs/heads/wit/rig/approved-f:refs/remotes/origin/wit/rig/approved-f
git worktree add -b wit/ep001/next-review ../wit-next origin/wit/rig/approved-f
cd ../wit-next
git log -1 --oneline
python .agents/skills/wit-handoff/preflight.py
```

หากใช้ sparse checkout ให้รวม .agents/skills, creative/library/motion, creative/pose_rig, episodes/EP001/onescene_v1 และ tools ด้วย สกิลของสาขานี้ไม่ได้ตามไปสาขาเก่าเอง ถ้าเครื่องมือไม่แสดงชื่อสกิลให้อ่านไฟล์ SKILL.md ใน repo โดยตรง

## สิ่งที่เจมส์รับแล้ว

- EP001 “หกโมงเย็นที่อโศก” ยึด `47b18b5` ที่ episodes/EP001/onescene_v1/production/EP001_V5_1.json มี S01–49 รวม 3,240 เฟรม F0–3239 ที่ 24 fps ยาว 135 วินาที
- Pass04 `3be4ec4` และบันทึก `c51d313` รับภาพ S01 จับราว และ S06–08 รับลูกชิ้น ขึ้นรถ เงยตามรถไฟ เก็บคลิปเดิมเป็นหลักฐาน ภาพผ่านก่อนเปลี่ยน Rig ไฟล์ Guide ใช้เสียงประกอบชั่วคราว ยังไม่มีเสียงพากย์เต็มตอนที่ตรวจรับ
- Rig F `cea4317` อนุมัติรูปทรงและสีผิว ใช้กับคน 260 คู่ ซอมบี้ 30 คู่ รวม 120 หัว ปรับไหล่ตามชุดต้นแบบ ซ่อนโคนแขนเมื่อยืนตรง คงมือที่ล็อกเป้าหมาย ใช้สีผิวตามรหัสหัว รวมสีติดเชื้อ ถุงมือคงสีเดิม
- [เทียบ E กับ F](https://drive.google.com/file/d/1ELaJ2S1aKhYGJn9HQG8uigTmc33NnuGV/view) · [F เต็มตัว 4 คน 8 ทิศ](https://drive.google.com/file/d/1OwZUOcUMgLGQkEHDLrYdAybccE-VbbFY/view) · [โฟลเดอร์ภาพตรวจ](https://drive.google.com/drive/folders/1sdsF9QrMaUz4anne2gL0m6_XUYrIbdGN) มีสิทธิ์อ่านสำหรับผู้มีลิงก์ ระวังไฟล์ภายใน
- Production Lab `7522662` เป็นเครื่องมือทดลองใน boards ใช้ทำงานรายช็อต ติดตามไฟล์ที่ต้องเรนเดอร์ซ้ำ ตรวจท่าและจังหวะ ไม่ได้ติดตั้ง Story Minute หรือเปลี่ยนระบบเสียง ไม่ได้ยืนยันความเร็ว GPU

## เมื่อมอบงาน ให้ระบุสาขา ช็อต เฟรม ผลส่ง และสิทธิ์ทุกครั้ง

| ผู้รับ | เปิด .agents/skills/ชื่อ/SKILL.md | ใช้งานและส่งกลับ |
|---|---|---|
| 00 ต้น | wit-handoff | ตรวจ branch, SHA, ขอบเขตและสิทธิ์ แยกงานผ่านกับรอตรวจ รายงานไฟล์และสิ่งที่ทดสอบจริง |
| 06 กำกับ | wit-reel-direction | ยึด V5.1 ตรวจจังหวะ บท กล้อง และอารมณ์ แม้ปิดเสียงก็ควรอ่านท่าได้ ใช้ FX เมื่อจำเป็น |
| 02 อาร์ต | wit-production + wit-motion-continuity | ใช้ manifest 9f4f617 คู่ชุด/หัวจริง ตรวจลำดับแขน มือ พร็อพ และกระโปรง ไม่ส่ง placeholder เป็นภาพจบ |
| 03 มูฟ | wit-production + wit-motion-continuity | ใช้ motion plan 51a818e และ Rig F จาก checkout เดียวกัน ตรวจ 8 มุม รอยต่อ การจับ และภาพย้อน |
| 04 โทน | wit-production | ตรวจ WAV รายคิวและระยะจริงของ Google Gemini TTS ก่อนซิงก์ ส่งรายชื่อช็อต ข้อความ เสียง และค่าใช้จ่ายก่อนสังเคราะห์ |
| OneScene / 00 | wit-production + wit-motion-continuity + ffmpeg-skill | ประกอบใน Lab ตรวจจาก MP4 ที่ถอดรหัสแล้ว ดู 1× และช้าช่วงสัมผัส ระบุไฟล์ที่ตรวจเสมอ |

ตัวอย่างคำสั่งสั้นสำหรับทีม 03 — “ฐาน wit/rig/approved-f ใช้ wit-production และ wit-motion-continuity ตรวจ S06 F264–287 และ S07 F288–309 ตัว 01 เทียบ Pass04 ส่งเฟรมก่อน/หลังกับผลตรวจ ห้ามเปลี่ยนบทหรือช็อตอื่น”

## งานที่ควรทำต่อเมื่อเจมส์สั่งผลิต

1. ตรวจ S06–07 ในกล้องจริงก่อนแก้ จุดเตือน fold เป็นการวัดมุมฉายบนจอ อาจเป็นการบังตามปกติ ดูการส่งไม้ลูกชิ้นแถว F246 และต่อถึง S08 รถไฟต้องไม่กระโดดเมื่อเหลือแม่ค้า ตรวจ S01 มือจับราว และ S13 มือคว้าแขน F684–695 ย้อนใน S02
2. รักษาช็อต 2.5D เดิม S19, S21, S45, S46, S48, S49 ตรวจ S14 → S47 และ F3239 ดำเงียบ หลีกเลี่ยงการรัน assemble.py ตรง ๆ เพราะอาจเขียนทับ Pass04
3. เสียงที่ GitHub `wit/ep001/v51-voice @ d7eae10` มี config และ run_voice.py ใต้ production/V51 ไม่พบ WAV รายคิวในส่วนเพิ่มนี้ ตรวจ VM และ cache ก่อน 31 เทคแบ่งเป็น 22 พูด 9 เงียบ ผู้บรรยาย Charon, S02 Orus, S34 Sulafat ตาม config ตรวจ “บางจาก” F2064, S48 เงียบ F3120–3131 กลับคำว่า “คุณ” F3132 ห้ามนำไกด์เก่า 145 วินาทีมาทับ
4. ใช้ VM CPU/GPU ของเจมส์เมื่อพร้อม เช็กการเข้าถึง ยอดเครดิตและวันหมดอายุจริงอีกครั้ง ตัวเลขเดิม 9,000 และ 8 ก.พ. ยังไม่ได้ยืนยันปี งบ TTS ที่แจ้ง 300 บาท/เดือน ไม่ใช่วงเงินคงเหลือ ก่อนใช้เงินจริงให้ยืนยันรายการและวงเงิน ห้ามส่งคีย์ในแชท
5. คง internalOnly และ VERIFY_BEFORE_RELEASE รอเรื่องสิทธิ์เสียงและ CAST-01 G03/YUM ห้ามย้ายบทหรือแก้ cast.csv เอง การอนุมัติ push ครั้งนี้ไม่รวม merge เผยแพร่ หรือค่าใช้จ่ายใหม่

## ตั้งเครื่องและตรวจโดยไม่ต้องเรนเดอร์ทั้งตอน

ใช้ Python 3.12, NumPy, Pillow, Playwright, Chromium WebGL2, FFmpeg/ffprobe, Node และ Playwright ฝั่ง Node กำหนด WORK เป็นพาธเต็มไปยังพื้นที่อินพุต อ่าน episodes/EP001/onescene_v1/boards/README.md ด้วย

| ปลายทาง | สาขาและไฟล์ต้นทาง |
|---|---|
| WORK/scratch/f | wit/p3/unified-integration @ 3445461 สร้าง output ด้วย node build.mjs ใน creative/pose_rig |
| WORK/input/episodes/EP001/art_production | wit/ep001/art-production @ 9f4f617 พาธเดียวกันใต้ repo |
| WORK/input/episodes/EP001/onescene_v1/production/motion | wit/ep001/production-motion @ 51a818e |
| WORK/input/creative/library/motion และ expression | wit/library/motion @ 8cd2269 และ wit/library/expression @ 3ee4ab8 |
| Git object ใน checkout ปัจจุบัน | fetch wit/library/terrain @ ba19f6c ให้ git show อ่าน terrain_adapter.js ได้ |
| WORK/input/orig.mp4 | Rough Cut รุ่น 24a709a19e93… ตรวจ SHA-256 เต็มตาม README ต้องใช้ไฟล์เดิม |
| WORK/production_lab/voice | WAV ของแต่ละเทค เช่น V51_S02.wav เมื่อมีจริง ใช้ --voice ระบุโฟลเดอร์อื่นได้ |

สาขาเสริม wit/library/assets @ bf933d1, audio @ 11e9e9a, camera @ 5390d9b, direction @ 0e122e9 ไม่ถือว่า Object Interaction 929890f อยู่บน origin แล้ว
ใช้ git fetch origin ตามชื่อสาขาในตาราง แล้ว git archive ตาม SHA เฉพาะพาธลง WORK/input ที่ว่าง เก็บไฟล์เดิมแยกไว้ อย่าดึง angle.js หรือ motion.js ของ Rig จาก scratch/f มาทับ F

```bash
# จาก root เมื่อเตรียม WORK แล้ว
python .agents/skills/wit-handoff/preflight.py --ep001
python .agents/skills/wit-motion-continuity/test_check.py
# ทดสอบ Rig ใน checkout ที่มี creative/pose_rig/output หลัง build
node creative/pose_rig/p9/motion/test.cjs
cd episodes/EP001/onescene_v1/boards
python test_lab.py
python lab.py plan --shots 1 6 7 8 13
python lab.py audit --shots 1 6 7 8 13
# ทำต่อเมื่อสั่งเรนเดอร์
python lab.py trial --shots 6 7 8
# เฉพาะ MP4 เต็มตอนตามสเปก Pass04 ระบุไฟล์เป้าหมายจริง
python lab.py review --video "$WORK/shared/downloads/EP001_V51_MotionPass04_Guide.mp4"
```

ผลเดิมของ Rig F ผ่าน 6,960 ตัวอย่าง 290 คู่ และ 6,000 ท่าชุดเดิม ภาพตัวอย่าง 32 ช่องตรง F การตรวจนี้ไม่ได้แปลว่าทุกท่าทุกชุดผ่านสายตาแล้ว การตรวจ timing ใช้เสียงจำลอง ไม่ยืนยันการออกเสียงไทย ฟังก์ชันประกอบของ Lab ยังใช้ effects.wav และไม่ได้มิกซ์พากย์ให้เอง

## จุดย้อนกลับ

สาขา wit/ep001/ ตามลำดับงาน ได้แก่ visual-pass-01 @ e7b89ad (งานทดลองแยก), contact-v2 @ ff34751, grip-review @ dc29754, continuity-pass03 @ 7af473f, continuity-pass04 @ c51d313 และ production-lab @ 7522662 ใช้ wit/rig/approved-f เป็นจุดเริ่มล่าสุดเสมอสำหรับรอบนี้ ดู SHA ปลายสาขาจาก git ls-remote origin refs/heads/wit/rig/approved-f
