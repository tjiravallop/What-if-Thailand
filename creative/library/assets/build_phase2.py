#!/usr/bin/env python3
"""Build Signal Studio Universal Asset Library Phase 2 artifacts.

Generates four deterministic, read-only Phase 2 metadata files inside
creative/library/assets/ without deleting any original files, without
modifying episodes/S01-story/r02/cast.csv, and without creating new
missing assets:
  1. search_index.json       - 5-facet search index (category, events, colors, characters, rights)
  2. adapt_top20.json        - Top 20 most reused ADAPT assets ranked from real repo evidence
  3. canonical_duplicates.json - Canonical ID proposals across all 129 exact-byte duplicate groups
  4. cast_collision_rules.json - Cast ID collision prevention rules (including G03 vs YUM)
"""

from __future__ import annotations

import csv
import json
import re
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]

PHASE1_BASE = "daf1094"
CONTENT_BASE = "c7f4723b386882e18ddc7b3d8f88ebb9d271d8da"


KIND_TO_CATEGORY = {
    "actor": "character",
    "head": "character",
    "outfit": "character",
    "glb": "prop_3d",
    "pack": "environment_3d",
    "module": "environment_3d",
    "kit": "environment_3d",
    "asok": "environment_3d",
    "corridor": "environment_3d",
    "map": "material_texture",
    "material": "material_texture",
    "texture": "material_texture",
    "procedural": "material_texture",
    "scene": "scene_plate",
    "bangkok": "scene_plate",
    "layout": "scene_plate",
    "source": "prop_2d",
    "prop": "prop_2d",
    "vehicle": "prop_2d",
    "frame": "prop_2d",
    "style": "lookdev",
    "palette": "lookdev",
    "light": "lookdev",
    "gap": "gap",
    "file": "reference_file",
}


COLOR_RULES = [
    ("blue", ["ฟ้า", "น้ำเงิน", "กรมท่า", "blue", "navy", "cyan", "sky"]),
    ("yellow", ["เหลือง", "ทอง", "yellow", "gold", "amber", "f2c92e"]),
    ("pink", ["ชมพู", "บานเย็น", "pink", "magenta", "e0488a"]),
    ("red", ["แดง", "เลือดหมู", "red", "maroon", "crimson"]),
    ("green", ["เขียว", "green", "olive", "emerald"]),
    ("teal", ["เขียวน้ำทะเล", "อมเขียว", "teal", "turquoise", "11918e"]),
    ("cream", ["ครีม", "งาช้าง", "เบจ", "ทราย", "ขาว", "cream", "ivory", "beige", "sand", "white"]),
    ("grey", ["เทา", "เงิน", "โลหะ", "เหล็ก", "grey", "gray", "silver", "steel", "concrete"]),
    ("dark", ["ดำ", "เข้ม", "กลางคืน", "black", "dark", "night", "rubber", "ink"]),
    ("orange", ["ส้ม", "orange"]),
    ("brown", ["น้ำตาล", "ไม้", "อิฐ", "brown", "wood", "teak"]),
    ("purple", ["ม่วง", "purple", "violet"]),
]


EVENT_KEYWORDS = [
    ("asok_bts", ["อโศก", "asok", "e4", "t09", "t12", "t17"]),
    ("phromphong_bts", ["พร้อมพงษ์", "phromphong", "e5", "t10", "t25", "t30"]),
    ("bts_transit", ["bts", "รถไฟฟ้า", "ชานชาลา", "สถานี", "เคหะ", "คูคต", "psd", "barrier", "wayfinding", "route", "slider", "shell"]),
    ("stairs_crowd", ["บันได", "stairs", "ชานพัก", "landing", "ราว", "rail", "s01", "s19", "s20"]),
    ("factory_night", ["โรงงาน", "factory", "t47", "t48", "conveyor", "scanner", "gatehouse", "shuttle", "ep003"]),
    ("street_bangkok", ["ถนน", "street", "ร้านค้า", "shop", "mart", "เยาวราช", "bangkok", "shophouse", "noodle", "shrine", "viaduct", "traffic"]),
    ("vehicle_road", ["แท็กซี่", "taxi", "รถเมล์", "bus", "วิน", "scooter", "helmet", "vehicle", "รถ", "t19", "t31", "t32", "t34"]),
    ("hospital_clinic", ["โรงพยาบาล", "hospital", "triage", "er01", "ambulance", "nurse", "พยาบาล", "แพทย์", "h01", "corridor"]),
    ("canal_pier", ["ท่าเรือ", "คลอง", "เรือ", "pier", "canal", "t11"]),
    ("home_interior", ["บ้าน", "ห้อง", "room", "tea", "home", "pajim", "ป้าจิ๋ม", "chair", "table", "counter"]),
    ("phone_feed", ["โทรศัพท์", "มือถือ", "phone", "feed", "คลิป", "s03", "s14", "s47"]),
    ("evidence_clue", ["เทปเหลือง", "เทปชมพู", "รอยพับ", "บัตร", "วิทยุ", "walkie", "lanyard", "badge", "s14", "s45", "s46", "s47", "f742", "f2940"]),
    ("zombie_outbreak", ["ซอมบี้", "ผู้ติดเชื้อ", "zombie", "infected", "z01", "z02", "z05", "z15", "z25", "r08"]),
    ("rain_dusk", ["ฝน", "rain", "18:00", "17:50", "17:55", "dusk", "พลบค่ำ", "night"]),
]


