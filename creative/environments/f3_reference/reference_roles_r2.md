# F3 Asset Factory Phase B R2 — Reference Role Separation & Rights Check

ขอบเขต: `creative/environments/f3_reference/` บน branch `wit/assets/f3-reference` (ฐาน `work @ 27b1209`)  
สถานะสิทธิ์: **Project Owner (00 ต้น) ยืนยันสิทธิ์แล้วเมื่อ 2026-12-21** สำหรับ `t19_side_sedan_maroon.png` และ `T25/near.png` และสลับใน `references.csv`, `assets.csv`, `smoke.csv` แล้ว (ฝั่ง `production/asset_factory/rights.smoke.example.json` ให้ 05 อัปเดตตอนรันคิว)

## 1. แยกบทบาท Style Reference vs Object Reference (6 โจทย์ Smoke)

เพื่อลด Content Leakage จากภาพอ้างอิงเดิม (เช่น ป้ายแท็กซี่หลังคารถ, ทรงเก้าอี้, ประตูม้วนปิดเต็มเฟรม) ใน Phase B R2 กำหนดบทบาทแยกชัดเจนระหว่าง **Style Reference** (คุมเส้นหมึก คู่สี และระนาบแสงเงาเท่านั้น) กับ **Object Reference** (คุมรูปทรงวัตถุและสัดส่วนเท่านั้น)

| asset_id | category | Reference ปัจจุบัน | บทบาท | ความขัดแย้ง / Leakage ที่พบใน R1 | สถานะ R2 |
|---|---|---|---|---|---|
| `F3_SOI` | `FAR` | `creative/environments/handoff/T30/far.png` | **Style Ref** | R1 พบกุญแจทองลอยจาก Global Prompt `"amber key from upper left"` | คงไฟล์เดิม แก้ `preset.json` เป็น `"warm amber illumination from upper left"` |
| `F3_HOME` | `FAR` | `creative/environments/handoff/T28/far.png` | **Style Ref** | R1 พบกุญแจทองลอยจาก Global Prompt | คงไฟล์เดิม แก้ `preset.json` และเติม `negative_by_asset.F3_HOME` |
| `F3_BTS` | `FAR` | `creative/environments/handoff/T25/far.png` | **Style Ref** | R1 description มี `motorcycle queue bay` ทำให้ SDXL เติมคนขี่มอเตอร์ไซค์ | คงไฟล์เดิม ลบ `motorcycle queue bay` และเติม `negative_by_asset.F3_BTS` |
| `F3_SEDAN` | `PROPS` | `creative/environments/handoff/props_library/T19_HighAngle_Side/t19_side_sedan_maroon.png` | **Style + Sedan Silhouette Ref** | เดิมใช้ `t19_side_taxi_blue.png` มีป้ายแท็กซี่หลังคา | **สลับแล้ว (ยืนยันสิทธิ์ 2026-12-21)** ใช้ `t19_side_sedan_maroon.png` ไม่มีป้ายหลังคา |
| `F3_RACK` | `PROPS` | `creative/environments/handoff/props_library/EP002_Furniture_Props/furn_pajim_wood_chair.png` | **Style Ref เท่านั้น (weight ต่ำ)** | เป็นเก้าอี้ไม้ ทำให้เกิด Leakage กลายเป็นเก้าอี้แทนชั้นรองเท้า 3 ชั้นเปล่า | คง path เดิมใน CSV เพื่อให้ `check.py` ผ่าน แต่ห้ามใช้เป็น Object Ref |
| `F3_SOI_NEAR` | `NEAR` | `creative/environments/handoff/T25/near.png` | **Style + Left-Edge Layout Ref** | เดิมใช้ `T34/near.png` เป็นประตูม้วนเหล็กปิดเต็มเฟรมพร้อมแม่กุญแจ | **สลับแล้ว (ยืนยันสิทธิ์ 2026-12-21)** ใช้ `T25/near.png` ร่วมกับ `layouts/F3_SOI_NEAR_mask.svg` |

## 2. รายการยืนยันสิทธิ์ / Consent

1. **`creative/environments/handoff/props_library/T19_HighAngle_Side/t19_side_sedan_maroon.png`** — **ยืนยันแล้ว (2026-12-21)**
   - SHA-256: `f9407b61554bbbd90d8062b54a690dcdae83794353766827187aae0618794c6a`
   - อัปเดตใน `references.csv`, `assets.csv`, `smoke.csv` แล้ว
2. **`creative/environments/handoff/T25/near.png`** — **ยืนยันแล้ว (2026-12-21)**
   - SHA-256: `ef6a0769a18bbb835c4ebc215089fcf471b0fab166941050eefb576b9511612a`
   - อัปเดตใน `assets.csv`, `smoke.csv` แล้ว (มีใน `references.csv` เดิม)
3. **`F3_RACK` — Neutral Style Swatch หรือ Shoe-rack Object Reference ใหม่**
   - ยังไม่มีไฟล์ชั้นวางรองเท้า 3 ชั้นเปล่าใน `props_library/`
   - ห้ามใช้ `furn_pajim_wood_chair.png` เป็น Object Ref; ให้ป้อนเฉพาะ Style Ref weight ต่ำมากพร้อมบังคับด้วย `negative_by_asset.F3_RACK`

## 3. Holdout Guard

ห้ามนำไฟล์ holdout จาก `lora.csv` มาป้อนเป็น Reference หรือ input ในคิวทดลองเด็ดขาด:
- `T19/far.png`
- `T27/far.png`
- `T21/far.png`
- `prop_h01_wheelchair.png`
- `t19_front_ambulance_rescue.png`
- `passenger.webp`

## 4. Filled Mask สำหรับ `F3_SOI_NEAR`

- ไฟล์ต้นฉบับ (คงเดิมไม่แก้): `creative/environments/f3_reference/layouts/F3_SOI_NEAR.svg`
- ไฟล์ Filled Mask ใหม่: `creative/environments/f3_reference/layouts/F3_SOI_NEAR_mask.svg` (`fill="#fff" stroke="none"` ใช้ path เดียวกับต้นฉบับสำหรับเป็น Binary Mask แยกจากเส้นขอบ)

## 5. ส่งต่อให้ 05 (คิว) — จุดเชื่อมฝั่ง `production/asset_factory/`

รอบนี้ไม่ได้แก้ไฟล์นอก `creative/environments/f3_reference/` เพื่อให้ 05 ปรับฝั่ง runner/workflow ต่อได้ตรงจุด:
- ประกอบ Prompt จาก `preset.json` โดยแยกอ่าน `style`, `lighting`, `layers[category]` (คง `positive` เดิมไว้เป็น fallback ที่อัปเดตคำแล้ว)
- ต่อท้าย `negative` ด้วย `negative_by_category[category]` และ `negative_by_asset[asset_id]` (ถ้ามีคีย์)
- พิจารณาผูก `layouts/F3_SOI_NEAR_mask.svg` เข้ากับ Mask/ControlNet ของ `F3_SOI_NEAR` และบันทึกภาพ `raw_pre_cut.png` ก่อนตัด alpha เพื่อตรวจกรณี `coverage == 0.0`
- หลังเจ้าของยืนยันสิทธิ์ข้อ 2 จึงค่อยสลับค่า `reference` ใน `assets.csv`/`smoke.csv` และอัปเดต `references.csv` + `rights.smoke.example.json`
