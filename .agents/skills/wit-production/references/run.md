# เริ่มจาก ZIP

แตกให้ได้ ~/.agents/skills/wit-production/SKILL.md หรือวางใน .agents/skills ของโปรเจกต์ แล้วเปิดเซสชัน Codex ใหม่ เลือกติดตั้งที่เดียว หลีกเลี่ยงการทับโฟลเดอร์เก่า ถ้ารันผ่านเชลล์ใช้โฟลเดอร์ที่แตกได้โดยตรง

ทดสอบบน Linux ใช้ Python 3.12, FFmpeg ที่มี libx264 และ libass, ffprobe, fontconfig, fonts-noto-core และ Chromium พร้อมไลบรารีระบบ ใช้เครื่องที่ติดตั้งแล้วได้เลย สำหรับสภาพแวดล้อมใหม่ที่อนุญาตให้ติดตั้ง dependency ใช้คำสั่งต่อไปนี้จากโฟลเดอร์ทำงาน

```bash
S="$HOME/.agents/skills/wit-production"
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r "$S/assets/requirements.txt"
python -m playwright install chromium
fc-match "Noto Sans Thai"
```

ถ้ามีระบบ Chromium อยู่แล้วจะใช้ก่อน Playwright ตั้ง CHROME เป็น path ของ binary ได้ ถ้าใช้ซอร์สใน repo จาก root ให้ใช้ environment ของ repo และรันคำสั่งนี้แทนขั้นติดตั้ง ZIP

```bash
S="$PWD/.agents/skills/wit-production"
node creative/pose_rig/build.mjs
# สร้าง ZIP พร้อมของที่ใช้รันได้โดยไม่ต้องพก repo เลือกชื่อใหม่ทุกครั้ง
python "$S/scripts/bundle.py" /tmp/wit-production.zip
```

## ลองสองช็อต

```bash
P="$S/scripts/studio.py"
python "$P" init demo
python "$P" video demo
python "$P" finish demo --guide
python "$P" qc demo --guide
```

เปิด demo/output/540/guide.mp4 ต้องเห็นคนเดินบนรถไฟ ตัดเข้าซอมบี้ มีซับ เพลง และเสียงประกอบ ยาว 144 เฟรม ไม่มีเสียงพูด ลองแก้ซับใน demo/episode.json แล้วเรียก finish และ qc แบบเดิมได้เลย

## ทำตอนจริง

```bash
python "$P" init EP002
# แก้ EP002/episode.json ให้ครบก่อนรันแผน
python "$P" plan EP002
python "$P" video EP002
# วางเสียงตาม output/540/voices.txt หรือเจนด้วย Gemini 3.8 Flash TTS (ดู references/tts.md)
python "$P" tts EP002                # Dry run (offline)
# python "$P" tts EP002 --execute    # เรียก API จริงเมื่อตั้ง GEMINI_API_KEY แล้ว
python "$P" finish EP002
python "$P" qc EP002
```

ผลอยู่ใน output/540/ มี timeline.json, captions.srt, voices.txt, ภาพเงียบ silent-*.mp4, mix.wav และ review.mp4 ไฟล์ guide.wav และ guide.mp4 แยกจากรุ่นพากย์ เก็บสำเนาก่อนทำรอบใหม่ qc ตรวจไฟล์ที่มีอยู่ จึงต้อง finish ใหม่ทุกครั้งหลังแก้เสียงหรือซับ

ทดสอบช่วงด้วย video EP002 --start 0 --end 72 ปลายช่วงไม่นับรวม ถ้าแบ่งงานให้ตัดที่ขอบช็อตตาม timeline.json แล้วเรียก video EP002 อีกครั้งเพื่อรวมทั้งหมด หลังหยุดกลางคันรันคำสั่งเดิมซ้ำได้ ระบบตรวจและใช้ช็อตที่สมบูรณ์ซ้ำ หากเปลี่ยนภาพ เวลา หรือท่า ให้รัน video ก่อน finish เสมอ

เมื่อภาพผ่านและได้รับคำสั่งทำ Full HD ให้เพิ่ม --full ท้าย video, finish และ qc ทุกครั้ง ใช้ VM สำหรับงานยาว ผลอยู่ใน output/1080/ เลือกมาสเตอร์หลังตรวจบนมือถือ เก็บ SHA ของซอร์สและไฟล์ส่งออกด้วย sha256sum

## ตรวจ MP4 หลังจบงานแบบเลือกใช้

หลัง `studio.py qc` หากต้องตรวจรอยต่อหรือส่งซ้ำหลังแก้เสียง ใช้ MP4 กับ episode.json ที่มี shots และ frames ตรงรุ่นกัน เครื่องมืออ่านไฟล์ 24 fps แนวตั้งที่เริ่มเวลา 0 ด้วย FFmpeg, ffprobe, Pillow และ NumPy ใช้โฟลเดอร์รายงานใหม่ทุกครั้ง

```bash
python "$S/scripts/check_delivery.py" "$MOVIE" "$EPISODE_JSON" "$REPORT_DIR"
```

