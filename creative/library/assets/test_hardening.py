#!/usr/bin/env python3
"""Regression tests for Library Hardening 01 (INT-GAP-03) and rights/cast guards.

Covers all 5 required regression cases:
  1. G03 in EP001 must NOT claim YUM appears in EP001 (per-actor episode isolation;
     distinguishes CROSS_EPISODE_RESERVATION from SAME_EPISODE_COLLISION while keeping BLOCK).
  2. Real same-episode collision in EP027 (both YUM@EP027 and G03@EP027 -> BLOCK + SAME_EPISODE_COLLISION).
  3. Same role reuse across its own episodes (e.g. TON 02/02A@EP001/EP024, G01 26/26A@EP009 -> PASS).
  4. Blocked T09/T10 sources/scenes remain flagged blocked and excluded from --rights safe-internal.
  5. internalOnly=true preserved across all Phase 2 files, all 2,195 records, and guard outputs,
     with zero modifications to episodes/S01-story/r02/cast.csv and zero deleted originals.
"""

from __future__ import annotations

import csv
import json
import subprocess
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(HERE))

import library  # noqa: E402


class LibraryHardening01Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.cast_rules = json.loads((HERE / "cast_collision_rules.json").read_text("utf8"))
        cls.search_index = json.loads((HERE / "search_index.json").read_text("utf8"))
        cls.adapt_top20 = json.loads((HERE / "adapt_top20.json").read_text("utf8"))
        cls.canonical = json.loads((HERE / "canonical_duplicates.json").read_text("utf8"))
        cls.cast_csv_rows = list(
            csv.DictReader((ROOT / "episodes/S01-story/r02/cast.csv").read_text("utf-8-sig").splitlines())
        )

    # 1. G03 EP001 must NOT claim YUM is in EP001
    def test_01_g03_ep001_does_not_attribute_ep001_to_yum(self) -> None:
        yum_csv_eps = sorted({r["episode"].strip() for r in self.cast_csv_rows if r["actor"].strip() == "YUM"})
        self.assertEqual(yum_csv_eps, ["EP025", "EP026", "EP027", "EP030"])
        self.assertNotIn("EP001", yum_csv_eps)

        # Verify reservedPairs stores exact per-actor episodes without cross-contamination
        w05 = next(rp for rp in self.cast_rules["reservedPairs"] if rp["pair"] == "W05/T05")
        self.assertIn("episodesByActor", w05)
        self.assertEqual(w05["episodesByActor"]["YUM"], yum_csv_eps)
        self.assertNotIn("EP001", w05["episodesByActor"]["YUM"])
        self.assertIn("EP001", w05["episodesByActor"]["G03"])
        self.assertEqual(w05["sourceByActor"]["G03"], "LOCKED_OWNER_APPROVED_EP001")
        self.assertEqual(w05["sourceByActor"]["YUM"], "CAST_CSV")

        # Guard call for G03 in EP001: still BLOCK under cross-episode reservation rule,
        # but sameEpisodeCollision MUST be False and YUM's episodes MUST NOT contain EP001!
        res = library.check_cast_selection("W05/T05", role="G03", episode="EP001")
        self.assertEqual(res["verdict"], "BLOCK")
        self.assertFalse(res["sameEpisodeCollision"])
        self.assertTrue(res["crossEpisodeReservation"])
        self.assertTrue(res["internalOnly"])
        self.assertFalse(res["castCsvModified"])

        cast01 = [f for f in res["findings"] if f["ruleId"] == "CAST-01"]
        self.assertEqual(len(cast01), 1)
        f0 = cast01[0]
        self.assertEqual(f0["conflictingActor"], "YUM")
        self.assertEqual(f0["collisionScope"], "CROSS_EPISODE_RESERVATION")
        self.assertEqual(f0["conflictingActorEpisodes"], yum_csv_eps)
        self.assertNotIn("EP001", f0["conflictingActorEpisodes"])
        self.assertEqual(f0["sameEpisodeOverlap"], [])
        self.assertIn("ไม่ชนใน EP001", f0["message"])

    # 2. Real same-episode collision in EP027 (both directions: YUM@EP027 and G03@EP027)
    def test_02_real_same_episode_collision_ep027(self) -> None:
        res_yum = library.check_cast_selection("W05/T05", role="YUM", episode="EP027")
        self.assertEqual(res_yum["verdict"], "BLOCK")
        self.assertTrue(res_yum["sameEpisodeCollision"])
        self.assertFalse(res_yum["crossEpisodeReservation"])
        f_yum = next(f for f in res_yum["findings"] if f["ruleId"] == "CAST-01")
        self.assertEqual(f_yum["conflictingActor"], "G03")
        self.assertEqual(f_yum["collisionScope"], "SAME_EPISODE_COLLISION")
        self.assertEqual(f_yum["sameEpisodeOverlap"], ["EP027"])
        self.assertIn("EP027", f_yum["conflictingActorEpisodes"])

        res_g03 = library.check_cast_selection("W05/T05", role="G03", episode="EP027")
        self.assertEqual(res_g03["verdict"], "BLOCK")
        self.assertTrue(res_g03["sameEpisodeCollision"])
        f_g03 = next(f for f in res_g03["findings"] if f["ruleId"] == "CAST-01")
        self.assertEqual(f_g03["conflictingActor"], "YUM")
        self.assertEqual(f_g03["collisionScope"], "SAME_EPISODE_COLLISION")
        self.assertEqual(f_g03["sameEpisodeOverlap"], ["EP027"])
        self.assertEqual(f_g03["conflictingActorEpisodes"], ["EP025", "EP026", "EP027", "EP030"])

    # 3. Same role reuse must PASS (and same-episode outfit warning for TON@EP030 stays WARN, not BLOCK)
    def test_03_same_role_reuse_passes(self) -> None:
        for pair, role, ep in [
            ("02/02A", "TON", "EP001"),
            ("02/02A", "TON", "EP024"),
            ("26/26A", "G01", "EP009"),
            ("01/C01", "WORK", "EP003"),
            ("14/C02", "MATE", "EP028"),
        ]:
            res = library.check_cast_selection(pair, role=role, episode=ep)
            self.assertEqual(res["verdict"], "PASS", f"{role} {pair}@{ep} should PASS, got {res}")
            self.assertEqual(res["findings"], [])
            self.assertFalse(res["sameEpisodeCollision"])
            self.assertFalse(res["crossEpisodeReservation"])

        # Same role TON in EP030 shares outfit 02 with BUS (02/02B) -> WARN (CAST-04), NOT P0_BLOCK
        res_ep030 = library.check_cast_selection("02/02A", role="TON", episode="EP030")
        self.assertEqual(res_ep030["verdict"], "WARN")
        self.assertTrue(all(f["ruleId"] == "CAST-04" for f in res_ep030["findings"]))

    # 4. Blocked T09/T10 items remain blocked and excluded from safe-internal search
    def test_04_blocked_t09_t10_guard(self) -> None:
        entries = self.search_index["entries"]
        for blocked_id in ("scene:T09", "scene:T10", "prop:T10.helmet", "prop:T10.scooter_maroon"):
            self.assertIn(blocked_id, entries)
            self.assertTrue(entries[blocked_id]["blocked"], f"{blocked_id} must be blocked")
            self.assertEqual(entries[blocked_id]["rightsTier"], "BLOCKED_INTERNAL_REF_ONLY")
            self.assertTrue(entries[blocked_id]["internalOnly"])

        # CLI --rights safe-internal must NEVER return any T09 or T10 blocked item
        proc = subprocess.run(
            [sys.executable, str(HERE / "library.py"), "--rights", "safe-internal", "--json", "--limit", "2500"],
            cwd=ROOT,
            capture_output=True,
            text=True,
            check=True,
        )
        data = json.loads(proc.stdout)
        self.assertTrue(data["internalOnly"])
        for it in data["items"]:
            rid = it["id"]
            p = it.get("path") or ""
            self.assertNotIn(rid, ("scene:T09", "scene:T10"))
            self.assertNotIn("/T09/", p)
            self.assertNotIn("/T10/", p)
            self.assertFalse(it["phase2"]["blocked"])

        # Top 20 ADAPT must not include DRAFT_ONLY T09/T10 scenes
        top_ids = {x["id"] for x in self.adapt_top20["items"]}
        self.assertNotIn("scene:T09", top_ids)
        self.assertNotIn("scene:T10", top_ids)

    # 5. internalOnly=true preserved everywhere & cast.csv untouched & originals intact
    def test_05_internal_only_rights_and_immutability(self) -> None:
        for name, obj in [
            ("search_index.json", self.search_index),
            ("adapt_top20.json", self.adapt_top20),
            ("canonical_duplicates.json", self.canonical),
            ("cast_collision_rules.json", self.cast_rules),
        ]:
            self.assertTrue(obj.get("internalOnly"), f"{name} must set internalOnly=true")

        self.assertEqual(self.search_index["recordCount"], 2195)
        self.assertTrue(all(e["internalOnly"] is True for e in self.search_index["entries"].values()))
        self.assertTrue(all(it["internalOnly"] is True for it in self.adapt_top20["items"]))
        self.assertFalse(self.canonical["originalsDeleted"])
        self.assertEqual(self.canonical["summary"]["totalDuplicateGroups"], 129)
        self.assertFalse(self.cast_rules["castCsvModified"])

        # Ensure cast.csv has zero uncommitted edits vs HEAD and still contains original YUM=W05/T05 rows
        diff_cast = subprocess.run(
            ["git", "diff", "--name-only", "66df1a7", "--", "episodes/S01-story/r02/cast.csv"],
            cwd=ROOT,
            capture_output=True,
            text=True,
            check=True,
        )
        self.assertEqual(diff_cast.stdout.strip(), "", "episodes/S01-story/r02/cast.csv must not be modified")


if __name__ == "__main__":
    unittest.main(verbosity=2)