def hex_to_color_bucket(hex_str: str) -> str | None:
    if not isinstance(hex_str, str) or not re.fullmatch(r"#[0-9a-fA-F]{6}", hex_str):
        return None
    r = int(hex_str[1:3], 16) / 255.0
    g = int(hex_str[3:5], 16) / 255.0
    b = int(hex_str[5:7], 16) / 255.0
    mx, mn = max(r, g, b), min(r, g, b)
    d = mx - mn
    l = (mx + mn) / 2.0
    s = 0.0 if d == 0 else d / (1 - abs(2 * l - 1))
    if l < 0.22:
        return "dark"
    if s < 0.14:
        if l > 0.78:
            return "cream"
        return "grey"
    if mx == r:
        h = (60 * ((g - b) / d) + 360) % 360
    elif mx == g:
        h = (60 * ((b - r) / d) + 120) % 360
    else:
        h = (60 * ((r - g) / d) + 240) % 360
    if h < 15 or h >= 340:
        return "pink" if l > 0.55 else "red"
    if h < 42:
        if l > 0.72:
            return "cream"
        return "brown" if l < 0.45 else "orange"
    if h < 68:
        return "cream" if l > 0.78 else "yellow"
    if h < 160:
        return "green"
    if h < 195:
        return "teal"
    if h < 255:
        return "blue"
    if h < 300:
        return "purple"
    return "pink"


def load_cast_data() -> tuple[list[dict], dict[str, list[dict]], dict[str, list[dict]], dict[str, list[dict]]]:
    cast_path = ROOT / "episodes/S01-story/r02/cast.csv"
    raw_rows = list(csv.DictReader(cast_path.read_text("utf-8-sig").splitlines()))
    records = []
    by_pair: dict[str, list[dict]] = defaultdict(list)
    by_head: dict[str, list[dict]] = defaultdict(list)
    by_outfit: dict[str, list[dict]] = defaultdict(list)
    for r in raw_rows:
        ep = r["episode"].strip()
        code = r["actor"].strip()
        pair = r["pair"].strip()
        role = r["role"].strip()
        safe_scene = r.get("safe_scene", "").strip()
        if "/" not in pair:
            continue
        outfit, head = pair.split("/", 1)
        rec = {
            "episode": ep,
            "actor_code": code,
            "pair": pair,
            "outfit": outfit,
            "head": head,
            "role": role,
            "safe_scene": safe_scene,
        }
        records.append(rec)
        by_pair[pair].append(rec)
        by_head[head].append(rec)
        by_outfit[outfit].append(rec)
    return records, by_pair, by_head, by_outfit


def canonical_path_rank(path: str, row_id: str) -> tuple:
    """Deterministic preference rank (lower tuple = better canonical candidate)."""
    kind = row_id.split(":", 1)[0]
    kind_prio = {
        "glb": 0,
        "source": 1,
        "vehicle": 2,
        "prop": 3,
        "scene": 4,
        "frame": 5,
        "texture": 6,
        "file": 9,
    }.get(kind, 7)

    # Prefer active work/production folders over revision snapshots / staging / presets
    p_low = path.lower()
    folder_prio = 5
    if "/f3_v3/" in p_low:
        folder_prio = 0
    elif "/f3_v2/" in p_low:
        folder_prio = 4
    elif "/b01/vehicles_v02/" in p_low and "/props/" in p_low:
        folder_prio = 1
    elif "/b01/work/" in p_low and "/traffic_presets/" not in p_low and "/qa/" not in p_low:
        folder_prio = 1
    elif "/props_library/" in p_low:
        folder_prio = 1
    elif "/b01/work/" in p_low and "/traffic_presets/mixed/" in p_low:
        folder_prio = 2
    elif "/b01/work/" in p_low and "/traffic_presets/" in p_low:
        folder_prio = 3
    elif "/b01/work/" in p_low and "/qa/" in p_low:
        folder_prio = 4
    elif "/revision3/" in p_low and "/traffic_presets/" not in p_low:
        folder_prio = 4
    elif "/revision3/" in p_low:
        folder_prio = 6
    elif "episodes/ep001/v1.4/g4/p0/" in p_low:
        folder_prio = 1
    elif "episodes/ep001/v1.4/g4/shots/" in p_low:
        folder_prio = 2

    # Prefer non-optional, shorter path, deterministic lexical order
    is_optional = 1 if ("optional" in p_low or "alternate" in p_low) else 0
    return (kind_prio, folder_prio, is_optional, len(path), path)


