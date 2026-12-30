# EP001 V5.1 Production Art — Asset Manifest & Handoff (02 อาร์ต → OneScene / 03 มูฟ)

- **บทและ Shot List อ้างอิง:** `wit/ep001/production-shotlist @ 47b18b5` (`EP001_V5_1.json`, `24 fps`, `49` ช็อต `S01–S49`, `F0–3239`)
- **Branch Production Art:** `wit/ep001/art-production` (base `bf933d1`)
- **สิทธิ์ใช้งาน:** `internalOnly: true` ทุกรายการ (ไม่แก้บท ไม่แก้ `cast.csv` ไม่แก้ Engine ไม่ย้าย `YUM`)
- **ความพร้อมผลิต:** ปิดของขาด P0/P1 ครบ **7/7 รายการ** (`READY`: **35** ช็อต, `READY + P2 Placeholder`: **14** ช็อต, `MISSING P0/P1`: **0**)

## 1. รายการอัปเดตสำคัญจากการเทียบ V5.1 (`47b18b5`)
1. **G01 ลุงเสื้อส้ม (`26/26A`) รวมบทเป็นคนเดียวครบสาย (`S01`, `S02`, `S12`, `S13`, `S14`, `S16`)** — โดน 05/Z05 คว้าแขนซ้ายใน S13 (`F684–695` ซึ่งใช้ครอปซ้ำใน S02) แล้วเดินกุมแขนซ้ายออกขวาใน S16
2. **S40 ผังเปิดประตู 6/6 (`sign_route_strip_e4_e5_6stations_doors.png`)** — เปลี่ยนจากสีแดงเตือนเป็น **สีผัง BTS สุขุมวิทปกติ + ไอคอนประตูแยกออก 6 จุด (`E10→E5`)** ตามคำสั่ง V5.1 (`ไม่สื่อว่ายืนยันผู้ติดเชื้อ`), `E4 อโศก` สีเทานอกวงนับ (ลบไฟล์สีแดงเก่าออกแล้วกันหยิบผิด)
3. **S20 ป้ายคู่บนชานพัก (`sign_return_to_kheha_landing` + `sign_exit_street_landing` ใหม่)** — เพิ่มป้าย `← ทางลงถนน / STREET EXIT` ติดตั้งใน `asok_stairs_ep001_kit.js` ที่ `[4.08, 0.55, 11.42]` ให้กล้องเห็นป้ายเคหะและทางลงถนนพร้อมกันก่อน G03 หมุนไหล่ (คงกติกาไม่ใส่เลขทางออกเดา)
4. **หน้าจอมือถือ V5.1 (`ui/phone_feed_*.png`)** — อัปเดต S01/S03 ใส่ป้าย `ถ่าย 17:50 • อโศก`, `เหตุการณ์สมมติ` และชื่อช่อง `@bkk_commuter_live` เหนือขอบประตู; อัปเดต S23 เป็นข้อความตรงบท **`"อย่าไปอโศกนะ ลงพร้อมพงษ์เลย!"`** + `18.4K แชร์`; ปรับ S36 ผังบนมือถือเป็นโทนประตูเปิดสีปกติตรงกับ S35–40
5. **S11 สายวิทยุ:** ระบุชัดว่าเป็น `wrist_strap_anchor` ของวิทยุ รปภ. ไม่ใช่สายบัตรเทปเหลือง G03

## 2. แนวทางใช้เงาเทา (Grey Silhouette) สำหรับฝูงชนพื้นหลัง — ทำได้ด้วยระบบเดิมทันที
- **สรุป:** **ทำได้โดยไม่ต้องแก้ Engine และไม่ต้องเปิด Crowd Library ใหม่**
- **กลไกเดิมที่มีอยู่แล้ว:** `bindActor()` ใน `.agents/skills/wit-stage-onescene/engine/toon_3d_core.js` คืนค่า `{ mesh, mat }` ที่เป็น `THREE.MeshBasicMaterial` และรองรับ `type: 'cutout'` อยู่แล้ว → แค่สั่ง `actor.mat.color.set('#566373')` ร่วมกับ linear fog บนตัวประกอบพื้นหลัง (`01/01A`, `13/13A`, `03/03A`) จะได้เงาเทาเคลื่อนไหวทันที
- **กติกาแยกชั้น:** ตัวละครหลักทั้งหมด (`TON`, `G01`, `G02`, `G03`, `05/05A`, `05/Z05`, `VENDOR`, `WIN`) และตัวประกอบแถวหน้าที่มีการสัมผัส/ชนต้องใช้ **สีจริงเต็มรูปแบบ** • ใช้เงาเทาเฉพาะแถวกลาง/พื้นหลังในช็อตฝูงชนหนาแน่น 12 ช็อต: **S01, S09, S15, S16, S18, S19, S26, S28, S32, S38, S41, S42**

