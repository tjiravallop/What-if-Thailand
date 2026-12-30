#!/usr/bin/env python3
"""
Generate complete 49-shot EP001 V4 Rough Cut Asset Manifest (JSON)
and OneScene / 03 Motion Handoff Guide (Markdown).

Source of Truth:
  - Script: EP001_DIRECTION_V4.md (2c8d5cf / 3f4aeec, 24 fps, F0-3239, 49 shots, 22 beats)
  - Continuity Locks:
      * G03 = W05/T05 (owner recast lock, cast.csv untouched, W16/T16 archived)
      * prop_g03_card_yellow_tape (#F2C92E, 28 deg down-left fold, real 3rd front button at F2940)
      * prop_guard_radio_pink_tape (#E0488A, 22 deg bottom-right fold, strictly separated from G03 yellow tape)
      * internalOnly = true on all assets
"""
import json
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
REPO_ROOT = os.path.abspath(os.path.join(BASE_DIR, "..", "..", ".."))

# Verified canonical repo asset paths (checked on disk)
A = {
    # New P0/P1 Production Art assets (this branch)
    "radio_pink_glb": "episodes/EP001/art_production/props/prop_guard_radio_pink_tape/prop_guard_radio_pink_tape.glb",
    "radio_pink_spec": "episodes/EP001/art_production/props/prop_guard_radio_pink_tape/prop_guard_radio_pink_tape.json",
    "route_overhead": "episodes/EP001/art_production/signs/sign_route_strip_e4_e5_overhead.png",
    "route_green": "episodes/EP001/art_production/signs/sign_route_strip_e4_e5_6stations_green.png",
    "route_red": "episodes/EP001/art_production/signs/sign_route_strip_e4_e5_6stations_red.png",
    "sign_kheha": "episodes/EP001/art_production/signs/sign_return_to_kheha_landing.png",
    "sign_kheha_decal": "episodes/EP001/art_production/signs/sign_return_to_kheha_landing_decal.png",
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
    "info_pillar": "creative/environments/handoff/props_library/Thai_Props_BTS/bts_info_pillar.png",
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

# Continuity-locked actors (zero W16/T16, zero yellow crowd outfits in G03 frames)
ACT = {
    "TON": {"role": "Protagonist (ตัวเอก)", "characterId": "02", "outfitId": "02A", "rig": "R01"},
    "G03": {"role": "G03 เสื้อฟ้า (บัตรเทปเหลือง)", "characterId": "W05", "outfitId": "T05", "rig": "R02", "lockNote": "Owner recast lock replacing W16/T16; cast.csv untouched"},
    "GUARD_OK": {"role": "รปภ. (ก่อนกลายร่าง 17:33)", "characterId": "05", "outfitId": "05A", "rig": "R01"},
    "GUARD_Z": {"role": "รปภ. (ติดเชื้อ 17:50)", "characterId": "05", "outfitId": "Z05", "rig": "R01"},
    "G01": {"role": "G01 เสื้อส้มกุมแขนซ้าย", "characterId": "26", "outfitId": "26A", "rig": "R01"},
    "G02": {"role": "G02 เสื้อเทามือขวาพันผ้า", "characterId": "W08", "outfitId": "T08", "rig": "R02"},
    "UNCLE": {"role": "ลุงก้มเก็บวิทยุ", "characterId": "03", "outfitId": "03A", "rig": "R01"},
    "VENDOR": {"role": "แม่ค้าลูกชิ้น", "characterId": "08", "outfitId": "08A", "rig": "R02"},
    "WIN": {"role": "พี่วินมอเตอร์ไซค์", "characterId": "07", "outfitId": "07A", "rig": "R01"},
    "CROWD_M": {"role": "ผู้โดยสารประกอบ (ชาย)", "characterId": "01", "outfitId": "01A", "rig": "R01"},
    "CROWD_F": {"role": "ผู้โดยสารประกอบ (หญิง)", "characterId": "13", "outfitId": "13A", "rig": "R02"},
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
    # (shotId, beatId, title, f0, f1, priority, actors, envs, props, signs_ui, placeholders, motion_03, continuity_note)
    raw = [
        ("S01", "b01_visual_shock_crane", "ราวสั่น", 0, 35, "P0",
         ["CROWD_M", "CROWD_F"],
         [env("asok_stairs_ep001_kit", "asok_stairs_kit", "NEW_EP001", "Use heroRailGrp x=6.00 + setRailVibration()"),
          env("material_library_p3", "mat_lib", "EXISTING_LIBRARY")],
         [], [], [],
         "03: มือขวาเปียกกำราว x=6.00 ที่ [6.00,0.27,8.68] แล้วหลุดพร้อมแรงกระแทกจากคนสวนขึ้นหลังเฟรม",
         "ใช้ราวซ้าย x=6.00 เดียวกับ S02/S19"),

        ("S02", "b01_visual_shock_crane", "ฝูงชนสวนกัน", 36, 71, "P0",
         ["CROWD_M", "CROWD_F"],
         [env("asok_stairs_ep001_kit", "asok_stairs_kit", "NEW_EP001", "Enable skywalkS02 + gridlockStreet"),
          env("material_library_p3", "mat_lib", "EXISTING_LIBRARY")],
         [],
         [prop("bts_sign_e4_asok", "sign_e4", "EXISTING_LIBRARY", note="Mounted on asokSignMount [5.15,2.75,7.12]")],
         ["P2: Rain streak particle layer (handled by OneScene physics_fx.js)"],
         "03: ฝูงชนสวนกันบนบันไดอโศก (คนลงเบรก คนขึ้นชนไหล่) หยุดก่อนหัวบังกล้องลดระดับ",
         "อโศก 18:00 เชื่อมแกนราวเดียวกับ S01"),

        ("S03", "b02_flash_shock_1750", "ภาพที่ค้างในฟีด", 72, 119, "P0",
         ["GUARD_Z"],
         [env("bts_stage_p3", "bts_stage", "EXISTING_LIBRARY", "Train door vertical frame"),
          env("t15_platform_ref", "env_t15", "EXISTING_LIBRARY")],
         [prop("prop_guard_radio_pink_tape", "radio_pink_glb", "NEW_EP001", "waist_belt_left -> free_fall",
               "22-deg pink tape corner visible on impact")],
         [prop("phone_feed_1750_asok_overlay", "phone_1750_ov", "NEW_EP001", note="Full-frame transparent mobile feed HUD 'ถ่าย 17:50 อโศก'")],
         [],
         "03: วิทยุหลุดจากเอว 05/Z05 ร่วงชนขอบประตู ตัดก่อนเห็นมือคนเก็บ",
         "เทปชมพู #E0488A ของ รปภ. เท่านั้น ห้ามสลับกับเทปเหลือง G03"),

        ("S04", "b03_hook_subversion_99pct", "เลือกก่อนรู้ผล", 120, 179, "P0",
         ["TON"],
         [env("bts_stage_p3", "bts_stage", "EXISTING_LIBRARY", "Inbound BTS train interior"),
          env("t17_train_ref", "env_t17", "EXISTING_LIBRARY")],
         [prop("phone_light", "phone_glb", "EXISTING_LIBRARY", "hand_right_grip", "Mount phone_feed_1750_asok on front glass")],
         [prop("phone_feed_1750_asok", "phone_1750", "NEW_EP001", note="3D screen texture on phone_light.glb"),
          prop("sign_route_strip_e4_e5_overhead", "route_overhead", "NEW_EP001", note="Overhead door route strip")],
         [],
         "03: นิ้วโป้งหยุดเลื่อนจอ สายตา TON เงยจากมือถือไปผังเหนือประตู",
         "18:00 มุ่งหน้าอโศก คง S04 แบบคำถาม"),

        ("S05", "b03_hook_subversion_99pct", "รอฟังคำตอบ", 180, 215, "P0",
         ["TON"],
         [env("bts_stage_p3", "bts_stage", "EXISTING_LIBRARY", "Door header POV")],
         [],
         [prop("sign_route_strip_e4_e5_overhead", "route_overhead", "NEW_EP001", note="E5 พร้อมพงษ์ sits strictly 1 stop RIGHT of E4 อโศก")],
         [],
         "03: นิ้วชี้ค้างใต้ชื่อพร้อมพงษ์ (ข้อมือชดเชยแรงโยกรถ ไม่แตะจุดอโศก) เว้นท้าย 12f",
         "พร้อมพงษ์อยู่ขวาอโศก 1 จุดตรงกับ S21/S24/S35-40"),

        ("S06", "b04_meatball_bus_gag_6s", "ลงไปซื้อ", 216, 287, "P1",
         ["CROWD_M", "VENDOR"],
         [env("pack_bkk_street", "street_pack", "EXISTING_LIBRARY", "Sukhumvit roadside bus stop"),
          env("t19_street_ref", "env_t19", "EXISTING_LIBRARY")],
         [prop("thai_grill_skewer_cart", "meatball_cart", "EXISTING_LIBRARY", note="Right foreground cart"),
          prop("t19_side_bus_bmta_cream_red", "bus_side", "EXISTING_LIBRARY", note="Left cream-red BMTA bus")],
         [prop("bkk_sign_sukhumvit_rd", "sign_sukhumvit", "EXISTING_LIBRARY", note="Bus stop / Sukhumvit pole separating bus & cart")],
         ["P2: Meatball skewer prop in hand (simple cylinder + 3 spheres placeholder for Rough Cut)"],
         "03: ผู้โดยสารก้าวลงรถเมล์รับไม้ลูกชิ้นจากแม่ค้า รถจอดนิ่งตรงเสา",
         "ตำแหน่งรถเมล์เทียบเสาต้องล็อกเดิมไป S07"),

        ("S07", "b04_meatball_bus_gag_6s", "ตำแหน่งเดิม", 288, 359, "P1",
         ["CROWD_M", "VENDOR"],
         [env("pack_bkk_street", "street_pack", "EXISTING_LIBRARY"),
          env("t19_street_ref", "env_t19", "EXISTING_LIBRARY")],
         [prop("thai_grill_skewer_cart", "meatball_cart", "EXISTING_LIBRARY"),
          prop("t19_side_bus_bmta_cream_red", "bus_side", "EXISTING_LIBRARY", note="Same bus position & door scuff")],
         [prop("bkk_sign_sukhumvit_rd", "sign_sukhumvit", "EXISTING_LIBRARY")],
         ["P2: Single remaining meatball on wooden skewer placeholder", "P2: Bus driver seated silhouette inside cab"],
         "03: คนเดิมถือไม้เหลือลูกเดียวก้าวกลับขึ้นรถเมล์คันเดิม",
         "รถเมล์ไม่ขยับจากเสาป้ายของ S06"),

        ("S08", "b05_tilt_up_bts_asok", "เงาบนหลังคา", 360, 419, "P1",
         ["VENDOR"],
         [env("pack_bkk_street", "street_pack", "EXISTING_LIBRARY", "Tilt up BTS viaduct beam"),
          env("bts_stage_p3", "bts_stage", "EXISTING_LIBRARY", "Elevated viaduct silhouette")],
         [prop("thai_grill_skewer_cart", "meatball_cart", "EXISTING_LIBRARY")],
         [prop("bkk_sign_asok_intersection", "sign_asok_rd", "EXISTING_LIBRARY")],
         ["P2: Meatball skewer tongs placeholder"],
         "03: แม่ค้าหยุดพลิกไม้แล้วเงยหน้าตามแสงไฟขบวนรถ (เริ่มโหมดค่ำ F400)",
         "เปลี่ยนแสงเข้าสู่โหมดค่ำ F400"),

        ("S09", "b05_tilt_up_bts_asok", "คนรอถอย", 420, 479, "P1",
         ["CROWD_M", "CROWD_F"],
         [env("bts_stage_p3", "bts_stage", "EXISTING_LIBRARY", "Asok platform diagonal view"),
          env("t15_platform_ref", "env_t15", "EXISTING_LIBRARY")],
         [],
         [prop("bts_sign_e4_asok", "sign_e4", "EXISTING_LIBRARY"),
          prop("bts_sign_mind_the_gap", "sign_mind_gap", "EXISTING_LIBRARY"),
          prop("phone_feed_1750_asok_overlay", "phone_1750_ov", "NEW_EP001", note="Re-enter 17:50 clip framing")],
         [],
         "03: แถวหน้าถ่ายน้ำหนักถอยหลัง คนด้านหลังยังเดินเข้าจนช่องว่างหาย",
         "กรอบคลิป 17:50 อโศก"),

        ("S10", "b06a_clip_1750_part1", "รปภ. เซ", 480, 539, "P0",
         ["GUARD_Z", "CROWD_M"],
         [env("bts_stage_p3", "bts_stage", "EXISTING_LIBRARY", "T15 chest-level door frame"),
          env("t15_platform_ref", "env_t15", "EXISTING_LIBRARY")],
         [prop("prop_guard_radio_pink_tape", "radio_pink_glb", "NEW_EP001", "waist_belt_left", "Clipped on guard belt before brushing off")],
         [prop("phone_feed_1750_asok_overlay", "phone_1750_ov", "NEW_EP001")],
         [],
         "03: 05/Z05 ก้าวลงพลาด ไหล่ตามช้ากว่าสะโพก มือปัดโดนวิทยุที่เข็มขัด",
         "ตัวละคร 05/Z05 + วิทยุเทปชมพูที่เอว"),

        ("S11", "b06a_clip_1750_part1", "จำสีนี้", 540, 599, "P0",
         ["GUARD_Z"],
         [env("bts_stage_p3", "bts_stage", "EXISTING_LIBRARY", "Platform floor yellow tactile edge")],
         [prop("prop_guard_radio_pink_tape", "radio_pink_glb", "NEW_EP001", "world_floor_drop",
               "Macro 3/4 low angle: wrist strap tightens then slacks, radio rolls pink tape face-up showing 22-deg corner")],
         [prop("bts_sign_mind_the_gap", "sign_mind_gap", "EXISTING_LIBRARY")],
         [],
         "03: แรงตกและหมุนวิทยุบนพื้นให้ด้านหน้าเทปชมพู + มุมพับ 22 องศาหงายชัดตรงกับ S30",
         "ลายเทปชมพูและมุมพับต้องตรงกับ S03 และ S30 100%"),

        ("S12", "b06b_protagonist_react_cu", "อย่าเก็บ", 600, 647, "P1",
         ["TON"],
         [env("bts_stage_p3", "bts_stage", "EXISTING_LIBRARY", "Inbound train interior CU")],
         [prop("phone_light", "phone_glb", "EXISTING_LIBRARY", "hand_right_grip", "Emits subtle under-eye phone glow")],
         [],
         [],
         "03: ตา TON ไล่ลงซ้ายก่อน คางตาม ปากอ้าจะห้ามแต่ไม่ทัน",
         "ต่อเนื่องจาก S04 ในตู้ขบวนเดียวกัน"),

        ("S13", "b06c_clip_1750_part2", "มือที่คว้า", 648, 707, "P0",
         ["UNCLE", "GUARD_Z"],
         [env("bts_stage_p3", "bts_stage", "EXISTING_LIBRARY", "T15 knee-level platform"),
          env("t15_platform_ref", "env_t15", "EXISTING_LIBRARY")],
         [prop("prop_guard_radio_pink_tape", "radio_pink_glb", "NEW_EP001", "hand_right_offer_uncle",
               "Uncle lifts radio halfway from left; guard grabs wrist from right")],
         [prop("phone_feed_1750_asok_overlay", "phone_1750_ov", "NEW_EP001")],
         [],
         "03: ลุง 03/03A ยื่นวิทยุเทปชมพูขึ้นครึ่งทาง มือ รปภ. 05/Z05 ปิดรอบแขน ศอกลุงสะดุด",
         "วิทยุชิ้นเดียวกับ S11"),

        ("S14", "b06c_clip_1750_part2", "ก่อนนิ้วบัง", 708, 767, "P0",
         ["G01", "G02", "G03", "GUARD_Z", "UNCLE"],
         [env("bts_stage_p3", "bts_stage", "EXISTING_LIBRARY", "Wide static axis T15"),
          env("t15_platform_ref", "env_t15", "EXISTING_LIBRARY")],
         [prop("prop_g03_card_yellow_tape", "card_yellow_glb", "EXISTING_P3G", "chest_button_3_W05",
               "CRITICAL F742 evidence frame: G03 W05/T05 on left with 28-deg down-left yellow tape readable BEFORE finger occlusion at F744"),
          prop("prop_guard_radio_pink_tape", "radio_pink_glb", "NEW_EP001", "world_floor_drop", "Secondary prop near guard/uncle")],
         [prop("bts_sign_e4_asok", "sign_e4", "EXISTING_LIBRARY"),
          prop("phone_feed_1750_asok_overlay", "phone_1750_ov", "NEW_EP001")],
         ["P2: Camera-holder foreground finger occlusion silhouette at F744 (2D/3D soft foreground shape)"],
         "03: G01 (ขวา) G02 (กลาง มือขวายังไม่พันผ้า) G03 W05/T05 (ซ้าย) แตกออกเห็นชัด F724-743; ล็อก F742 เป็นภาพหลักฐานจริงส่งต่อ S47 ห้ามกลับด้าน",
         "เก็บ F742 จริงห้ามวาดแทน; G03=W05/T05; G02 มือขวายังไม่พันผ้า"),

        ("S15", "b07_scope_reveal_gridlock_hybrid", "ถนนใต้สถานี", 768, 827, "P1",
         ["CROWD_M", "CROWD_F"],
         [env("pack_bkk_street", "street_pack", "EXISTING_LIBRARY", "Elevated crane drop between BTS piers & vehicles"),
          env("t19_street_ref", "env_t19", "EXISTING_LIBRARY")],
         [prop("t19_front_bus_bmta_cream_red", "bus_front", "EXISTING_LIBRARY", note="Same cream-red bus from S06-07"),
          prop("t19_side_taxi_green_yellow", "taxi_side", "EXISTING_LIBRARY"),
          prop("t19_side_taxi_pink", "taxi_pink", "EXISTING_LIBRARY")],
         [prop("bkk_sign_asok_intersection", "sign_asok_rd", "EXISTING_LIBRARY")],
         [],
         "03: คนแทรกช่องว่างระหว่างรถที่หยุดนิ่ง ล้อไม่หมุน",
         "อโศก 18:01 ฝนกลับ เชื่อมรถเมล์คันเดิมจาก S06-07"),

        ("S16", "b07_scope_reveal_gridlock_hybrid", "คนแยกกัน", 828, 875, "P1",
         ["G01", "G02"],
         [env("pack_bkk_street", "street_pack", "EXISTING_LIBRARY", "Roadside with taxi foreground & underpass right")],
         [prop("t19_side_taxi_green_yellow", "taxi_side", "EXISTING_LIBRARY", note="Foreground green-yellow taxi")],
         [],
         ["P2: White bandage wrap on G02 W08/T08 right hand (cross-episode EP002 S01 continuity)"],
         "03: G01 (26/26A เสื้อส้ม) กุมแขนซ้ายเดินออกขวา; G02 (W08/T08 เสื้อเทา) มือขวาพันผ้าเอื้อมจับด้ามประตูแท็กซี่",
         "เช็กข้ามตอน: G01 กุมแขนซ้าย -> คิว 085; G02 มือขวาพันแล้ว -> แท็กซี่ EP002 S01"),

        ("S17", "b07_scope_reveal_gridlock_hybrid", "ขึ้นได้ ไปไม่ได้", 876, 935, "P1",
         ["G02"],
         [env("pack_bkk_street", "street_pack", "EXISTING_LIBRARY", "Low beside taxi wheel")],
         [prop("t19_side_taxi_green_yellow", "taxi_side", "EXISTING_LIBRARY"),
          prop("t19_side_taxi_pink", "taxi_pink", "EXISTING_LIBRARY", note="Adjacent car reflection")],
         [],
         ["P2: Taxi rear door swing & suspension dip rig/2.5D card for Rough Cut"],
         "03: G02 มุดตัวเข้าแท็กซี่ ดึงประตูปิด ล้อรถยังคงนิ่งสนิท",
         "รถทุกคันบนถนนขยับไม่ได้"),

        ("S18", "b07b_status_card_1_fail", "ทางแรกตัน", 936, 1031, "P1",
         [],
         [env("pack_bkk_street", "street_pack", "EXISTING_LIBRARY", "Frozen street plate from S15-17")],
         [prop("topdown_bus_bmta_cream_red", "bus_top", "EXISTING_LIBRARY"),
          prop("topdown_taxi_green_yellow", "taxi_top", "EXISTING_LIBRARY")],
         [],
         ["P2: 2D Motion Graphic red blocked route line from stair exit to vehicle rear (OneScene 2d_insert)"],
         "03: ไม่มีคีย์ท่าหลัก (ฝูงชนพื้นหลังเคลื่อนช้าขณะเส้นทางถนนขึ้นสีแดง)",
         "ทางถนนตัน ไม่ปิดล้อรถ"),

        ("S19", "b08_stairs_bottleneck_pov", "ซ้ายที่คนเบียด", 1032, 1103, "P0",
         ["G03", "CROWD_M", "CROWD_F"],
         [env("asok_stairs_ep001_kit", "asok_stairs_kit", "NEW_EP001", "Exact 6f07468 / bf54b40 coords, NO column at z=7.20"),
          env("asok_blockout_spec", "asok_blockout", "EXISTING_P3G")],
         [prop("prop_g03_card_yellow_tape", "card_yellow_glb", "EXISTING_P3G", "chest_button_3_W05_hidden",
               "Mounted on W05/T05 front chest — MUST NOT read clearly in S19 POV")],
         [],
         [],
         "03: ใช้เส้นทางและท่า 6dbbac8/d705c87 เดิม: G03 W05/T05 มือเปล่าลงซ้าย, คนล่างล้ม, คนหน้ากางแขนยัน",
         "คิวร่วม #1: ตาม G03 ลงซ้ายได้โดยไม่เห็นบัตรชัด"),

        ("S20", "b08_stairs_bottleneck_pov", "เธอเปลี่ยนทาง", 1104, 1163, "P0",
         ["G03", "CROWD_M"],
         [env("asok_stairs_ep001_kit", "asok_stairs_kit", "NEW_EP001", "Set s20CutawayRail.visible=false for unobstructed MS side view")],
         [prop("prop_g03_card_yellow_tape", "card_yellow_glb", "EXISTING_P3G", "chest_button_3_W05_hidden",
               "Hidden by arm/shoulder turn")],
         [prop("sign_return_to_kheha_landing_decal", "sign_kheha_decal", "NEW_EP001",
               note="Mounted on khehaSignMount [4.58,0.85,10.12]; NO unverified Exit numbers")],
         [],
         "03: เสื้อฟ้า W05/T05 ปักเท้าบนชานพัก มือซ้ายแตะต้นแขนขวาแวบเดียวกลางภาพ (ซ่อนสายบัตร) หันไหล่ก่อนสะโพก เลี้ยวกลับขึ้นสถานี",
         "V4 ปรับใหม่: แตะต้นแขนขวาแวบเดียว + จบที่ป้ายไปทางเคหะ (ไม่มีเลขทางออกเดา)"),

        ("S21", "b08_stairs_bottleneck_pov", "สวนทางหนึ่งสถานี", 1164, 1223, "P0",
         ["G03"],
         [env("bts_stage_p3", "bts_stage", "EXISTING_LIBRARY", "Outbound train interior looking out door")],
         [prop("prop_g03_card_yellow_tape", "card_yellow_glb", "EXISTING_P3G", "chest_button_3_W05_hidden",
               "Hidden behind shoulder as G03 faces away")],
         [prop("bts_sign_e4_asok", "sign_e4", "EXISTING_LIBRARY", note="Platform wall [4.596,2.67,0.0]"),
          prop("sign_route_strip_e4_e5_overhead", "route_overhead", "NEW_EP001", note="Train header E4 -> E5 [1.31,2.38,0.0]")],
         [],
         "03: G03 W05/T05 ก้าวขึ้นรถขาออกหันหลังให้กล้อง ซ่อนสายบัตรหลังไหล่ ก่อนประตูปิด",
         "18:04 อโศก -> พร้อมพงษ์; เห็นทั้งป้ายอโศกและผัง E4->E5"),

        ("S22", "b09_social_feed_1809", "กลับมาที่คุณ", 1224, 1295, "P1",
         ["TON"],
         [env("bts_stage_p3", "bts_stage", "EXISTING_LIBRARY", "Inbound train OTS")],
         [prop("phone_light", "phone_glb", "EXISTING_LIBRARY", "hand_right_grip", "Display phone_feed_1809_warning")],
         [prop("phone_feed_1809_warning", "phone_1809", "NEW_EP001"),
          prop("bts_sign_e6_thonglo", "sign_e6", "EXISTING_LIBRARY", note="Distant Thong Lo platform sign outside window")],
         [],
         "03: นิ้วโป้ง TON ปัดจอหนึ่งครั้งแล้วหยุดที่โพสต์เตือน 18:09",
         "18:09 ทองหล่อ -> พร้อมพงษ์; ภาพในโพสต์ตรงกับ S03"),

        ("S23", "b09_social_feed_1809", "คำแนะนำตรงใจ", 1296, 1367, "P1",
         ["TON"],
         [],
         [],
         [prop("phone_feed_1809_warning", "phone_1809", "NEW_EP001",
               note="2D zoom onto static warning card: 'ใครจะเข้าอโศก ลงพร้อมพงษ์ก่อนนะ!' + 18.4K แชร์")],
         [],
         "03: นิ้วโป้งเลื่อนพ้นบรรทัดเผยยอด 18.4K (ข้อความไม่ขยับ)",
         "ใช้ข้อความโพสต์ตรงตามบท V4"),

        ("S24", "b09b_status_card_2_safe_trap", "คำตอบสีเขียว", 1368, 1463, "P0",
         [],
         [],
         [],
         [prop("sign_route_strip_e4_e5_6stations_green", "route_green", "NEW_EP001",
               note="Crop E4-E5 keeping Phrom Phong on RIGHT lit green, no red X yet")],
         ["P2: Small win-moto route icon extension from E5 node (OneScene 2d_insert)"],
         "03: ไม่มีคีย์ตัวละคร (2D graphic hold)",
         "ผังแกนเดียวกับ S05 และเตรียมพลิกเป็นแดงใน S40"),

        ("S25", "b09c_protagonist_relieved", "แตะผ่าน", 1464, 1523, "P1",
         ["TON"],
         [env("bts_stage_p3", "bts_stage", "EXISTING_LIBRARY", "Phrom Phong concourse fare gate area")],
         [prop("bts_fare_gate_unit", "fare_gate", "EXISTING_LIBRARY", note="Hero foreground tap reader")],
         [prop("sign_e5_phromphong", "sign_e5", "NEW_EP001", note="Visible behind hand")],
         ["P2: BTS transit card (flat 85x54mm card placeholder in TON right hand)"],
         "03: ข้อมือ TON ลดแตะบัตรค้าง รอไฟเปลี่ยนแล้วจึงยกมือ ไม้กั้นเปิด",
         "18:11 ป้าย E5 พร้อมพงษ์ต้องอ่านชัด"),

        ("S26", "b09c_protagonist_relieved", "โล่งครั้งแรก", 1524, 1583, "P1",
         ["TON", "CROWD_M"],
         [env("pack_bkk_street", "street_pack", "EXISTING_LIBRARY", "Phrom Phong exit canopy looking toward distant win queue")],
         [prop("t19_side_scooter_red", "scooter_red", "EXISTING_LIBRARY", note="Distant win-moto queue")],
         [prop("sign_e5_phromphong", "sign_e5", "NEW_EP001")],
         [],
         "03: TON ไหล่ตก ผ่อนกราม สูดลม ยิ้มมุมปาก แล้วล้วงมือถืออีกครั้ง",
         "ปูอารมณ์โล่งก่อนย้อนเข้า S27"),

        ("S27", "b10a_logic_twist_worry", "ค้างที่ภาพเดิม", 1584, 1655, "P1",
         ["TON"],
         [env("pack_bkk_street", "street_pack", "EXISTING_LIBRARY", "Under Phrom Phong shelter OTS")],
         [prop("phone_light", "phone_glb", "EXISTING_LIBRARY", "hand_left_hold", "Display phone_feed_1750_asok")],
         [prop("phone_feed_1750_asok", "phone_1750", "NEW_EP001", note="Thumb pauses at timestamp 'ถ่าย 17:50 อโศก'")],
         [],
         "03: หัวแม่มือจะกดปิดคลิปแต่ชะงักตรงป้ายเวลา 17:50 แล้วปัดย้อน 1 โพสต์",
         "เชื่อมต่อเวลา 17:50 ไปหาคลิป 17:33"),

        ("S28", "b10a_logic_twist_worry", "ย้อนจากปลายทาง", 1656, 1727, "P1",
         ["TON"],
         [env("pack_bkk_street", "street_pack", "EXISTING_LIBRARY", "End of Phrom Phong win queue")],
         [prop("phone_light", "phone_glb", "EXISTING_LIBRARY", "hand_left_hold")],
         [],
         [],
         "03: คิ้วขมวดทีละข้าง ลมหายใจสั้นลง เท้าหยุดที่ท้ายแถว",
         "เสียงวิทยุซ่าเข้าก่อนภาพ 5f"),

        ("S29", "b10b_clip_1745_part1", "อีกคลิป ก่อนอโศก", 1728, 1799, "P0",
         ["GUARD_OK", "CROWD_M"],
         [env("bts_stage_p3", "bts_stage", "EXISTING_LIBRARY", "T17 train interior tilted from seat"),
          env("t17_train_ref", "env_t17", "EXISTING_LIBRARY")],
         [prop("prop_guard_radio_pink_tape", "radio_pink_glb", "NEW_EP001", "hand_right_ptt",
               "Guard 05/05A healthy, leaning on pole, raising pink-tape radio to mouth")],
         [],
         ["P2: Clip timestamp overlay 'ถ่าย 17:33' (text HUD in OneScene)"],
         "03: รถโยก รปภ. 05/05A พิงเสา ยังยืนได้ ยกวิทยุเทปชมพูเข้าหาปาก",
         "รปภ. ยังเป็น 05/05A (ก่อนกลายร่าง) + วิทยุเทปชมพูเครื่องเดิม"),

        ("S30", "b10b_clip_1745_part1", "รอยพันเดียวกัน", 1800, 1871, "P0",
         ["GUARD_OK"],
         [env("bts_stage_p3", "bts_stage", "EXISTING_LIBRARY", "T17 OTS CU")],
         [prop("prop_guard_radio_pink_tape", "radio_pink_glb", "NEW_EP001", "hand_right_ptt",
               "CRITICAL continuity: thumb on -X PTT button while 22-deg pink tape folded corner matches S11 screen position")],
         [],
         [],
         "03: นิ้วโป้ง 05/05A กดปุ่ม PTT ด้าน -X ค้าง มือสั่นเล็กน้อยหลังออกแรง อย่าให้นิ้วบังมุมพับเทปชมพูด้าน +X",
         "ยืนยันวิทยุเทปชมพูเครื่องเดียวกับ S03/S11"),

        ("S31", "b10c_protagonist_shock_cu", "ยังขอความช่วยเหลือ", 1872, 1943, "P1",
         ["TON"],
         [env("pack_bkk_street", "street_pack", "EXISTING_LIBRARY")],
         [prop("phone_light", "phone_glb", "EXISTING_LIBRARY", "hand_left_hold")],
         [],
         [],
         "03: รูม่านตาหยุด กรามเกร็ง นิ้วเร่งปุ่มเสียงข้างเครื่อง",
         "คงระยะ CU ไม่ซูมขยายตา"),

        ("S32", "b10d_clip_1745_part2_bangchak", "ชวนฟัง", 1944, 1991, "P1",
         ["GUARD_OK", "CROWD_F"],
         [env("bts_stage_p3", "bts_stage", "EXISTING_LIBRARY", "T17 wide; NO station name visible yet"),
          env("t17_train_ref", "env_t17", "EXISTING_LIBRARY")],
         [prop("prop_guard_radio_pink_tape", "radio_pink_glb", "NEW_EP001", "hand_right_lowered")],
         [],
         ["P2: Train ceiling PA speaker grille mesh (simple recessed box/vent on ceiling of bts_stage.js)"],
         "03: รปภ. ลดวิทยุลง คนข้างหลังเงยหน้ามองลำโพงเพดาน",
         "ห้ามเห็นป้ายชื่อสถานีใน S32"),

        ("S33", "b10d_clip_1745_part2_bangchak", "ช่องว่าง", 1992, 2015, "P1",
         ["TON"],
         [env("pack_bkk_street", "street_pack", "EXISTING_LIBRARY", "Rain outside canopy")],
         [prop("phone_light", "phone_glb", "EXISTING_LIBRARY", "hand_right_near_ear")],
         [],
         [],
         "03: ECU หู TON เอียงรับเสียง กลั้นหายใจสั้น ๆ ไม่ขยับปาก",
         "F1992-2010 ลดพื้นเสียง 19f ไม่มีซับ"),

        ("S34", "b10d_clip_1745_part2_bangchak", "ชื่อที่เปลี่ยนเรื่อง", 2016, 2111, "P1",
         [],
         [env("bts_stage_p3", "bts_stage", "EXISTING_LIBRARY", "Tilt up grab-pole to ceiling PA speaker")],
         [],
         [],
         ["P2: Overhead PA speaker grille + swinging BTS grab-strap ring (physics_fx.js pendulum)"],
         "03: ห่วงจับแกว่งผ่านครั้งเดียวแล้วปล่อยลำโพงโล่งก่อนคำว่า 'บางจาก' F2064",
         "ซับ 'บางจาก' ห้ามขึ้นก่อน F2064"),

        ("S35", "b11a_bts_6stations_counting", "เริ่มนับที่ต้นทาง", 2112, 2183, "P0",
         [],
         [],
         [],
         [prop("sign_route_strip_e4_e5_6stations_red", "route_red", "NEW_EP001",
               note="Zoom right segment (E10 บางจาก #1), inbound travel RIGHT->LEFT"),
          prop("bts_sign_e10_bangchak", "sign_e10", "EXISTING_LIBRARY", note="Optional inset reference")],
         [],
         "03: ไม่มีคีย์ตัวละคร (2D animated station reveal #1 บางจาก)",
         "ทิศทางขวาไปซ้ายตรงกับ S05/S36-40"),

        ("S36", "b11a_bts_6stations_counting", "สองกับสาม", 2184, 2267, "P0",
         ["TON"],
         [env("pack_bkk_street", "street_pack", "EXISTING_LIBRARY", "OTS over right shoulder")],
         [prop("phone_light", "phone_glb", "EXISTING_LIBRARY", "hand_left_hold", "Display phone_feed_1733_clip_map")],
         [prop("phone_feed_1733_clip_map", "phone_1733", "NEW_EP001", note="Shows #2 อ่อนนุช & #3 พระโขนง right-to-left"),
          prop("bts_sign_e9_onnut", "sign_e9", "EXISTING_LIBRARY"),
          prop("bts_sign_e8_phrakhanong", "sign_e8", "EXISTING_LIBRARY")],
         [],
         "03: นิ้ว TON เลื่อนไปอ่อนนุช หยุด แล้วไปพระโขนง แยก 2 จังหวะ",
         "ทิศเดียวกับ S35"),

        ("S37", "b11a_bts_6stations_counting", "สี่กับห้า", 2268, 2351, "P0",
         [],
         [],
         [],
         [prop("sign_route_strip_e4_e5_6stations_red", "route_red", "NEW_EP001",
               note="Pan strip left revealing #4 เอกมัย & #5 ทองหล่อ"),
          prop("bts_sign_e7_ekkamai", "sign_e7", "EXISTING_LIBRARY"),
          prop("bts_sign_e6_thonglo", "sign_e6", "EXISTING_LIBRARY")],
         [],
         "03: ไม่มีคีย์ตัวละคร (2D graphic pan #4-#5)",
         "คงจุด #3 เป็นหลักก่อนเผย #4-#5"),

        ("S38", "b11a_bts_6stations_counting", "หกคือที่ยืนอยู่", 2352, 2447, "P0",
         ["TON", "CROWD_M", "CROWD_F"],
         [env("pack_bkk_street", "street_pack", "EXISTING_LIBRARY", "Match-cut E5 on phone to real Phrom Phong sign overhead")],
         [prop("phone_light", "phone_glb", "EXISTING_LIBRARY", "hand_left_lower")],
         [prop("sign_e5_phromphong", "sign_e5", "NEW_EP001", note="Hero reveal aligning with point #6"),
          prop("phone_feed_1733_clip_map", "phone_1733", "NEW_EP001")],
         [],
         "03: มือถือลดออกจากเฟรม เผยป้าย E5 พร้อมพงษ์จริงเหนือไหล่",
         "จับคู่ E5 บนผังกับป้าย E5 พร้อมพงษ์จริง"),

        ("S39", "b11b_protagonist_fear_cu", "เพิ่งเข้าใจ", 2448, 2543, "P1",
         ["TON"],
         [env("pack_bkk_street", "street_pack", "EXISTING_LIBRARY")],
         [],
         [prop("sign_e5_phromphong", "sign_e5", "NEW_EP001", note="Soft bg out of focus")],
         [],
         "03: TON กลืนน้ำลาย ริมฝีปากแยก สายตาไล่จากป้ายลงมาหาคนในคิว เท้าหลังไม่ขยับ",
         "ตัดเสียงรถเหลือเสียงหายใจ"),

        ("S40", "b11c_bts_6stations_fail_flip", "ย้อนคำตอบสีเขียว", 2544, 2615, "P0",
         [],
         [],
         [],
         [prop("sign_route_strip_e4_e5_6stations_green", "route_green", "NEW_EP001", note="Start state flipping to red"),
          prop("sign_route_strip_e4_e5_6stations_red", "route_red", "NEW_EP001",
               note="Final 6/6 red state; E4 อโศก greyed outside count; NO infected icons")],
         [],
         "03: ไม่มีคีย์ตัวละคร (2D graphic flip green E5 -> 6/6 red)",
         "หยุดที่ 6/6 อโศกสีเทานอกวงนับ"),

        ("S41", "b11c_bts_6stations_fail_flip", "ประตูที่คนลงได้", 2616, 2711, "P0",
         ["G03", "CROWD_M", "CROWD_F"],
         [env("pack_bkk_street", "street_pack", "EXISTING_LIBRARY", "Phrom Phong exit gate flowing into win queue")],
         [prop("bts_fare_gate_unit", "fare_gate", "EXISTING_LIBRARY"),
          prop("prop_g03_card_yellow_tape", "card_yellow_glb", "EXISTING_P3G", "chest_button_3_W05_hidden",
               "Occluded by foreground commuter shoulders")],
         [prop("sign_e5_phromphong", "sign_e5", "NEW_EP001")],
         [],
         "03: คนไหลเข้าคิวหลายทาง; G03 W05/T05 ยืนอยู่ก่อนแล้วแต่ไหล่อื่นบังบัตร",
         "ห้ามเผยบัตรเทปเหลืองก่อน S45-46"),

        ("S42", "b12_win_queue_dolly_zoom_coldcut", "คิวในฝน", 2712, 2759, "P1",
         ["WIN", "TON", "G03", "CROWD_M"],
         [env("pack_bkk_street", "street_pack", "EXISTING_LIBRARY", "Rain shelter win-moto queue WS")],
         [prop("t19_side_scooter_red", "scooter_red", "EXISTING_LIBRARY", note="Lead win-moto departing left"),
          prop("t19_side_scooter_delivery", "scooter_deliv", "EXISTING_LIBRARY", note="Second moto waiting")],
         [prop("bkk_sign_sukhumvit_rd", "sign_sukhumvit", "EXISTING_LIBRARY")],
         ["P2: Overhead rain shelter awning & puddle plane (pack_bkk_street + physics_fx.js rain)"],
         "03: พี่วิน 07/07A ขี่รถออกซ้าย คนหน้าแถวขยับ 2 ก้าว คนท้ายรอ",
         "วางตำแหน่ง G03 W05/T05 อยู่ข้างหน้า TON 1 คิว"),

        ("S43", "b12_win_queue_dolly_zoom_coldcut", "ตามเข้าแถว", 2760, 2831, "P1",
         ["TON", "G03", "CROWD_M"],
         [env("pack_bkk_street", "street_pack", "EXISTING_LIBRARY", "Wet concrete pavement seam")],
         [prop("prop_g03_card_yellow_tape", "card_yellow_glb", "EXISTING_P3G", "chest_button_3_W05_hidden",
               "Still facing away from TON")],
         [],
         [],
         "03: TON ก้าวตาม พื้นรองเท้าปักตรงรอยต่อแผ่นปูน G03 W05/T05 ข้างหน้าหยุดเหลื่อมกัน",
         "เชื่อมระยะเข้าสู่ S44-45"),

        ("S44", "b12_win_queue_dolly_zoom_coldcut", "โล่งแค่ชั่วครู่", 2832, 2891, "P1",
         ["TON", "G03"],
         [env("pack_bkk_street", "street_pack", "EXISTING_LIBRARY")],
         [],
         [],
         [],
         "03: TON ผ่อนลมเหมือน S26; ขอบไหล่เสื้อฟ้า W05/T05 ริมซ้ายกระตุกก่อน TON เหลือบลงและกลั้นหายใจ",
         "ห้ามกลับแกนกล้อง"),

        ("S45", "b12_win_queue_dolly_zoom_coldcut", "อะไรที่แขน", 2892, 2951, "P0",
         ["G03", "CROWD_M"],
         [env("pack_bkk_street", "street_pack", "EXISTING_LIBRARY", "Peek gap between bystander shoulders")],
         [prop("prop_g03_card_yellow_tape", "card_yellow_glb", "EXISTING_P3G", "chest_button_3_W05",
               "CRITICAL F2940: plastic clip taps REAL 3rd front button of W05/T05 shirt as fabric pulls taut")],
         [],
         [],
         "03: คิวเป๊ะตาม V4 — มือซ้าย G03 เริ่มยก F2904, แตะต้นแขนขวา F2922, ผ้าตึงรั้งสายบัตร F2926, คลิปกระทบกระดุมเม็ดที่ 3 จริง F2940 (หยุดก่อนเห็นหน้า)",
         "จุดยึดกระดุมหน้าจริงเม็ดที่ 3 ของ W05/T05; ซับหลบมือ"),

        ("S46", "b12_win_queue_dolly_zoom_coldcut", "เทปเหลือง", 2952, 3023, "P0",
         ["G03"],
         [env("pack_bkk_street", "street_pack", "EXISTING_LIBRARY", "Macro rear-right shoulder framing")],
         [prop("prop_g03_card_yellow_tape", "card_yellow_glb", "EXISTING_P3G", "chest_button_3_W05",
               "CRITICAL: Yellow tape #F2C92E 28-deg down-left 18x12mm; lanyard swings past rest then settles >=18f near X45% Y48%; shoulder hides face")],
         [],
         [],
         "03: สายบัตรแกว่งเลยจุดพักแล้วคืนครึ่งระยะ นิ่งอย่างน้อย 18f วางรอยพับใกล้ X45% Y48% เพื่อ match-cut เข้า S47",
         "งดพากย์และซับ; ห้ามกลับด้านซ้ายขวา"),

        ("S47", "b12_win_queue_dolly_zoom_coldcut", "ภาพก่อนถูกบัง", 3024, 3071, "P0",
         ["G01", "G02", "G03"],
         [env("bts_stage_p3", "bts_stage", "EXISTING_LIBRARY", "Direct S14 footage cut — NO redraw, NO horizontal flip")],
         [prop("prop_g03_card_yellow_tape", "card_yellow_glb", "EXISTING_P3G", "chest_button_3_W05",
               "Exact S14 render footage: play F736-742 (7f) then freeze F742 for 41f = 48f total (V4); NO red circle overlay")],
         [prop("phone_feed_1750_asok_overlay", "phone_1750_ov", "NEW_EP001", note="Same 17:50 Asok frame")],
         [],
         "03: ใช้เรนเดอร์จริงจาก S14 (V4: F736-742 ต่อเนื่อง 7f + ค้าง F742 อีก 41f รวม 48f; เทียบรอยพับ X45% Y48% ห้ามกลับด้าน)",
         "ห้ามวาดแทน ห้ามกลับซ้ายขวา ห้ามตีวงเฉลย (หมายเหตุ: V4 กำหนด F736-742 + ค้าง 41f รวม 48f; V3 เดิมคือ F736-745 + ค้าง 38f — ยึด V4 ตามมติเจมส์)"),

        ("S48", "b12_win_queue_dolly_zoom_coldcut", "จำได้แล้ว", 3072, 3191, "P0",
         ["G03", "TON"],
         [env("pack_bkk_street", "street_pack", "EXISTING_LIBRARY", "Vertigo dolly zoom 2.4m->3.6m, FOV 44->30.1 deg")],
         [prop("prop_g03_card_yellow_tape", "card_yellow_glb", "EXISTING_P3G", "chest_button_3_W05",
               "Focus pulls from yellow tape lanyard to cheek edge in first 18f")],
         [],
         [],
         "03: G03 W05/T05 คลายมือ หยุด แล้วเริ่มหันแค่คางที่ F3132; TON ชะงักไม่ถอย (เช็กไหล่ไม่ลอยขณะ dolly zoom)",
         "ล็อกความต่อเนื่องหลังไหล่ W05/T05"),

        ("S49", "b12_win_queue_dolly_zoom_coldcut", "ไม่ให้เห็นตา", 3192, 3239, "P0",
         ["G03"],
         [env("pack_bkk_street", "street_pack", "EXISTING_LIBRARY", "Foreground shelter pillar slicing eye line")],
         [prop("prop_g03_card_yellow_tape", "card_yellow_glb", "EXISTING_P3G", "chest_button_3_W05",
               "Still lanyard + chin held in same frame F3227-3238")],
         [],
         [],
         "03: คาง W05/T05 หมุนต่อแล้วหยุดกึก F3227-3238 สายบัตรนิ่ง เสาเฉือนแนวดวงตา ตัดดำสนิท F3239 ก่อนเห็นตา",
         "ตัดดำ F3239 หยุดทุกเสียง ไม่ขึ้นเครดิตหรือเฉลย"),
    ]

    shots = []
    for (sid, bid, title, f0, f1, prio, actor_keys, envs, props, signs_ui, placeholders, motion_03, cont) in raw:
        status = "READY_WITH_P2_PLACEHOLDER" if placeholders else "READY"
        shots.append({
            "shotId": sid,
            "beatId": bid,
            "title": title,
            "fps": 24,
            "frameInclusive": [f0, f1],
            "codeRange": [f0, f1 + 1],
            "durationFrames": f1 - f0 + 1,
            "priority": prio,
            "artStatus": status,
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
    # Validate all repo paths exist right now
    missing_paths = []
    for k, rel in A.items():
        full = os.path.join(REPO_ROOT, rel)
        if not os.path.exists(full):
            missing_paths.append((k, rel))
    if missing_paths:
        raise FileNotFoundError(f"Manifest references missing repo files: {missing_paths}")

    shots = build_shots()
    assert len(shots) == 49, f"Expected 49 shots, got {len(shots)}"
    # Verify contiguous frames F0..3239
    cur = 0
    for s in shots:
        f0, f1 = s["frameInclusive"]
        assert f0 == cur, f"Non-contiguous shot {s['shotId']}: expected {cur}, got {f0}"
        cur = f1 + 1
    assert cur == 3240, f"Expected total 3240 frames (F0-3239), got {cur}"

    prio_counts = {p: sum(1 for s in shots if s["priority"] == p) for p in ("P0", "P1", "P2")}
    status_counts = {
        "READY": sum(1 for s in shots if s["artStatus"] == "READY"),
        "READY_WITH_P2_PLACEHOLDER": sum(1 for s in shots if s["artStatus"] == "READY_WITH_P2_PLACEHOLDER"),
        "MISSING_P0_P1": 0,
    }

    manifest = {
        "schemaVersion": "1.0.0",
        "episode": "EP001",
        "title": "หกโมงเย็นที่อโศก",
        "scriptSource": {
            "file": "episodes/EP001/onescene_v1/EP001_DIRECTION_V4.md",
            "branchRef": "origin/wit/onescene/ep001-003-revision @ 3f4aeec (V4 base 2c8d5cf)",
            "fps": 24,
            "totalShots": 49,
            "totalBeats": 22,
            "totalFrames": 3240,
            "frameRangeInclusive": [0, 3239],
        },
        "productionBranch": "wit/ep001/art-production",
        "baseSha": "bf933d1",
        "continuityLocks": {
            "G03": {
                "characterId": "W05",
                "outfitId": "T05",
                "rig": "R02",
                "replaces": "W16/T16 (kept archived in library)",
                "castCsvModified": False,
                "yumMoved": False,
            },
            "prop_g03_card_yellow_tape": {
                "path": A["card_yellow_glb"],
                "tapeHex": "#F2C92E",
                "foldAngleDeg": 28,
                "foldDirection": "down-left",
                "buttonAnchor": "real 3rd front button of W05/T05 shirt (F2940)",
                "s47Rule": "Exact S14 render footage F736-742 (7f) + F742 freeze 41f = 48f total (V4); NO redraw, NO horizontal flip.",
            },
            "prop_guard_radio_pink_tape": {
                "path": A["radio_pink_glb"],
                "tapeHex": "#E0488A",
                "foldAngleDeg": 22,
                "foldPosition": "front lower-right corner (+X)",
                "pttSide": "-X",
                "carrier": "05/05A (S29-32) and 05/Z05 (S03, S10-14)",
                "separationRule": "Strictly separate from G03 yellow-tape card; never swap colors or owners.",
            },
            "asokStairsCoordinateLock": {
                "source": "ASOK_BLOCKOUT_SPEC.json (6f07468) + s19_21_stage.js (bf54b40)",
                "columnOmittedAt": [4.65, "y", 7.20],
                "unverifiedExitNumbersOmitted": True,
            },
        },
        "closedGapsSummary": [
            {"id": "P0-1", "assetId": "prop_guard_radio_pink_tape", "priority": "P0", "path": A["radio_pink_glb"], "shots": ["S03", "S10", "S11", "S13", "S14", "S29", "S30", "S32"]},
            {"id": "P0-2", "assetId": "sign_route_strip_e4_e5", "priority": "P0", "path": A["route_overhead"], "variants": [A["route_green"], A["route_red"]], "shots": ["S04", "S05", "S21", "S24", "S35", "S37", "S40"]},
            {"id": "P0-3", "assetId": "sign_return_to_kheha_landing", "priority": "P0", "path": A["sign_kheha_decal"], "hangingSprite": A["sign_kheha"], "shots": ["S20"]},
            {"id": "P0-4", "assetId": "asok_stairs_ep001_kit", "priority": "P0", "path": A["asok_stairs_kit"], "shots": ["S01", "S02", "S19", "S20"]},
            {"id": "P1-1", "assetId": "sign_e5_phromphong", "priority": "P1", "path": A["sign_e5"], "decal": A["sign_e5_decal"], "shots": ["S25", "S38", "S41"]},
            {"id": "P1-2", "assetId": "prop_phone_feed_screen", "priority": "P1", "path": A["phone_1750"], "variants": [A["phone_1750_ov"], A["phone_1809"], A["phone_1733"]], "shots": ["S03", "S04", "S09", "S10", "S13", "S14", "S22", "S23", "S27", "S36", "S38", "S47"]},
        ],
        "summaryCounts": {
            "shotsByPriority": prio_counts,
            "shotsByArtStatus": status_counts,
            "uniqueVerifiedRepoPaths": len(A),
            "newAssetsCreatedThisBranch": 15,
            "reusedLibraryPaths": len(A) - 15,
        },
        "rightsPolicy": {
            "internalOnly": True,
            "verifiedForExternalRelease": False,
            "blockedCastIds": ["T09", "T10"],
            "note": "Preserve internalOnly and existing rights flags until formal legal/commercial audit.",
        },
        "shots": shots,
    }

    manifest_path = os.path.join(BASE_DIR, "ep001_shot_asset_manifest.json")
    with open(manifest_path, "w", encoding="utf-8") as f:
        json.dump(manifest, f, ensure_ascii=False, indent=2)

    # Generate concise Thai Handoff Markdown for OneScene & 03 Motion
    md_lines = [
        "# EP001 Production Art — Rough Cut Asset Handoff (02 อาร์ต → OneScene / 03 มูฟ)",
        "",
        "- **ตอน:** EP001 หกโมงเย็นที่อโศก (`EP001_DIRECTION_V4.md`, 24 fps, 49 ช็อต `S01–S49`, 22 บีต, `F0–3239`)",
        "- **Branch:** `wit/ep001/art-production` (ฐานตรวจสอบแล้ว `bf933d1`)",
        "- **สิทธิ์ใช้งาน:** `internalOnly: true` ทุกรายการ (คงสถานะสิทธิ์เดิม ห้ามเผยแพร่ภายนอกก่อนผ่านตรวจสิทธิ์)",
        "- **สถานะความพร้อม Rough Cut:** **ปิดรายการขาด P0/P1 ครบ 6/6 รายการ** — ทุกช็อต `S01–S49` มี Asset ID + Path จริงเรียกใช้ได้ทันที (`READY`: %d ช็อต, `READY + P2 Placeholder`: %d ช็อต, `MISSING P0/P1`: 0)" % (
            status_counts["READY"], status_counts["READY_WITH_P2_PLACEHOLDER"]
        ),
        "",
        "## 1. รายการปิดของขาด P0 / P1 (สร้างใหม่เฉพาะที่ขาดในคลัง)",
        "",
        "| ลำดับ | Priority | Asset ID | Path ใช้งานจริง | ช็อตที่ใช้ | หมายเหตุ Continuity |",
        "|---|---|---|---|---|---|",
        f"| 1 | P0 | `prop_guard_radio_pink_tape` | `{A['radio_pink_glb']}` | S03, S10, S11, S13, S14, S29, S30, S32 | เทปชมพู `#E0488A`, มุมพับ 22° ด้านหน้าขวาล่าง (`+X`), ปุ่ม PTT `-X`, FrontSide CCW ล้วน |",
        f"| 2 | P0 | `sign_route_strip_e4_e5` | `{A['route_overhead']}` (+ `_6stations_green.png`, `_6stations_red.png`) | S04, S05, S21, S24, S35, S37, S40 | วางซ้ายไปขวา `E3→E10`: ทำให้ E5 อยู่ขวา E4 ใน S05/S21/S24 และขบวนเข้าอโศกวิ่งขวาไปซ้าย `E10→E5` ใน S35–40 ตรงกัน 100% |",
        f"| 3 | P0 | `sign_return_to_kheha_landing` | `{A['sign_kheha_decal']}` (และ `{A['sign_kheha']}`) | S20 | สไตล์เดียวกับ `bts_sign_khukhot_up.png`, **ไม่ใส่เลขทางออกที่ยังตรวจไม่ได้** |",
        f"| 4 | P0 | `asok_stairs_ep001_kit` | `{A['asok_stairs_kit']}` | S01, S02, S19, S20 | ต่อยอดพิกัด `6f07468` / `s19_21_stage.js` เดิมเป๊ะ (**คงตัดเสา `z=7.20`**) + ราวเปียก S01 (`setRailVibration`) + Skywalk S02 + ช่องแขวนป้ายจริง |",
        f"| 5 | P1 | `sign_e5_phromphong` | `{A['sign_e5']}` (และ `{A['sign_e5_decal']}`) | S25, S38, S41 | สไตล์เดียวกับ `bts_sign_e4_asok.png` (`E5 พร้อมพงษ์ / PHROM PHONG`) |",
        f"| 6 | P1 | `prop_phone_feed_screen` | `{A['phone_1750']}`, `{A['phone_1750_ov']}`, `{A['phone_1809']}`, `{A['phone_1733']}` | S03, S04, S09–10, S13–14, S22–23, S27, S36, S38, S47 | UI ไทยไร้โลโก้แบรนด์จริง พร้อมสเปกวางบนหน้าจอ `phone_light.glb` (`localCenter [0.00175, 0.080, 0.0102]`) |",
        "",
        "## 2. ล็อกความต่อเนื่อง (Continuity Locks — ห้ามเปลี่ยน)",
        "- **G03 = `W05/T05`** (ล็อกตามมติเจมส์แทน `W16/T16`; ไม่แก้ `episodes/S01-story/r02/cast.csv` และไม่ย้าย `YUM`)",
        "- **บัตรเทปเหลือง G03:** ใช้ของเดิม `creative/p3g/art/prop_g03_card_yellow_tape/prop_g03_card_yellow_tape.glb` (`#F2C92E`, พับ 28° ชี้ลงซ้าย `18×12 มม.`, จุดยึดกระดุมหน้าจริงเม็ดที่ 3 ที่ `F2940`)",
        "- **แยกเทปชมพู vs เทปเหลืองขาด:** รปภ. (`05/05A`, `05/Z05`) ใช้ `prop_guard_radio_pink_tape` (`#E0488A`) เท่านั้น • G03 (`W05/T05`) ใช้ `prop_g03_card_yellow_tape` (`#F2C92E`) เท่านั้น",
        "- **S14 → S47:** ใช้เรนเดอร์จริงของ S14 (`F736–742` + ค้าง `F742` 41f = 48f ตาม V4) ห้ามวาดแทน ห้ามกลับซ้ายขวา",
        "- **ฝูงชน (`CAST-06`):** ห้ามใช้ตัวละครเสื้อเหลือง (`W01/W10/W14/29`) หรือ `W05` ซ้ำในเฟรมที่มี G03 และห้ามใช้ `T09/T10`",
        "",
        "## 3. รายการ P2 Placeholder ที่ยอมรับได้ใน Rough Cut",
        "1. `S06–S08`: ไม้ลูกชิ้นในมือผู้โดยสาร / ที่คีบลูกชิ้นแม่ค้า (ใช้รูปทรงพื้นฐานก่อน)",
        "2. `S14`: เงา/รูปทรงนิ้วมือคนถ่ายบังขอบขวาที่ `F744`",
        "3. `S16–S17`: ผ้าพันมือขวาของ `G02 (W08/T08)` + แอนิเมชันประตูแท็กซี่และช่วงล่างยุบ",
        "4. `S18`, `S24`: กราฟิกเส้นทาง 2D Overlay (ทางถนนตันสีแดง / เส้นต่อวินมอเตอร์ไซค์จาก E5)",
        "5. `S25`: บัตรโดยสาร BTS ในมือขวา `02/02A` (`85×54 มม.`)",
        "6. `S32`, `S34`: ตะแกรงลำโพง PA บนเพดานขบวน + ห่วงจับแกว่ง (`physics_fx.js`)",
        "7. `S02`, `S42`: ฝนฉากหน้าและหลังคากันสาดคิววิน (`pack_bkk_street.js` + `physics_fx.js`)",
        "",
        "## 4. รายการส่งต่อเฉพาะช็อตให้ 03 มูฟ (Action Items)",
        "- **S01 (`F0–35`):** มือขวาเปียกกำราวซ้าย `x=6.00` ที่ `[6.00, 0.27, 8.68]` แล้วหลุดตามแรงกระแทกคนสวนขึ้น",
        "- **S03 & S11 (`F72–119`, `F540–599`):** คิววิทยุหลุดจากเอวซ้าย `05/Z05` ตกขอบประตูแล้วหมุนหงายเทปชมพูมุมพับ 22°",
        "- **S14 (`F708–767`):** จัด 3 คน (`G01` ขวา, `G02` กลางมือยังไม่พัน, `G03 W05/T05` ซ้าย) อ่านเทปเหลืองชัด `F724–743` ก่อนนิ้วบัง `F744` เพื่อเก็บ `F742` จริง",
        "- **S19–S21 (`F1032–1223`):** คงเส้นทาง `6dbbac8/d705c87` + เพิ่มคิว V4 ใน S20 ให้ `W05/T05` แตะต้นแขนขวาแวบเดียวกลางภาพขณะหันกลับไปป้ายเคหะ",
        "- **S29–S30 (`F1728–1871`):** `05/05A` กดปุ่ม PTT ด้าน `-X` ด้วยนิ้วโป้งโดยไม่บังมุมพับเทปชมพูด้าน `+X`",
        "- **S45–S46 (`F2892–3023`):** `W05/T05` มือซ้ายยก `F2904` แตะต้นแขนขวา `F2922` ผ้าตึง `F2926` คลิปกระทบกระดุมหน้าเม็ดที่ 3 จริง `F2940`; S46 แกว่งแล้วนิ่ง ≥18f ใกล้ `X45% Y48%`",
        "- **S48–S49 (`F3072–3239`):** `W05/T05` เริ่มหันคาง `F3132` แล้วหยุดกึก `F3227–3238` ขอบเสาเฉือนแนวดวงตา ตัดดำ `F3239`",
        "",
        "## 5. ตารางสรุปรายช็อตครบ 49 ช็อต (`S01–S49`)",
        "*(รายละเอียดเต็มระดับ Path + Socket อยู่ใน `ep001_shot_asset_manifest.json`)*",
        "",
        "| Shot | Frames | Prio | Status | Cast | Key Props / Signs / Sets |",
        "|---|---|---|---|---|---|",
    ]
    for s in shots:
        f0, f1 = s["frameInclusive"]
        cast_str = ", ".join(f"{a['characterId']}/{a['outfitId']}" for a in s["actors"]) or "—"
        keys = [e["assetId"] for e in s["environment"][:1]] + [p["assetId"] for p in s["props"][:2]] + [x["assetId"] for x in s["signsAndUI"][:2]]
        key_str = ", ".join(f"`{k}`" for k in keys) or "2D Graphic"
        st_short = "READY" if s["artStatus"] == "READY" else "READY+P2"
        md_lines.append(f"| {s['shotId']} | F{f0}–{f1} | {s['priority']} | {st_short} | {cast_str} | {key_str} |")

    handoff_path = os.path.join(BASE_DIR, "EP001_ROUGH_CUT_ART_HANDOFF.md")
    with open(handoff_path, "w", encoding="utf-8") as f:
        f.write("\n".join(md_lines) + "\n")

    print(f"Manifest written: {manifest_path} ({os.path.getsize(manifest_path):,} B)")
    print(f"Handoff MD written: {handoff_path} ({os.path.getsize(handoff_path):,} B)")
    print(f"Shots: {len(shots)} | Priority: {prio_counts} | Status: {status_counts}")


if __name__ == "__main__":
    main()
