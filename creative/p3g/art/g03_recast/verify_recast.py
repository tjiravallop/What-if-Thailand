#!/usr/bin/env python3
"""Offline verifier for EP001 G03 character recasting deliverables."""

from __future__ import annotations

import json
import pathlib
import subprocess
import sys
import tempfile
from PIL import Image

REPO = pathlib.Path(__file__).resolve().parents[4]
DIR = pathlib.Path(__file__).resolve().parent
SPEC = DIR / "G03_RECAST_CANDIDATES.json"
PNG = DIR / "g03_recast_comparison.png"


def main() -> None:
    assert SPEC.exists(), f"Missing {SPEC}"
    assert PNG.exists(), f"Missing {PNG}"

    data = json.loads(SPEC.read_text("utf-8"))
    assert len(data["candidates"]) == 3, "Must propose exactly 3 candidates"
    assert data["scope_guard"]["scene_files_modified"] is False
    assert data["scope_guard"]["pose_rig_modified"] is False
    assert data["scope_guard"]["new_character_created"] is False

    # Check PNG dimensions and non-empty pixels
    im = Image.open(PNG)
    assert im.size == (2480, 1780), f"Unexpected PNG size {im.size}"
    extrema = im.convert("RGB").getextrema()
    assert any(hi > lo for lo, hi in extrema), "PNG appears blank"

    # Programmatic Rig/Wardrobe check via Node against live creative/pose_rig/
    pairs = [data["outgoing_character"]["character_id"]] + [c["character_id"] for c in data["candidates"]]
    with tempfile.TemporaryDirectory(prefix="verify_recast_") as td:
        js = r"""
const fs = require('node:fs');
const path = require('node:path');
const repo = process.argv[1];
const out = process.argv[2];
const pairs = JSON.parse(process.argv[3]);
const rig = path.join(repo, 'creative/pose_rig');
const read = s => fs.readFileSync(path.join(rig, s), 'utf8');
const b64 = s => fs.readFileSync(path.join(rig, s)).toString('base64');

const portrait = read('../phase_05/f3_v3/hero.js').split('function upper(')[0]
  .replace('const pitch=.014', 'const pitch=(m.swing??0)*.14+.014');
const castSkins = read('cast-skins.js')
  .replace('@castAtlas', () => b64('cast-heads.webp'))
  .replace('@castRects', () => read('cast-heads.json').trim())
  .replace('@bodyAtlas', () => b64('cast-bodies.webp'))
  .replace('@bodyRects', () => read('cast-bodies.json').trim())
  .replace('@sideHeads', () => b64('p9/zombie-profiles.webp'))
  .replace('@zombieHeads', () => b64('zombie-heads.webp'))
  .replace('@zombieRects', () => read('zombie-heads.json').trim())
  .replace('@zombieBodies', () => b64('zombie-bodies.webp'));
const draw = read('draw.js')
  .replace('// @castSkins', () => castSkins)
  .replace('@atlas', () => b64('../phase_05/f3_v3/art/infected.png'))
  .replace('// @portrait', () => portrait);
const code = read('poses.js')
  .replace('function atTimeZombie', () => read('sequence.js') + '\n function atTimeZombie')
  .replace('// @motion', () => read('motion.js'))
  .replace('// @locomotion', () => read('locomotion.js'))
  .replace('// @extraMotions', () => read('extra-motions.js'))
  .replace('// @zombieMotions', () => read('zombie-motions.js'))
  .replace('// @profiles', () => read('profiles.js'))
  .replace(' return {bones,profiles,resolveProfile,stairPresets,actions,zombieActions,bikeDefaults,sample,atTime,sampleZombie,atTimeZombie}',
    () => draw + '\n return {bones,profiles,resolveProfile,stairPresets,actions,zombieActions,bikeDefaults,sample,atTime,sampleZombie,atTimeZombie,sequence,draw,ready,characters,zombieCharacters,castExpressions,drawCastRef,drawCastHead,drawZombieRef,drawZombieHead,drawZombieProfile}');
fs.writeFileSync(path.join(out, 'f3-rig.js'), code);

const sheets = [0,1,2,3,4,5,'z'].map(i => b64('p5-'+i+'.webp'));
const wardrobe = read('wardrobe.js')
  .replace('/*OUTFITS*/', () => read('outfits.json'))
  .replace('/*SPRITES*/', () => JSON.stringify(sheets));
fs.writeFileSync(path.join(out, 'f3-wardrobe.js'), wardrobe);

const F3Rig = require(path.join(out, 'f3-rig.js'));
const F3Wardrobe = require(path.join(out, 'f3-wardrobe.js'));
const p5Csv = read('p5_pairs.csv');
const actions = Object.keys(F3Rig.actions);
if (actions.length !== 78) throw new Error('Expected 78 actions, got ' + actions.length);

for (const pair of pairs) {
  const [outfit, head] = pair.split('/');
  const o = F3Wardrobe.outfits.find(x => x.id === outfit);
  if (!o) throw new Error('Unknown outfit ' + outfit);
  if (o.profile !== 'R02') throw new Error('Non-R02 profile ' + pair);
  if (!F3Wardrobe.pairs.some(p => p.outfit === outfit && p.head === head)) {
    throw new Error('Invalid wardrobe pair ' + pair);
  }
  if (!p5Csv.includes(`${outfit},${head}`) && !p5Csv.includes(`${outfit}/${head}`)) {
    throw new Error('Pair missing in p5_pairs.csv: ' + pair);
  }
  const bound = F3Wardrobe.bind(outfit, head);
  for (const act of actions) {
    const m = bound.sample(act, 0.5);
    if (!m || !m.hip || m.profileSpec.id !== 'R02') {
      throw new Error(`Motion sample failed: ${pair} ${act}`);
    }
  }
  // Check candidates have no camera
  if (pair !== 'W16/T16' && o.style === 'camera') {
    throw new Error('Candidate still has camera style: ' + pair);
  }
}
console.log('RIG_CHECK_OK', pairs.join(','), 'actions=' + actions.length);
"""
        res = subprocess.run(
            ["node", "-e", js, str(REPO), td, json.dumps(pairs)],
            check=True,
            capture_output=True,
            text=True,
        )
        print(res.stdout.strip())

    # Verify contrast ratios match outfits.json
    outfits = {o["id"]: o for o in json.loads((REPO / "creative/pose_rig/outfits.json").read_text("utf-8"))}

    def rel_lum(hex_str: str) -> float:
        vals = [int(hex_str[i : i + 2], 16) / 255.0 for i in (1, 3, 5)]
        lin = [v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4 for v in vals]
        return 0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2]

    def cr(h1: str, h2: str) -> float:
        l1, l2 = rel_lum(h1), rel_lum(h2)
        return round((max(l1, l2) + 0.05) / (min(l1, l2) + 0.05), 2)

    for entry in [data["outgoing_character"]] + data["candidates"]:
        o = outfits[entry["outfit_id"]]
        assert o["shirt"].lower() == entry["shirt_hex"].lower(), f"Shirt hex mismatch for {entry['character_id']}"
        assert o["pants"].lower() == entry["pants_hex"].lower(), f"Pants hex mismatch for {entry['character_id']}"
        assert o["sleeve"] == entry["sleeve"], f"Sleeve mismatch for {entry['character_id']}"
        assert o["style"] == entry["style"], f"Style mismatch for {entry['character_id']}"
        calc_cr = cr(o["shirt"], "#F2C92E")
        assert abs(calc_cr - entry["yellow_tape_contrast_ratio"]) <= 0.02, f"CR mismatch {calc_cr} vs {entry['yellow_tape_contrast_ratio']}"

    print("ALL G03 RECAST CHECKS PASSED (3 candidates, R02 78 actions, contrast, PNG 2480x1780)")


if __name__ == "__main__":
    main()
