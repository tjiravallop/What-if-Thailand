#!/usr/bin/env python3
"""
Generate complete 49-shot EP001 V5.1 Production Asset Manifest (JSON)
and OneScene / 03 Motion Handoff Guide (Markdown).

Source of Truth:
  - Shotlist: wit/ep001/production-shotlist @ 47b18b5
      episodes/EP001/onescene_v1/production/EP001_V5_1.json
      sha256: c2e839770d7cf588fca4651bbfb18ad6b544e7d3572a0d2e7fc2352db34bf5e5
      24 fps | 49 shots S01-S49 | F0-3239 (3,240 frames)
  - Continuity Locks:
      * G03 = W05/T05 (owner recast lock; cast.csv untouched; W16/T16 archived; YUM untouched)
      * G01 = 26/26A (ลุงเสื้อส้ม unified across S01, S02, S12, S13, S14, S16 per V5.1)
      * G02 = W08/T08 (เสื้อเทา: unbandaged in S14 -> right hand bandaged in S16-17 -> EP002 S01)
      * Guard = 05/05A (S29-32 pre-infection) / 05/Z05 (S01-03, S10-14 infected)
      * prop_g03_card_yellow_tape (#F2C92E, 28 deg down-left fold, real 3rd front button at F2940)
      * prop_guard_radio_pink_tape (#E0488A, 22 deg bottom-right fold, -X PTT, wrist strap in S11)
      * S40 6/6 graphic uses normal BTS Sukhumvit open-door palette (NO red infection alert coding)
      * High-density crowd background extras: grey silhouette tint (#566373) via existing MeshBasicMaterial + linear fog (NO new Crowd Library, NO Engine edits)
      * internalOnly = true on all assets
"""
import json
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
REPO_ROOT = os.path.abspath(os.path.join(BASE_DIR, "..", "..", ".."))

A = {
    # New EP001 V5.1 Production Art assets (7 closed P0/P1 items on this branch)
    "radio_pink_glb": "episodes/EP001/art_production/props/prop_guard_radio_pink_tape/prop_guard_radio_pink_tape.glb",
    "radio_pink_spec": "episodes/EP001/art_production/props/prop_guard_radio_pink_tape/prop_guard_radio_pink_tape.json",
    "route_overhead": "episodes/EP001/art_production/signs/sign_route_strip_e4_e5_overhead.png",
    "route_green": "episodes/EP001/art_production/signs/sign_route_strip_e4_e5_6stations_green.png",
    "route_doors": "episodes/EP001/art_production/signs/sign_route_strip_e4_e5_6stations_doors.png",
    "sign_kheha": "episodes/EP001/art_production/signs/sign_return_to_kheha_landing.png",
    "sign_kheha_decal": "episodes/EP001/art_production/signs/sign_return_to_kheha_landing_decal.png",
    "sign_exit_street": "episodes/EP001/art_production/signs/sign_exit_street_landing.png",
    "sign_exit_street_decal": "episodes/EP001/art_production/signs/sign_exit_street_landing_decal.png",
    "sign_e5": "episodes/EP001/art_production/signs/sign_e5_phromphong.png",
    "sign_e5_decal": "episodes/EP001/art_production/signs/sign_e5_phromphong_decal.png",
    "phone_1750": "episodes/EP001/art_production/ui/phone_feed_1750_asok.png",
    "phone_1750_ov": "episodes/EP001/art_production/ui/phone_feed_1750_asok_overlay.png",
    "phone_1809": "episodes/EP001/art_production/ui/phone_feed_1809_warning.png",
    "phone_1733": "episodes/EP001/art_production/ui/phone_feed_1733_clip_map.png",
    "asok_stairs_kit": "episodes/EP001/art_production/sets/asok_stairs_ep001_kit.js",
    # Existing P3-G Art & Engine / Library assets (reused untouched)
    "card_yellow_glb": "creative/p3g/art/prop_g03_card_yellow_tape/prop_g03_card_yellow_tape.glb",
    "card_yellow_spec": "creative/p3g/art/prop_g03_card_yellow_tape/prop_g03_card_yellow_tape.json",
    "asok_blockout": "creative/p3g/art/ASOK_BLOCKOUT_SPEC.json",
    "bts_stage": ".agents/skills/wit-production/scripts/bts_stage.js",
    "street_pack": ".agents/skills/wit-stage-onescene/packs/pack_bkk_street.js",
    "mat_lib": "creative/environments/stage_25d_art/p3/MATERIAL_LIBRARY.json",
    "phone_glb": ".agents/skills/wit-stage-onescene/assets/ep003/phone_light.glb",
    "sign_e4": "creative/environments/handoff/props_library/Thai_Signs_BTS/bts_sign_e4_asok.png",
    "sign_e6": "creative/environments/handoff/props_library/Thai_Signs_BTS/bts_sign_e6_thonglo.png",
    "sign_e7": "creative/environments/handoff/props_library/Thai_Signs_BTS/bts_sign_e7_ekkamai.png",
    "sign_e8": "creative/environments/handoff/props_library/Thai_Signs_BTS/bts_sign_e8_phrakhanong.png",
    "sign_e9": "creative/environments/handoff/props_library/Thai_Signs_BTS/bts_sign_e9_onnut.png",
    "sign_e10": "creative/environments/handoff/props_library/Thai_Signs_BTS/bts_sign_e10_bangchak.png",
    "sign_mind_gap": "creative/environments/handoff/props_library/Thai_Signs_BTS/bts_sign_mind_the_gap.png",
    "sign_asok_rd": "creative/environments/handoff/props_library/Thai_Signs_BKK_Streets/bkk_sign_asok_intersection.png",
    "sign_sukhumvit": "creative/environments/handoff/props_library/Thai_Signs_BKK_Streets/bkk_sign_sukhumvit_rd.png",
    "fare_gate": "creative/environments/handoff/props_library/Thai_Props_BTS/bts_fare_gate_unit.png",
    "meatball_cart": "creative/environments/handoff/props_library/Thai_Props_StreetLife/thai_grill_skewer_cart.png",
    "bus_side": "creative/environments/handoff/props_library/T19_HighAngle_Side/t19_side_bus_bmta_cream_red.png",
    "bus_front": "creative/environments/handoff/props_library/T19_HighAngle_Front/t19_front_bus_bmta_cream_red.png",
    "bus_top": "creative/environments/handoff/props_library/T14_TopDown_Vehicles/topdown_bus_bmta_cream_red.png",
    "taxi_side": "creative/environments/handoff/props_library/T19_HighAngle_Side/t19_side_taxi_green_yellow.png",
    "taxi_pink": "creative/environments/handoff/props_library/T19_HighAngle_Side/t19_side_taxi_pink.png",
    "taxi_top": "creative/environments/handoff/props_library/T14_TopDown_Vehicles/topdown_taxi_green_yellow.png",
    "scooter_red": "creative/environments/handoff/props_library/T19_HighAngle_Side/t19_side_scooter_red.png",
    "scooter_deliv": "creative/environments/handoff/props_library/T19_HighAngle_Side/t19_side_scooter_delivery.png",
    "env_t15": "creative/environments/handoff/T15/scene.json",
    "env_t17": "creative/environments/handoff/T17/scene.json",
    "env_t19": "creative/environments/handoff/T19/scene.json",
}

# Continuity-locked EP001 V5.1 Cast (zero W16/T16, zero T09/T10, zero yellow crowd outfits in G03 frames)
ACT = {
    "TON": {"role": "Protagonist (ตัวเอก)", "characterId": "02", "outfitId": "02A", "rig": "R01"},
    "G03": {"role": "G03 เสื้อฟ้า (บัตรเทปเหลือง)", "characterId": "W05", "outfitId": "T05", "rig": "R02", "lockNote": "Owner recast lock replacing W16/T16; cast.csv untouched"},
    "GUARD_OK": {"role": "รปภ. (ก่อนกลายร่าง 17:33)", "characterId": "05", "outfitId": "05A", "rig": "R01"},
    "GUARD_Z": {"role": "รปภ. (ติดเชื้อ 17:50)", "characterId": "05", "outfitId": "Z05", "rig": "R01"},
    "G01": {"role": "G01 ลุงเสื้อส้ม (เก็บวิทยุ/กุมแขนซ้าย)", "characterId": "26", "outfitId": "26A", "rig": "R01", "lockNote": "V5.1 unified role across S01, S02, S12, S13, S14, S16"},
    "G02": {"role": "G02 เสื้อเทา (มือขวาพันผ้าหลัง S14)", "characterId": "W08", "outfitId": "T08", "rig": "R02"},
    "VENDOR": {"role": "แม่ค้าลูกชิ้น", "characterId": "08", "outfitId": "08A", "rig": "R02"},
    "WIN": {"role": "พี่วินมอเตอร์ไซค์", "characterId": "07", "outfitId": "07A", "rig": "R01"},
    "CROWD_M": {"role": "ตัวประกอบชาย (สีจริงแถวหน้า / เงาเทาพื้นหลัง)", "characterId": "01", "outfitId": "01A", "rig": "R01"},
    "CROWD_F": {"role": "ตัวประกอบหญิง (สีจริงแถวหน้า / เงาเทาพื้นหลัง)", "characterId": "13", "outfitId": "13A", "rig": "R02"},
    "CROWD_M2": {"role": "ตัวประกอบชาย 2 (เงาเทาพื้นหลัง)", "characterId": "03", "outfitId": "03A", "rig": "R01"},
}


