#!/usr/bin/env python3
"""
Automated QA verifier for EP001 Production Art Rough Cut Handoff.
Checks:
  1) All 49 shots S01-S49 exist with contiguous frames F0-3239 (3240 frames, 24 fps).
  2) Every repo asset path referenced in ep001_shot_asset_manifest.json exists on disk.
  3) Continuity locks: G03 = W05/T05 (zero W16/T16 active), pink radio #E0488A != yellow card #F2C92E.
  4) GLB binary sanity on prop_guard_radio_pink_tape.glb (valid glTF 2.0, zero doubleSided, zero emissiveFactor > 0).
  5) Rights guard: internalOnly = true on all specs & shots, zero T09/T10 cast usage.
  6) Strict boundary guard: cast.csv, Engine, Motion/Rig, and other teams' files untouched.
  7) Existing Asset Library checker (`creative/library/assets/library.py --check`) still passes.
"""
import json
import os
import struct
import subprocess
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
REPO_ROOT = BASE_DIR.parents[2]


def check_glb(glb_path: Path):
    data = glb_path.read_bytes()
    assert data[:4] == b"glTF", f"{glb_path}: invalid GLB magic"
    ver, length = struct.unpack_from("<II", data, 4)
    assert ver == 2 and length == len(data), f"{glb_path}: bad version/length"
    jlen, jtype = struct.unpack_from("<II", data, 12)
    assert jtype == 0x4E4F534A, f"{glb_path}: missing JSON chunk"
    gltf = json.loads(data[20 : 20 + jlen].decode("utf-8"))
    for i, m in enumerate(gltf.get("materials", [])):
        assert not m.get("doubleSided", False), f"{glb_path}: material[{i}] has doubleSided=true"
        ef = m.get("emissiveFactor", [0, 0, 0])
        assert all(v == 0 for v in ef), f"{glb_path}: material[{i}] has non-zero emissiveFactor {ef}"
    return len(gltf.get("meshes", [])), len(gltf.get("materials", []))