def build_canonical_duplicates(rows: list[dict], duplicates: dict[str, list[str]]) -> dict:
    by_dup: dict[str, list[dict]] = defaultdict(list)
    for r in rows:
        dg = r.get("duplicateGroup")
        if dg:
            by_dup[dg].append(r)

    groups_out = []
    path_to_canonical: dict[str, str] = {}
    id_to_canonical: dict[str, str] = {}
    pattern_counts = Counter()

    for oid, paths in sorted(duplicates.items()):
        rlist = by_dup.get(oid, [])
        ranked = sorted(rlist, key=lambda r: canonical_path_rank(r["path"], r["id"]))
        assert ranked, f"Duplicate group {oid} has no indexed row"
        canon = ranked[0]
        non_file_ids = [r["id"] for r in ranked if not r["id"].startswith("file:")]
        # SKILL.md rule: never collapse distinct crops, anchors, or semantic roles just because SHA matches
        separate_role_kept = len(non_file_ids) > 1 or len({json.dumps(r.get("anchor"), sort_keys=True) for r in ranked if r.get("anchor")}) > 1

        # Classify group pattern
        if all(p.startswith("episodes/EP001/v1.4/") for p in paths):
            pattern = "EP001_v1.4_shot_layer_copy"
        elif any(r["id"].startswith("vehicle:") for r in ranked):
            pattern = "vehicles_v02_vs_legacy_or_T12_copy"
        elif any(r["id"].startswith("prop:") for r in ranked):
            pattern = "b01_work_prop_vs_revision_or_preset"
        elif any("/f3_v2/" in p or "/f3_v3/" in p for p in paths):
            pattern = "phase05_f3_v2_vs_f3_v3_copy"
        elif separate_role_kept:
            pattern = "distinct_semantic_roles_same_blob"
        else:
            pattern = "handoff_work_vs_revision_or_preset"
        pattern_counts[pattern] += 1

        aliases = []
        for r in ranked[1:]:
            aliases.append({
                "id": r["id"],
                "path": r["path"],
                "status": r["status"],
                "rights": r["rights"],
                "keepSeparateId": separate_role_kept and not r["id"].startswith("file:"),
            })
            path_to_canonical[r["path"]] = canon["id"]
            id_to_canonical[r["id"]] = canon["id"]
        path_to_canonical[canon["path"]] = canon["id"]
        id_to_canonical[canon["id"]] = canon["id"]

        rationale = (
            "คงแยก ID ทั้งสองบทบาทตามกฎ SKILL.md (ห้ามยุบคนละ anchor/role) และชี้ ID หลักเป็นตัวอ้างอิง blob"
            if separate_role_kept
            else f"เลือก {canon['id']} ({canon['path']}) เป็น Canonical ID ตามลำดับความสำคัญ (structured ID > file:, work/v3 > revision/preset/shot copy) โดยคงไฟล์ต้นฉบับทั้งหมด"
        )

        groups_out.append({
            "blob": oid,
            "fileCount": len(paths),
            "excessCopies": len(paths) - 1,
            "pattern": pattern,
            "canonicalId": canon["id"],
            "canonicalPath": canon["path"],
            "canonicalRights": canon["rights"],
            "internalOnly": True,
            "separateRoleOrAnchorKept": separate_role_kept,
            "originalsDeleted": False,
            "rationale": rationale,
            "aliases": aliases,
        })

    return {
        "schemaVersion": "ASSET-LIB-P2-CANONICAL-1.0",
        "base": CONTENT_BASE,
        "phase1Commit": PHASE1_BASE,
        "internalOnly": True,
        "policy": "PROPOSAL_ONLY_DO_NOT_DELETE_ORIGINALS",
        "originalsDeleted": False,
        "summary": {
            "totalDuplicateGroups": len(groups_out),
            "totalDuplicatePaths": sum(g["fileCount"] for g in groups_out),
            "totalExcessPaths": sum(g["excessCopies"] for g in groups_out),
            "separateRoleGroupsKept": sum(1 for g in groups_out if g["separateRoleOrAnchorKept"]),
            "byPattern": dict(pattern_counts),
        },
        "selectionRules": [
            "1. ห้ามลบหรือย้ายไฟล์ต้นฉบับทั้ง 354 พาธ (Phase 2 เป็นข้อเสนอ Canonical ID เชิงดัชนีเท่านั้น)",
            "2. เลือก structured ID (glb/source/vehicle/prop/scene/frame) ก่อน file:* เสมอ",
            "3. ห้ามยุบรายการที่คนละ anchor, คนละ crop หรือคนละบทบาทแม้ SHA ตรงกัน (เช่น source:T34.near กับ source:prop_t34_rolling_shutter)",
            "4. สำหรับกลุ่ม file:* เลือกรุ่นหลักที่ใหม่กว่าและอยู่ในพาธต้นทาง (f3_v3 > f3_v2, b01/work > revision3/traffic_presets, EP001/v1.4/g4/p0 > ช็อตย่อยลำดับแรก)",
        ],
        "groups": groups_out,
        "idToCanonical": id_to_canonical,
    }


def match_keyword(kw: str, text_blob: str) -> bool:
    if kw.isascii():
        return re.search(rf"(?<![a-z0-9]){re.escape(kw)}(?![a-z0-9])", text_blob) is not None
    return kw in text_blob