- คัตจากความยาวช็อตได้อัตโนมัติ เพิ่ม `--cut N` ซ้ำได้เมื่อมีคัตในช็อต ให้ N เป็นเฟรมแรกของภาพใหม่ เริ่มนับจาก 0 ดูก่อนคัต เฟรมคัต และเฟรมถัดไปใน joins.jpg
- อ่าน `inspect_flash` ใน delivery.json แล้วเปิดดูเฟรมที่เตือนด้วยตา ตัวตรวจย่อภาพและหาบริเวณที่ความสว่างเปลี่ยนแรงหนึ่งเฟรมแล้วคืนค่า จังหวะเร็วอาจเตือนเกิน และรายละเอียดเล็กอาจหลุด จึงไม่ตัดสินผลจากรายการนี้อัตโนมัติ
- ใส่ `--quiet A B` เฉพาะช่วงที่ตั้งใจเงียบทุกแทร็กตั้งแต่ A ถึงก่อน B ตรวจ peak หลังถอดเสียงที่ 48 kHz สองช่อง เกิน −60 dBFS ถือว่าไม่ผ่าน
- เมื่อเปลี่ยนเสียงอย่างเดียว เพิ่ม `--same-picture "$ORIGINAL"` เพื่อเทียบเฟรมที่ถอดรหัสจริงทั้งคลิปกับต้นฉบับในสภาพแวดล้อมเดียวกัน หากภาพหรือเวลาต่างถือว่าไม่ผ่าน ควรคัดลอกสตรีมภาพตอนรวมเสียง กรณีแก้ซับฝังภาพด้วยให้ตรวจซับแยก
- ทดสอบออฟไลน์ด้วย `python "$S/scripts/test_delivery.py"` แนวคิดตรวจคัตและไฟล์ส่งจาก [Bloodshot QA](https://github.com/anomalyco/bloodshot/blob/08436850f336bc2f2cce1b53e4ff482199887732/skills/bloodshot/references/qa.md) ใช้ตัวตรวจของ Studio เดิมสำหรับโครงฉากและมาตรฐานไฟล์ ไม่ต้องติดตั้ง Bloodshot

## P2-I

ตัวอย่างซ้อมตัดต่อ EP002 R03 ช่วง 01:00–01:12 จาก G1 เฉพาะ SH19–21 ใช้ F3 → Stage ทางเดิน 36 เฟรม → F3 ตัดกลับเข้าประโยคเดิมตอนเห็นป้าย “2 ชั่วโมง” ตัวอย่างนี้ใช้ไฟล์ชุดที่ล็อกไว้เท่านั้น แยกจาก G2 และงานส่งจริง

ใช้ S จากขั้นติดตั้งด้านบน ตั้ง INPUTS เป็นพาธโฟลเดอร์ที่แตกชุดซ้อมไว้ และ NEW_OUT เป็นพาธใหม่ที่ยังไม่มีอยู่ เตรียม 7 ไฟล์ใน INPUTS ระดับเดียวกัน สคริปต์ตรวจ SHA-256 ทุกไฟล์ก่อนเปิด Chromium

- จากสาขา EP002 R03 ที่ 569fb40 ใช้ r03_director.js ใน motion และ EP002_R03.srt ใน audio
- จาก creative/environments/handoff ใช้ T37/far.png, T44/far.png และ sky_parallax/Sky_BKK_RainyDusk_1751.png ตั้งชื่อในชุดซ้อมเป็น T37.png, T44.png และ sky.png ตามลำดับ
- ใช้ EP002_R03_preview_540p.mp4 จาก Drive ของโครงการ และ SC04_SH12_L02.wav จากแพ็กเสียง EP002 เดิม ทั้งคู่ต้องตรงกับรุ่นที่ล็อก ห้ามใช้ไฟล์คิวอื่นแทน

```bash
python -B "$S/scripts/trial_25d.py" run "$INPUTS" "$NEW_OUT" --workers 2
```

เปิด first/A.mp4 เทียบ edit/B.mp4 และดู edit/delivery.json คู่กับ joins.jpg และ poses.jpg ใน edit เวลารอบสองนับถึงการประกอบ MP4 ก่อนตรวจ QA ซ้ำ ห้ามรับผลถ้ามีภาพเปลี่ยน เวลาเฟรมคลาด หรือเทคผิดรุ่นผ่านได้

1. ปิดเสียงดูบัตร 085 ที่ f58 คัตเข้าพยาบาล f96 กลับเคาน์เตอร์ f132 ท่าชี้ f144 และป้ายคล้องคอ f192 โดยยังไม่เห็นหน้าเจ้าของป้าย
2. ฟังเสียงล้วนตรง 4.00–6.75 วินาที เทียบความชัด คำว่า “สอง” และเสียงห้องทั้งสองฝั่งของรอยต่อ เทค B ทดลองหน่วง 4 เฟรม ใช้เสียงห้องช่วง 6.875–7.833 วินาทีจากมิกซ์เดิม จึงเปลี่ยนพื้นเสียงในช่วงที่แก้ด้วย งานจริงให้ใช้แทร็กแยก
3. เปิดทั้งสองไฟล์ 1× บนมือถือ ดูว่าซับอ่านทันและคำเฉลยไม่มาก่อนภาพที่ f132 กับ f226 บันทึกผลแยกจากผลตรวจอัตโนมัติ ชื่อ A/B ในตัวอย่างใช้เทียบเสียงพยาบาลเท่านั้น ไม่มีการเลือกหรือเปลี่ยน Signature Voice
