# Demo · 3D Room Cutaway + Procedural PMREM IBL + WIT Rig F (`02/02A`)

ต้นแบบจาก agy 3571e90 นำมาใช้ร่วมกับ [WitStudio](../../.agents/skills/wit-production/scripts/explainer/studio.js) ใน Lab แล้ว ทดสอบเฉพาะผล PMREM ด้วย python creative/cutaway_ibl_demo/test_studio.py หรือ ?ibl=1&reflection=0&hud=0 เทียบ ?ibl=1&reflection=1&hud=0 ดู [MIT](../../.agents/skills/wit-production/scripts/explainer/LICENSE)

เดโมทดลองแยกสาขา (`wit/demo/cutaway-ibl-rigf`) เพื่อทดสอบการนำเทคนิค **MIT** จาก `doorlessai/explainer-video` (ดู [REF_005](../../docs/references/REF_005_EXPLAINER_VIDEO_TECHNIQUES.md)) มาผสานกับ **ตัวละครและ Rig F / P9 จริงของ What If Thailand** แบบออฟไลน์ 100%

## สิ่งที่ทดสอบในเดโมนี้
1. **ผังห้องตัดผ่า 3D (Isometric Room 404 Cutaway):** ห้องเช่าไทย 4.4×4.4 ม. เปิดผนังหน้าพร้อมขอบตัดเหล็ก, โถงทางเดิน, ประตู `404` แง้ม, เตียง, โต๊ะคอมจอ CCTV, แอร์ติดผนัง, และกล้องวงจรปิดมุมห้อง
2. **Beveled Geometry + `THREE.InstancedMesh` Auto-Batching:** กล่องลบเหลี่ยมจับแสง + รวมกระเบื้องและชิ้นส่วนซ้ำเข้า `InstancedMesh` อัตโนมัติ
3. **แสง ACES Filmic + Procedural PMREM IBL:** สร้าง Environment Map จาก Canvas 512×256 โดยไม่ใช้ไฟล์ `.hdr` + `PCFSoftShadowMap` 2048px + โหมดเทียบ A/B (`?ibl=0` vs `?ibl=1`)
4. **ตัวละครและ Rig F / P9 จริง (`02/02A` ชายวัยทำงาน):** โหลดจาก `f3-rig.js`, `f3-wardrobe.js`, `angle.js`, `hands.js`, `motion.js` วาดลง Smart Standee (`alphaTest: 0.42`) พร้อม `customDepthMaterial` ให้ทอดเงาตามรูปทรงตัวละครจริงบนพื้นห้อง 3D

## วิธีรันซ้ำ (Offline · $0)
```bash
python3 creative/cutaway_ibl_demo/render.py
```

ผลลัพธ์อยู่ใน `creative/cutaway_ibl_demo/output/` (อยู่นอก Git):
- `ab_ibl_compare.png` — ภาพเทียบซ้าย `NO_IBL` vs ขวา `ACES + PMREM IBL` ที่เฟรม `F060`
- `contact_sheet_4up.png` — ภาพ 4 จังหวะ (`F000`, `F040`, `F072`, `F110`)
- `room404_cutaway_ibl_rigf_540p.mp4` — คลิป 5.0 วิ (`540×960`, `24 fps`, `120 เฟรม`)