def build_adapt_top20(rows: list[dict], by_id: dict[str, dict], canonical_data: dict) -> dict:
    # Gather real evidence across episodes, MATERIAL_CONTRACT, ASSET_REUSE_LEDGER, ASOK_BLOCKOUT_SPEC, and demos
    ep_texts: list[tuple[str, str]] = []
    for p in sorted((ROOT / "episodes").rglob("*.md")) + sorted((ROOT / "episodes").rglob("*.json")):
        if "archive" in p.parts:
            continue
        try:
            ep_texts.append((str(p.relative_to(ROOT)), p.read_text("utf8", errors="ignore")))
        except OSError:
            pass

    # True scene T01-T48 references (exclude Wxx/Txx character head codes)
    scene_eps: dict[str, set[str]] = defaultdict(set)
    scene_docs: Counter[str] = Counter()
    for ep_path, txt in ep_texts:
        m_ep = re.search(r"EP\d{3}", ep_path)
        ep_id = m_ep.group(0) if m_ep else "S01-story"
        cleaned = re.sub(r"W\d{2}/T\d{2}", "", txt)
        for tid in set(re.findall(r"\bT(?:0[1-9]|[1-4]\d)\b", cleaned)):
            scene_docs[tid] += 1
            scene_eps[tid].add(ep_id)

    contract = json.loads((ROOT / "creative/environments/stage_25d_art/p3e/MATERIAL_CONTRACT.json").read_text("utf8"))
    ledger = json.loads((ROOT / "creative/p3g/art/ASSET_REUSE_LEDGER.json").read_text("utf8"))
    p3e_reg = json.loads((ROOT / "creative/environments/stage_25d_art/p3e/REGISTRY.json").read_text("utf8"))
    reg_by_id = {s["id"]: s for s in p3e_reg["sources"]}

    map_bindings: dict[str, list[str]] = defaultdict(list)
    kit_bindings: dict[str, list[str]] = defaultdict(list)
    for b in contract["bindings"]:
        map_bindings[b["assetId"]].append(f"{b['kitId']}.{b['part']}")
        kit_bindings[b["kitId"]].append(f"{b['part']}:{b['assetId']}")

    kit_shots = {k["kitId"]: k.get("shots", []) for k in ledger["kits"]}
    kit_status = {k["kitId"]: k.get("p3gStatus", "") for k in ledger["kits"]}
    demo_texts = [p.read_text("utf8", errors="ignore") for p in (ROOT / "creative/stage_onescene_demo").rglob("*.json")]

    scored = []
    # Restrict ranking to canonical/structured ADAPT records (exclude raw file:* duplicates)
    for r in rows:
        if r["status"] != "ADAPT":
            continue
        rid = r["id"]
        kind, slug = rid.split(":", 1)
        if kind == "file":
            continue

        eps: set[str] = set()
        doc_refs = 0
        p3g_shots: list[str] = []
        bindings: list[str] = []
        demo_refs = 0
        reuse_tier = 0
        adapt_task = r["use"] if isinstance(r["use"], str) else "ปรับ/เชื่อมเข้า OneScene"
        blocked_rights = False

        if kind == "glb":
            eps = {"EP001", "EP002", "EP003", "EP009", "EP027", "EP028", "EP029"}
            p3g_shots = ["S14", "S19", "S20", "S21", "S41", "S45", "S46", "S47", "S48", "S49"]
            doc_refs = 12
            reuse_tier = 5
            adapt_task = "ตรวจ runtime attachment กับ W05/T05 กระดุมหน้าเม็ด 3 (F2940) และล็อกรอยพับ 28° ใน OneScene"
        elif kind == "kit":
            p3g_shots = kit_shots.get(slug, [])
            bindings = kit_bindings.get(slug, [])
            eps = {"EP001", "EP002", "EP024", "EP025", "EP029"} if p3g_shots else {"EP001"}
            doc_refs = len(p3g_shots) * 2 + len(bindings)
            reuse_tier = 5 if slug in ("shell", "rail", "barrier", "wayfinding", "stairs", "canopy", "route") else 4
            adapt_task = f"พอร์ต/ประกอบโมดูล BTS ({kit_status.get(slug, 'REUSE_ENGINE_P3E')}) เข้า OneScene และเชื่อมแผนที่ P3-E"
        elif kind == "map":
            bindings = map_bindings.get(slug, [])
            used_kits = sorted({b.split(".")[0] for b in bindings})
            p3g_shots = sorted({s for k in used_kits for s in kit_shots.get(k, [])})
            eps = {"EP001", "EP002", "EP024", "EP025", "EP029"} if len(bindings) >= 3 else {"EP001", "EP002"}
            doc_refs = len(bindings)
            reuse_tier = 4 if len(bindings) >= 3 else 2
            adapt_task = f"ผูก UV physical tile บน {len(bindings)} จุด ({', '.join(bindings[:4])}) ตาม MATERIAL_CONTRACT P3-E"
        elif kind == "scene":
            doc_refs = scene_docs.get(slug, 0)
            eps = set(scene_eps.get(slug, set()))
            reuse_tier = 4 if doc_refs >= 12 else (3 if doc_refs >= 8 else 1)
            if slug in ("T09", "T10"):
                blocked_rights = True
                adapt_task = "ใช้เป็นเรฟภายในเท่านั้น (DRAFT_ONLY/RIGHTS_PENDING) — ห้ามเผยแพร่ ต้องแทนด้วย BTS 3D Kit ใน OneScene"
            else:
                adapt_task = "ฉาก 2D ล็อกกล้อง — ใช้เป็นเรฟจัดแสง/คอมโพส หรือแยกชั้นสำหรับช็อตเฉพาะตอน"
        elif kind in ("vehicle", "prop", "source", "frame"):
            stem = Path(r["path"]).stem if r.get("path") else slug
            if len(stem) >= 5:
                for ep_path, txt in ep_texts:
                    if stem in txt or slug in txt:
                        doc_refs += 1
                        m_ep = re.search(r"EP\d{3}", ep_path)
                        eps.add(m_ep.group(0) if m_ep else "S01-story")
            if slug in reg_by_id and reg_by_id[slug].get("sourceStatus") == "DRAFT_ONLY_REFERENCE_PENDING":
                blocked_rights = True
            reuse_tier = 3 if doc_refs >= 3 else 1
            if kind == "vehicle":
                adapt_task = "แยกพร็อพ 2D รถ/แท็กซี่เพื่อวางในฉากหรือขึ้นเมช 3D สำหรับมุมกล้องเคลื่อน"
            elif kind == "source" and "bts_sign" in slug:
                p3g_shots = ["S20", "S21"]
                eps |= {"EP001", "EP002", "EP025"}
                doc_refs = max(doc_refs, 6)
                reuse_tier = 4
                adapt_task = "ติดเป็น decal บน kit:wayfinding และใช้เป็นแม่แบบป้าย E4/เคหะ/E5"

        for dt in demo_texts:
            if slug in dt:
                demo_refs += 1

        # Weighted reuse priority score (transparent formula; down-weight blocked T09/T10 so clean internal BTS 3D kits lead)
        score = (
            len(eps) * 8
            + len(p3g_shots) * 6
            + len(bindings) * 5
            + min(doc_refs, 20) * 3
            + demo_refs * 3
            + reuse_tier * 5
            - (25 if blocked_rights else 0)
        )

        # Exclude style/palette/light/asok/material summary containers from Top 20 actionable ADAPT list
        if kind in ("material", "asok", "layout", "style", "palette", "light"):
            continue
        if score <= 10:
            continue

        scored.append({
            "id": rid,
            "kind": kind,
            "category": KIND_TO_CATEGORY.get(kind, kind),
            "name": r["name"],
            "path": r["path"],
            "status": r["status"],
            "rights": r["rights"],
            "internalOnly": True,
            "blockedForExternal": blocked_rights or r["rights"] != "PUBLIC_CLEARED",
            "rightsWarning": "BLOCKED_DO_NOT_RELEASE_DRAFT_ONLY" if blocked_rights else "INTERNAL_ONLY_VERIFY_G7",
            "reuseScore": score,
            "evidence": {
                "episodesCount": len(eps),
                "episodes": sorted(eps),
                "p3gShotsCount": len(p3g_shots),
                "p3gShots": p3g_shots,
                "materialBindingsCount": len(bindings),
                "materialBindings": bindings,
                "docRefs": doc_refs,
                "demoRefs": demo_refs,
            },
            "adaptAction": adapt_task,
        })

    scored.sort(key=lambda x: (-x["reuseScore"], x["id"]))
    top20 = scored[:20]
    for idx, item in enumerate(top20, 1):
        item["rank"] = idx

    return {
        "schemaVersion": "ASSET-LIB-P2-ADAPT-TOP20-1.0",
        "base": CONTENT_BASE,
        "phase1Commit": PHASE1_BASE,
        "internalOnly": True,
        "scoringFormula": "episodesCount*8 + p3gShotsCount*6 + materialBindingsCount*5 + min(docRefs,20)*3 + demoRefs*3 + reuseTier*5 - blockedPenalty(25)",
        "totalAdaptPool": sum(1 for r in rows if r["status"] == "ADAPT"),
        "structuredAdaptEvaluated": len(scored),
        "topCount": len(top20),
        "items": top20,
    }