def prop(aid, path_key, source, socket=None, note=""):
    d = {"assetId": aid, "path": A[path_key], "source": source}
    if socket:
        d["attachmentSocket"] = socket
    if note:
        d["note"] = note
    return d


def env(aid, path_key, source, note=""):
    d = {"assetId": aid, "path": A[path_key], "source": source}
    if note:
        d["note"] = note
    return d


def build_shots():
    # (shotId, visual, f0, f1, prio, crowdMode, actors, envs, props, signs_ui, placeholders, motion_03, continuity)
    raw = [
        ("S01", "หนีสวนขึ้นมา", 0, 35, "P0", "hero_plus_grey_silhouette_bg",
         ["G01", "GUARD_Z", "CROWD_M", "CROWD_F", "CROWD_M2"],
         [env("asok_stairs_ep001_kit", "asok_stairs_kit", "NEW_EP001", "Platform-end stair top + hero wet rail x=6.00 + setRailVibration()"),
          env("material_library_p3", "mat_lib", "EXISTING_LIBRARY")],
         [prop("prop_guard_radio_pink_tape", "radio_pink_glb", "NEW_EP001", "waist_belt_left", "On 05/Z05 entering frame F24-35")],
         [prop("phone_feed_1750_asok_overlay", "phone_1750_ov", "NEW_EP001", note="V5.1 S01 POV mobile HUD: 'ถ่าย 17:50 • อโศก' + 'เหตุการณ์สมมติ'"),
          prop("bts_sign_e4_asok", "sign_e4", "EXISTING_LIBRARY")],
         ["P2: Rain streaks (OneScene physics_fx.js)"],
         "03: F0-23 มือเปียกหลุดจากราว x=6.00 กลางแรงชนคนวิ่งสวนขึ้น; F24-35 กล้องเหวี่ยงตามไหล่ส้ม G01 (26/26A) ก้มหน้าประตู เห็น 05/Z05 พุ่งเข้ากรอบ",
         "V5.1: เปิดด้วย POV มือถือ อโศก 17:50 • เหตุการณ์สมมติ; G01=26/26A; ตัวประกอบหลังใช้เงาเทา #566373 ได้"),

        ("S02", "มือใครคว้าใคร", 36, 71, "P0", "none",
         ["G01", "GUARD_Z", "TON"],
         [env("bts_stage_p3", "bts_stage", "EXISTING_LIBRARY", "Direct S13 F684-695 12f crop for F36-47, then phone slip F48-71")],
         [prop("prop_guard_radio_pink_tape", "radio_pink_glb", "NEW_EP001", "hand_left_offer_g01", "Partially visible in S13 crop"),
          prop("phone_light", "phone_glb", "EXISTING_LIBRARY", "hand_right_grip", "Phone bezel revealed F48-71 as protagonist rewinds clip")],
         [prop("phone_feed_1750_asok_overlay", "phone_1750_ov", "NEW_EP001", note="17:50 mobile frame stays visible as TON thumb rewinds")],
         [],
         "03: V5.1 — ใช้เรนเดอร์ S13 F684-695 ครอปแขนเสื้อส้ม G01 โดนมือ 05/Z05 คว้า (F36-47, ห้ามเห็นหน้า G03); F48-71 มือถือไถลเผยขอบจอ + นิ้ว TON เลื่อนย้อน",
         "V5.1 เปลี่ยนจาก crane_drop เป็นช็อตมือถือครอป S13 (F684-695) ห้ามเห็นใบหน้า G03"),

        ("S03", "ภาพที่ค้างในฟีด", 72, 119, "P0", "none",
         ["GUARD_Z"],
         [env("bts_stage_p3", "bts_stage", "EXISTING_LIBRARY", "Train door vertical frame"),
          env("t15_platform_ref", "env_t15", "EXISTING_LIBRARY")],
         [prop("prop_guard_radio_pink_tape", "radio_pink_glb", "NEW_EP001", "waist_belt_left -> free_fall", "22-deg pink tape corner visible on sill impact")],
         [prop("phone_feed_1750_asok_overlay", "phone_1750_ov", "NEW_EP001", note="V5.1: channel '@bkk_commuter_live' cleanly above top door lintel")],
         [],
         "03: วิทยุเทปชมพูหลุดจากเอว 05/Z05 ร่วงชนขอบประตู ตัดก่อนเห็นคนรับ",
         "เทปชมพู #E0488A ของ รปภ. เท่านั้น; ชื่อช่องอยู่เหนือขอบประตู"),

        ("S04", "เลือกก่อนรู้ผล", 120, 179, "P0", "none",
         ["TON"],
         [env("bts_stage_p3", "bts_stage", "EXISTING_LIBRARY", "Inbound train interior with moving window reflections"),
          env("t17_train_ref", "env_t17", "EXISTING_LIBRARY")],
         [prop("phone_light", "phone_glb", "EXISTING_LIBRARY", "hand_right_grip", "Display phone_feed_1750_asok")],
         [prop("phone_feed_1750_asok", "phone_1750", "NEW_EP001"),
          prop("sign_route_strip_e4_e5_overhead", "route_overhead", "NEW_EP001")],
         [],
         "03: นิ้วหยุดเลื่อน ตา TON เปลี่ยนจากจอมือถือไปผังเหนือประตู",
         "ตอนนี้ 18:00 มุ่งหน้าอโศก"),

        ("S05", "รอฟังคำตอบ", 180, 215, "P0", "none",
         ["TON"],
         [env("bts_stage_p3", "bts_stage", "EXISTING_LIBRARY", "Door header POV")],
         [],
         [prop("sign_route_strip_e4_e5_overhead", "route_overhead", "NEW_EP001", note="E5 พร้อมพงษ์ sits strictly 1 stop RIGHT of E4 อโศก")],
         [],
         "03: นิ้วชี้ค้างใต้ชื่อพร้อมพงษ์ ข้อมือชดเชยแรงโยกรถ ไม่แตะอโศก (หยุดเสียงก่อนแตร F204 เว้นท้าย 12f)",
         "พร้อมพงษ์อยู่ขวาอโศก 1 จุด ตรงกับ S21/S24/S35-40"),

        ("S06", "ลงไปซื้อ", 216, 287, "P1", "hero_only",
         ["CROWD_M", "VENDOR"],
         [env("pack_bkk_street", "street_pack", "EXISTING_LIBRARY"),
          env("t19_street_ref", "env_t19", "EXISTING_LIBRARY")],
         [prop("thai_grill_skewer_cart", "meatball_cart", "EXISTING_LIBRARY"),
          prop("t19_side_bus_bmta_cream_red", "bus_side", "EXISTING_LIBRARY")],
         [prop("bkk_sign_sukhumvit_rd", "sign_sukhumvit", "EXISTING_LIBRARY")],
         ["P2: Meatball skewer prop in hand (cylinder + 3 spheres placeholder)"],
         "03: ผู้โดยสารลงเต็มน้ำหนักรับไม้ลูกชิ้นจากแม่ค้า 08/08A รถเมล์จอดตรงเสา",
         "ล็อกตำแหน่งรถเมล์เทียบเสาไป S07"),

        ("S07", "ตำแหน่งเดิม", 288, 359, "P1", "hero_only",
         ["CROWD_M", "VENDOR"],
         [env("pack_bkk_street", "street_pack", "EXISTING_LIBRARY"),
          env("t19_street_ref", "env_t19", "EXISTING_LIBRARY")],
         [prop("thai_grill_skewer_cart", "meatball_cart", "EXISTING_LIBRARY"),
          prop("t19_side_bus_bmta_cream_red", "bus_side", "EXISTING_LIBRARY", note="Same bus position & door scuff")],
         [prop("bkk_sign_sukhumvit_rd", "sign_sukhumvit", "EXISTING_LIBRARY")],
         ["P2: Single remaining meatball skewer placeholder", "P2: Bus driver seated silhouette in cab"],
         "03: เสาเดิมตรงขอบหน้าต่าง ล้อนิ่ง ไม้เหลือลูกเดียว คนเดิมก้าวกลับขึ้นรถ ประตูพับหลังคำว่า 'ที่เดิมเลย'",
         "รถเมล์ไม่ขยับจาก S06"),

        ("S08", "เงาบนหลังคา", 360, 419, "P1", "hero_only",
         ["VENDOR"],
         [env("pack_bkk_street", "street_pack", "EXISTING_LIBRARY"),
          env("bts_stage_p3", "bts_stage", "EXISTING_LIBRARY", "Elevated BTS beam")],
         [prop("thai_grill_skewer_cart", "meatball_cart", "EXISTING_LIBRARY")],
         [prop("bkk_sign_asok_intersection", "sign_asok_rd", "EXISTING_LIBRARY")],
         ["P2: Skewer tongs placeholder"],
         "03: แม่ค้า 08/08A หยุดพลิกไม้แล้วเงยหน้าตามไฟหน้าขบวน BTS (เริ่มโหมดค่ำ F400)",
         "เริ่มโหมดค่ำ F400"),

        ("S09", "คนรอถอย", 420, 479, "P1", "hero_plus_grey_silhouette_bg",
         ["CROWD_M", "CROWD_F", "CROWD_M2"],
         [env("bts_stage_p3", "bts_stage", "EXISTING_LIBRARY", "Asok platform diagonal view"),
          env("t15_platform_ref", "env_t15", "EXISTING_LIBRARY")],
         [],
         [prop("bts_sign_e4_asok", "sign_e4", "EXISTING_LIBRARY"),
          prop("bts_sign_mind_the_gap", "sign_mind_gap", "EXISTING_LIBRARY"),
          prop("phone_feed_1750_asok_overlay", "phone_1750_ov", "NEW_EP001")],
         [],
         "03: หัวแถวถ่ายน้ำหนักถอย คนหลังยังเดินเข้าจนช่องว่างหาย (แถวหลังใช้เงาเทา #566373 ลดความรก)",
         "กรอบคลิป 17:50 อโศก"),

        ("S10", "รปภ. เซ", 480, 539, "P0", "hero_only",
         ["GUARD_Z", "CROWD_M"],
         [env("bts_stage_p3", "bts_stage", "EXISTING_LIBRARY", "T15 chest-level door frame"),
          env("t15_platform_ref", "env_t15", "EXISTING_LIBRARY")],
         [prop("prop_guard_radio_pink_tape", "radio_pink_glb", "NEW_EP001", "waist_belt_left")],
         [prop("phone_feed_1750_asok_overlay", "phone_1750_ov", "NEW_EP001")],
         [],
         "03: บานแยก 05/Z05 ลงเท้าพลาด ไหล่ตามช้ากว่าสะโพก มือปัดเข็มขัด",
         "05/Z05 + วิทยุเทปชมพูที่เอว"),

        ("S11", "จำสีนี้", 540, 599, "P0", "none",
         ["GUARD_Z"],
         [env("bts_stage_p3", "bts_stage", "EXISTING_LIBRARY", "Platform floor tactile strip")],
         [prop("prop_guard_radio_pink_tape", "radio_pink_glb", "NEW_EP001", "world_floor_drop",
               "Macro 3/4: RADIO WRIST STRAP (NOT G03 lanyard!) tightens then slacks; radio rolls pink tape 22-deg corner face-up")],
         [prop("bts_sign_mind_the_gap", "sign_mind_gap", "EXISTING_LIBRARY")],
         [],
         "03: สายคล้องวิทยุ (wrist_strap_anchor) ตึงแล้วคลาย มุมเครื่องกระแทกพื้นหมุนให้เทปชมพูมุมพับ 22° หงายชัดตรง S30",
         "หมายเหตุ V5.1: 'สาย' ใน S11 คือสายคล้องวิทยุ รปภ. ไม่ใช่สายบัตรเทปเหลือง G03"),

        ("S12", "อย่าเก็บ", 600, 647, "P1", "none",
         ["TON", "G01"],
         [env("bts_stage_p3", "bts_stage", "EXISTING_LIBRARY", "Inbound train CU + phone foreground")],
         [prop("phone_light", "phone_glb", "EXISTING_LIBRARY", "hand_right_grip", "F624-647 phone screen shows orange sleeve G01 reaching down from right")],
         [prop("phone_feed_1750_asok", "phone_1750", "NEW_EP001")],
         [],
         "03: F600-623 ตา TON ไล่ลง คางตาม; F624-647 ขอบจอด้านหน้าชัดขึ้น เห็นแขนเสื้อส้ม G01 (26/26A) ก้มลงมาจากขวา",
         "V5.1: ลุงเสื้อส้มคือ G01 (26/26A)"),

        ("S13", "มือที่คว้า", 648, 707, "P0", "none",
         ["G01", "GUARD_Z"],
         [env("bts_stage_p3", "bts_stage", "EXISTING_LIBRARY", "T15 knee-level platform"),
          env("t15_platform_ref", "env_t15", "EXISTING_LIBRARY")],
         [prop("prop_guard_radio_pink_tape", "radio_pink_glb", "NEW_EP001", "hand_left_offer_g01",
               "G01 (26/26A) on RIGHT offers radio with LEFT hand; 05/Z05 on center-left grabs G01 left arm")],
         [prop("phone_feed_1750_asok_overlay", "phone_1750_ov", "NEW_EP001")],
         [],
         "03: V5.1 — G01 (26/26A) อยู่ขวายื่นวิทยุด้วยมือซ้าย; 05/Z05 คว้าแขนซ้าย F684-695 (12f นี้ใช้ซ้ำใน S02!) จบด้วยนิ้วคลายจากวิทยุ รักษาแกนไป S14",
         "ล็อกแกนและ F684-695 ใช้ซ้ำใน S02; G01 โดนคว้าแขนซ้ายเชื่อมต่อไป S16"),

        ("S14", "ก่อนนิ้วบัง", 708, 767, "P0", "hero_only",
         ["G01", "G02", "G03", "GUARD_Z"],
         [env("bts_stage_p3", "bts_stage", "EXISTING_LIBRARY", "Wide static axis T15"),
          env("t15_platform_ref", "env_t15", "EXISTING_LIBRARY")],
         [prop("prop_g03_card_yellow_tape", "card_yellow_glb", "EXISTING_P3G", "chest_button_3_W05",
               "CRITICAL F742 evidence: G03 W05/T05 on LEFT, 28-deg down-left yellow tape readable F724-743 BEFORE finger F744"),
          prop("prop_guard_radio_pink_tape", "radio_pink_glb", "NEW_EP001", "world_floor_drop", "Dropped near 05/Z05")],
         [prop("bts_sign_e4_asok", "sign_e4", "EXISTING_LIBRARY"),
          prop("phone_feed_1750_asok_overlay", "phone_1750_ov", "NEW_EP001")],
         ["P2: Foreground finger occlusion silhouette at F744"],
         "03: G01 (26/26A ขวา) G02 (W08/T08 กลาง มือขวายังไม่พัน) G03 (W05/T05 ซ้าย) แตกออก; เก็บ F742 จริงส่งต่อ S47 ห้ามกลับด้าน",
         "เก็บ F742 จริงห้ามวาดแทน; G03=W05/T05; G02 มือยังไม่พัน"),

        ("S15", "ถนนใต้สถานี", 768, 827, "P1", "hero_plus_grey_silhouette_bg",
         ["CROWD_M", "CROWD_F", "CROWD_M2"],
         [env("pack_bkk_street", "street_pack", "EXISTING_LIBRARY"),
          env("t19_street_ref", "env_t19", "EXISTING_LIBRARY")],
         [prop("t19_front_bus_bmta_cream_red", "bus_front", "EXISTING_LIBRARY", note="Same cream-red bus from S06-07"),
          prop("t19_side_taxi_green_yellow", "taxi_side", "EXISTING_LIBRARY"),
          prop("t19_side_taxi_pink", "taxi_pink", "EXISTING_LIBRARY")],
         [prop("bkk_sign_asok_intersection", "sign_asok_rd", "EXISTING_LIBRARY")],
         [],
         "03: คนแทรกช่องว่างระหว่างรถที่หยุดนิ่ง ล้อไม่หมุน (ใช้เงาเทา #566373 สำหรับฝูงชนระยะไกล)",
         "อโศก 18:01 ฝนกลับ รถเมล์คันเดิมจาก S06-07"),

        ("S16", "คนแยกกัน", 828, 875, "P1", "hero_plus_grey_silhouette_bg",
         ["G01", "G02", "CROWD_M", "CROWD_F"],
         [env("pack_bkk_street", "street_pack", "EXISTING_LIBRARY")],
         [prop("t19_side_taxi_green_yellow", "taxi_side", "EXISTING_LIBRARY")],
         [],
         ["P2: White bandage wrap on G02 W08/T08 right hand (EP002 S01 continuity)"],
         "03: G01 (26/26A เสื้อส้ม) กุมแขนซ้ายเดินออกขวา; G02 (W08/T08 เสื้อเทา) มือขวาพันผ้าเอื้อมจับด้ามแท็กซี่",
         "G01 กุมแขนซ้ายเชื่อมจาก S13; G02 มือขวาพันแล้วเชื่อมไป EP002 S01"),

        ("S17", "ขึ้นได้ ไปไม่ได้", 876, 935, "P1", "none",
         ["G02"],
         [env("pack_bkk_street", "street_pack", "EXISTING_LIBRARY")],
         [prop("t19_side_taxi_green_yellow", "taxi_side", "EXISTING_LIBRARY"),
          prop("t19_side_taxi_pink", "taxi_pink", "EXISTING_LIBRARY")],
         [],
         ["P2: Taxi rear door swing & suspension dip + adjacent car mirror reflection"],
         "03: G02 มุดตัวเข้าแท็กซี่ ปิดประตู ช่วงล่างยุบ ล้อนิ่ง",
         "รถทุกคันนิ่ง"),

        ("S18", "ทางแรกตัน", 936, 1031, "P1", "hero_plus_grey_silhouette_bg",
         ["CROWD_M", "CROWD_F"],
         [env("pack_bkk_street", "street_pack", "EXISTING_LIBRARY")],
         [prop("topdown_bus_bmta_cream_red", "bus_top", "EXISTING_LIBRARY"),
          prop("topdown_taxi_green_yellow", "taxi_top", "EXISTING_LIBRARY")],
         [],
         ["P2: 2D Motion Graphic red blocked street route line (stairs to vehicle rear, not covering wheels)"],
         "03: เส้นแดงชนท้ายรถแล้วหยุด เฉพาะคนเดินเท้าเงาเทาพื้นหลังยังเคลื่อน",
         "แดงเฉพาะทางถนน ไม่ปิดล้อ"),

        ("S19", "ซ้ายที่คนเบียด", 1032, 1103, "P0", "hero_plus_grey_silhouette_bg",
         ["G03", "CROWD_M", "CROWD_F", "CROWD_M2"],
         [env("asok_stairs_ep001_kit", "asok_stairs_kit", "NEW_EP001", "Locked 6f07468 / bf54b40 coords, NO column at z=7.20"),
          env("asok_blockout_spec", "asok_blockout", "EXISTING_P3G")],
         [prop("prop_g03_card_yellow_tape", "card_yellow_glb", "EXISTING_P3G", "chest_button_3_W05_hidden")],
         [],
         [],
         "03: คงเส้นทาง 6dbbac8/d705c87: G03 W05/T05 ลงซ้ายมือเปล่า, คนล่างล้ม, คนหน้ากางแขนยัน (แถวหลังใช้เงาเทา #566373 เพื่อดันเสื้อฟ้าให้ชัด)",
         "ห้ามเห็นบัตรเทปเหลืองชัดใน S19"),

        ("S20", "เธอเปลี่ยนทาง", 1104, 1163, "P0", "hero_only",
         ["G03", "CROWD_M"],
         [env("asok_stairs_ep001_kit", "asok_stairs_kit", "NEW_EP001", "Set s20CutawayRail.visible=false; mount BOTH khehaTex & exitStreetTex")],
         [prop("prop_g03_card_yellow_tape", "card_yellow_glb", "EXISTING_P3G", "chest_button_3_W05_hidden")],
         [prop("sign_return_to_kheha_landing_decal", "sign_kheha_decal", "NEW_EP001", note="[4.58,0.85,10.12] NO unverified exit #"),
          prop("sign_exit_street_landing_decal", "sign_exit_street_decal", "NEW_EP001", note="V5.1 S20 dual sign [4.08,0.55,11.42] framed together before shoulder turn")],
         [],
         "03: V5.1 — เปิดเฟรมเห็นทั้งป้ายไปทางเคหะและทางลงถนนก่อนหมุนไหล่; W05/T05 ปักเท้า แตะต้นแขนขวาแวบเดียวซ่อนสายบัตร หันไหล่ก่อนสะโพกกลับเข้าสถานี",
         "V5.1: เห็นป้ายเคหะ + ป้ายทางลงถนนพร้อมกัน (ไม่มีเลขทางออกเดา)"),

        ("S21", "สวนทางหนึ่งสถานี", 1164, 1223, "P0", "none",
         ["G03"],
         [env("bts_stage_p3", "bts_stage", "EXISTING_LIBRARY", "Outbound train door diagonal wide")],
         [prop("prop_g03_card_yellow_tape", "card_yellow_glb", "EXISTING_P3G", "chest_button_3_W05_hidden")],
         [prop("bts_sign_e4_asok", "sign_e4", "EXISTING_LIBRARY", note="Mount at [4.596,2.67,0.0] covering procedural plaque"),
          prop("sign_route_strip_e4_e5_overhead", "route_overhead", "NEW_EP001", note="[1.31,2.38,0.0]")],
         [],
         "03: G03 W05/T05 ก้าวขึ้นรถขาออกหันหลังให้กล้อง ซ่อนสายบัตรหลังไหล่ ก่อนประตูปิด",
         "18:04 อโศก -> พร้อมพงษ์"),

        ("S22", "กลับมาที่คุณ", 1224, 1295, "P1", "none",
         ["TON"],
         [env("bts_stage_p3", "bts_stage", "EXISTING_LIBRARY", "Inbound train OTS")],
         [prop("phone_light", "phone_glb", "EXISTING_LIBRARY", "hand_right_grip", "Display phone_feed_1809_warning")],
         [prop("phone_feed_1809_warning", "phone_1809", "NEW_EP001"),
          prop("bts_sign_e6_thonglo", "sign_e6", "EXISTING_LIBRARY")],
         [],
         "03: นิ้วโป้ง TON ปัดหนึ่งครั้งหยุดโพสต์เตือน 18:09 ที่มีภาพเดียวกับ S03",
         "18:09 ทองหล่อ -> พร้อมพงษ์"),

        ("S23", "คำแนะนำตรงใจ", 1296, 1367, "P1", "none",
         ["TON"],
         [],
         [],
         [prop("phone_feed_1809_warning", "phone_1809", "NEW_EP001",
               note="V5.1 exact headline: 'อย่าไปอโศกนะ ลงพร้อมพงษ์เลย!' + '18.4K แชร์'")],
         [],
         "03: นิ้วเลื่อนพ้นบรรทัดเผยยอดแชร์ 18.4K ข้อความไม่ขยับ",
         "V5.1 อัปเดตข้อความโพสต์ให้ตรงเสียงพากย์แล้ว"),

        ("S24", "คำตอบสีเขียว", 1368, 1463, "P0", "none",
         [],
         [],
         [],
         [prop("sign_route_strip_e4_e5_6stations_green", "route_green", "NEW_EP001", note="Crop E4-E5 keeping Phrom Phong right lit green")],
         ["P2: Small win-moto route extension icon from E5 (OneScene 2d_insert)"],
         "03: ไม่มีคีย์ตัวละคร (2D graphic hold)",
         "แกนเดียวกับ S05 เตรียมต่อเข้า S40"),

        ("S25", "แตะผ่าน", 1464, 1523, "P1", "none",
         ["TON"],
         [env("bts_stage_p3", "bts_stage", "EXISTING_LIBRARY", "Phrom Phong fare gate")],
         [prop("bts_fare_gate_unit", "fare_gate", "EXISTING_LIBRARY")],
         [prop("sign_e5_phromphong", "sign_e5", "NEW_EP001")],
         ["P2: BTS transit card (85x54mm flat card placeholder in TON hand)"],
         "03: ข้อมือลดแตะบัตรค้าง ไฟเปลี่ยนก่อนยกมือ ไม้กั้นเปิด",
         "18:11 ป้าย E5 พร้อมพงษ์หลังมือ"),

        ("S26", "โล่งครั้งแรก", 1524, 1583, "P1", "hero_plus_grey_silhouette_bg",
         ["TON", "CROWD_M"],
         [env("pack_bkk_street", "street_pack", "EXISTING_LIBRARY", "Phrom Phong exit looking toward distant win queue")],
         [prop("t19_side_scooter_red", "scooter_red", "EXISTING_LIBRARY")],
         [prop("sign_e5_phromphong", "sign_e5", "NEW_EP001")],
         [],
         "03: TON ไหล่ตก ผ่อนกราม สูดลม ยิ้มมุมเดียว ล้วงมือถืออีกครั้ง",
         "คิววินระยะไกลใช้เงาเทาได้"),

        ("S27", "ค้างที่ภาพเดิม", 1584, 1655, "P1", "none",
         ["TON"],
         [env("pack_bkk_street", "street_pack", "EXISTING_LIBRARY")],
         [prop("phone_light", "phone_glb", "EXISTING_LIBRARY", "hand_left_hold", "Display phone_feed_1750_asok")],
         [prop("phone_feed_1750_asok", "phone_1750", "NEW_EP001")],
         [],
         "03: หัวแม่มือจะปิดคลิปแต่ชะงักตรงเวลา 17:50 แล้วเลื่อนย้อนหนึ่งโพสต์",
         "เชื่อมต่อเวลา 17:50 -> 17:33 (ก่อนหน้านั้น 17 นาที)"),

        ("S28", "ย้อนจากปลายทาง", 1656, 1727, "P1", "hero_plus_grey_silhouette_bg",
         ["TON", "CROWD_M"],
         [env("pack_bkk_street", "street_pack", "EXISTING_LIBRARY", "Back of Phrom Phong win queue")],
         [prop("phone_light", "phone_glb", "EXISTING_LIBRARY", "hand_left_hold")],
         [],
         [],
         "03: คิ้วขมวดทีละข้าง ลมหายใจสั้นลง เท้าหยุดที่ท้ายแถว",
         "เสียงวิทยุซ่าเข้าก่อนภาพ 5f"),

        ("S29", "อีกคลิป ก่อนอโศก", 1728, 1799, "P0", "hero_only",
         ["GUARD_OK", "CROWD_M"],
         [env("bts_stage_p3", "bts_stage", "EXISTING_LIBRARY", "T17 tilted seat view"),
          env("t17_train_ref", "env_t17", "EXISTING_LIBRARY")],
         [prop("prop_guard_radio_pink_tape", "radio_pink_glb", "NEW_EP001", "hand_right_ptt")],
         [],
         ["P2: Clip timestamp overlay 'ถ่าย 17:33' (text HUD in OneScene)"],
         "03: รถโยก รปภ. 05/05A พิงเสายังยืนได้ ยกวิทยุเทปชมพูเข้าหาปาก",
         "05/05A (ก่อนกลายร่าง) + วิทยุเทปชมพูเครื่องเดิม"),

        ("S30", "รอยพันเดียวกัน", 1800, 1871, "P0", "none",
         ["GUARD_OK"],
         [env("bts_stage_p3", "bts_stage", "EXISTING_LIBRARY", "T17 OTS CU")],
         [prop("prop_guard_radio_pink_tape", "radio_pink_glb", "NEW_EP001", "hand_right_ptt",
               "Thumb holds -X PTT while +X 22-deg pink tape folded corner aligns with S11 screen position")],
         [],
         [],
         "03: นิ้วโป้ง 05/05A กดปุ่ม PTT -X ค้าง มือสั่นหลังออกแรง ห้ามบังมุมพับเทปชมพู +X",
         "ยืนยันวิทยุเทปชมพูเครื่องเดียวกับ S03/S11"),

        ("S31", "ยังขอความช่วยเหลือ", 1872, 1943, "P1", "none",
         ["TON"],
         [env("pack_bkk_street", "street_pack", "EXISTING_LIBRARY")],
         [prop("phone_light", "phone_glb", "EXISTING_LIBRARY", "hand_left_hold")],
         [],
         [],
         "03: รูม่านตาหยุด กรามเกร็ง นิ้วเร่งปุ่มเสียงแทนการกรีดร้อง",
         "คงระยะ CU ไม่ขยายตา"),

        ("S32", "ชวนฟัง", 1944, 1991, "P1", "hero_plus_grey_silhouette_bg",
         ["GUARD_OK", "CROWD_F"],
         [env("bts_stage_p3", "bts_stage", "EXISTING_LIBRARY", "T17 wide; NO station sign visible"),
          env("t17_train_ref", "env_t17", "EXISTING_LIBRARY")],
         [prop("prop_guard_radio_pink_tape", "radio_pink_glb", "NEW_EP001", "hand_right_lowered")],
         [],
         ["P2: Train ceiling PA speaker grille mesh placeholder"],
         "03: 05/05A ลดวิทยุลง คนข้างหลังเงยหน้ามองลำโพงเพดาน",
         "ห้ามเห็นป้ายชื่อสถานีใน S32"),

        ("S33", "ช่องว่าง", 1992, 2015, "P1", "none",
         ["TON"],
         [env("pack_bkk_street", "street_pack", "EXISTING_LIBRARY")],
         [prop("phone_light", "phone_glb", "EXISTING_LIBRARY", "hand_right_near_ear")],
         [],
         [],
         "03: ECU หู TON เอียงรับเสียง กลั้นหายใจสั้น ๆ ไม่ขยับปาก",
         "F1992-2010 ลดพื้นเสียง 19f ไม่มีซับ"),

        ("S34", "ชื่อที่เปลี่ยนเรื่อง", 2016, 2111, "P1", "none",
         [],
         [env("bts_stage_p3", "bts_stage", "EXISTING_LIBRARY", "Tilt up grab-pole to PA speaker")],
         [],
         [],
         ["P2: Ceiling PA speaker grille + swinging grab-strap ring (physics_fx.js)"],
         "03: ห่วงจับแกว่งผ่านครั้งเดียว ปล่อยลำโพงโล่งก่อนคำว่า 'บางจาก' F2064",
         "Anchor paBangChak = F2064 ห้ามขึ้นซับล่วงหน้า"),

        ("S35", "เริ่มนับที่ต้นทาง", 2112, 2183, "P0", "none",
         [],
         [],
         [],
         [prop("sign_route_strip_e4_e5_6stations_doors", "route_doors", "NEW_EP001",
               note="V5.1 neutral Sukhumvit open-door palette; zoom right E10 บางจาก (#1), travel RIGHT->LEFT"),
          prop("bts_sign_e10_bangchak", "sign_e10", "EXISTING_LIBRARY")],
         [],
         "03: ไม่มีคีย์ตัวละคร (2D reveal stop #1 บางจาก + ประตูแยก)",
         "ปัจจุบัน 18:14 พร้อมพงษ์; ใช้ผังสีปกติ V5.1"),

        ("S36", "สองกับสาม", 2184, 2267, "P0", "none",
         ["TON"],
         [env("pack_bkk_street", "street_pack", "EXISTING_LIBRARY", "OTS phone map")],
         [prop("phone_light", "phone_glb", "EXISTING_LIBRARY", "hand_left_hold", "Display phone_feed_1733_clip_map")],
         [prop("phone_feed_1733_clip_map", "phone_1733", "NEW_EP001", note="V5.1 neutral open-door phone map #2 อ่อนนุช -> #3 พระโขนง"),
          prop("bts_sign_e9_onnut", "sign_e9", "EXISTING_LIBRARY"),
          prop("bts_sign_e8_phrakhanong", "sign_e8", "EXISTING_LIBRARY")],
         [],
         "03: นิ้ว TON เลื่อนไปอ่อนนุช หยุด แล้วไปพระโขนง แยก 2 จังหวะ",
         "ทิศขวาไปซ้ายตรง S35/S37/S40"),

        ("S37", "สี่กับห้า", 2268, 2351, "P0", "none",
         [],
         [],
         [],
         [prop("sign_route_strip_e4_e5_6stations_doors", "route_doors", "NEW_EP001",
               note="Pan strip left keeping #3 anchored while opening doors at #4 เอกมัย & #5 ทองหล่อ"),
          prop("bts_sign_e7_ekkamai", "sign_e7", "EXISTING_LIBRARY"),
          prop("bts_sign_e6_thonglo", "sign_e6", "EXISTING_LIBRARY")],
         [],
         "03: ไม่มีคีย์ตัวละคร (2D pan #4-#5 ประตูแยก)",
         "ใช้ผังสีปกติ V5.1"),

        ("S38", "หกคือที่ยืนอยู่", 2352, 2447, "P0", "hero_plus_grey_silhouette_bg",
         ["TON", "CROWD_M", "CROWD_F"],
         [env("pack_bkk_street", "street_pack", "EXISTING_LIBRARY")],
         [prop("phone_light", "phone_glb", "EXISTING_LIBRARY", "hand_left_lower")],
         [prop("sign_e5_phromphong", "sign_e5", "NEW_EP001"),
          prop("phone_feed_1733_clip_map", "phone_1733", "NEW_EP001")],
         [],
         "03: มือถือลดจากเฟรม เผยป้าย E5 พร้อมพงษ์จริงตรงตำแหน่งจุด 6 เหนือคิววิน",
         "จับคู่ E5 บนผังกับป้าย E5 พร้อมพงษ์จริง"),

        ("S39", "เพิ่งเข้าใจ", 2448, 2543, "P1", "none",
         ["TON"],
         [env("pack_bkk_street", "street_pack", "EXISTING_LIBRARY")],
         [],
         [prop("sign_e5_phromphong", "sign_e5", "NEW_EP001")],
         [],
         "03: TON กลืนน้ำลาย ริมฝีปากแยก สายตาไล่จากป้ายสู่คนในคิว เท้าหลังไม่ขยับ",
         "ตัดเสียงรถเหลือเสียงหายใจ"),

        ("S40", "ย้อนคำตอบสีเขียว", 2544, 2615, "P0", "none",
         [],
         [],
         [],
         [prop("sign_route_strip_e4_e5_6stations_green", "route_green", "NEW_EP001", note="Start state from S24"),
          prop("sign_route_strip_e4_e5_6stations_doors", "route_doors", "NEW_EP001",
               note="V5.1 CRITICAL: swap green E5 into splitting open-door pictogram matching other 5 stops (6/6), NORMAL BTS colors, NO red infection alert")],
         [],
         "03: ไม่มีคีย์ตัวละคร (2D graphic transition green E5 -> 6/6 open-door neutral strip)",
         "V5.1: ใช้สีเดียวกับผังปกติ ไม่สื่อว่ายืนยันผู้ติดเชื้อ; อโศกสีเทานอกวงนับ"),

        ("S41", "ประตูที่คนลงได้", 2616, 2711, "P0", "hero_plus_grey_silhouette_bg",
         ["G03", "CROWD_M", "CROWD_F", "CROWD_M2"],
         [env("pack_bkk_street", "street_pack", "EXISTING_LIBRARY", "Phrom Phong dual exit streams merging into win queue")],
         [prop("bts_fare_gate_unit", "fare_gate", "EXISTING_LIBRARY"),
          prop("prop_g03_card_yellow_tape", "card_yellow_glb", "EXISTING_P3G", "chest_button_3_W05_hidden")],
         [prop("sign_e5_phromphong", "sign_e5", "NEW_EP001")],
         [],
         "03: สองกลุ่มจากทางออกสองฝั่งรวมเข้าแถวเดียวกัน; G03 W05/T05 อยู่ก่อนแล้ว ไหล่อื่นบังบัตร (คนระยะไกลใช้เงาเทา #566373)",
         "ห้ามเผยบัตรเทปเหลืองก่อน S45-46"),

        ("S42", "คิวในฝน", 2712, 2759, "P1", "hero_plus_grey_silhouette_bg",
         ["WIN", "TON", "G03", "CROWD_M", "CROWD_F"],
         [env("pack_bkk_street", "street_pack", "EXISTING_LIBRARY", "Rain shelter win queue WS")],
         [prop("t19_side_scooter_red", "scooter_red", "EXISTING_LIBRARY"),
          prop("t19_side_scooter_delivery", "scooter_deliv", "EXISTING_LIBRARY")],
         [prop("bkk_sign_sukhumvit_rd", "sign_sukhumvit", "EXISTING_LIBRARY")],
         ["P2: Rain shelter awning & wet puddle reflection (pack_bkk_street + physics_fx.js)"],
         "03: พี่วิน 07/07A ออกซ้าย คนหน้าเดิน 2 ก้าว คนท้ายรอ",
         "วาง G03 W05/T05 อยู่หน้า TON 1 คิว"),

        ("S43", "ตามเข้าแถว", 2760, 2831, "P1", "hero_only",
         ["TON", "G03", "CROWD_M"],
         [env("pack_bkk_street", "street_pack", "EXISTING_LIBRARY")],
         [prop("prop_g03_card_yellow_tape", "card_yellow_glb", "EXISTING_P3G", "chest_button_3_W05_hidden")],
         [],
         [],
         "03: TON ก้าวตาม รองเท้าปักรอยต่อแผ่นปูน G03 W05/T05 ข้างหน้าหยุดเหลื่อมกัน",
         "เชื่อมระยะเข้า S44-45"),

        ("S44", "โล่งแค่ชั่วครู่", 2832, 2891, "P1", "none",
         ["TON", "G03"],
         [env("pack_bkk_street", "street_pack", "EXISTING_LIBRARY")],
         [],
         [],
         [],
         "03: TON ผ่อนลมเหมือน S26; ไหล่เสื้อฟ้า W05/T05 ริมซ้ายกระตุกก่อน TON เหลือบลงกลั้นหายใจ",
         "ไม่กลับแกน"),

        ("S45", "อะไรที่แขน", 2892, 2951, "P0", "hero_only",
         ["G03", "CROWD_M"],
         [env("pack_bkk_street", "street_pack", "EXISTING_LIBRARY", "Peek gap between shoulders")],
         [prop("prop_g03_card_yellow_tape", "card_yellow_glb", "EXISTING_P3G", "chest_button_3_W05",
               "CRITICAL F2940: plastic clip taps REAL 3rd front button of W05/T05 shirt")],
         [],
         [],
         "03: มือซ้าย G03 ยก F2904 แตะต้นแขนขวา F2922 ผ้าตึง F2926 คลิปกระทบกระดุมหน้าจริงเม็ดที่ 3 F2940 หยุดก่อนเห็นหน้า",
         "จุดยึดกระดุมหน้าจริงเม็ดที่ 3 ของ W05/T05"),

        ("S46", "เทปเหลือง", 2952, 3023, "P0", "none",
         ["G03"],
         [env("pack_bkk_street", "street_pack", "EXISTING_LIBRARY", "Macro rear-right shoulder")],
         [prop("prop_g03_card_yellow_tape", "card_yellow_glb", "EXISTING_P3G", "chest_button_3_W05",
               "Yellow tape #F2C92E 28-deg down-left 18x12mm; swings past rest then holds >=18f near X45% Y48%; shoulder hides face")],
         [],
         [],
         "03: สายบัตรแกว่งเลยจุดพักแล้วคืนครึ่งระยะ นิ่ง >=18f ใกล้ X45% Y48% เพื่อ match-cut เข้า S47",
         "ห้ามกลับด้านซ้ายขวา งดพากย์และซับ"),

        ("S47", "ภาพก่อนถูกบัง", 3024, 3071, "P0", "none",
         ["G01", "G02", "G03"],
         [env("bts_stage_p3", "bts_stage", "EXISTING_LIBRARY", "Direct S14 footage cut — NO redraw, NO horizontal flip")],
         [prop("prop_g03_card_yellow_tape", "card_yellow_glb", "EXISTING_P3G", "chest_button_3_W05",
               "Play exact S14 render F736-742 (7f) then freeze F742 for 41f = 48f total; NO red circle")],
         [prop("phone_feed_1750_asok_overlay", "phone_1750_ov", "NEW_EP001")],
         [],
         "03: ใช้เรนเดอร์จริง S14 (F736-742 ต่อเนื่อง 7f + ค้าง F742 อีก 41f รวม 48f) ห้ามกลับซ้ายขวา",
         "ห้ามวาดแทน ห้ามกลับด้าน ห้ามตีวงเฉลย"),

        ("S48", "จำได้แล้ว", 3072, 3191, "P0", "none",
         ["G03", "TON"],
         [env("pack_bkk_street", "street_pack", "EXISTING_LIBRARY", "Vertigo dolly zoom 2.4m->3.6m, FOV 44->30.1 deg")],
         [prop("prop_g03_card_yellow_tape", "card_yellow_glb", "EXISTING_P3G", "chest_button_3_W05")],
         [],
         [],
         "03: G03 W05/T05 คลายมือ หยุด แล้วเริ่มหันแค่คาง F3132 (ตรง anchor resumeKhun=3132 หลัง pause 3120-3131); TON ชะงักไม่ถอย",
         "ล็อกความต่อเนื่องหลังไหล่ W05/T05"),

        ("S49", "ไม่ให้เห็นตา", 3192, 3239, "P0", "none",
         ["G03"],
         [env("pack_bkk_street", "street_pack", "EXISTING_LIBRARY", "Foreground pillar slicing eye line")],
         [prop("prop_g03_card_yellow_tape", "card_yellow_glb", "EXISTING_P3G", "chest_button_3_W05")],
         [],
         [],
         "03: คางหมุนต่อแล้วหยุดกึก F3227-3238 ค้างเทปเหลืองกับคางในกรอบเดียว เสาเฉือนแนวดวงตา ตัดดำ F3239 ก่อนเห็นตา",
         "ตัดดำ F3239 หยุดทุกเสียง ไม่ขึ้นเครดิต"),
    ]

    shots = []
    for (sid, visual, f0, f1, prio, crowd_mode, actor_keys, envs, props, signs_ui, placeholders, motion_03, cont) in raw:
        status = "READY_WITH_P2_PLACEHOLDER" if placeholders else "READY"
        shots.append({
            "shotId": sid,
            "visual": visual,
            "fps": 24,
            "frameInclusive": [f0, f1],
            "codeRange": [f0, f1 + 1],
            "durationFrames": f1 - f0 + 1,
            "priority": prio,
            "artStatus": status,
            "crowdMode": crowd_mode,
            "actors": [ACT[k] for k in actor_keys],
            "environment": envs,
            "props": props,
            "signsAndUI": signs_ui,
            "p2RoughCutPlaceholders": placeholders,
            "handoffTo03Motion": motion_03,
            "continuityLock": cont,
            "rights": {"internalOnly": True, "verifiedForExternalRelease": False},
        })
    return shots