def main():
    manifest_path = BASE_DIR / "ep001_shot_asset_manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))

    # 1. 49 shots contiguous F0..3239
    shots = manifest["shots"]
    assert len(shots) == 49, f"Expected 49 shots, got {len(shots)}"
    cur = 0
    for idx, s in enumerate(shots, 1):
        assert s["shotId"] == f"S{idx:02d}", f"Bad shotId {s['shotId']}"
        f0, f1 = s["frameInclusive"]
        assert f0 == cur and s["codeRange"] == [f0, f1 + 1], f"Bad range on {s['shotId']}"
        cur = f1 + 1
        # Rights + cast checks
        assert s["rights"]["internalOnly"] is True, f"{s['shotId']}: internalOnly not true"
        for a in s["actors"]:
            cid, oid = a["characterId"], a["outfitId"]
            assert cid not in ("T09", "T10", "W16"), f"{s['shotId']}: forbidden actor {cid}/{oid}"
            assert oid not in ("T09", "T10", "T16"), f"{s['shotId']}: forbidden outfit {cid}/{oid}"
    assert cur == 3240, f"Expected 3240 total frames, got {cur}"
    print("[PASS] 49 shots S01-S49 contiguous F0-3239 (3,240 frames @ 24 fps)")

    # 2. All referenced repo paths exist
    checked_paths = set()
    for s in shots:
        for group in ("environment", "props", "signsAndUI"):
            for item in s[group]:
                rel = item["path"]
                assert (REPO_ROOT / rel).exists(), f"{s['shotId']}: missing path {rel}"
                checked_paths.add(rel)
    print(f"[PASS] All {len(checked_paths)} unique referenced repo asset paths exist on disk")

    # 3. Continuity locks & V5.1 rules
    locks = manifest["continuityLocks"]
    assert manifest["scriptSource"]["version"] == "V5.1"
    assert locks["G03"]["characterId"] == "W05" and locks["G03"]["outfitId"] == "T05"
    assert locks["G03"]["castCsvModified"] is False and locks["G03"]["yumMoved"] is False
    assert locks["G01"]["characterId"] == "26" and locks["G01"]["outfitId"] == "26A"
    assert locks["prop_g03_card_yellow_tape"]["tapeHex"] == "#F2C92E"
    assert locks["prop_guard_radio_pink_tape"]["tapeHex"] == "#E0488A"
    assert locks["asokStairsCoordinateLock"]["unverifiedExitNumbersOmitted"] is True
    assert len(locks["asokStairsCoordinateLock"]["s20DualSigns"]) == 2
    assert "6stations_doors.png" in locks["s40RouteColorRule"]["assetPath"]
    assert not (BASE_DIR / "signs/sign_route_strip_e4_e5_6stations_red.png").exists(), "Superseded V4 red strip must be removed"
    cs = manifest["crowdSilhouetteStrategy"]
    assert cs["feasibleWithExistingSystem"] is True and cs["newCrowdLibraryRequired"] is False and cs["engineEditRequired"] is False
    print("[PASS] V5.1 Continuity locks verified (G03=W05/T05, G01=26/26A, S20 dual signs, S40 neutral doors, grey-BG crowd ready)")

    # 4. GLB binary checks
    m_cnt, mat_cnt = check_glb(BASE_DIR / "props/prop_guard_radio_pink_tape/prop_guard_radio_pink_tape.glb")
    print(f"[PASS] prop_guard_radio_pink_tape.glb valid glTF 2.0 ({m_cnt} meshes, {mat_cnt} mats, 0 doubleSided, 0 emissive)")

    # 5. All spec JSON files valid & internalOnly=true
    spec_files = [
        BASE_DIR / "props/prop_guard_radio_pink_tape/prop_guard_radio_pink_tape.json",
        BASE_DIR / "signs/sign_e5_phromphong.json",
        BASE_DIR / "signs/sign_return_to_kheha_landing.json",
        BASE_DIR / "signs/sign_exit_street_landing.json",
        BASE_DIR / "signs/sign_route_strip_e4_e5.json",
        BASE_DIR / "ui/prop_phone_feed_screen.json",
        BASE_DIR / "sets/asok_stairs_ep001_spec.json",
    ]
    for sf in spec_files:
        obj = json.loads(sf.read_text(encoding="utf-8"))
        assert obj["rights"]["internalOnly"] is True, f"{sf}: internalOnly must be true"
    print(f"[PASS] All {len(spec_files)} asset spec JSONs valid with internalOnly=true")

    # 6. Contact sheets exist & non-empty
    for cs in ("01_ep001_new_assets_contact_sheet.png", "02_ep001_scene_placement_samples.png"):
        p = BASE_DIR / "contact_sheets" / cs
        assert p.exists() and p.stat().st_size > 20_000, f"Missing or tiny contact sheet {p}"
    print("[PASS] Both WebGL2 contact sheets present and non-empty")

    # 7. Boundary guard via git status
    st = subprocess.check_output(["git", "status", "--short"], cwd=REPO_ROOT, text=True).splitlines()
    for line in st:
        rel = line[3:].strip().strip('"')
        assert rel.startswith("episodes/EP001/art_production/"), f"Out-of-scope file modified: {line}"
    print(f"[PASS] Git boundary guard clean ({len(st)} path(s), strictly under episodes/EP001/art_production/)")

    # 8. Existing Asset Library check still passes
    lib_py = REPO_ROOT / "creative/library/assets/library.py"
    if lib_py.exists():
        subprocess.check_call([sys.executable, str(lib_py), "--check"], cwd=REPO_ROOT)
        print("[PASS] creative/library/assets/library.py --check passed")

    print("\nALL EP001 PRODUCTION ART QA CHECKS PASSED.")


if __name__ == "__main__":
    main()
