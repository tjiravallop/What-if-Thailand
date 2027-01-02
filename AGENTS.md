# Signal Studio (2.5D Active Rules)

เมื่อรับงาน EP001 V5.1, Rig F หรือ Production Lab ให้อ่าน PROJECT_STATUS.md แล้วเปิด [NEXT_CHAT.md](NEXT_CHAT.md) ก่อนเลือกสกิล หากทำบน branch ทีมเดิม ตรวจเทียบกับ wit/rig/approved-f ผ่าน worktree แยก ห้ามสันนิษฐานว่าโค้ดใหม่เข้า main แล้ว

เริ่มจาก [PROJECT_STATUS.md](PROJECT_STATUS.md) ทุกครั้ง ใช้ภาษาไทยกับเจ้าของ เปิดเฉพาะส่วนที่เกี่ยวกับคำขอใน [MASTER_PROJECT_BIBLE.md](MASTER_PROJECT_BIBLE.md), [ASSET_INDEX.md](ASSET_INDEX.md) และ README ของงานนั้น **ห้ามอ่านไฟล์ใน `docs/archive/` หรือประวัติ Git ทั้งหมดโดยไม่จำเป็น**

## กติกาทำงานและส่งต่อข้าม AI (Antigravity ↔ Codex)
- ตรวจสาขา (`git branch --show-current`) และ `git status --short` ก่อนแก้ เทียบกับสาขาล่าสุด (`work` หรือสาขา `wit/*` ที่รับช่วง — อย่าทำงานบน `main` เก่า) ใช้ซอร์สเดิม ทดสอบเฉพาะส่วนก่อนเรนเดอร์เต็ม
- คำขอล่าสุดของเจ้าของกำหนดขอบเขตงาน แยก **อนุมัติแล้ว / รอรีวิว / ข้อเสนอ** ให้ชัด หยุดก่อนข้าม Gate (00 ต้นตรวจรวมได้ตาม [PRODUCTION_COMPLIANCE.md](PRODUCTION_COMPLIANCE.md), เจ้าของอนุมัติงบและการเผยแพร่)
- จบงานให้ทำตาม [`wit-handoff`](.agents/skills/wit-handoff/SKILL.md): อัปเดต [PROJECT_STATUS.md](PROJECT_STATUS.md) (และ [ASSET_INDEX.md](ASSET_INDEX.md) เมื่อมีไฟล์/รุ่นใหม่), commit เฉพาะไฟล์ที่เกี่ยวข้อง, สรุปสาขา+SHA+ผลตรวจ+ข้อค้าง, และ **ถามยืนยันเจ้าของก่อน `git push` หรืออัปโหลดไฟล์ขึ้น Google Drive**
- งาน Render Node / VM (`render.py`, `setup.sh`): เปิดอ่านเฉพาะตอนใช้งานที่ [docs/RENDER_NODE.md](docs/RENDER_NODE.md)
- งานแก้ Rig (`creative/pose_rig/`, `motion_15/`, `cast_f3/`): **อ่านเฉพาะ 15 บรรทัดท้าย (`tail -n 15 RIG_ROADMAP.md`)** แล้วเพิ่มแถวต่อท้ายตามเดิม (ห้ามลบ/แก้แถวเก่า เพราะ `rig-log.yml` ตรวจ)

## สกิล Active (`.agents/skills/` — ดูรายละเอียดใน [README](.agents/skills/README.md))
เปิดเฉพาะสกิลที่ตรงงาน และอ่าน `references/*.md` เฉพาะหัวข้อที่ต้องใช้ในเทิร์นนั้น:
- [`wit-production`](.agents/skills/wit-production/SKILL.md) — ผลิตคลิป F3 2.5D (`Stage 2.5D`, `P9`, `Studio`, `Gemini TTS`, `QC`, `check_delivery`)
- [`wit-f3-3d-set`](.agents/skills/wit-f3-3d-set/SKILL.md) — ปั้นฉาก/พร็อพ 3D คุมธีม TRUE F3 (เส้นขอบหมึก, PMREM IBL เฉพาะจุด, Auto-Calibrate สัดส่วนจริง Rig F, ตรวจกรอบ 9:16)
- [`wit-motion-continuity`](.agents/skills/wit-motion-continuity/SKILL.md) — เปิดเมื่อแก้ท่าหรือประกอบตอน ตรวจตัวละคร ข้อมือ พร็อพ ภาพย้อน และไฟล์ส่งจริง บังคับใช้ตัวตรวจ EP001 V5.1 เฉพาะคัตที่ตรงสเปก
- [`wit-reel-direction`](.agents/skills/wit-reel-direction/SKILL.md) — กำกับบท ภาพ กล้อง การแสดง เสียง และตารางซิงก์ 2.5D
- [`ffmpeg-skill`](.agents/skills/ffmpeg-skill/SKILL.md) — ตรวจมาสเตอร์หลังประกอบ ซับ ความดัง และส่งออก (`production/post_qc.py` ใช้พาธนี้)
- [`wit-handoff`](.agents/skills/wit-handoff/SKILL.md) — รับ-ส่งงานข้าม AI, เช็กสาขา, ซิงก์ Drive และคุม Usage
