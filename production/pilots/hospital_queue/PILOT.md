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

### บันทึกหลังดูตัวเต็ม 7eb5641

เจ้าของชอบจังหวะมุกและส่วนที่เหลือ ขอทดลองเปลี่ยนเฉพาะ “ถ้าเกิดว่า…” ใน H02 ที่ f72 ใช้ Charon ของ EP002 R03 ก่อน Director’s Cut ฐาน work a455418 คอมมิต 2cc33cc เลือกเทค d5bee92 คืนมา ยังไม่ได้รับ WAV และยังไม่เปลี่ยนเสียงในไฟล์รีวิว

- ขอ `episodes/EP002/r03/audio/voice/R03_SC01_SH02.wav` จาก Render Node ดู cache_key ใน [ทะเบียนเสียง](../../../episodes/S01-story/directors-cut-v2/EP002-tts-lock.json) เทียบกับ voice/tts_manifest.json และ out_sha256 ถ้ามี กรณีมีแต่แคชให้ใช้ WAV ชื่อ cache_key ในโฟลเดอร์ bc โดยตรง ห้ามสร้างเทคใหม่แทน
- ใช้เฉพาะวลีแรกถึงช่วงพัก ตัดก่อน “ซอมบี้ระบาดในประเทศไทย” คงเสียง “ซอมบี้เข้าโรงพยาบาลไทย” ของ H02 ไว้ ซับวลีแรก f72–95 ตามด้วยช่วงพักก่อนซับ f101 ตรวจจากเสียงจริงก่อนต่อ ระวังเสียงพยางค์ท้ายขาด ฟัง A/B ที่ความเร็วปกติ ไม่บวก gain ซ้ำจากคำอธิบายคอมมิตเก่า
- เก็บเทคและ charon_sync.json เดิมไว้เทียบ เขียนรุ่นทดลองแยก ใช้ภาพ MP4 เดิมโดยคัดลอกสตรีมวิดีโอ ตรวจซ้ำหลังเข้ารหัส AAC รวมถึงความดังและจังหวะเฉลยเดิม

ตรวจไฟล์รีวิวจาก compose โดยใช้ episode.json ในผลลัพธ์เดียวกัน ใส่ `--same-picture "$ORIGINAL"` เพิ่มเมื่อเทียบรุ่นแก้เฉพาะเสียงกับ MP4 ตัวเต็มที่เจ้าของดู

```bash
python -B .agents/skills/wit-production/scripts/check_delivery.py \
  "$NEW_OUT/Hospital-VO-review.mp4" "$NEW_OUT/episode.json" "$NEW_OUT/check" \
  --cut 531 --quiet 492 504
```

รุ่นฐาน 7eb5641 ตรวจ MP4 576 เฟรม รอยต่อ 7 จุด ไม่พบเฟรมที่เข้าเกณฑ์เตือน ค่าสูงสุดหลังถอดเสียงช่วง f492–503 ประมาณ −83 dBFS
