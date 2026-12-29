#!/usr/bin/env python3
"""Search and verify the What If Thailand Camera Library (creative/library/camera/).

Usage:
  python3 creative/library/camera/find.py --verify
  python3 creative/library/camera/find.py --status READY
  python3 creative/library/camera/find.py --direction DIR-RV-02
  python3 creative/library/camera/find.py --query dolly
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
CAMERAS_JSON = HERE / 'cameras.json'
RECIPES_JSON = HERE / 'recipes.json'

REQ_PRESET_KEYS = {
    'id', 'category', 'name', 'thaiName', 'status', 'engineApi',
    'fovDeg', 'distanceM', 'eyeHeightM', 'rollDeg', 'easing',
    'directionLinks', 'provenIn', 'useWhen', 'guardrails',
}
VALID_STATUS = {'READY', 'ADAPT', 'MISSING'}


def load_data():
    cams = json.loads(CAMERAS_JSON.read_text(encoding='utf8'))
    rcps = json.loads(RECIPES_JSON.read_text(encoding='utf8'))
    return cams, rcps


def load_direction_ids(dir_ref: str = 'fa1de89') -> set[str]:
    raw = subprocess.check_output(
        ['git', 'show', f'{dir_ref}:creative/library/direction/catalog.json'],
        cwd=str(REPO),
        text=True,
    )
    cat = json.loads(raw)
    return {p['id'] for c in cat['categories'] for p in c['patterns']}


def verify(dir_ref: str = 'fa1de89') -> int:
    cams, rcps = load_data()
    dir_ids = load_direction_ids(dir_ref)
    presets = cams['presets']
    ids = set()
    counts = {'READY': 0, 'ADAPT': 0, 'MISSING': 0}
    checked_links = 0
    for p in presets:
        missing = REQ_PRESET_KEYS - set(p.keys())
        assert not missing, f"{p.get('id')} missing keys: {missing}"
        assert p['status'] in VALID_STATUS, f"{p['id']} invalid status: {p['status']}"
        assert p['id'] not in ids, f"Duplicate preset id: {p['id']}"
        assert len(p['fovDeg']) == 2 and p['fovDeg'][0] <= p['fovDeg'][1], f"{p['id']} invalid fovDeg"
        assert len(p['distanceM']) == 2 and p['distanceM'][0] <= p['distanceM'][1], f"{p['id']} invalid distanceM"
        assert p['guardrails'], f"{p['id']} must have guardrails"
        for dl in p['directionLinks']:
            assert dl in dir_ids, f"{p['id']} references unknown DIR id {dl} (checked vs {dir_ref})"
            checked_links += 1
        ids.add(p['id'])
        counts[p['status']] += 1

    r_ids = set()
    r_counts = {'READY': 0, 'ADAPT': 0, 'MISSING': 0}
    for r in rcps['recipes']:
        assert r['id'] not in r_ids, f"Duplicate recipe id: {r['id']}"
        assert r['status'] in VALID_STATUS, f"{r['id']} invalid status"
        for st in r['sequence']:
            assert st['preset'] in ids, f"{r['id']} references unknown preset {st['preset']}"
        for dl in r['directionLinks']:
            assert dl in dir_ids, f"{r['id']} references unknown DIR id {dl} (checked vs {dir_ref})"
            checked_links += 1
        r_ids.add(r['id'])
        r_counts[r['status']] += 1

    assert (HERE / 'README.md').exists() and (HERE / 'SKILL.md').exists()
    print(
        f"CAMERA_LIB_VERIFY_OK: {len(presets)} presets "
        f"(READY={counts['READY']}, ADAPT={counts['ADAPT']}, MISSING={counts['MISSING']}) | "
        f"{len(r_ids)} recipes (READY={r_counts['READY']}, ADAPT={r_counts['ADAPT']}, MISSING={r_counts['MISSING']}) | "
        f"DIR_LINKS_OK={checked_links} (verified vs {dir_ref}, {len(dir_ids)} DIR patterns)"
    )
    return 0


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument('--verify', action='store_true')
    ap.add_argument('--dir-ref', default='fa1de89')
    ap.add_argument('--category', default='')
    ap.add_argument('--status', default='')
    ap.add_argument('--direction', default='')
    ap.add_argument('--query', default='')
    args = ap.parse_args()

    if args.verify:
        return verify(args.dir_ref)

    cams, rcps = load_data()
    q = args.query.lower()
    hits = []
    for p in cams['presets']:
        if args.category and p['category'] != args.category:
            continue
        if args.status and p['status'] != args.status.upper():
            continue
        if args.direction and args.direction.upper() not in p['directionLinks']:
            continue
        blob = json.dumps(p, ensure_ascii=False).lower()
        if q and q not in blob:
            continue
        hits.append(p)

    for p in hits:
        print(f"{p['id']} [{p['status']}] {p['name']} ({p['thaiName']}) | fov={p['fovDeg']} | api={p['engineApi']}")
    if not hits:
        print('No matching camera presets.')
    else:
        matched_ids = {p['id'] for p in hits}
        rec_hits = [r for r in rcps['recipes'] if any(s['preset'] in matched_ids for s in r['sequence'])]
        if rec_hits:
            print('\nMatching recipes:')
            for r in rec_hits:
                seq = ' -> '.join(s['preset'] for s in r['sequence'])
                print(f"  {r['id']} [{r['status']}] {r['name']} ({r['durationSec']}s): {seq}")
    return 0


if __name__ == '__main__':
    sys.exit(main())