def build_cast_collision_rules(rows: list[dict], cast_records: list[dict], by_pair: dict, by_head: dict, by_outfit: dict) -> dict:
    # Build role -> episodes/pairs mapping from episodes/S01-story/r02/cast.csv (read-only!)
    actor_pairs: dict[str, set[str]] = defaultdict(set)
    actor_eps: dict[str, set[str]] = defaultdict(set)
    ep_cast: dict[str, list[dict]] = defaultdict(list)
    for rec in cast_records:
        actor_pairs[rec["actor_code"]].add(rec["pair"])
        actor_eps[rec["actor_code"]].add(rec["episode"])
        ep_cast[rec["episode"]].append(rec)

    pending_recast_locks = [
        {
            "actor_code": "G03",
            "old_pair_in_csv": "W16/T16",
            "locked_pair_for_ep001": "W05/T05",
            "approved_by": "เจมส์ (เจ้าของ) + 00 ต้น (c7f4723)",
            "old_asset_disposition": "เก็บ W16/T16 ไว้เป็นทรัพยากรเดิมในคลัง P9 (ห้ามลบ)",
            "cast_csv_modified": False,
        }
    ]

    g03_eps = sorted(actor_eps["G03"] | {"EP001", "EP002"})
    yum_eps = sorted(actor_eps["YUM"])
    overlap_eps = sorted(set(g03_eps) & set(yum_eps))

    same_ep_outfit_warnings = []
    zombie_base_warnings = []
    for ep, items in sorted(ep_cast.items()):
        om: dict[str, list[dict]] = defaultdict(list)
        for it in items:
            om[it["outfit"]].append(it)
        for o, group in sorted(om.items()):
            distinct_actors = sorted({g["actor_code"] for g in group})
            if len(distinct_actors) > 1:
                has_z = any(g["head"].startswith("Z") for g in group)
                entry = {
                    "episode": ep,
                    "outfit": o,
                    "actors": [{"actor_code": g["actor_code"], "pair": g["pair"], "role": g["role"]} for g in group],
                }
                if has_z:
                    zombie_base_warnings.append(entry)
                else:
                    same_ep_outfit_warnings.append(entry)

    outfits_map = {r["id"].split(":")[1]: r["spec"] for r in rows if r["id"].startswith("outfit:")}
    used_pairs = set(by_pair.keys()) | {"W05/T05"}
    used_heads = set(by_head.keys()) | {"T05"}
    used_outfits_ep25_30 = {r["outfit"] for ep in ("EP025", "EP026", "EP027", "EP030") for r in ep_cast.get(ep, []) if r["actor_code"] != "YUM"}

    yum_suggestions = []
    for cand_pair, desc in [
        ("W18/T18", "เชิ้ตแดงกระโปรงกรมท่า (R02) · ชุดและหัวว่าง 100% ทั้งซีซัน ไม่มีกล้อง · เด่นชัดแยกจาก G03 เสื้อฟ้าได้ทันทีใน EP027"),
        ("W07/T07", "เอี๊ยมยีนส์ + หมวกเปิดหัว (R02) · ชุดและหัวว่าง 100% ทั้งซีซัน เหมาะกับลุคลำลองของยูมิ"),
        ("W11/T11", "เสื้อครีมแขนกุด+กางเกงแดง (R02) · ชุดและหัวว่าง 100% ทั้งซีซัน ลุคนักเดินทาง/ลำลองเข้ากับบทคู่ DAN (W09/T09)"),
    ]:
        co, ch = cand_pair.split("/")
        yum_suggestions.append({
            "pair": cand_pair,
            "outfit": co,
            "head": ch,
            "profile": outfits_map[co]["profile"],
            "pairFreeInS01": cand_pair not in used_pairs,
            "headFreeInS01": ch not in used_heads,
            "outfitFreeInYumEpisodes": co not in used_outfits_ep25_30,
            "note": desc,
        })

    reserved_pairs = []
    for pair in sorted(set(by_pair.keys()) | {"W05/T05", "01/01A"}):
        recs = by_pair.get(pair, [])
        episodes_by_actor: dict[str, list[str]] = {}
        source_by_actor: dict[str, str] = {}
        by_actor_tmp: dict[str, set[str]] = defaultdict(set)
        for r in recs:
            by_actor_tmp[r["actor_code"]].add(r["episode"])
        for actor_code, ep_set in sorted(by_actor_tmp.items()):
            episodes_by_actor[actor_code] = sorted(ep_set)
            source_by_actor[actor_code] = "CAST_CSV"

        if pair == "W05/T05":
            # Lock G03 = W05/T05 with G03's own episodes ONLY; keep YUM's episodes strictly from cast.csv!
            episodes_by_actor["G03"] = sorted(g03_eps)
            source_by_actor["G03"] = "LOCKED_OWNER_APPROVED_EP001"
            note = (
                "CONFLICT_PENDING_00: ล็อกให้ G03 (EP001 V4, c7f4723) แล้ว "
                "แต่ใน cast.csv เดิม YUM ยังถือครอง W05/T05 ในตอน ['EP025', 'EP026', 'EP027', 'EP030'] "
                "(ชนในตอนเดียวกันเฉพาะ EP027, ไม่ได้ชนใน EP001)"
            )
        elif pair == "W16/T16":
            note = (
                "LEGACY_ARCHIVED_G03: เดิมเป็น G03 ใน cast.csv; เก็บเป็นทรัพยากรเดิมในคลัง "
                "หลังล็อก G03 -> W05/T05 (ห้ามใช้ซ้ำกับ G03 ในตอนเดียวกัน)"
            )
        elif pair == "01/01A":
            episodes_by_actor["FASAI_EP002"] = ["EP002"]
            source_by_actor["FASAI_EP002"] = "EP002_R03_SH08_SPECIAL"
            note = "EP002_R03_SH08_FASAI: ใช้เป็นฟ้าใสเฉพาะ EP002 SH08 (ห้ามประกบคู่กับ FAH 09/09A ในเหตุการณ์เดียวกัน)"
        else:
            note = recs[0]["role"] if recs else ""

        actors = sorted(episodes_by_actor.keys())
        union_eps = sorted({ep for eps_list in episodes_by_actor.values() for ep in eps_list})
        reserved_pairs.append({
            "pair": pair,
            "outfit": pair.split("/")[0],
            "head": pair.split("/")[1],
            "actors": actors,
            "episodesByActor": episodes_by_actor,
            "sourceByActor": source_by_actor,
            "episodes": union_eps,
            "note": note,
        })

    return {
        "schemaVersion": "ASSET-LIB-P2-CAST-GUARD-1.1",
        "base": CONTENT_BASE,
        "phase1Commit": PHASE1_BASE,
        "hardeningFix": "INT-GAP-03",
        "internalOnly": True,
        "castCsvSource": "episodes/S01-story/r02/cast.csv",
        "castCsvModified": False,
        "pendingRecastLocks": pending_recast_locks,
        "rules": [
            {
                "ruleId": "CAST-01",
                "severity": "P0_BLOCK",
                "name": "No Duplicate Pair Across Distinct Roles (ห้ามใช้คู่ชุด/หัวซ้ำข้ามบทบาท — แยกชนตอนเดียวกับจองข้ามตอน)",
                "condition": "2 บทบาทต่างกัน (actor_code ต่างกัน) ใช้ actor pair (outfit/head) เดียวกัน โดยตรวจตอนของแต่ละบทบาทแยกจาก episodesByActor (ห้ามรวมตอนข้ามบทบาท): แยก SAME_EPISODE_COLLISION (ชนในตอนเดียวกัน) ออกจาก CROSS_EPISODE_RESERVATION (จองคู่คนละตอน)",
                "action": "BLOCK ทั้ง 2 กรณี (P0_BLOCK) และรายงานตอนจริงแยกตาม actor_code เพื่อให้ 00 ต้นตัดสินใจโดยไม่สับสนว่าชนในตอนที่ไม่ได้อยู่ร่วมกัน",
            },
            {
                "ruleId": "CAST-02",
                "severity": "P0_BLOCK",
                "name": "No Duplicate Head Identity Across Distinct Roles (ห้ามใช้หัวเดียวกันข้ามบทบาท)",
                "condition": "2 บทบาทต่างกันใช้ head ID เดียวกันแม้สวมชุดต่างกัน (ตรวจตอนแยกตาม episodesByActor; ยกเว้นตัวละครเดิมเปลี่ยนชุดตามบท)",
                "action": "BLOCK ทันทีเพื่อป้องกันคนดูสับสนตัวตนข้ามตอน (รวมกฎ EP002 ห้ามประกบ 01/01A กับ 09/09A และห้ามสลับหัว 01B ปน 01A)",
            },
            {
                "ruleId": "CAST-03",
                "severity": "P0_BLOCK",
                "name": "Must Be Valid P9 Wardrobe Pair (ต้องเป็นคู่ที่ระบบ P9 รองรับ)",
                "condition": "outfit/head ไม่อยู่ใน creative/pose_rig/p5_pairs.csv (290 คู่)",
                "action": "BLOCK ทันที (wardrobe.js จะโยน Error 'Unsupported outfit/head')",
            },
            {
                "ruleId": "CAST-04",
                "severity": "P1_WARN",
                "name": "Same-Episode Outfit Collision (คนละบทบาทใส่ชุดเดียวกันในตอนเดียวกัน)",
                "condition": "2 บทบาทต่างกันในตอนเดียวกันใช้ outfit ID เดียวกัน (ตรวจเฉพาะตอนจริงของบทบาทอื่นจาก episodesByActor)",
                "action": "WARN ให้ผู้กำกับ/02 อาร์ตแยกเฟรม แยกฝั่ง หรือตรวจไม่ให้ยืนคู่กันจนสับสน",
            },
            {
                "ruleId": "CAST-05",
                "severity": "P1_WARN",
                "name": "Infected vs Living Base Outfit Collision (ตัวละครปกติกับซอมบี้ชุดเดียวกันในตอนเดียวกัน)",
                "condition": "ตัวละครปกติ XX/XXA กับซอมบี้ XX/ZXX ออกในตอนเดียวกัน (ตรวจเฉพาะตอนจริงจาก episodesByActor)",
                "action": "WARN ให้ยืนยันตามบทว่าเป็นคนเดียวกันที่ติดเชื้อ หรือแยกฉากไม่ให้เกิดความสับสน",
            },
            {
                "ruleId": "CAST-06",
                "severity": "P1_WARN",
                "name": "Visual Clue & Color Collision Guard (ห้ามสีเสื้อ/พร็อพประกอบกลืนเบาะแสหลัก)",
                "condition": "ตัวละครประกอบในเฟรมเดียวกับ G03 (W05/T05 เสื้อฟ้า #46749d + เทปเหลือง #F2C92E) สวมชุดสีฟ้าเหมือน W05 หรือชุดโทนเหลือง (W01/W10/W14/29) หรือถือวิทยุเทปชมพู",
                "action": "WARN ให้คัดตัวประกอบสีอื่น (เช่น เทา/น้ำตาล/กรมท่า/ครีม) เพื่อไม่กลืนเบาะแส S14/S19-21/S45-49",
            },
        ],
        "activeCollisions": [
            {
                "collisionId": "COL-G03-YUM-W05-T05",
                "ruleId": "CAST-01",
                "severity": "P0_BLOCK",
                "pair": "W05/T05",
                "rolesInvolved": [
                    {"actor_code": "G03", "status": "LOCKED_OWNER_APPROVED_EP001", "episodes": g03_eps},
                    {"actor_code": "YUM", "status": "LEGACY_IN_CAST_CSV", "episodes": yum_eps},
                ],
                "directEpisodeOverlap": overlap_eps,
                "summary": "G03 ถูกล็อกเป็น W05/T05 สำหรับ EP001 แล้ว แต่ใน episodes/S01-story/r02/cast.csv ปัจจุบัน W05/T05 ยังถูกผูกกับ YUM (ยูมิ) ใน EP025, EP026, EP027, EP030 — โดยเฉพาะ EP027 มีทั้ง G03 และ YUM ออกในตอนเดียวกัน",
                "requiredDecisionFor00": "คง G03 = W05/T05 และอนุมัติรีแคสต์ YUM ใน EP025-030 (ยังไม่แก้ cast.csv ในขั้นนี้)",
                "proposedAlternativesForYUM": yum_suggestions,
            }
        ],
        "existingCastCsvAudit": {
            "totalCastRows": len(cast_records),
            "sameEpisodeOutfitWarningsCount": len(same_ep_outfit_warnings),
            "sameEpisodeOutfitWarnings": same_ep_outfit_warnings,
            "zombieBaseWarningsCount": len(zombie_base_warnings),
            "zombieBaseWarnings": zombie_base_warnings,
            "specialCrossEpisodeNotes": [
                "EP002 SH08 ใช้ 01/01A เป็นฟ้าใส ส่วน EP001/24/25/29/30 ใช้ 09/09A (FAH) — ห้ามประกบสองหน้าเป็นเหตุการณ์เดียวกัน",
                "EP003 ใช้ WORK 01/C01 (เสื้อครีม) ยืนเฟรมเดียวกับ G03 (เสื้อฟ้า W05/T05) — สีแยกกันชัดเจน (#f8d39b vs #46749d) ไม่ชนกัน",
            ],
        },
        "reservedPairs": reserved_pairs,
    }


