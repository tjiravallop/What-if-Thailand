# P2-F/G · CI ตรวจอัตโนมัติ

[run_ci.py](run_ci.py) รวมการตรวจของ P0 ไว้ในคำสั่งเดียว ใช้ทั้งในเครื่องและ [GitHub Actions](../../.github/workflows/p2-ci.yml) ทำงานแบบออฟไลน์ อ่าน repo อย่างเดียว ไม่เรียก TTS ไม่ใช้คีย์และไม่อ่าน WAV ส่วนตัว [rig-log.yml](../../.github/workflows/rig-log.yml) เดิมยังทำงานตามปกติ

```bash
bash setup.sh && source .venv/bin/activate
python -B tools/ci/run_ci.py --out ci-out                     # ครบ 6 ชุด
python -B tools/ci/run_ci.py --out ci-out --only locks,mutations
python -B tools/ci/run_ci.py --out ci-pilot --only pilot
```

| ชุด | ตรวจอะไร |
|---|---|
| env | รุ่น Python, แพ็กเกจ, Node, FFmpeg, Chromium, ฟอนต์ไทย, SHA และ fingerprint ของสภาพแวดล้อมภาพ |
| p0 | 9 คำสั่งใน [P0_INTEGRATION.md](../../docs/P0_INTEGRATION.md) ตรวจ schema, seek เจ็ดกล้อง, casting, cache และ SRT เก็บ log แยกต่อคำสั่ง |
| locks | สร้าง EP002 DC และ Pilot ใหม่ในโฟลเดอร์ชั่วคราว เทียบซับเป็นเฟรม (41 + 14 วรรค) และนักพากย์ 36 คิวกับ [baseline.json](baseline.json) |
| frames | เรนเดอร์ Stage 7 กล้อง × f11/เฟรมท้าย ด้วย Chromium ของ Playwright + SwiftShader seek ไป-กลับ แล้วเทียบ hash พิกเซลกับ [ภาพฐาน](baseline_frames/) ถ้าต่างเก็บ diff.png |
| mutations | สร้างกรณีผิดชั่วคราว ต้องจับได้ครบ: เปลี่ยนเสียง TAXI, เลื่อนซับ SH03 หนึ่งเฟรม, พยาบาลเดินทะลุเก้าอี้ HQ02 จากนั้นชุดดีต้องผ่าน |
| pilot | รัน `test_audio.py`, `test_voice_vm.py`, `test_delivery.py`, `test_review_delivery.py` และ `test_signature.py` ด้วยไฟล์ชั่วคราว ตรวจคิวและช่วงเงียบ จำลองเสียง 7 คิวและใช้แคชซ้ำ ตรวจคัต ภาพเปลี่ยน และเสียงแทรกใน MP4 จำลอง รวมถึงซับแผนและซับซิงก์ 14 วรรคกับการสลับ A/B และตรวจว่า [ทะเบียนเสียง R03](../../production/audio/signature/README.md) ใช้ต้นทางและความยาวตรงกับ H02 |

ชุด env ตรวจทั้งรุ่นและการเปิด Chrome จริงผ่าน Playwright เมื่อผิดพลาดจะบันทึก FAIL แล้วหยุดก่อนทำงานต่อ ลองตั้ง `CHROME=/path/that/does/not/exist` แล้วเรียก `--only env,pilot` ต้องเห็น env ล้มเพียงชุดเดียว

เมื่อเลือก `--only locks`, `frames` หรือ `mutations` โดยไม่มี p0 ระบบสร้าง rig หนึ่งครั้งก่อนชุดแรกที่ต้องใช้ หากมี p0 จะใช้ผล build จาก p0 ใช้โฟลเดอร์ผลใหม่แยกตาม SHA และรอบที่ตรวจ

ผลอยู่ใน `ci-out/` ได้แก่ report.md, report.json, env.json, p0.json, pilot.json, logs/, frames/ (มี .diff.png เมื่อภาพต่าง) และบน Actions อัปโหลดเป็น artifact `p2-ci-<sha>` เก็บ 14 วัน

## ภาพฐาน

ตรึงด้วย fingerprint ของ Chromium, Playwright, SwiftShader flags, Three.js และสถาปัตยกรรม ไม่รวมโค้ด Engine เพื่อให้โค้ดที่เปลี่ยนภาพฟ้องเป็นภาพต่าง CI ไม่อัปเดตภาพฐานเอง (`--write-baseline` ปฏิเสธเมื่อมี `CI`) ถ้าภาพต่างหรือไม่มีฐานของสภาพแวดล้อมนั้น ให้เปิด artifact ตรวจภาพและหาเหตุก่อน เมื่อรีวิวผ่านแล้ว 00 จึงสั่งในเครื่อง

```bash
python -B tools/ci/run_ci.py --write-baseline --note "เหตุผล + SHA ที่รีวิวแล้ว"
```

ผล pilot ยืนยันการทำงานของตัวตรวจด้วยข้อมูลจำลองเท่านั้น เจ้าของเลือก B แล้ว ให้[ตรวจไฟล์ส่งจริง](../../production/pilots/hospital_queue/PILOT.md#p2-g) บนมือถือ ฟังรอยต่อ H02 จังหวะฝีเท้า ช่วงเงียบ และคำเฉลยก่อนอนุมัติงานจริง ดู [แผนส่งต่อ](../../docs/P2_NEXT.md)

## เมื่อพบ regression

เปิด worktree จาก SHA ล่าสุดที่ผ่าน รันซ้ำลงโฟลเดอร์ใหม่ต่อ SHA แล้วเทียบ report กับ frames ก่อนเสนอ revert เฉพาะคอมมิตต้นเหตุ ห้าม force push หรือเขียนทับไฟล์ที่อนุมัติ

```bash
git worktree add ../wit-ci-<sha> <sha>
cd ../wit-ci-<sha> && bash setup.sh && source .venv/bin/activate
python -B tools/ci/run_ci.py --out ../ci-<sha>
```
