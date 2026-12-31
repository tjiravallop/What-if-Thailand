# REF_005 · เทคนิค 3D/Lighting/QA ที่ดึงมาอ้างอิงจาก `doorlessai/explainer-video` (MIT)

- **แหล่งอ้างอิง:** [`doorlessai/explainer-video`](https://github.com/doorlessai/explainer-video) (MIT License · ตรวจสถานะ ณ 31 ธ.ค. 2026 · 8,270★)
- **สถานะในโครงการ:** **Reference + Isolated Prototype (`wit/demo/cutaway-ibl-rigf`)** — **ไม่ติดตั้งเป็น Skill ทับใน repo หลัก** เพื่อคุม Usage และไม่ให้ชนกับ `wit-production`, `wit-stage-onescene`, และ `Rig F / P9`
- **เดโมทดสอบร่วมกับตัวละครและ Rig F ของเรา:** [creative/cutaway_ibl_demo/README.md](../../creative/cutaway_ibl_demo/README.md)

---

## 1. เทคนิคที่ดึงมาใช้ต่อยอดระบบ 2.5D ของเราได้ (MIT License)

| # | เทคนิค | ไฟล์ต้นทางใน `explainer-video` | ประโยชน์ต่อระบบ What If Thailand (`Stage 2.5D` / `OneScene`) |
|---|---|---|---|
| 1 | **Procedural Studio PMREM IBL + ACES Filmic** | `core/runtime/physical-world.js`, `three-helpers.js` | สร้าง Environment Map สะท้อนแสงจาก Canvas 512×256 ผ่าน `THREE.PMREMGenerator` โดยไม่ใช้ไฟล์ `.hdr` + `ACESFilmicToneMapping` + `PCFSoftShadowMap` (2048px) ทำให้โลหะ กระจก พื้นเปียก และฉากกลางคืนมีมิติ |
| 2 | **Beveled Stock + Auto-Instancing (`InstancedMesh`)** | `styles/fern-3d-crime-room/demo/index.html` | กล่องลบเหลี่ยมบาง (`0.032`) เพื่อให้ขอบจับแสง Key/Rim + รวมชิ้นส่วนซ้ำ (กระเบื้อง เสา หลอดไฟ เกล็ดแอร์) เข้า `THREE.InstancedMesh` อัตโนมัติ ลด draw call บน CPU/SwiftShader |
| 3 | **3D Isometric Room Cutaway** | `styles/fern-3d-crime-room` | ผังห้องตัดผ่า 3D แบบเปิดผนังหน้าพร้อมขอบตัดเหล็ก/ปูน (Recessed Reveals) เหมาะกับฉากอธิบายผังหอพัก ห้อง 404 ลิฟต์ ชานชาลา และคลังบท 54 ตอน |
| 4 | **3D-Aware `readcheck` (Obstacle Projection)** | `core/render/readcheck.mjs`, `core/runtime/glb-loader.js` | โปรเจกต์ `Box3` ของวัตถุ 3D ลงพิกัดจอ แล้วตรวจอัตโนมัติว่าข้อความ/ซับไม่หลุดขอบ ไม่ทับกัน (`>32%`) และไม่บังวัตถุ/ตัวละคร (`>25%`) ก่อนเรนเดอร์จริง |
| 5 | **Deterministic `.glb` Animation Scrub** | `core/runtime/glb-loader.js` | `model.setTime(t)` รีเซ็ต `AnimationMixer` ทุกครั้งที่ `seekTo(t)` ทำให้พร็อพ 3D ที่ขยับได้ (ประตูลิฟต์/รถไฟ พัดลม กล้องหมุน) ย้อนเฟรมได้แม่นยำ 100% |
| 6 | **Volumetric Depth Searchlight Pass** | `styles/macmave-3d-mystery` | ใช้ Depth Texture ยิงลำแสงไฟฉาย/ไฟหน้ารถให้ถูกวัตถุ 3D บังจริง เหมาะกับตอนผี/ระทึกขวัญกลางคืน |

---

## 2. ข้อจำกัดของ `explainer-video` (จุดที่ระบบ WIT ของเราเหนือกว่า — ห้ามแทนที่)

1. **ไม่มี Character Rig / แอ็กติ้งตัวละคร:** เน้นวัตถุแข็ง แผนที่ กราฟ และเงาคน — เทียบไม่ได้กับ **Rig F / P9** (8 มุม, 50 ชุด, 90 หัว, สีหน้า, IK จับพร็อพ) และ `wit-motion-continuity` ของเรา
2. **ตัวเรนเดอร์เป็น Single-Thread Sequential:** `render-video.mjs` จับภาพทีละเฟรมเรียงลำดับ ไม่มี Multi-worker chunking และไม่มี Per-shot SHA-256 Cache/Resume เหมือน `wit-stage-onescene` / `production_v5_1`
3. **เสียงพากย์ไทยค่าเริ่มต้น (`edge-tts`):** อ่านเรียบ ไม่สามารถคุมโทนหน้าตาย/กระซิบ/ตะโกนได้เหมือน `gemini-3.8-flash-tts` (`Charon` + Casting 01–02) ของเรา
4. **การตัดบรรทัดซับ (`layoutBalancedCaption`):** แบ่งคำด้วยช่องว่าง เหมาะกับภาษาอังกฤษมากกว่าภาษาไทย

---

## 3. สไตล์อ้างอิงใน 133 แบบที่เหมาะเป็นช็อตแทรกใน What If Thailand

- `fern-3d-crime-room` — ผังห้องตัดผ่า 3D (หอพัก, ห้อง 404, ลิฟต์, ชานชาลา)
- `macmave-3d-mystery` — แสงกลางคืน + ลำแสงไฟฉาย/ไฟหน้ารถ
- `kento-bento-blueprint` — ผังสืบสวน + ภาพถ่ายเทียบเวลา (ฉากเฉลยหลักฐานในมือถือ)
- `vox-halftone` / `geopolitics-chokepoint` — แผนที่เส้นทางรถไฟฟ้า/ผังเมืองไทย
