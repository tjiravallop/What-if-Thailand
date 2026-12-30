# EP001 Production Art — Rough Cut Asset Handoff (02 อาร์ต → OneScene / 03 มูฟ)

- **ตอน:** EP001 หกโมงเย็นที่อโศก (`EP001_DIRECTION_V4.md`, 24 fps, 49 ช็อต `S01–S49`, 22 บีต, `F0–3239`)
- **Branch:** `wit/ep001/art-production` (ฐานตรวจสอบแล้ว `bf933d1`)
- **สิทธิ์ใช้งาน:** `internalOnly: true` ทุกรายการ (คงสถานะสิทธิ์เดิม ห้ามเผยแพร่ภายนอกก่อนผ่านตรวจสิทธิ์)
- **สถานะความพร้อม Rough Cut:** **ปิดรายการขาด P0/P1 ครบ 6/6 รายการ** — ทุกช็อต `S01–S49` มี Asset ID + Path จริงเรียกใช้ได้ทันที (`READY`: 35 ช็อต, `READY + P2 Placeholder`: 14 ช็อต, `MISSING P0/P1`: 0)

## 1. รายการปิดของขาด P0 / P1 (สร้างใหม่เฉพาะที่ขาดในคลัง)

| ลำดับ | Priority | Asset ID | Path ใช้งานจริง | ช็อตที่ใช้ | หมายเหตุ Continuity |
|---|---|---|---|---|---|
| 1 | P0 | `prop_guard_radio_pink_tape` | `episodes/EP001/art_production/props/prop_guard_radio_pink_tape/prop_guard_radio_pink_tape.glb` | S03, S10, S11, S13, S14, S29, S30, S32 | เทปชมพู `#E0488A`, มุมพับ 22° ด้านหน้าขวาล่าง (`+X`), ปุ่ม PTT `-X`, FrontSide CCW ล้วน |
| 2 | P0 | `sign_route_strip_e4_e5` | `episodes/EP001/art_production/signs/sign_route_strip_e4_e5_overhead.png` (+ `_6stations_green.png`, `_6stations_red.png`) | S04, S05, S21, S24, S35, S37, S40 | วางซ้ายไปขวา `E3→E10`: ทำให้ E5 อยู่ขวา E4 ใน S05/S21/S24 และขบวนเข้าอโศกวิ่งขวาไปซ้าย `E10→E5` ใน S35–40 ตรงกัน 100% |
| 3 | P0 | `sign_return_to_kheha_landing` | `episodes/EP001/art_production/signs/sign_return_to_kheha_landing_decal.png` (และ `episodes/EP001/art_production/signs/sign_return_to_kheha_landing.png`) | S20 | สไตล์เดียวกับ `bts_sign_khukhot_up.png`, **ไม่ใส่เลขทางออกที่ยังตรวจไม่ได้** |
| 4 | P0 | `asok_stairs_ep001_kit` | `episodes/EP001/art_production/sets/asok_stairs_ep001_kit.js` | S01, S02, S19, S20 | ต่อยอดพิกัด `6f07468` / `s19_21_stage.js` เดิมเป๊ะ (**คงตัดเสา `z=7.20`**) + ราวเปียก S01 (`setRailVibration`) + Skywalk S02 + ช่องแขวนป้ายจริง |
| 5 | P1 | `sign_e5_phromphong` | `episodes/EP001/art_production/signs/sign_e5_phromphong.png` (และ `episodes/EP001/art_production/signs/sign_e5_phromphong_decal.png`) | S25, S38, S41 | สไตล์เดียวกับ `bts_sign_e4_asok.png` (`E5 พร้อมพงษ์ / PHROM PHONG`) |
| 6 | P1 | `prop_phone_feed_screen` | `episodes/EP001/art_production/ui/phone_feed_1750_asok.png`, `episodes/EP001/art_production/ui/phone_feed_1750_asok_overlay.png`, `episodes/EP001/art_production/ui/phone_feed_1809_warning.png`, `episodes/EP001/art_production/ui/phone_feed_1733_clip_map.png` | S03, S04, S09–10, S13–14, S22–23, S27, S36, S38, S47 | UI ไทยไร้โลโก้แบรนด์จริง พร้อมสเปกวางบนหน้าจอ `phone_light.glb` (`localCenter [0.00175, 0.080, 0.0102]`) |