## 3. รายการของที่ปิดครบ (P0 / P1 — 7 รายการ)
| # | Prio | Asset ID | Path ใช้งานจริง | ช็อตที่ใช้ |
|---|---|---|---|---|
| 1 | P0 | `prop_guard_radio_pink_tape` | `episodes/EP001/art_production/props/prop_guard_radio_pink_tape/prop_guard_radio_pink_tape.glb` | S01–03, S10–11, S13–14, S29–30, S32 |
| 2 | P0 | `sign_route_strip_e4_e5` | `episodes/EP001/art_production/signs/sign_route_strip_e4_e5_overhead.png`, `_6stations_green.png`, `_6stations_doors.png` | S04–05, S21, S24, S35, S37, S40 |
| 3 | P0 | `sign_return_to_kheha_landing` | `episodes/EP001/art_production/signs/sign_return_to_kheha_landing_decal.png` (และ `episodes/EP001/art_production/signs/sign_return_to_kheha_landing.png`) | S20 |
| 4 | P0 | `asok_stairs_ep001_kit` | `episodes/EP001/art_production/sets/asok_stairs_ep001_kit.js` | S01, S19, S20 |
| 5 | P0 | `sign_exit_street_landing` *(ใหม่ V5.1)* | `episodes/EP001/art_production/signs/sign_exit_street_landing_decal.png` (และ `episodes/EP001/art_production/signs/sign_exit_street_landing.png`) | S20 |
| 6 | P1 | `sign_e5_phromphong` | `episodes/EP001/art_production/signs/sign_e5_phromphong.png` (และ `episodes/EP001/art_production/signs/sign_e5_phromphong_decal.png`) | S25–26, S38–39, S41 |
| 7 | P1 | `prop_phone_feed_screen` | `episodes/EP001/art_production/ui/phone_feed_1750_asok.png`, `_overlay.png`, `episodes/EP001/art_production/ui/phone_feed_1809_warning.png`, `episodes/EP001/art_production/ui/phone_feed_1733_clip_map.png` | S01–04, S09–10, S12–14, S22–23, S27, S36, S38, S47 |

## 4. ล็อกความต่อเนื่องครบ 7 หมวด
- **ตัวละครและเครื่องแต่งกาย:** `TON=02/02A`, `G03=W05/T05`, `G01=26/26A` (ลุงเสื้อส้ม), `G02=W08/T08` (มือขวาพันผ้าหลัง S14), `รปภ.=05/05A` (17:33) → `05/Z05` (17:50), `แม่ค้า=08/08A`, `วิน=07/07A` • ห้ามใช้ `W16/T16`, `T09/T10` และห้ามตัวประกอบเสื้อเหลืองในเฟรม G03
- **บัตรเทปเหลือง G03:** `creative/p3g/art/prop_g03_card_yellow_tape/prop_g03_card_yellow_tape.glb` (`#F2C92E`, พับ 28° ชี้ลงซ้าย `18×12 มม.`, กระดุมหน้าจริงเม็ดที่ 3 `F2940`, S47 ใช้ S14 จริง `F736–742` + ค้าง `F742` 41f ห้ามกลับด้าน)
- **วิทยุเทปชมพู รปภ.:** `prop_guard_radio_pink_tape.glb` (`#E0488A`, พับ 22° ขวาล่าง `+X`, PTT `-X`, สายคล้องข้อมือ S11) แยกขาดจากเทปเหลือง G03
- **ป้ายสถานี/เส้นทาง:** ซ้ายไปขวา `E3→E10` (`E5` ขวา `E4` ใน S05/S21/S24 และขบวนเข้าอโศกวิ่งขวาไปซ้าย `E10→E5` ใน S35–40); S20 เห็นทั้งป้ายเคหะและทางลงถนนโดยไม่มีเลขทางออกเดา
- **โทรศัพท์และหน้าจอ:** ใช้ `phone_light.glb` + ชุดจอฟีด 4 ไฟล์ไร้แบรนด์จริง ตรงคำพูดและเวลา V5.1 ทุกช็อต

## 5. ตารางสรุปรายช็อตครบ 49 ช็อต (`EP001 V5.1 · S01–S49`)
*(Path ระดับไฟล์ + Attachment Socket + คิวส่ง `03 มูฟ` ครบถ้วนอยู่ใน `ep001_shot_asset_manifest.json`)*