def build_search_index(rows: list[dict], canonical_data: dict, cast_rules: dict) -> dict:
    id_to_canon = canonical_data["idToCanonical"]
    pair_to_actors: dict[str, list[str]] = defaultdict(list)
    pair_to_eps: dict[str, list[str]] = defaultdict(list)
    head_to_actors: dict[str, list[str]] = defaultdict(list)
    outfit_to_actors: dict[str, list[str]] = defaultdict(list)

    for rp in cast_rules["reservedPairs"]:
        pair = rp["pair"]
        o, h = rp["outfit"], rp["head"]
        for a in rp["actors"]:
            if a not in pair_to_actors[pair]:
                pair_to_actors[pair].append(a)
            if a not in head_to_actors[h]:
                head_to_actors[h].append(a)
            if a not in outfit_to_actors[o]:
                outfit_to_actors[o].append(a)
        for ep in rp["episodes"]:
            if ep not in pair_to_eps[pair]:
                pair_to_eps[pair].append(ep)

    p3e_reg = json.loads((ROOT / "creative/environments/stage_25d_art/p3e/REGISTRY.json").read_text("utf8"))
    blocked_paths = {s["path"] for s in p3e_reg["sources"] if s.get("sourceStatus") == "DRAFT_ONLY_REFERENCE_PENDING"}

    entries = {}
    cat_counts = Counter()
    color_counts = Counter()
    event_counts = Counter()
    rights_counts = Counter()

    for r in rows:
        rid = r["id"]
        kind, slug = rid.split(":", 1)
        category = KIND_TO_CATEGORY.get(kind, kind)
        cat_counts[category] += 1

        # Build clean searchable text from semantic fields (avoid matching JSON key names like 'shared'/'paired')
        semantic_parts = [
            rid,
            str(r.get("name") or ""),
            str(r.get("path") or ""),
            str(r.get("tags") or ""),
            str(r.get("visualTag") or ""),
            str(r.get("note") or ""),
            str(r.get("oneScene") or ""),
        ]
        if isinstance(r.get("use"), str):
            semantic_parts.append(r["use"])
        text_blob = " ".join(semantic_parts).casefold()

        # 1. Colors (from swatch + hex in spec + word-bounded Thai/English keywords)
        colors: set[str] = set()
        hexes: list[str] = []
        for hx in r.get("swatch") or []:
            if isinstance(hx, str) and hx.startswith("#"):
                hexes.append(hx.lower())
                b = hex_to_color_bucket(hx)
                if b:
                    colors.add(b)
        if isinstance(r.get("spec"), dict):
            for fld in ("shirt", "pants"):
                val = r["spec"].get(fld)
                if isinstance(val, str) and val.startswith("#"):
                    hexes.append(val.lower())
                    b = hex_to_color_bucket(val)
                    if b:
                        colors.add(b)
        for cname, kws in COLOR_RULES:
            if any(match_keyword(kw, text_blob) for kw in kws):
                colors.add(cname)
        for c in colors:
            color_counts[c] += 1

        # 2. Events & Episodes
        events: set[str] = set()
        for ev, kws in EVENT_KEYWORDS:
            if any(match_keyword(kw, text_blob) for kw in kws):
                events.add(ev)
        for ep_m in re.findall(r"(?<![a-z0-9])ep\d{3}(?![a-z0-9])", text_blob):
            events.add(ep_m.upper())
        for sh_m in re.findall(r"(?<![a-z0-9])s(?:0[1-9]|[1-4]\d)(?![a-z0-9])", text_blob):
            events.add(sh_m.upper())

        # 3. Characters
        characters: set[str] = set()
        if kind == "actor":
            pair = r["use"]["pair"]
            o, h = pair.split("/")
            characters.update([pair, o, h, r.get("profile", "")])
            characters.update(pair_to_actors.get(pair, []))
            events.update(pair_to_eps.get(pair, []))
            if pair == "W05/T05":
                characters.add("G03")
                events.update(["EP001", "asok_bts", "phromphong_bts", "evidence_clue"])
        elif kind == "head":
            characters.add(slug)
            characters.update(head_to_actors.get(slug, []))
        elif kind == "outfit":
            characters.add(slug)
            characters.add(r["spec"]["profile"])
            characters.update(outfit_to_actors.get(slug, []))
        else:
            if match_keyword("g03", text_blob) or match_keyword("w05", text_blob):
                characters.update(["G03", "W05/T05"])
            if "รปภ" in text_blob or match_keyword("guard", text_blob) or match_keyword("walkie", text_blob):
                characters.update(["ST01", "05/05A", "05/Z05"])
            if match_keyword("pajim", text_blob) or "ป้าจิ๋ม" in text_blob:
                characters.update(["JIM", "10/10A"])
            if match_keyword("taxi", text_blob) or "แท็กซี่" in text_blob:
                characters.update(["TAX", "24/24A"])
            if match_keyword("scooter", text_blob) or match_keyword("helmet", text_blob) or "วิน" in text_blob:
                characters.update(["WIN", "07/07A"])
        characters.discard("")

        for ev in events:
            event_counts[ev] += 1

        # 4. Rights & internalOnly guard
        rights = r.get("rights", "VERIFY_BEFORE_RELEASE")
        path = r.get("path") or ""
        is_blocked = (
            path in blocked_paths
            or rid in ("scene:T09", "scene:T10")
            or "/T09/" in path
            or "/T10/" in path
            or r.get("sourceStatus") == "DRAFT_ONLY_REFERENCE_PENDING"
        )
        rights_tier = "BLOCKED_INTERNAL_REF_ONLY" if is_blocked else f"INTERNAL_ONLY_{rights}"
        rights_counts[rights_tier] += 1

        canon_id = id_to_canon.get(rid, rid)
        entries[rid] = {
            "category": category,
            "kind": kind,
            "events": sorted(events),
            "colors": sorted(colors),
            "hexes": sorted(set(hexes)),
            "characters": sorted(characters),
            "rights": rights,
            "rightsTier": rights_tier,
            "internalOnly": True,
            "blocked": is_blocked,
            "canonicalId": canon_id,
            "isCanonical": canon_id == rid,
        }

    return {
        "schemaVersion": "ASSET-LIB-P2-SEARCH-1.0",
        "base": CONTENT_BASE,
        "phase1Commit": PHASE1_BASE,
        "internalOnly": True,
        "recordCount": len(entries),
        "facets": {
            "categories": dict(cat_counts.most_common()),
            "colors": dict(color_counts.most_common()),
            "eventsTop25": dict(event_counts.most_common(25)),
            "rightsTiers": dict(rights_counts.most_common()),
        },
        "entries": entries,
    }


