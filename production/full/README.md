# P8 Full · Checkpoint 1 · ชุดตรวจการจัดฉาก

ทำงานบน `work` จาก `429c3eb` แยกจาก EP001 ของ AGY ขอบเขต 8 ช็อต × 144 เฟรม ที่ 24 fps เจ้าของให้ผ่านภาพ R01 แล้ว รอบนี้เป็นชุดตรวจภาพเงียบ

## ตรวจงาน

ดาวน์โหลด `P8_Review.html` แล้วเปิดใน Chrome หรือ Edge ที่รัน JavaScript ได้ ไฟล์มีภาพ ฟอนต์ และเครื่องเล่นในตัว เล่นวนทีละช็อตด้วยความเร็ว 0.25× ถึง 2× ใช้แถบเลื่อนหรือปุ่มลูกศรซ้ายขวาเพื่อดูทีละเฟรม เลขเฟรมเริ่มจาก 0 ในแต่ละช็อต เวลาวินาทีสะสมทั้งชุด เครื่องที่วาดภาพไม่ทันอาจข้ามเฟรมระหว่างเล่น เลื่อนด้วยมือเพื่อตรวจตำแหน่งที่แน่นอน

แตะภาพเพื่อหยุดและปักหมุด พิมพ์แล้วกดบันทึกคอมเมนต์ เลือกผลรายช็อต กดผ่านทั้งชุดเพื่อรับเฉพาะช็อตที่ยังรอตรวจ ส่งออก JSON หรือคัดลอกก่อนปิดหน้า ข้อมูลอยู่ในหน่วยความจำ การนำเข้าแทนที่รายการตรวจปัจจุบันและตรวจรหัสโครงการ ลำดับช็อต รุ่น เฟรม และพิกัดหมุดแบบ 0–1

ภาพเต็มใน `frames/` เลือกเฟรม 0, 72, 143 ของแต่ละช็อต คลิปทดสอบ 8 วินาทีเลือกช่วงช็อตละ 24 เฟรมตาม `proof.json` ดูคิวเสียงที่วางไว้และจุดที่ควรตรวจใน `P8_report.md`

## สร้างซ้ำ

ใน ZIP โฟลเดอร์ `source/` มีเฉพาะไฟล์ระบบที่เพิ่มและแก้ ใช้กับ repo สาขา work บนฐานที่ระบุ ต้องมี Node 20+, Python 3.10+, Pillow, numpy, Playwright พร้อม Chromium และ FFmpeg/ffprobe เตรียม Rig และชั้นภาพตาม [BG Library](../../creative/environments/handoff/library/README.md) หากยังไม่มี output จากนั้นทำงานจากราก repo

```sh
node creative/pose_rig/build.mjs
(cd creative/environments/handoff/b01/revision3 && node build.cjs)
(cd creative/environments/handoff/pilots && python3 -c 'from build import bundle; bundle()' && python3 scenes.py)
(cd creative/environments/handoff/library && python3 build.py)
python3 -m unittest production.full.test_director
python3 -m production.full.bundle
python3 -m production.full.smoke
python3 -m production.full.check
python3 -m production.full.handoff
```

ผลลัพธ์อยู่ใน `production/full/output/` ซึ่ง Git ข้ามไว้ เก็บผลรุ่นก่อนแยกก่อนเริ่มรอบใหม่ เปลี่ยน revision ในแผนเมื่อแก้ช็อต ส่งออก JSON จากหน้ารีวิวรุ่นนั้นเสมอ

## ข้อมูลและส่วนเชื่อมต่อ