def main():
    missing = [(k, rel) for k, rel in A.items() if not os.path.exists(os.path.join(REPO_ROOT, rel))]
    if missing:
        raise FileNotFoundError(f"Manifest references missing repo files: {missing}")

    shots = build_shots()
    assert len(shots) == 49
    cur = 0
    for s in shots:
        f0, f1 = s["frameInclusive"]
        assert f0 == cur, f"Non-contiguous {s['shotId']}: {f0} != {cur}"
        cur = f1 + 1
    assert cur == 3240

    prio_counts = {p: sum(1 for s in shots if s["priority"] == p) for p in ("P0", "P1", "P2")}
    status_counts = {
        "READY": sum(1 for s in shots if s["artStatus"] == "READY"),
        "READY_WITH_P2_PLACEHOLDER": sum(1 for s in shots if s["artStatus"] == "READY_WITH_P2_PLACEHOLDER"),
        "MISSING_P0_P1": 0,
    }
    grey_crowd_shots = [s["shotId"] for s in shots if s["crowdMode"] == "hero_plus_grey_silhouette_bg"]

    manifest = {
        "schemaVersion": "1.1.0",
        "episode": "EP001",
        "title": "หกโมงเย็นที่อโศก",
        "scriptSource": {
            "version": "V5.1",
            "file": "episodes/EP001/onescene_v1/production/EP001_V5_1.json",
            "branchRef": "origin/wit/ep001/production-shotlist @ 47b18b5",
            "sha256": "c2e839770d7cf588fca4651bbfb18ad6b544e7d3572a0d2e7fc2352db34bf5e5",
            "fps": 24,
            "totalShots": 49,
            "totalFrames": 3240,
            "frameRangeInclusive": [0, 3239],
            "anchors": {"stopBeforeHorn": 204, "paBangChak": 2064, "pauseInclusive": [3120, 3131], "resumeKhun": 3132},
        },
        "productionBranch": "wit/ep001/art-production",
        "baseSha": "bf933d1",
        "continuityLocks": {
            "G03": {
                "characterId": "W05",
                "outfitId": "T05",
                "rig": "R02",
                "replaces": "W16/T16 (archived)",
                "castCsvModified": False,
                "yumMoved": False,
            },
            "G01": {
                "characterId": "26",
                "outfitId": "26A",
                "rig": "R01",
                "v51Unification": "Unified orange-shirt uncle role across S01, S02, S12, S13, S14, S16 (grabbed left arm at S13 F684-695, clutches left arm exiting right in S16).",
            },
            "G02": {
                "characterId": "W08",
                "outfitId": "T08",
                "rig": "R02",
                "bandageRule": "Unbandaged in S14 -> right hand bandaged entering taxi in S16-17 -> EP002 S01.",
            },
            "prop_g03_card_yellow_tape": {
                "path": A["card_yellow_glb"],
                "tapeHex": "#F2C92E",
                "foldAngleDeg": 28,
                "foldDirection": "down-left",
                "buttonAnchor": "real 3rd front button of W05/T05 shirt (F2940)",
                "s47Rule": "Exact S14 render F736-742 (7f) + F742 freeze 41f = 48f total; NO redraw, NO flip.",
            },
            "prop_guard_radio_pink_tape": {
                "path": A["radio_pink_glb"],
                "tapeHex": "#E0488A",
                "foldAngleDeg": 22,
                "foldPosition": "front lower-right corner (+X)",
                "pttSide": "-X",
                "wristStrapClarification": "S11 strap is the radio wrist strap (wrist_strap_anchor), NOT G03 yellow-tape lanyard.",
                "carrier": "05/05A (S29-32) and 05/Z05 (S01-03, S10-14)",
            },
            "s40RouteColorRule": {
                "assetPath": A["route_doors"],
                "rule": "V5.1 S40: Normal BTS Sukhumvit palette + splitting open-door pictograms across 6 stops (E10->E5), E4 Asok greyed outside count; ZERO red infection-alert coloring.",
            },
            "asokStairsCoordinateLock": {
                "source": "ASOK_BLOCKOUT_SPEC.json (6f07468) + s19_21_stage.js (bf54b40)",
                "columnOmittedAt": [4.65, "y", 7.20],
                "s20DualSigns": [A["sign_kheha_decal"], A["sign_exit_street_decal"]],
                "unverifiedExitNumbersOmitted": True,
            },
        },
        "crowdSilhouetteStrategy": {
            "feasibleWithExistingSystem": True,
            "newCrowdLibraryRequired": False,
            "engineEditRequired": False,
            "existingMechanism": {
                "file": ".agents/skills/wit-stage-onescene/engine/toon_3d_core.js",
                "method": "bindActor() returns { mesh, mat } where mat is THREE.MeshBasicMaterial. Setting actor.mat.color.set('#566373') (or '#4A5666') with linear fog turns existing P9 standees (01/01A, 13/13A, 03/03A) into low-contrast cool-grey background silhouettes with zero Engine modification and zero new crowd library.",
                "optionalStaticCutout": "bindActor() also natively supports { type: 'cutout', image, height } for distant static rows.",
            },
            "heroForegroundRule": "Keep foreground interaction actors and all named cast (TON, G01, G02, G03, 05/05A, 05/Z05, VENDOR, WIN) in full color. Apply grey silhouette tint ONLY to mid/background dense crowd layers.",
            "recommendedShots": grey_crowd_shots,
        },
        "closedGapsSummary": [
            {"id": "P0-1", "assetId": "prop_guard_radio_pink_tape", "priority": "P0", "path": A["radio_pink_glb"], "shots": ["S01", "S02", "S03", "S10", "S11", "S13", "S14", "S29", "S30", "S32"]},
            {"id": "P0-2", "assetId": "sign_route_strip_e4_e5", "priority": "P0", "path": A["route_overhead"], "variants": [A["route_green"], A["route_doors"]], "shots": ["S04", "S05", "S21", "S24", "S35", "S37", "S40"]},
            {"id": "P0-3", "assetId": "sign_return_to_kheha_landing", "priority": "P0", "path": A["sign_kheha_decal"], "hangingSprite": A["sign_kheha"], "shots": ["S20"]},
            {"id": "P0-4", "assetId": "asok_stairs_ep001_kit", "priority": "P0", "path": A["asok_stairs_kit"], "shots": ["S01", "S19", "S20"]},
            {"id": "P0-5", "assetId": "sign_exit_street_landing", "priority": "P0", "path": A["sign_exit_street_decal"], "hangingSprite": A["sign_exit_street"], "shots": ["S20"], "v51New": True},
            {"id": "P1-1", "assetId": "sign_e5_phromphong", "priority": "P1", "path": A["sign_e5"], "decal": A["sign_e5_decal"], "shots": ["S25", "S26", "S38", "S39", "S41"]},
            {"id": "P1-2", "assetId": "prop_phone_feed_screen", "priority": "P1", "path": A["phone_1750"], "variants": [A["phone_1750_ov"], A["phone_1809"], A["phone_1733"]], "shots": ["S01", "S02", "S03", "S04", "S09", "S10", "S12", "S13", "S14", "S22", "S23", "S27", "S36", "S38", "S47"]},
        ],
        "summaryCounts": {
            "shotsByPriority": prio_counts,
            "shotsByArtStatus": status_counts,
            "greySilhouetteCrowdShots": len(grey_crowd_shots),
            "uniqueVerifiedRepoPaths": len(A),
            "newAssetsCreatedThisBranch": 16,
            "reusedLibraryPaths": len(A) - 16,
        },
        "rightsPolicy": {
            "internalOnly": True,
            "verifiedForExternalRelease": False,
            "blockedCastIds": ["T09", "T10"],
        },
        "shots": shots,
    }

    manifest_path = os.path.join(BASE_DIR, "ep001_shot_asset_manifest.json")
    with open(manifest_path, "w", encoding="utf-8") as f:
        json.dump(manifest, f, ensure_ascii=False, indent=2)

    md = [
        "# EP001 V5.1 Production Art — Asset Manifest & Handoff (02 อาร์ต → OneScene / 03 มูฟ)",
        "",
        "- **บทและ Shot List อ้างอิง:** `wit/ep001/production-shotlist @ 47b18b5` (`EP001_V5_1.json`, `24 fps`, `49` ช็อต `S01–S49`, `F0–3239`)",
        "- **Branch Production Art:** `wit/ep001/art-production` (base `bf933d1`)",
        "- **สิทธิ์ใช้งาน:** `internalOnly: true` ทุกรายการ (ไม่แก้บท ไม่แก้ `cast.csv` ไม่แก้ Engine ไม่ย้าย `YUM`)",
        f"- **ความพร้อมผลิต:** ปิดของขาด P0/P1 ครบ **7/7 รายการ** (`READY`: **{status_counts['READY']}** ช็อต, `READY + P2 Placeholder`: **{status_counts['READY_WITH_P2_PLACEHOLDER']}** ช็อต, `MISSING P0/P1`: **0**)",
        "",
        "## 1. รายการอัปเดตสำคัญจากการเทียบ V5.1 (`47b18b5`)",
        "1. **G01 ลุงเสื้อส้ม (`26/26A`) รวมบทเป็นคนเดียวครบสาย (`S01`, `S02`, `S12`, `S13`, `S14`, `S16`)** — โดน 05/Z05 คว้าแขนซ้ายใน S13 (`F684–695` ซึ่งใช้ครอปซ้ำใน S02) แล้วเดินกุมแขนซ้ายออกขวาใน S16",
        "2. **S40 ผังเปิดประตู 6/6 (`sign_route_strip_e4_e5_6stations_doors.png`)** — เปลี่ยนจากสีแดงเตือนเป็น **สีผัง BTS สุขุมวิทปกติ + ไอคอนประตูแยกออก 6 จุด (`E10→E5`)** ตามคำสั่ง V5.1 (`ไม่สื่อว่ายืนยันผู้ติดเชื้อ`), `E4 อโศก` สีเทานอกวงนับ (ลบไฟล์สีแดงเก่าออกแล้วกันหยิบผิด)",
        "3. **S20 ป้ายคู่บนชานพัก (`sign_return_to_kheha_landing` + `sign_exit_street_landing` ใหม่)** — เพิ่มป้าย `← ทางลงถนน / STREET EXIT` ติดตั้งใน `asok_stairs_ep001_kit.js` ที่ `[4.08, 0.55, 11.42]` ให้กล้องเห็นป้ายเคหะและทางลงถนนพร้อมกันก่อน G03 หมุนไหล่ (คงกติกาไม่ใส่เลขทางออกเดา)",
        "4. **หน้าจอมือถือ V5.1 (`ui/phone_feed_*.png`)** — อัปเดต S01/S03 ใส่ป้าย `ถ่าย 17:50 • อโศก`, `เหตุการณ์สมมติ` และชื่อช่อง `@bkk_commuter_live` เหนือขอบประตู; อัปเดต S23 เป็นข้อความตรงบท **`\"อย่าไปอโศกนะ ลงพร้อมพงษ์เลย!\"`** + `18.4K แชร์`; ปรับ S36 ผังบนมือถือเป็นโทนประตูเปิดสีปกติตรงกับ S35–40",
        "5. **S11 สายวิทยุ:** ระบุชัดว่าเป็น `wrist_strap_anchor` ของวิทยุ รปภ. ไม่ใช่สายบัตรเทปเหลือง G03",
        "",
        "## 2. แนวทางใช้เงาเทา (Grey Silhouette) สำหรับฝูงชนพื้นหลัง — ทำได้ด้วยระบบเดิมทันที",
        "- **สรุป:** **ทำได้โดยไม่ต้องแก้ Engine และไม่ต้องเปิด Crowd Library ใหม่**",
        "- **กลไกเดิมที่มีอยู่แล้ว:** `bindActor()` ใน `.agents/skills/wit-stage-onescene/engine/toon_3d_core.js` คืนค่า `{ mesh, mat }` ที่เป็น `THREE.MeshBasicMaterial` และรองรับ `type: 'cutout'` อยู่แล้ว → แค่สั่ง `actor.mat.color.set('#566373')` ร่วมกับ linear fog บนตัวประกอบพื้นหลัง (`01/01A`, `13/13A`, `03/03A`) จะได้เงาเทาเคลื่อนไหวทันที",
        f"- **กติกาแยกชั้น:** ตัวละครหลักทั้งหมด (`TON`, `G01`, `G02`, `G03`, `05/05A`, `05/Z05`, `VENDOR`, `WIN`) และตัวประกอบแถวหน้าที่มีการสัมผัส/ชนต้องใช้ **สีจริงเต็มรูปแบบ** • ใช้เงาเทาเฉพาะแถวกลาง/พื้นหลังในช็อตฝูงชนหนาแน่น {len(grey_crowd_shots)} ช็อต: **" + ", ".join(grey_crowd_shots) + "**",
        "",
        "## 3. รายการของที่ปิดครบ (P0 / P1 — 7 รายการ)",
        "| # | Prio | Asset ID | Path ใช้งานจริง | ช็อตที่ใช้ |",
        "|---|---|---|---|---|",
        f"| 1 | P0 | `prop_guard_radio_pink_tape` | `{A['radio_pink_glb']}` | S01–03, S10–11, S13–14, S29–30, S32 |",
        f"| 2 | P0 | `sign_route_strip_e4_e5` | `{A['route_overhead']}`, `_6stations_green.png`, `_6stations_doors.png` | S04–05, S21, S24, S35, S37, S40 |",
        f"| 3 | P0 | `sign_return_to_kheha_landing` | `{A['sign_kheha_decal']}` (และ `{A['sign_kheha']}`) | S20 |",
        f"| 4 | P0 | `asok_stairs_ep001_kit` | `{A['asok_stairs_kit']}` | S01, S19, S20 |",
        f"| 5 | P0 | `sign_exit_street_landing` *(ใหม่ V5.1)* | `{A['sign_exit_street_decal']}` (และ `{A['sign_exit_street']}`) | S20 |",
        f"| 6 | P1 | `sign_e5_phromphong` | `{A['sign_e5']}` (และ `{A['sign_e5_decal']}`) | S25–26, S38–39, S41 |",
        f"| 7 | P1 | `prop_phone_feed_screen` | `{A['phone_1750']}`, `_overlay.png`, `{A['phone_1809']}`, `{A['phone_1733']}` | S01–04, S09–10, S12–14, S22–23, S27, S36, S38, S47 |",
        "",
        "## 4. ล็อกความต่อเนื่องครบ 7 หมวด",
        "- **ตัวละครและเครื่องแต่งกาย:** `TON=02/02A`, `G03=W05/T05`, `G01=26/26A` (ลุงเสื้อส้ม), `G02=W08/T08` (มือขวาพันผ้าหลัง S14), `รปภ.=05/05A` (17:33) → `05/Z05` (17:50), `แม่ค้า=08/08A`, `วิน=07/07A` • ห้ามใช้ `W16/T16`, `T09/T10` และห้ามตัวประกอบเสื้อเหลืองในเฟรม G03",
        "- **บัตรเทปเหลือง G03:** `creative/p3g/art/prop_g03_card_yellow_tape/prop_g03_card_yellow_tape.glb` (`#F2C92E`, พับ 28° ชี้ลงซ้าย `18×12 มม.`, กระดุมหน้าจริงเม็ดที่ 3 `F2940`, S47 ใช้ S14 จริง `F736–742` + ค้าง `F742` 41f ห้ามกลับด้าน)",
        "- **วิทยุเทปชมพู รปภ.:** `prop_guard_radio_pink_tape.glb` (`#E0488A`, พับ 22° ขวาล่าง `+X`, PTT `-X`, สายคล้องข้อมือ S11) แยกขาดจากเทปเหลือง G03",
        "- **ป้ายสถานี/เส้นทาง:** ซ้ายไปขวา `E3→E10` (`E5` ขวา `E4` ใน S05/S21/S24 และขบวนเข้าอโศกวิ่งขวาไปซ้าย `E10→E5` ใน S35–40); S20 เห็นทั้งป้ายเคหะและทางลงถนนโดยไม่มีเลขทางออกเดา",
        "- **โทรศัพท์และหน้าจอ:** ใช้ `phone_light.glb` + ชุดจอฟีด 4 ไฟล์ไร้แบรนด์จริง ตรงคำพูดและเวลา V5.1 ทุกช็อต",
        "",
        "## 5. ตารางสรุปรายช็อตครบ 49 ช็อต (`EP001 V5.1 · S01–S49`)",
        "*(Path ระดับไฟล์ + Attachment Socket + คิวส่ง `03 มูฟ` ครบถ้วนอยู่ใน `ep001_shot_asset_manifest.json`)*",
        "",
        "| Shot | Frames | Prio | Status | Crowd Mode | Cast | Key Assets |",
        "|---|---|---|---|---|---|---|",
    ]
    for s in shots:
        f0, f1 = s["frameInclusive"]
        cast_str = ", ".join(f"{a['characterId']}/{a['outfitId']}" for a in s["actors"][:4]) or "—"
        keys = [e["assetId"] for e in s["environment"][:1]] + [p["assetId"] for p in s["props"][:2]] + [x["assetId"] for x in s["signsAndUI"][:2]]
        key_str = ", ".join(f"`{k}`" for k in keys) or "2D Graphic"
        st_short = "READY" if s["artStatus"] == "READY" else "READY+P2"
        cm = "Grey-BG" if s["crowdMode"] == "hero_plus_grey_silhouette_bg" else ("Hero" if s["crowdMode"] == "hero_only" else "—")
        md.append(f"| {s['shotId']} | F{f0}–{f1} | {s['priority']} | {st_short} | {cm} | {cast_str} | {key_str} |")

    handoff_path = os.path.join(BASE_DIR, "EP001_ROUGH_CUT_ART_HANDOFF.md")
    with open(handoff_path, "w", encoding="utf-8") as f:
        f.write("\n".join(md) + "\n")

    print(f"V5.1 Manifest written: {manifest_path} ({os.path.getsize(manifest_path):,} B)")
    print(f"V5.1 Handoff written : {handoff_path} ({os.path.getsize(handoff_path):,} B)")
    print(f"Shots: {len(shots)} | Priority: {prio_counts} | Status: {status_counts} | Grey-BG Crowd Shots: {len(grey_crowd_shots)}")


if __name__ == "__main__":
    main()
