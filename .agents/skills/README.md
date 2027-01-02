# สกิลหลักสำหรับ What If Thailand (2.5D Active Stack)

EP001 / Rig F / Lab → [ตารางส่งต่องานและคำสั่ง](../../NEXT_CHAT.md) · ตรวจจาก root ด้วย `python .agents/skills/wit-handoff/preflight.py`

เลือกเปิดเฉพาะสกิลที่ตรงงาน และเปิดเฉพาะไฟล์ `references/*.md` ที่ต้องใช้ในเทิร์นนั้นเพื่อประหยัด Usage — ยึดคำสั่งล่าสุดของเจ้าของ, [PROJECT_STATUS.md](../../PROJECT_STATUS.md) และ [ASSET_INDEX.md](../../ASSET_INDEX.md) เป็นหลัก

## สกิล Active (6 ตัวใน `.agents/skills/`)

| งาน | สกิล |
| --- | --- |
| ผลิตคลิป F3 2.5D (`Stage 2.5D`, `P9`, `Studio`, `Gemini TTS`, `QC`, `check_delivery`) | [wit-production](wit-production/SKILL.md) · [วิธีอัปเดต](wit-production/README.md) |
| ปั้นฉาก/พร็อพ 3D คุมธีม TRUE F3 (`EdgesGeometry`, `PMREM IBL`, Auto-Calibrate สัดส่วน Rig F, กรอบ 9:16) | [wit-f3-3d-set](wit-f3-3d-set/SKILL.md) |
| ตรวจตัวละคร จุดสัมผัส รีเพลย์ และ MP4 หลังประกอบ | [wit-motion-continuity](wit-motion-continuity/SKILL.md) |
| กำกับบท ภาพ กล้อง การแสดง เสียง และตารางซิงก์ 2.5D | [wit-reel-direction](wit-reel-direction/SKILL.md) |
| ตรวจมาสเตอร์หลังประกอบ ซับ ความดัง และส่งออก (`production/post_qc.py` อ้างพาธนี้) | [ffmpeg-skill](ffmpeg-skill/SKILL.md) |
| รับ-ส่งงานข้าม AI (Antigravity ↔ Codex), เช็กสาขา, ซิงก์ Drive และคุม Usage | [wit-handoff](wit-handoff/SKILL.md) |

## ตรวจหลังเรนเดอร์ (`ffmpeg-skill`)

คงโฟลเดอร์ `ffmpeg-skill/` ตามต้นฉบับ [kajisho5/ffmpeg-skill](https://github.com/kajisho5/ffmpeg-skill/tree/490396f2f59ad7ac89c5442260d8a4f7a6bf0acd) ([MIT](ffmpeg-skill/LICENSE)) เพราะ `production/post_qc.py` เรียกสคริปต์ใน `ffmpeg-skill/scripts/` โดยตรง

```sh
python3 production/post_qc.py path/to/master.mp4 --frames 576 --fps 24
```

ดู `review.json` และ `safe_area.png` ในโฟลเดอร์ `post_qc_*` ข้างมาสเตอร์ เกณฑ์ Reels เป็นค่าประมาณ ควรตรวจบนมือถือและฟังเสียงจริงก่อนอนุมัติเผยแพร่

## สกิลเก่าที่ย้ายเข้า Archive (ไม่โหลดทุกเทิร์น)

สกิลอ้างอิงเดิม 7 ชุดจาก [AIhubSkill](https://github.com/itchampclub/AIhubSkill) (`5ff4562e0055340c2608aa389b7be07ac05f71ce`) ถูกย้ายไปที่ [`docs/archive/legacy_skills/`](../../docs/archive/legacy_skills/README.md) แล้ว เพราะแนวทางกำกับหลักถูกรวมอยู่ใน [`wit-reel-direction`](wit-reel-direction/SKILL.md) (เทียบใน [`legacy-map.md`](wit-reel-direction/references/legacy-map.md)) — ใบอนุญาตและประกาศส่วนประกอบอยู่ที่ [`third_party/aihubskill/`](../third_party/aihubskill/THIRD_PARTY_NOTICES.md)