- Codex รับบทบรรยายหรือช็อตลิสต์ในแชต ใช้ `director.propose(text)` แยกหนึ่งบรรทัดต่อช่วง แล้วกำกับตำแหน่ง สีหน้า ท่า และการตัดต่อใน `plan.json` ด้วยมือ ไม่มีการเรียก API ภายนอก
- `assets.json` เก็บคู่ที่ P5 ผูกได้จริง 260 คู่คน 30 คู่ซอมบี้ และ F3/hero ของฉากวิ่ง แยกข้อมูลเสื้อ หัว สีหน้า งานท่า P1–P6 พร็อพ แหล่งสื่อ และฉาก T01–T24 สถานะ READY ใช้ได้ในระบบ ADAPT ต้องจัดให้เหมาะกับแม่แบบ DRAFT_ONLY ตรวจร่างเท่านั้น MISSING ขาดไฟล์หรือคิวเสียง
- แผนกำหนด cast ถาวร การเปลี่ยนต้องมี reason ช็อตทั่วไปใช้ actors กับ mark ตามระยะเท้า หรือ x/y/scale ที่กำกับเอง พื้นที่มีช่วงเดินใช้ค่าซ้ายขวาจาก marks การเดินสวนผ่านขอบภาพใช้ crossing บน T16 ตำแหน่งที่ระบุเองและช่องฝูงชนยังต้องตรวจด้วยตา จำกัด 21 คนรวมตัวหลัก ช็อตแม่แบบใช้ roles ตามลำดับ P6.A, P6.C, TRACK, REAR หรือ PHONE
- `camera.js` รักษาอัตราส่วนแผ่นภาพและใช้ระยะแพนแยกชั้น ตั้ง pan จาก −1 ถึง 1, zoom ตั้งแต่ 1, x/y หน่วยพิกเซล หรือ keys เรียงจาก at 0 ถึง 1 การตามแนวราบใช้ target.x และ target.vx หน่วยพิกเซลต่อวินาที แม่แบบ TRACK วิ่งได้สองทิศตาม direction ±1 และมีเสาบังจริง REAR ใช้กล้องหลังเฉพาะ T17 ส่วน occlusion_cut ใช้แถบปิดรอยต่อกำหนด edge เป็น out/in คู่กัน
- ระบุ fallback เป็นรหัสฉากทดแทนที่ตรวจไว้ในแผนเมื่อฉากหลักหาย ระบบแจ้งเตือนและใช้ DRAFT_PLACEHOLDER ไม่มีการแทนตัวละครหรือมุมที่ขาดโดยอัตโนมัติ สถานะในทะเบียนเป็นเรื่องความพร้อมทางเทคนิค สิทธิ์เผยแพร่ตรวจแยกด้วย P8
- `manifest.json` ใช้กับ P8 เดิมพร้อม stage.html ในโฟลเดอร์ output เดียวกัน ข้อมูลใน data/ ของ ZIP ใช้ตรวจย้อนกลับ ให้สร้างใหม่ด้วย bundle เพื่อใช้กับ P8 ซอร์สเดิมของ Rig และฉากยังอยู่ที่เดิม
- `smoke` เรนเดอร์ 2 เฟรมต่อช็อตผ่านตัวผลิตจริง `check` ทดสอบหน้าออฟไลน์บน Chromium จับภาพและสร้างคลิปสั้น `handoff` ใช้ผลตรวจล่าสุดเพื่อสร้างสตอรีบอร์ด รายงาน และ ZIP ทั้งสามคำสั่งสำหรับชุดทดลอง 8 ช็อตนี้

เจ้าของให้ผ่านทั้งสอง Checkpoint แล้ว ดู [ขั้นตอน Checkpoint 2](CP2.md) สำหรับเสียงไกด์ ซับ SRT หน้ารีวิว R02 และตรวจมาสเตอร์

## P8 Render Node · Ubuntu 24.04 x86_64

ใช้สาขา `wit/p8/node-safety` ฐาน `ef769ce` ตรวจ SHA ที่ผู้ส่งงานระบุก่อนรัน ติดตั้งจากราก repo ด้วยบัญชี render ที่ใช้ sudo ได้ เปิด venv เพื่อให้เห็น Node 22 ของโครงการหากเครื่องเดิมมี Node ต่ำกว่า 20

```bash
git rev-parse HEAD
bash setup.sh
source .venv/bin/activate
node --version
node creative/pose_rig/build.mjs
python -m unittest production.tests.test_node
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
python -m production.full.benchmark --plan-only
python -m production.full.benchmark --smoke --workers 1 2 --repeat 1
python -m production.full.benchmark --workers 1 2 4 6 8 --repeat 3
```

ชุดทดสอบใช้สินทรัพย์ integration_12s สร้าง manifest ใหม่แยกจาก EP001 และ R02 มี F3, ฝูงชน, HTML, วิดีโอ, เสียงสังเคราะห์และซับไทย ไม่มีงานเผยแพร่ ชุดย่อ 24 เฟรมตรวจการทำงานเท่านั้น ชุดจริง P8_NODE_BENCH_10S_R01 มี 8 ช็อต × 30 เฟรม 1080×1920 24 fps FFV1 เสียง 480,000 ตัวอย่างต่อช่อง ปิด mobile และ Post QC เพื่อจับเวลา build ถึง Technical QC