## 2. ล็อกความต่อเนื่อง (Continuity Locks — ห้ามเปลี่ยน)
- **G03 = `W05/T05`** (ล็อกตามมติเจมส์แทน `W16/T16`; ไม่แก้ `episodes/S01-story/r02/cast.csv` และไม่ย้าย `YUM`)
- **บัตรเทปเหลือง G03:** ใช้ของเดิม `creative/p3g/art/prop_g03_card_yellow_tape/prop_g03_card_yellow_tape.glb` (`#F2C92E`, พับ 28° ชี้ลงซ้าย `18×12 มม.`, จุดยึดกระดุมหน้าจริงเม็ดที่ 3 ที่ `F2940`)
- **แยกเทปชมพู vs เทปเหลืองขาด:** รปภ. (`05/05A`, `05/Z05`) ใช้ `prop_guard_radio_pink_tape` (`#E0488A`) เท่านั้น • G03 (`W05/T05`) ใช้ `prop_g03_card_yellow_tape` (`#F2C92E`) เท่านั้น
- **S14 → S47:** ใช้เรนเดอร์จริงของ S14 (`F736–742` + ค้าง `F742` 41f = 48f ตาม V4) ห้ามวาดแทน ห้ามกลับซ้ายขวา
- **ฝูงชน (`CAST-06`):** ห้ามใช้ตัวละครเสื้อเหลือง (`W01/W10/W14/29`) หรือ `W05` ซ้ำในเฟรมที่มี G03 และห้ามใช้ `T09/T10`

## 3. รายการ P2 Placeholder ที่ยอมรับได้ใน Rough Cut
1. `S06–S08`: ไม้ลูกชิ้นในมือผู้โดยสาร / ที่คีบลูกชิ้นแม่ค้า (ใช้รูปทรงพื้นฐานก่อน)
2. `S14`: เงา/รูปทรงนิ้วมือคนถ่ายบังขอบขวาที่ `F744`
3. `S16–S17`: ผ้าพันมือขวาของ `G02 (W08/T08)` + แอนิเมชันประตูแท็กซี่และช่วงล่างยุบ
4. `S18`, `S24`: กราฟิกเส้นทาง 2D Overlay (ทางถนนตันสีแดง / เส้นต่อวินมอเตอร์ไซค์จาก E5)
5. `S25`: บัตรโดยสาร BTS ในมือขวา `02/02A` (`85×54 มม.`)
6. `S32`, `S34`: ตะแกรงลำโพง PA บนเพดานขบวน + ห่วงจับแกว่ง (`physics_fx.js`)
7. `S02`, `S42`: ฝนฉากหน้าและหลังคากันสาดคิววิน (`pack_bkk_street.js` + `physics_fx.js`)

## 4. รายการส่งต่อเฉพาะช็อตให้ 03 มูฟ (Action Items)
- **S01 (`F0–35`):** มือขวาเปียกกำราวซ้าย `x=6.00` ที่ `[6.00, 0.27, 8.68]` แล้วหลุดตามแรงกระแทกคนสวนขึ้น
- **S03 & S11 (`F72–119`, `F540–599`):** คิววิทยุหลุดจากเอวซ้าย `05/Z05` ตกขอบประตูแล้วหมุนหงายเทปชมพูมุมพับ 22°
- **S14 (`F708–767`):** จัด 3 คน (`G01` ขวา, `G02` กลางมือยังไม่พัน, `G03 W05/T05` ซ้าย) อ่านเทปเหลืองชัด `F724–743` ก่อนนิ้วบัง `F744` เพื่อเก็บ `F742` จริง
- **S19–S21 (`F1032–1223`):** คงเส้นทาง `6dbbac8/d705c87` + เพิ่มคิว V4 ใน S20 ให้ `W05/T05` แตะต้นแขนขวาแวบเดียวกลางภาพขณะหันกลับไปป้ายเคหะ
- **S29–S30 (`F1728–1871`):** `05/05A` กดปุ่ม PTT ด้าน `-X` ด้วยนิ้วโป้งโดยไม่บังมุมพับเทปชมพูด้าน `+X`
- **S45–S46 (`F2892–3023`):** `W05/T05` มือซ้ายยก `F2904` แตะต้นแขนขวา `F2922` ผ้าตึง `F2926` คลิปกระทบกระดุมหน้าเม็ดที่ 3 จริง `F2940`; S46 แกว่งแล้วนิ่ง ≥18f ใกล้ `X45% Y48%`
- **S48–S49 (`F3072–3239`):** `W05/T05` เริ่มหันคาง `F3132` แล้วหยุดกึก `F3227–3238` ขอบเสาเฉือนแนวดวงตา ตัดดำ `F3239`

