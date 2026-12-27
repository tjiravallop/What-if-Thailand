# P1-C และ P1-D · คิวถัดไป · ใช้เสียง Charon แล้ว รอเจ้าของรีวิว

รวมภาพ cfec750 และเสียง ba6334f บน wit/p1/pilot คง [แผนเสียง](audio/README.md) แบบล็อกไว้และเพิ่มสี่เสียงสังเคราะห์ [ตัวตรวจภาพ](visual/MOTION.md) สร้างไฟล์ภาพสะอาด 540×960 ไม่มีซับ ไม่มีเสียง

## VM จากราก repo ที่ตั้งค่า .venv ด้วย setup.sh แล้ว

ใช้คำสั่งนี้เมื่ออนุมัติค่า API เท่านั้น ตัด --execute ออกเพื่อซ้อมออฟไลน์ โปรแกรมขอ GEMINI_API_KEY แบบซ่อนหากไม่มีใน environment ไม่เก็บใน ZIP ใช้โมเดลตาม tts.py ของโครงการ ผู้ใช้ต้องมีสิทธิ์เรียกโมเดลจริง

```bash
set -eo pipefail
git fetch origin wit/p1/pilot
T=$(mktemp -d "$HOME/hospital-XXXXXXXX")
git archive FETCH_HEAD .agents/skills/wit-production production/lib production/audio/narrative_v2 production/pilots/hospital_queue | tar -x -C "$T"
.venv/bin/python -B "$T/production/pilots/hospital_queue/audio/voice_vm.py" "$T/out" --execute
```

voice_vm.py เปิดสิทธิ์เฉพาะในหน่วยความจำเมื่อเลือก --execute ล็อก Charon H01–H07 สูงสุดเจ็ดคำขอ ไม่ retry อัตโนมัติ รันซ้ำใช้แคชของ Studio ได้ คืน Hospital-Charon.zip มี PCM16 stereo 48 kHz เจ็ดไฟล์ ตารางความยาวและ SRT ร่าง ถ้าเกินเวลาให้เก็บเทคเต็มและตรวจคำอ่านก่อนเลือกวิธีแก้

## 00 ประกอบบนเครื่องรีวิว

```bash
P=production/pilots/hospital_queue
python -B "$P/audio/test_audio.py"
python -B "$P/audio/test_voice_vm.py"
python -B "$P/compose.py" "$CLEAN_VIDEO" "$NEW_OUT" --takes "$WAV_FOLDER"
```

ใช้ไดเรกทอรีผลลัพธ์ว่างและชี้ WAV_FOLDER ไปที่ไฟล์ H01.wav ถึง H07.wav ที่แตกแล้ว ถ้าต้องการทดสอบเฉพาะเสียงประกอบให้ละ --takes และพาธออกทั้งคู่ คำสั่งตรวจไม่ให้ VO ล้นหรือตัดคำ มิกซ์ใน Studio ครั้งเดียว ตรวจความเงียบก่อนบีบอัดและถอดรหัส MP4 หลังรวม ใช้ซับ 14 วรรคตามบอร์ดชั่วคราว ต้องเทียบ waveform จริงก่อนล็อกซับ

ผลตรวจร่างก่อนหน้าไม่มี VO ผ่าน 576f 24fps วัด AAC ด้วย FFmpeg ebur128 ได้ −14.1 LUFS-I และ −1.9 dBTP ตรวจซ้ำหลังเติม VO และฟัง 1× บนมือถือ รอเจ้าของรีวิวก่อนเผยแพร่

## P1-D · Charon ชุดจริง

ใช้คำสั่ง compose เดิมพร้อม --takes และเพิ่ม `--sync "$P/charon_sync.json"` สำหรับเทค H01–H07 จาก Hospital-Charon.zip ที่ตรงกับ SHA256 รายไฟล์ เก็บ WAV ภายนอก repo ปรับ gain และ delay โดยไม่เปลี่ยนความเร็วหรือตัดคำ ใช้จุดพักตาม waveform จริง คัตหน้ายาย f531 และซับเฉลย f541 ปรับช่วงเงียบหลัง normalize เฉพาะปลายช่วงกรณีสัญญาณตกค้างไม่เกินหนึ่งหน่วย PCM16

ตรวจเสียง AAC จริงและเฟรมตัวอย่างจาก MP4 แล้ว 540×960 576f, 24 วินาที, −14.7 LUFS-I, −1.8 dBTP ช่วง f492–503 เงียบใน PCM ก่อนบีบอัด รอรีวิวบนมือถือและการอนุมัติก่อนทำ Master