ผลแต่ละรอบอยู่ใน `exports/P8_NODE_*/` ตาม path ที่พิมพ์ตอนเริ่ม เก็บ `manifest.json`, `results.json`, `summary.json` และ `build_report.json` ของแต่ละกรณี ตรวจ SHA-256 ภาพและเสียงที่ถอดรหัสกับ WAV เทียบรอบแรก ตรวจ warm 8/8 ซับ 8/8 แก้ B07 7/8 จงใจขอเฟรมเกินใน B07 เพื่อทดสอบ worker ล้ม ตรวจ recovery 8/8 แล้วรันสอง build ร่วมแคชใหม่ ต้องสร้างรวม 8 ช็อต ถ้าหยุดกลางทางตรวจรายงานแต่ละกรณีและรันใหม่ในโฟลเดอร์ใหม่

ค่า median_ms รวมเวลาประกอบและ Technical QC เฉพาะ cold shot cache ไม่ล้าง OS cache เก็บการใช้ CPU, RAM, swap และ disk I/O ทั้งเครื่องจาก /proc ระหว่าง build ควรรันบน VM ที่ว่าง ตรวจพื้นที่ว่างก่อนเริ่มเพราะเก็บ FFV1 แยกทุก cold run เลือกจำนวน worker ต่ำสุดที่อยู่ใน 5% ของเวลาที่ดีที่สุดโดยดู RAM ไม่เกิน 80% และไม่มี swap เพิ่มด้วย

### ผลิตจาก CP1 และเสียงเดิม

เตรียมฉากและ bundle ตามขั้นสร้างซ้ำด้านบน วาง WAV ตาม [CP2](CP2.md) ใน `production/full/output/cp2/voice/` ให้ครบก่อนเริ่ม ถ้าจะสร้างไกด์ใหม่จึงใช้ `bash setup.sh --voice` พร้อมโมเดลที่กำหนด อย่าแก้ input ระหว่าง build

```bash
run_id="R02_$(date -u +%Y%m%dT%H%M%SZ)"
python -m production.full.master --jobs 4 --build-id "$run_id" --post-qc
```

ใช้ 4 เป็นจุดเริ่มทดลอง ค่าเริ่มต้น 1 รักษาโหมดลำดับ ใช้ build ID ใหม่ทุกครั้ง ผลอยู่ใน `production/full/output/builds/<id>/cp2/` และ manifest อยู่เหนือ cp2 หนึ่งระดับ เมื่อเว้น build ID จะใช้ตำแหน่งเดิมสำหรับ revision/audit/delivery ของ CP2 ตัวเดิม เครื่องมือเหล่านั้นยังอ้างโฟลเดอร์เดิม ใช้ดิสก์ local ที่รองรับ flock และ atomic rename ไม่ลบ lock หรือ cache ระหว่างมีงาน แยก out-dir ให้แต่ละ build ที่ใช้ `python -m production.p8 build MANIFEST --jobs 4 --out-dir DIR --content`

Full เปิด Post QC ด้วย `--post-qc` หลัง Technical QC ผ่าน เรียกตัวตรวจ Reels พร้อม `--content` และตรวจ flicker ตามจุดตัด เก็บ `post_qc_*/review.json` และ `safe_area.png` ข้าง Master แยกจาก Build Report ผล Full ออก 0 เมื่อผ่านหรือมีเพียงคำเตือน 1 เมื่อ build ล้ม 2 เมื่อพบข้อผิดเกณฑ์หรือเวลาไม่ตรง 3 เมื่อเครื่องมือตรวจทำงานไม่สำเร็จ รายการ events ใช้เฟรมเริ่ม 0 เวลาเป็นวินาทีตาม FPS คงที่ของ P8 หลาย detector อาจเตือนเฟรมเดียวกัน ต้องตรวจภาพด้วยตาก่อนตัดสิน

ตรวจ Master เดิมโดยไม่เรนเดอร์ซ้ำ ใช้รายงานคู่กันเพื่อผูก Shot ID และตรวจ SHA-256 หากมีแต่ Master ให้แทน `--build-report ...` ด้วย `--frames 1152 --fps 24` สำหรับ R02 จะไม่มีข้อมูลรอยตัดและ Shot ID โหมดตรวจย้อนหลังออก 2 เมื่อมีรายการให้ทบทวน และ 1 เมื่อเครื่องมือผิดพลาด

```bash
d="production/full/output/builds/$run_id/cp2"
python -m production.post_qc "$d/P8_FULL_TEST_01_master.mp4" --content --build-report "$d/build_report.json"
```