| Shot | Frames | Prio | Status | Crowd Mode | Cast | Key Assets |
|---|---|---|---|---|---|---|
| S01 | F0–35 | P0 | READY+P2 | Grey-BG | 26/26A, 05/Z05, 01/01A, 13/13A | `asok_stairs_ep001_kit`, `prop_guard_radio_pink_tape`, `phone_feed_1750_asok_overlay`, `bts_sign_e4_asok` |
| S02 | F36–71 | P0 | READY | — | 26/26A, 05/Z05, 02/02A | `bts_stage_p3`, `prop_guard_radio_pink_tape`, `phone_light`, `phone_feed_1750_asok_overlay` |
| S03 | F72–119 | P0 | READY | — | 05/Z05 | `bts_stage_p3`, `prop_guard_radio_pink_tape`, `phone_feed_1750_asok_overlay` |
| S04 | F120–179 | P0 | READY | — | 02/02A | `bts_stage_p3`, `phone_light`, `phone_feed_1750_asok`, `sign_route_strip_e4_e5_overhead` |
| S05 | F180–215 | P0 | READY | — | 02/02A | `bts_stage_p3`, `sign_route_strip_e4_e5_overhead` |
| S06 | F216–287 | P1 | READY+P2 | Hero | 01/01A, 08/08A | `pack_bkk_street`, `thai_grill_skewer_cart`, `t19_side_bus_bmta_cream_red`, `bkk_sign_sukhumvit_rd` |
| S07 | F288–359 | P1 | READY+P2 | Hero | 01/01A, 08/08A | `pack_bkk_street`, `thai_grill_skewer_cart`, `t19_side_bus_bmta_cream_red`, `bkk_sign_sukhumvit_rd` |
| S08 | F360–419 | P1 | READY+P2 | Hero | 08/08A | `pack_bkk_street`, `thai_grill_skewer_cart`, `bkk_sign_asok_intersection` |
| S09 | F420–479 | P1 | READY | Grey-BG | 01/01A, 13/13A, 03/03A | `bts_stage_p3`, `bts_sign_e4_asok`, `bts_sign_mind_the_gap` |
| S10 | F480–539 | P0 | READY | Hero | 05/Z05, 01/01A | `bts_stage_p3`, `prop_guard_radio_pink_tape`, `phone_feed_1750_asok_overlay` |
| S11 | F540–599 | P0 | READY | — | 05/Z05 | `bts_stage_p3`, `prop_guard_radio_pink_tape`, `bts_sign_mind_the_gap` |
| S12 | F600–647 | P1 | READY | — | 02/02A, 26/26A | `bts_stage_p3`, `phone_light`, `phone_feed_1750_asok` |
| S13 | F648–707 | P0 | READY | — | 26/26A, 05/Z05 | `bts_stage_p3`, `prop_guard_radio_pink_tape`, `phone_feed_1750_asok_overlay` |
| S14 | F708–767 | P0 | READY+P2 | Hero | 26/26A, W08/T08, W05/T05, 05/Z05 | `bts_stage_p3`, `prop_g03_card_yellow_tape`, `prop_guard_radio_pink_tape`, `bts_sign_e4_asok`, `phone_feed_1750_asok_overlay` |
| S15 | F768–827 | P1 | READY | Grey-BG | 01/01A, 13/13A, 03/03A | `pack_bkk_street`, `t19_front_bus_bmta_cream_red`, `t19_side_taxi_green_yellow`, `bkk_sign_asok_intersection` |
| S16 | F828–875 | P1 | READY+P2 | Grey-BG | 26/26A, W08/T08, 01/01A, 13/13A | `pack_bkk_street`, `t19_side_taxi_green_yellow` |
| S17 | F876–935 | P1 | READY+P2 | — | W08/T08 | `pack_bkk_street`, `t19_side_taxi_green_yellow`, `t19_side_taxi_pink` |
| S18 | F936–1031 | P1 | READY+P2 | Grey-BG | 01/01A, 13/13A | `pack_bkk_street`, `topdown_bus_bmta_cream_red`, `topdown_taxi_green_yellow` |
| S19 | F1032–1103 | P0 | READY | Grey-BG | W05/T05, 01/01A, 13/13A, 03/03A | `asok_stairs_ep001_kit`, `prop_g03_card_yellow_tape` |
| S20 | F1104–1163 | P0 | READY | Hero | W05/T05, 01/01A | `asok_stairs_ep001_kit`, `prop_g03_card_yellow_tape`, `sign_return_to_kheha_landing_decal`, `sign_exit_street_landing_decal` |
| S21 | F1164–1223 | P0 | READY | — | W05/T05 | `bts_stage_p3`, `prop_g03_card_yellow_tape`, `bts_sign_e4_asok`, `sign_route_strip_e4_e5_overhead` |
| S22 | F1224–1295 | P1 | READY | — | 02/02A | `bts_stage_p3`, `phone_light`, `phone_feed_1809_warning`, `bts_sign_e6_thonglo` |
| S23 | F1296–1367 | P1 | READY | — | 02/02A | `phone_feed_1809_warning` |
| S24 | F1368–1463 | P0 | READY+P2 | — | — | `sign_route_strip_e4_e5_6stations_green` |
| S25 | F1464–1523 | P1 | READY+P2 | — | 02/02A | `bts_stage_p3`, `bts_fare_gate_unit`, `sign_e5_phromphong` |
| S26 | F1524–1583 | P1 | READY | Grey-BG | 02/02A, 01/01A | `pack_bkk_street`, `t19_side_scooter_red`, `sign_e5_phromphong` |
| S27 | F1584–1655 | P1 | READY | — | 02/02A | `pack_bkk_street`, `phone_light`, `phone_feed_1750_asok` |
| S28 | F1656–1727 | P1 | READY | Grey-BG | 02/02A, 01/01A | `pack_bkk_street`, `phone_light` |
| S29 | F1728–1799 | P0 | READY+P2 | Hero | 05/05A, 01/01A | `bts_stage_p3`, `prop_guard_radio_pink_tape` |
| S30 | F1800–1871 | P0 | READY | — | 05/05A | `bts_stage_p3`, `prop_guard_radio_pink_tape` |
| S31 | F1872–1943 | P1 | READY | — | 02/02A | `pack_bkk_street`, `phone_light` |
| S32 | F1944–1991 | P1 | READY+P2 | Grey-BG | 05/05A, 13/13A | `bts_stage_p3`, `prop_guard_radio_pink_tape` |
| S33 | F1992–2015 | P1 | READY | — | 02/02A | `pack_bkk_street`, `phone_light` |
| S34 | F2016–2111 | P1 | READY+P2 | — | — | `bts_stage_p3` |
| S35 | F2112–2183 | P0 | READY | — | — | `sign_route_strip_e4_e5_6stations_doors`, `bts_sign_e10_bangchak` |
| S36 | F2184–2267 | P0 | READY | — | 02/02A | `pack_bkk_street`, `phone_light`, `phone_feed_1733_clip_map`, `bts_sign_e9_onnut` |
| S37 | F2268–2351 | P0 | READY | — | — | `sign_route_strip_e4_e5_6stations_doors`, `bts_sign_e7_ekkamai` |
| S38 | F2352–2447 | P0 | READY | Grey-BG | 02/02A, 01/01A, 13/13A | `pack_bkk_street`, `phone_light`, `sign_e5_phromphong`, `phone_feed_1733_clip_map` |
| S39 | F2448–2543 | P1 | READY | — | 02/02A | `pack_bkk_street`, `sign_e5_phromphong` |
| S40 | F2544–2615 | P0 | READY | — | — | `sign_route_strip_e4_e5_6stations_green`, `sign_route_strip_e4_e5_6stations_doors` |
| S41 | F2616–2711 | P0 | READY | Grey-BG | W05/T05, 01/01A, 13/13A, 03/03A | `pack_bkk_street`, `bts_fare_gate_unit`, `prop_g03_card_yellow_tape`, `sign_e5_phromphong` |
| S42 | F2712–2759 | P1 | READY+P2 | Grey-BG | 07/07A, 02/02A, W05/T05, 01/01A | `pack_bkk_street`, `t19_side_scooter_red`, `t19_side_scooter_delivery`, `bkk_sign_sukhumvit_rd` |
| S43 | F2760–2831 | P1 | READY | Hero | 02/02A, W05/T05, 01/01A | `pack_bkk_street`, `prop_g03_card_yellow_tape` |
| S44 | F2832–2891 | P1 | READY | — | 02/02A, W05/T05 | `pack_bkk_street` |
| S45 | F2892–2951 | P0 | READY | Hero | W05/T05, 01/01A | `pack_bkk_street`, `prop_g03_card_yellow_tape` |
| S46 | F2952–3023 | P0 | READY | — | W05/T05 | `pack_bkk_street`, `prop_g03_card_yellow_tape` |
| S47 | F3024–3071 | P0 | READY | — | 26/26A, W08/T08, W05/T05 | `bts_stage_p3`, `prop_g03_card_yellow_tape`, `phone_feed_1750_asok_overlay` |
| S48 | F3072–3191 | P0 | READY | — | W05/T05, 02/02A | `pack_bkk_street`, `prop_g03_card_yellow_tape` |
| S49 | F3192–3239 | P0 | READY | — | W05/T05 | `pack_bkk_street`, `prop_g03_card_yellow_tape` |
