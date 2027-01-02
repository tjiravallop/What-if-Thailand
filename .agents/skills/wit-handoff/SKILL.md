---
name: wit-handoff
description: รับ-ส่งงานข้าม AI (Antigravity / Codex), ตรวจสาขาล่าสุด (work และ wit/*), ซิงก์ Google Drive หลัก, อัปเดต PROJECT_STATUS.md กับ ASSET_INDEX.md, ประหยัดโทเคน และทำ Git commit | Cross-AI handoff, branch check, Google Drive sync, token-lean status updates, and git commit checklist for What If Thailand.
---

# `wit-handoff` · รับ-ส่งงานข้าม AI และประหยัด Usage

รับงาน EP001 / P9 Rig F → [NEXT_CHAT.md](../../../NEXT_CHAT.md) ตรวจจาก root ด้วย `python .agents/skills/wit-handoff/preflight.py` เพิ่ม `--ep001` เมื่อต้องใช้ไฟล์ภาพใน WORK ระบุสิ่งที่ขาดและทำงานส่วนที่ไม่พึ่งไฟล์นั้นต่อ

ใช้สกิลนี้เมื่อเริ่มแชตใหม่ ตรวจงานค้าง ซิงก์ไฟล์กับ Google Drive หลัก หรือปิดรอบส่งมอบระหว่าง **Antigravity** กับ **Codex**

## 1. เริ่มแชตแบบประหยัดโทเคน (Start of Session)

1. ตรวจสาขาและสถานะ git ก่อนทุกครั้ง (`git branch --show-current`, `git status --short`, `git log -1 --oneline`) และตรวจว่าสาขาปัจจุบันไม่หลุดจากฐานล่าสุดบน GitHub (`work` หรือสาขา `wit/*` ที่รับช่วง)
2. อ่าน `PROJECT_STATUS.md` เป็นไฟล์แรก เปิด `ASSET_INDEX.md` เฉพาะเมื่อต้องใช้ไฟล์บน Drive (`1ckAk9cMxZK34VRb7K1XgUt-4QF5vZIFD`) หรือดึงเสียง/Asset จากคลังใช้ซ้ำ
3. **ห้ามอ่านไฟล์ใน `docs/archive/` โดยไม่จำเป็น** และถ้าต้องแก้โค้ด Rig ให้อ่านเฉพาะ 15 บรรทัดสุดท้ายของ `RIG_ROADMAP.md` (`tail -n 15 RIG_ROADMAP.md`) แทนการเปิดทั้งไฟล์
4. แยกให้ชัดระหว่าง **สิ่งที่เจ้าของอนุมัติแล้ว**, **สิ่งที่รอรีวิว**, และ **ข้อเสนอ/ข้อทดลอง** ห้ามข้าม Gate โดยไม่ได้รับอนุมัติ

## 2. การทำงานร่วมกับ Google Drive หลัก

- โฟลเดอร์งานหลัก: `What if : Thailand` (`1ckAk9cMxZK34VRb7K1XgUt-4QF5vZIFD`) — ดู File ID ล่าสุดทั้งหมดใน `ASSET_INDEX.md`
- ดาวน์โหลดไฟล์ขนาดใหญ่ลง `/tmp/` หรือ `output/` เสมอ **ห้าม commit `.mp4` / `.zip` / PNG ขนาดใหญ่จาก Drive เข้า Git**
- ห้ามย้าย/ลบ/จัดโฟลเดอร์ใหม่บน Drive หรืออัปโหลดทับโดยไม่ได้รับคำยืนยันจากเจ้าของ

## 3. Checklist 4 ข้อก่อนจบงาน (Mandatory Handoff)

1. **อัปเดตเอกสารกลาง:** แก้ `PROJECT_STATUS.md` ให้กระชับเฉพาะคิวปัจจุบัน (และอัปเดต `ASSET_INDEX.md` เมื่อมีไฟล์/รุ่นใหม่บน Drive หรือคลังใช้ซ้ำ)
2. **Commit เฉพาะไฟล์ที่เกี่ยวข้อง:** ตรวจ `git status --short` และ `git diff --stat` ห้ามรวมไฟล์ชั่วคราวหรือ `output/`
3. **สรุปส่งมอบชัดเจน:** ระบุสาขา + เลขคอมมิตสั้น (`git rev-parse --short HEAD`), สิ่งที่เปลี่ยน, ผลเทสต์ที่ตรวจแล้ว และ **สิ่งที่ยังไม่ตรวจ**
4. **ถามยืนยันเจ้าของก่อนเสมอ** ก่อนสั่ง `git push` หรืออัปโหลดไฟล์ขึ้น Google Drive