## 5. ตารางสรุปรายช็อตครบ 49 ช็อต (`S01–S49`)
*(รายละเอียดเต็มระดับ Path + Socket อยู่ใน `ep001_shot_asset_manifest.json`)*

| Shot | Frames | Prio | Status | Cast | Key Props / Signs / Sets |
|---|---|---|---|---|---|
| S01 | F0–35 | P0 | READY | 01/01A, 13/13A | `asok_stairs_ep001_kit` |
| S02 | F36–71 | P0 | READY+P2 | 01/01A, 13/13A | `asok_stairs_ep001_kit`, `bts_sign_e4_asok` |
| S03 | F72–119 | P0 | READY | 05/Z05 | `bts_stage_p3`, `prop_guard_radio_pink_tape`, `phone_feed_1750_asok_overlay` |
| S04 | F120–179 | P0 | READY | 02/02A | `bts_stage_p3`, `phone_light`, `phone_feed_1750_asok`, `sign_route_strip_e4_e5_overhead` |
| S05 | F180–215 | P0 | READY | 02/02A | `bts_stage_p3`, `sign_route_strip_e4_e5_overhead` |
| S06 | F216–287 | P1 | READY+P2 | 01/01A, 08/08A | `pack_bkk_street`, `thai_grill_skewer_cart`, `t19_side_bus_bmta_cream_red`, `bkk_sign_sukhumvit_rd` |
| S07 | F288–359 | P1 | READY+P2 | 01/01A, 08/08A | `pack_bkk_street`, `thai_grill_skewer_cart`, `t19_side_bus_bmta_cream_red`, `bkk_sign_sukhumvit_rd` |
| S08 | F360–419 | P1 | READY+P2 | 08/08A | `pack_bkk_street`, `thai_grill_skewer_cart`, `bkk_sign_asok_intersection` |
| S09 | F420–479 | P1 | READY | 01/01A, 13/13A | `bts_stage_p3`, `bts_sign_e4_asok`, `bts_sign_mind_the_gap` |
| S10 | F480–539 | P0 | READY | 05/Z05, 01/01A | `bts_stage_p3`, `prop_guard_radio_pink_tape`, `phone_feed_1750_asok_overlay` |
| S11 | F540–599 | P0 | READY | 05/Z05 | `bts_stage_p3`, `prop_guard_radio_pink_tape`, `bts_sign_mind_the_gap` |
| S12 | F600–647 | P1 | READY | 02/02A | `bts_stage_p3`, `phone_light` |
| S13 | F648–707 | P0 | READY | 03/03A, 05/Z05 | `bts_stage_p3`, `prop_guard_radio_pink_tape`, `phone_feed_1750_asok_overlay` |
| S14 | F708–767 | P0 | READY+P2 | 26/26A, W08/T08, W05/T05, 05/Z05, 03/03A | `bts_stage_p3`, `prop_g03_card_yellow_tape`, `prop_guard_radio_pink_tape`, `bts_sign_e4_asok`, `phone_feed_1750_asok_overlay` |
| S15 | F768–827 | P1 | READY | 01/01A, 13/13A | `pack_bkk_street`, `t19_front_bus_bmta_cream_red`, `t19_side_taxi_green_yellow`, `bkk_sign_asok_intersection` |
| S16 | F828–875 | P1 | READY+P2 | 26/26A, W08/T08 | `pack_bkk_street`, `t19_side_taxi_green_yellow` |
| S17 | F876–935 | P1 | READY+P2 | W08/T08 | `pack_bkk_street`, `t19_side_taxi_green_yellow`, `t19_side_taxi_pink` |
| S18 | F936–1031 | P1 | READY+P2 | — | `pack_bkk_street`, `topdown_bus_bmta_cream_red`, `topdown_taxi_green_yellow` |
| S19 | F1032–1103 | P0 | READY | W05/T05, 01/01A, 13/13A | `asok_stairs_ep001_kit`, `prop_g03_card_yellow_tape` |
| S20 | F1104–1163 | P0 | READY | W05/T05, 01/01A | `asok_stairs_ep001_kit`, `prop_g03_card_yellow_tape`, `sign_return_to_kheha_landing_decal` |
| S21 | F1164–1223 | P0 | READY | W05/T05 | `bts_stage_p3`, `prop_g03_card_yellow_tape`, `bts_sign_e4_asok`, `sign_route_strip_e4_e5_overhead` |
| S22 | F1224–1295 | P1 | READY | 02/02A | `bts_stage_p3`, `phone_light`, `phone_feed_1809_warning`, `bts_sign_e6_thonglo` |
| S23 | F1296–1367 | P1 | READY | 02/02A | `phone_feed_1809_warning` |
| S24 | F1368–1463 | P0 | READY+P2 | — | `sign_route_strip_e4_e5_6stations_green` |
| S25 | F1464–1523 | P1 | READY+P2 | 02/02A | `bts_stage_p3`, `bts_fare_gate_unit`, `sign_e5_phromphong` |
| S26 | F1524–1583 | P1 | READY | 02/02A, 01/01A | `pack_bkk_street`, `t19_side_scooter_red`, `sign_e5_phromphong` |
| S27 | F1584–1655 | P1 | READY | 02/02A | `pack_bkk_street`, `phone_light`, `phone_feed_1750_asok` |
| S28 | F1656–1727 | P1 | READY | 02/02A | `pack_bkk_street`, `phone_light` |
| S29 | F1728–1799 | P0 | READY+P2 | 05/05A, 01/01A | `bts_stage_p3`, `prop_guard_radio_pink_tape` |
| S30 | F1800–1871 | P0 | READY | 05/05A | `bts_stage_p3`, `prop_guard_radio_pink_tape` |
| S31 | F1872–1943 | P1 | READY | 02/02A | `pack_bkk_street`, `phone_light` |
| S32 | F1944–1991 | P1 | READY+P2 | 05/05A, 13/13A | `bts_stage_p3`, `prop_guard_radio_pink_tape` |
| S33 | F1992–2015 | P1 | READY | 02/02A | `pack_bkk_street`, `phone_light` |
| S34 | F2016–2111 | P1 | READY+P2 | — | `bts_stage_p3` |
| S35 | F2112–2183 | P0 | READY | — | `sign_route_strip_e4_e5_6stations_red`, `bts_sign_e10_bangchak` |
| S36 | F2184–2267 | P0 | READY | 02/02A | `pack_bkk_street`, `phone_light`, `phone_feed_1733_clip_map`, `bts_sign_e9_onnut` |
| S37 | F2268–2351 | P0 | READY | — | `sign_route_strip_e4_e5_6stations_red`, `bts_sign_e7_ekkamai` |
| S38 | F2352–2447 | P0 | READY | 02/02A, 01/01A, 13/13A | `pack_bkk_street`, `phone_light`, `sign_e5_phromphong`, `phone_feed_1733_clip_map` |
| S39 | F2448–2543 | P1 | READY | 02/02A | `pack_bkk_street`, `sign_e5_phromphong` |
| S40 | F2544–2615 | P0 | READY | — | `sign_route_strip_e4_e5_6stations_green`, `sign_route_strip_e4_e5_6stations_red` |
| S41 | F2616–2711 | P0 | READY | W05/T05, 01/01A, 13/13A | `pack_bkk_street`, `bts_fare_gate_unit`, `prop_g03_card_yellow_tape`, `sign_e5_phromphong` |
| S42 | F2712–2759 | P1 | READY+P2 | 07/07A, 02/02A, W05/T05, 01/01A | `pack_bkk_street`, `t19_side_scooter_red`, `t19_side_scooter_delivery`, `bkk_sign_sukhumvit_rd` |
| S43 | F2760–2831 | P1 | READY | 02/02A, W05/T05, 01/01A | `pack_bkk_street`, `prop_g03_card_yellow_tape` |
| S44 | F2832–2891 | P1 | READY | 02/02A, W05/T05 | `pack_bkk_street` |
| S45 | F2892–2951 | P0 | READY | W05/T05, 01/01A | `pack_bkk_street`, `prop_g03_card_yellow_tape` |
| S46 | F2952–3023 | P0 | READY | W05/T05 | `pack_bkk_street`, `prop_g03_card_yellow_tape` |
| S47 | F3024–3071 | P0 | READY | 26/26A, W08/T08, W05/T05 | `bts_stage_p3`, `prop_g03_card_yellow_tape`, `phone_feed_1750_asok_overlay` |
| S48 | F3072–3191 | P0 | READY | W05/T05, 02/02A | `pack_bkk_street`, `prop_g03_card_yellow_tape` |
| S49 | F3192–3239 | P0 | READY | W05/T05 | `pack_bkk_street`, `prop_g03_card_yellow_tape` |
