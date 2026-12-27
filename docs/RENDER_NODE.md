# Dev และ Render Node ทุก EP

แยกออกจาก [AGENTS.md](../AGENTS.md) เพื่อประหยัดโทเคน — เปิดอ่านเฉพาะเมื่อทำงานพัฒนาสคริปต์เรนเดอร์ (`render.py`), ตั้งค่าเครื่อง VM, หรือรันงานบน Render Node เท่านั้น

- Codex พัฒนาและทดสอบช่วงสั้น บันทึก branch, commit, รุ่นงานและช่วงที่ตรวจ ส่งงานเต็มให้ Render Node Ubuntu 24.04 LTS x86_64 แบบ CPU 32 vCPU / RAM 64 GB ห้ามใส่บัญชี ที่อยู่เครื่อง หรือข้อมูลเชื่อมต่อใน repo สาธารณะ
- หลังดึงโค้ดให้ตรวจ SHA และใช้ Python 3.12 ใน `.venv` ที่ราก repo ติดตั้งด้วย `bash setup.sh` ทุกครั้งที่เพิ่ม dependency ต้องแก้ไฟล์กลางในงานเดียวกัน ทั้ง Python ใน `requirements.txt` หรือไฟล์เสริมที่ `setup.sh` เรียก และแพ็กเกจระบบใน `setup.sh`
- ทุก `render.py` ต้องออกแบบให้แบ่งช่วง `[เริ่ม, จบ)` รันหลาย process ได้ ถ้าเปิด HTTP server ให้ bind เฉพาะ `('127.0.0.1', 0)` แล้วอ่านพอร์ตจริงจาก server เปิด Playwright Chromium แบบ headless พร้อม `--disable-gpu` และ `executable_path=os.getenv('CHROME') or shutil.which('chromium')` ให้ Playwright ใช้ bundled Chromium เมื่อไม่พบ ห้ามฝัง path เครื่อง
- แยกไฟล์ชั่วคราวและผลลัพธ์ตาม process/ช่วง ไฟล์ร่วมที่เนื้อหาเหมือนกัน เช่น SRT และ `contacts.json` ให้เขียนไฟล์ชั่วคราวชื่อไม่ซ้ำใน filesystem เดียวกัน ปิดแล้ว atomic rename เท่านั้น หรือกำหนดผู้เขียนคนเดียว หากเนื้อหาต่างกันต้องแยกไฟล์และรวมภายหลัง รอทุกช่วงสำเร็จก่อนมิกซ์และประกอบครั้งเดียว
- ดู [ตัวอย่าง EP001 V2](../creative/ep001/README.md#render-node) แยกชุดงานต่างเวอร์ชันและหลีกเลี่ยงการใช้ `output/` เดียวกันข้ามรุ่น
