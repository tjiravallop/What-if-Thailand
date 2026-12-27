# wit-production v1.4.1 · กติกาการเล่นมุมกล้องและคุมสเกล F3 2D

Skill สำหรับ Codex ที่รวบรวมวิธีทำคลิปการ์ตูนแนวตั้ง What If Thailand จาก EP001 ถึง G6 R2 เพื่อให้ทีมเริ่มตอนใหม่ได้โดยใช้บทเรียนและเครื่องมือชุดเดิม

[คำสั่งสำหรับ Codex](SKILL.md) · [ติดตั้งและรัน](references/run.md) · [บทเรียนการผลิต G0–G8](references/production.md) · [กติกามุมกล้องและสเกล F3 2D](references/camera_scale.md)

ลองสั่ง `$wit-production ทำตอนใหม่เรื่องรถไฟเที่ยวสุดท้าย เริ่มจากบทและสตอรีบอร์ดถึง G3` แล้วระบุความยาวและสิ่งที่อนุมัติไว้ ถ้าทำต่อจากตอนเก่าให้แนบบทหรือสถานะล่าสุดของตอนนั้นด้วย

เพิ่มแนวทาง [Hook 0–3 วินาที และ Signature 3–10 วินาที](references/production.md#opening) พร้อมการตรวจซับและรอยต่อใน G1/G5 และเพิ่ม [กติกาการเล่นมุมกล้องและคุมสเกล F3 2D](references/camera_scale.md) พร้อม helper `scripts/camera_scale.js`

## ขอบเขตรุ่นแรก

Codex ใช้คู่มือช่วยวางเรื่องและตรวจงาน ส่วนสคริปต์อ่าน episode.json เพื่อสร้างเวลา คิวพากย์ ซับ ภาพเคลื่อนไหว และเสียงผสม ZIP มี Rig F3 กับฉากเริ่มต้น 6 ฉาก การพากย์ต้องเตรียมเสียงเอง ช็อตปะทะซับซ้อนต้องกำกับเพิ่ม ตัวอย่างทดสอบมี 2 ช็อต 6 วินาที ยังต้องตรวจงานเต็มตอนและสิทธิ์ก่อนเผยแพร่

## เมื่อจะอัปเดต ให้แก้ต้นฉบับใน .agents/skills/wit-production

| สิ่งที่เปลี่ยน | ไฟล์ต้นทาง |
| --- | --- |
| จังหวะภาพ พากย์และมิกซ์ใน Gate เดิม | [แบ่งงานและตรวจรวม](references/direction.md) · [กล้อง](references/camera_direction.md) · [พากย์](references/narrative_direction.md) · [เสียงประกอบ](references/sound_direction.md) |
| วิธีเรียก ขอบเขตและลำดับการทำงานของ Codex | SKILL.md |
| บทเรียนที่ใช้ได้หลายตอน เช่น วิธีแก้มือผิดท่าและจังหวะเสียงติ๊ด | references/production.md |
| กติกาการเล่นมุมกล้อง คุมสเกล F3 2D, Tracking, FPS/3PS และรอยต่อข้ามคัต | [references/camera_scale.md](references/camera_scale.md) และ `scripts/camera_scale.js` |
| การติดตั้งและคำสั่งรัน | references/run.md |
| รูปแบบข้อมูลช็อตและตัวอย่าง | templates/episode.json และ scripts/studio.py |
| การวางตัวละคร กล้อง และการเคลื่อนที่ | scripts/stage.js |
| เสียงพากย์ ดนตรี การลดเสียงพื้นหลัง และเอฟเฟกต์ | scripts/sound.py และ scripts/effects.py |
| เจนเสียงพากย์ไทย Gemini 3.8 Flash TTS และโปรไฟล์เสียง | voice_profiles.json, scripts/tts.py, templates/tts_test_3cues.json และ [คู่มือ TTS](references/tts.md) |
| ฉากที่พกไปกับ ZIP และการสร้างรายการท่า | scripts/bundle.py และต้นฉบับใน creative/pose_rig ที่ root ของ repo |

เก็บเวลาเฉพาะตอน เทคเสียง และไฟล์เรนเดอร์แยกไว้ในงานของตอนนั้น หากเพิ่มฟิลด์ใหม่ ให้กำหนดค่าเริ่มต้นสำหรับแผนช็อตเดิมหรือเขียนวิธีย้ายข้อมูล ตรวจว่าชื่อท่าเดิมยังเรียกได้หลังเปลี่ยน Rig

## วิธีออกเวอร์ชันใหม่

1. บันทึกอาการ ช็อตที่พบ วิธีแก้ และผลที่คาดไว้ในคู่มือที่เกี่ยวข้อง เพิ่มประวัติรุ่นด้านล่างและแก้เลขรุ่นด้านบน ใช้เลขหลักท้ายสำหรับแก้บั๊ก หลักกลางสำหรับเพิ่มความสามารถ และหลักแรกเมื่อแผนเดิมต้องแก้ตาม
2. ทดสอบส่วนที่แก้ ตรวจ git diff และ commit ซอร์สก่อนสร้าง ZIP สำหรับส่งจริง เพราะ assets/source.txt บันทึก HEAD ตอนแพ็ก ตรวจว่าไม่มีงานค้างที่เกี่ยวข้อง
3. จาก root ของ repo ที่เปิด Python environment แล้ว ใช้คำสั่งต่อไปนี้ เปลี่ยนเลขรุ่นให้ตรงก่อนรัน

```bash
set -e
S=.agents/skills/wit-production
D=$(mktemp -d)
Z="$D/wit-production-1.4.2.zip"
python3 "$S/scripts/bundle.py" "$Z"
unzip -q "$Z" -d "$D"
test "$(cat "$D/wit-production/assets/source.txt")" = "$(git rev-parse HEAD)"
P="$D/wit-production/scripts/studio.py"
python3 "$P" init "$D/demo"
python3 "$P" video "$D/demo"
python3 "$P" finish "$D/demo" --guide
python3 "$P" qc "$D/demo" --guide
sha256sum "$Z"
```

4. เปิด demo/output/540/guide.mp4 ในโฟลเดอร์ชั่วคราว ตรวจ 144 เฟรมที่ 24 fps ซับไทย เสียงเท้าและจังหวะตัดเข้าซอมบี้ แก้ซับแล้วรัน video ซ้ำต้องขึ้น reuse สองช็อต ลอง finish โดยไม่มี --guide ต้องแจ้งคิวเสียงที่ขาด จากนั้นใส่ WAV ทั้งสองคิวและตรวจ finish กับ qc อีกครั้ง
5. ตรวจรายการใน ZIP ก่อนส่ง เก็บ ZIP รุ่นเก่ากับ checksum ไว้ย้อนกลับ ผู้ใช้ที่เคยติดตั้งจาก ZIP ต้องเปลี่ยนโฟลเดอร์ Skill เป็นรุ่นใหม่แล้วเปิดเซสชันใหม่ งานตอนเดิมเก็บแยกไว้ตามเดิม

## ประวัติรุ่น

- เอกสารหลัง 1.4.2 — เพิ่มคู่มือกำกับและตัวอย่าง 24 วินาทีสำหรับตรวจจังหวะร่วมกัน ไม่มีการเปลี่ยนสคริปต์ รูปแบบข้อมูล หรือออก ZIP ใหม่

- 1.4.2 — เพิ่มกฎข้อ 6 ใน [camera_scale.md](references/camera_scale.md) (In-Scene Prop Integration: แยก In-World vs Callout, คุมสเกล/Perspective 2.5D/จุดยึด/เงา/สี F3/Occlusion และใช้เลขสมมติที่เป็นกลาง) พร้อม helper ใหม่ใน `scripts/camera_scale.js` (`propScaleAtY`, `projectToVP`, `drawContactShadow`, `sceneTintColor`, `drawCalloutCard`)
- 1.4.1 — เพิ่ม [กติกาการเล่นมุมกล้องและคุมสเกล F3 2D](references/camera_scale.md) (กฎแกนหลัก 5 ข้อ + สูตรฉายและ Foot-Lock จาก Pilot T15–T17 + 14 ตัวอย่างอ้างอิง) และ helper กลาง `scripts/camera_scale.js` (`scaleAtY`, `invDepthLerp`, `projectPinHole`, `leadLockX`, `minZoomForRoll`, `cameraBob` steady/FPS/3PS, `objectWipeX`, `drawTopDownPerson`, `drawScaleGuide`)
- 1.4.0 — ผนวกรวม P9 + G5 เป็นระบบเดียว (`f3-scenes.js`, `unified_demo.json`): โหลด T14–T48 และ `props_library` แบบ On-demand, Shot Templates + JS Hook, Multi-series Config, 6 Color Presets + คุม `rimStrength`, Silhouette 2 โหมด, Incremental SHA-256 Cache, `--workers` ขนาน, auto `contacts.json` และ BT.709
- 1.3.0-rc3 — [สีหน้าตรง R4](references/p9.md) ผ่านแล้ว เพิ่ม 8 อารมณ์ต่อหัวคน 90 รหัส รวมกับ worry เดิมเป็น 810 แบบ พร้อมตัวเทียบมุมเฉียงและส่งออก PNG
- 1.3.0-rc2 — [หัว P9 R3](references/p9.md) รอรีวิว เพิ่มภาพ 4 มุมต่อรหัสสำหรับหัว 120 รหัส รวม 480 ภาพ เพิ่มโหมดซูมหัวและ PDF เทียบต้นฉบับ คงท่าวิ่ง R2 และชุดเดิม
- 1.3.0-rc1 — ภาพ P9 R2 รอรีวิว วาดหน้า ผม ชุด แขน ขา มือ และรองเท้าใหม่ แยกหัวและชุดในตัวตรวจ เพิ่มเช็กขอบชิ้นส่วนและ pivot ดู [วิธีตรวจและแก้รายตัว](references/p9.md)
- 1.2.0 — คลัง 120 หัว 290 คู่ ส่งออกแผ่นชิ้นส่วน 8 มุมและตารางจุดหมุน
- 1.1.1 — ใช้ท่าจาก Master เดิมทุกมุม พร้อมตัวตรวจภาพด้านขวา
- 1.1.0 — [P9.1–P9.5](references/p9.md) ท่าหลายมุม ตัวเล่นและส่งออกชิ้นส่วนพร้อม pivot
- 1.0.0 — รุ่นแรกจาก EP001 G6 R2 ฐาน ff72c2c มีตัวอย่างรถไฟ รองรับแยกไฟล์ไกด์และไฟล์พากย์ ใช้ช็อตเดิมซ้ำ และตรวจ MP4
