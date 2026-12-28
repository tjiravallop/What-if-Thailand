# เส้นทางข้อมูล OneScene ↔ Studio

**ระดับที่พิสูจน์แล้ว** ใช้ WAV เดิมได้ทั้งสองฝั่ง ดึงบัส Foley ดิบผ่าน Python ไปเป็นแทร็กของ Studio ได้ ส่วนการนำเข้าแพ็กเกจทั้งช็อตต้องเพิ่มตัวแปลง

| หัวข้อ | หลักฐานและข้อสรุป |
|---|---|
| Gemini TTS / Casting | work ใช้ gemini-3.8-flash-tts, voice_profiles.json และ tts.extract_cues ตรวจโปรไฟล์และ manual_audio ของ Charon ผ่าน ไม่มีการเรียกสร้างเสียง OneScene รับผล WAV เท่านั้น ไม่มี voice profile resolver หรือ cast lock ของ Studio |
| Signature B | ตรวจ SHA กับ r03.json ทั้งต้นทางและวลี 54,000 sample ต่อช่อง ทดสอบแทรกไฟล์วลีจริงที่ f72 ในบัสแยก ถอดรหัสตรงกับ Studio ทุก sample รักษา owner_choice=B สำหรับ H02 เลือกข้ามตอนทีละคิว ห้ามใช้ −3.90 dB เป็นค่าเริ่มต้น |
| เสียงพูด | CLI ใช้ audio.voiceCues[].wav และ frame แบบสัมบูรณ์ resolve จากโฟลเดอร์ฉากแล้วราก repo หรือ absolute path ส่วน Python ต้องใช้ wav_path และ gain เชิงเส้น FFmpeg ถอดเป็น float stereo 48 kHz ต้องแปลง frames, delay และลำดับ lines ของ Studio ก่อน |
| contacts.json | Studio อ่านรายการ frame/fx/gain และเรียก effects ตามจุดสัมผัส OneScene ไม่มีตัวอ่านนี้ footsteps_run สร้างชุดก้าวตามเวลาเอง หากมี contacts ให้ปิดชุดก้าวในช่วงเดียวกันหรือแปลงทีละก้าวโดยระบุผู้รับผิดชอบ |
| SFX Timeline | Studio tracks.at เป็น global frame รองรับ file, fx หรือ beep ส่วน OneScene ใช้ type กับ frame หรือ f0/f1 คำว่า step กับ footsteps_run มีความหมายต่างกัน ทดสอบรับ dry.wav ผ่าน tracks.file แล้ว |
| เซนเซอร์ | sound.py:118–130 วาง beep 1010 Hz ตามจำนวนเฟรมใน voice bus มีการเตือนเมื่อคำพูดซ้อน OneScene ไม่มีชนิดนี้ เก็บ [ติ๊ด!] ในซับและแยกเทคก่อน/หลัง ไม่ส่งข้อความเซนเซอร์ให้ TTS |
| Auto Ducking | Studio ใช้ RMS กลุ่มละ 80 sample, maximum filter 131, Gaussian σ46 ลด bed ตามสัญญาณจริงสูงสุด 55% ของแอมพลิจูด หรือประมาณ −6.94 dB OneScene ใช้หน้าต่างไฟล์และค่าตายตัวที่ตั้งได้ ผลวัดแยกในรายงาน |
| Master | Studio normalize_loudness ใช้ loudnorm สองรอบเมื่อค่าการวัดใช้ได้ OneScene มีการจำกัดพีกเพิ่ม ทั้งคู่ต้องวัดผลไฟล์จริงหลัง AAC ห้ามใช้ master หนึ่งเป็น bed ของอีกระบบ |
| P2-I | trial_25d.replace ตรวจ checksum และ lock ก่อนเขียน splice เฉพาะ [96,162) ของตัวอย่าง 288f ใช้ room tone และเทค 115,200 sample เฉพาะงานนั้น ใช้ซ้ำได้โดยตรงเฉพาะแนวตรวจและ mux ที่ copy วิดีโอ อย่านำเวลานี้ไปใช้กับทุกตอน |
| SHA-256 | tts.compute_cache_key บรรทัด 384–400 ผูก model/API version, voice, style, emotion, ข้อความและค่าการอ่าน ไม่รวมตำแหน่งเวลา ทดสอบย้าย delay แล้ว key เท่าเดิม ต้องตรวจ SHA เนื้อไฟล์ WAV แยกโดยเฉพาะ manual_audio และ B ตัว Foley ใหม่ยังไม่มี cache ต่อเหตุการณ์ |

## ข้อจำกัดของ bridge

เรียก export_wit_shot() จริงด้วย MP4 ภาพทดสอบและเสียง OneScene ได้ wit_shot_manifest.json, video และ audio ครบ WAV ที่คัดลอก SHA ตรงต้นทางและ Studio ถอดได้ 384,000 sample ต่อช่อง แต่ manifest มี mode=onescene_hd2d, video, audio, source_scene และ subtitles ไม่มีรายการ lines, tracks, VO แยก หรือสถานะผ่าน duck/master

ห้ามยัด manifest ลง shots โดยตรง ฟิลด์ audio ใน sound.py ใช้ค้นหาไฟล์เสียงพูด การส่ง WAV ที่รวมทุกอย่างแล้วอาจทำให้เสียงถูกใช้เป็น VO และผ่านการปรับความดังซ้ำ การอ่านไฟล์สำเร็จไม่ยืนยันความเข้ากันได้ระดับ episode.json

## รูปแบบที่ทดสอบใน audit.py

```json
{
  "series": {"fps": 24},
  "shots": [{"id": "AUDIT", "frames": 192, "character": "NARRATOR",
             "voice": "Charon", "manual_audio": "channel.wav", "delay": 24}],
  "tracks": [{"at": 0, "file": "dry.wav"}],
  "target_lufs": -14, "target_tp": -1.5
}
```

เป็นส่วนเสียงย่อของรอบ balanced ตัวสร้างจริงใช้ข้อความเดิมและไฟล์ในโฟลเดอร์ทดลอง บัส dry เกิดจาก FoleyTimeline.buf ก่อน mix_voice_cues และ master API นี้เป็นบัฟเฟอร์ภายใน ยังไม่มีสัญญา export แบบแยก stem

จุดเสี่ยงของ Studio คือ auto contact ถูกข้ามเมื่อห่างจาก **จุดเริ่มของ track ใดก็ได้** น้อยกว่า 4 เฟรมโดยไม่ดูชนิด กรณี beep ที่ f12 จึงตัดก้าว f12 ด้วย ในทางกลับกัน dry.wav เริ่ม f0 แต่มีเสียงก้าวในไฟล์ที่ f12 ระบบจะไม่เห็นจุดก้าวนั้น ต้องกรองซ้ำด้วย ID ก่อนส่ง หรือใช้ auto_contacts=false เมื่อ dry รับผิดชอบทุกก้าว