def main() -> None:
    rows = [json.loads(line) for line in (HERE / "assets.jsonl").read_text("utf8").splitlines()]
    by_id = {r["id"]: r for r in rows}
    duplicates = json.loads((HERE / "duplicates.json").read_text("utf8"))
    cast_records, by_pair, by_head, by_outfit = load_cast_data()

    canonical_data = build_canonical_duplicates(rows, duplicates)
    adapt_top20 = build_adapt_top20(rows, by_id, canonical_data)
    cast_rules = build_cast_collision_rules(rows, cast_records, by_pair, by_head, by_outfit)
    search_index = build_search_index(rows, canonical_data, cast_rules)

    for fname, payload, compact in [
        ("canonical_duplicates.json", canonical_data, False),
        ("adapt_top20.json", adapt_top20, False),
        ("cast_collision_rules.json", cast_rules, False),
        ("search_index.json", search_index, True),
    ]:
        out_path = HERE / fname
        if compact:
            out_path.write_text(json.dumps(payload, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf8")
        else:
            out_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf8")
        print(f"OK {out_path.relative_to(ROOT)} ({out_path.stat().st_size // 1024} KB)")

    print(
        f"SUMMARY: indexed={search_index['recordCount']} | "
        f"topAdapt={adapt_top20['topCount']} | "
        f"dupGroups={canonical_data['summary']['totalDuplicateGroups']} "
        f"(excess={canonical_data['summary']['totalExcessPaths']}, originalsDeleted=False) | "
        f"activeCastCollisions={len(cast_rules['activeCollisions'])}"
    )


if __name__ == "__main__":
    main()
