# F3 Asset Factory Phase B R2 — Reference Role Separation & Rights Check

ขอบเขต: `creative/environments/f3_reference/` บน branch `wit/assets/f3-reference` (ฐาน `work @ 27b1209`)  
สถานะสิทธิ์: **ห้ามอนุมัติสิทธิ์เอง** — ไฟล์อ้างอิงที่เสนอเปลี่ยนหรือขยายขอบเขต smoke ด้านล่างนี้ต้องรอ **00 (ต้น) / เจ้าของโปรเจกต์** ยืนยันก่อนนำเข้า `references.csv` และ `rights.smoke.example.json`

## 1. แยกบทบาท Style Reference vs Object Reference (6 โจทย์ Smoke)

เพื่อลด Content Leakage จากภาพอ้างอิงเดิม (เช่น ป้ายแท็กซี่หลังคารถ, ทรงเก้าอี้, ประตูม้วนปิดเต็มเฟรม) ใน Phase B R2 กำหนดบทบาทแยกชัดเจนระหว่าง **Style Reference** (คุมเส้นหมึก คู่สี และระนาบแสงเงาเท่านั้น) กับ **Object Reference** (คุมรูปทรงวัตถุและสัดส่วนเท่านั้น)

| asset_id | category | Reference ปัจจุบัน (คงตาม Consent เดิม) | บทบาทที่ควรใช้ | ความขัดแย้ง / Leakage ที่พบใน R1 | ข้อเสนอ R2 (รอเจ้าของยืนยันสิทธิ์ก่อนสลับ) |
|---|---|---|---|---|---|
| `F3_SOI` | `FAR` | `creative/environments/handoff/T30/far.png` | **Style Ref** (และ Layout hint เบาๆ) | โครงฉากสอดคล้อง แต่ R1 พบกุญแจทองลอยจาก Global Prompt `"amber key from upper left"` | คงไฟล์เดิมได้ หลังแก้ `preset.json` เป็น `"warm amber illumination from upper left"` |
| `F3_HOME` | `FAR` | `creative/environments/handoff/T28/far.png` | **Style Ref** | โครงฉากสอดคล้อง แต่ R1 พบกุญแจทองลอยจาก Global Prompt | คงไฟล์เดิมได้ หลังแก้ `preset.json` และเติม `negative_by_asset.F3_HOME` |
| `F3_BTS` | `FAR` | `creative/environments/handoff/T25/far.png` | **Style Ref** | R1 description มี `motorcycle queue bay` ทำให้ SDXL เติมคนขี่มอเตอร์ไซค์ | คงไฟล์เดิมได้ หลังลบ `motorcycle queue bay` ใน `assets.csv`/`smoke.csv` และเติม `negative_by_asset.F3_BTS` |
| `F3_SEDAN` | `PROPS` | `creative/environments/handoff/props_library/T19_HighAngle_Side/t19_side_taxi_blue.png` | **Object Ref ขัดแย้ง** | เป็นรถแท็กซี่ที่มีป้ายหลังคา (roof sign) ทำให้ HiDream รั่วเป็นไอคอนคล้ายดวงอาทิตย์บนหลังคา | เสนอเปลี่ยน Object/Style Ref เป็น `t19_side_sedan_maroon.png` (รถเก๋งไม่มีป้ายหลังคา) — **รอการยืนยันสิทธิ์** |
| `F3_RACK` | `PROPS` | `creative/environments/handoff/props_library/EP002_Furniture_Props/furn_pajim_wood_chair.png` | **Object Ref ขัดแย้ง** | เป็นเก้าอี้ไม้ ทำให้เกิด Leakage กลายเป็นเก้าอี้แทนชั้นรองเท้า 3 ชั้นเปล่า | ไม่ควรใช้เป็น Object Ref — เสนอใช้ neutral style-only swatch หรือจัดหา Object Ref ชั้นวางรองเท้าเปล่าใหม่ — **รอการยืนยันสิทธิ์** |
| `F3_SOI_NEAR` | `NEAR` | `creative/environments/handoff/T34/near.png` | **Object Ref ขัดแย้ง** | เป็นประตูม้วนเหล็กปิดเต็มเฟรมพร้อมแม่กุญแจ ขัดกับโจทย์กันสาด/ท่อน้ำด้านซ้ายที่เปิดกลางภาพ | เสนอเปลี่ยนไปใช้ `T25/near.png` (ขอบบังซ้ายแนวตั้ง เปิดกลาง โปร่งใส) ร่วมกับ `layouts/F3_SOI_NEAR_mask.svg` — **รอเพิ่ม consent ใน smoke** |

## 2. รายการที่ต้องยืนยันสิทธิ์ / Consent เพิ่มเติม (ยังไม่อนุมัติเอง)

1. **`creative/environments/handoff/props_library/T19_HighAngle_Side/t19_side_sedan_maroon.png`**
   - SHA-256: `f9407b61554bbbd90d8062b54a690dcdae83794353766827187aae0618794c6a`
   - สถานะ: ยังไม่อยู่ใน `references.csv` และ `rights.smoke.example.json`
   - เหตุผล: รถเก๋งด้านข้างไม่มีป้ายแท็กซี่หลังคา ใช้ลด Leakage ของ `F3_SEDAN`
2. **`creative/environments/handoff/T25/near.png`**
   - SHA-256: `ef6a0769a18bbb835c4ebc215089fcf471b0fab166941050eefb576b9511612a`
   - สถานะ: มีอยู่ใน `references.csv` แล้วในบทบาท `SUPPORT / INTERNAL_STYLE_ONLY` แต่ยังไม่อยู่ใน `rights.smoke.example.json`
   - เหตุผล: ขอบบังซ้ายแนวตั้งพร้อมพื้นที่กลางเปิดโล่ง เหมาะสำหรับ `F3_SOI_NEAR` มากกว่า `T34/near.png`
3. **`F3_RACK` — Neutral Style Swatch หรือ Shoe-rack Object Reference ใหม่**
   - สถานะ: ยังไม่มีไฟล์ชั้นวางรองเท้า 3 ชั้นเปล่าใน `props_library/`
   - ข้อเสนอ: ห้ามใช้ `furn_pajim_wood_chair.png` เป็น Object Ref; หากยังไม่มีไฟล์ใหม่ให้ป้อนเฉพาะ Style Ref (swatch สี/เส้น หรือ weight ต่ำมาก) พร้อมบังคับด้วย `negative_by_asset.F3_RACK`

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
