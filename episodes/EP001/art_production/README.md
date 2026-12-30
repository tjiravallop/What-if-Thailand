# EP001 Production Art (`episodes/EP001/art_production/`)

- **Episode:** EP001 หกโมงเย็นที่อโศก (`EP001_DIRECTION_V4.md`, 24 fps, `S01–S49`, `F0–3239`)
- **Branch:** `wit/ep001/art-production` (base `bf933d1`)
- **Owner / Director:** เจมส์ / 00 ต้น • **Team:** 02 อาร์ต
- **Rights:** `internalOnly: true` ทุกรายการ (ห้ามเผยแพร่ภายนอกก่อนผ่านตรวจสิทธิ์)

## โครงสร้างไฟล์ส่งมอบให้ OneScene (Rough Cut)
- `ep001_shot_asset_manifest.json` — Manifest ครบ 49 ช็อต `S01–S49` พร้อม Asset ID, Repo Path จริง, Socket, Priority (`P0`/`P1`/`P2`), Placeholder และคิวส่งต่อ `03 มูฟ`
- `EP001_ROUGH_CUT_ART_HANDOFF.md` — คู่มือส่งมอบและตารางสรุปรายช็อตภาษาไทย
- `props/prop_guard_radio_pink_tape/` — **P0-1** วิทยุ รปภ. เทปชมพู (`#E0488A`, พับ 22° ด้านหน้าขวาล่าง `+X`, ปุ่ม PTT `-X`, FrontSide CCW ล้วน)
- `signs/sign_route_strip_e4_e5_*` — **P0-2** ผังเส้นทาง `E4 → E5` (`overhead`, `6stations_green` S24, `6stations_red` S35–40)
- `signs/sign_return_to_kheha_landing*` — **P0-3** ป้าย `ไปทางเคหะ / TO KHEHA (E23)` สำหรับ S20 (ไม่ใส่เลขทางออกที่ยังตรวจไม่ได้)
- `sets/asok_stairs_ep001_kit.js` — **P0-4** ชุดบันไดอโศก 3D Reusable Module (คงพิกัด `6f07468` / `s19_21_stage.js`, ตัดเสา `z=7.20`, เพิ่มราวเปียก S01 + Skywalk S02 + จุดแขวนป้ายจริง)
- `signs/sign_e5_phromphong*` — **P1-1** ป้าย `E5 พร้อมพงษ์ / PHROM PHONG` สไตล์เดียวกับ `bts_sign_e4_asok.png`
- `ui/phone_feed_*.png` & `ui/prop_phone_feed_screen.json` — **P1-2** หน้าจอฟีดมือถือไร้แบรนด์ (`17:50 อโศก`, `18:09 เตือนพร้อมพงษ์ 18.4K`, `17:33 ผัง 6 สถานี`)
- `contact_sheets/01_ep001_new_assets_contact_sheet.png` — Contact Sheet ตรวจพร็อพ/ป้าย/UI/บันไดที่สร้างใหม่ทั้ง 6 รายการ
- `contact_sheets/02_ep001_scene_placement_samples.png` — ตัวอย่างการวางในฉากจริง 6 ช็อตหลัก (WebGL2 + P9)

## หลักฐานบน Google Drive (คงสิทธิ์เดิมตามโฟลเดอร์แม่)
- Folder: `EP001_Production_Art_RoughCut` — https://drive.google.com/drive/folders/1sdsF9QrMaUz4anne2gL0m6_XUYrIbdGN
  - `01_ep001_new_assets_contact_sheet.png` (`1yaie87osh_vMrq7eOvRonXZ6FqDGUTUx`)
  - `02_ep001_scene_placement_samples.png` (`1XXQVojRGszx-ObEX7taf48HHADzy_Ilb`)
  - `ep001_shot_asset_manifest.json` (`1WGMzZgFItKEqoawRyWLrCv0woBVDN-El`)
  - `EP001_ROUGH_CUT_ART_HANDOFF.md` (`1pKjGbQaz0W804hEBlSo2kFHpEjxT2G4H`)
  - `prop_guard_radio_pink_tape.glb` (`16IdyN7oDyymabVFfOW-vA8OujWW2KkRg`)

## วิธีตรวจอัตโนมัติ
```bash
python3 episodes/EP001/art_production/verify_ep001_art.py
```
