#!/usr/bin/env python3
"""Pin EP001-S015 clean Fahsai phone POV draft artifact into approved_media/registry.json (tagged DRAFT_REUSE_ONLY)."""
from __future__ import annotations

import hashlib
import json
import shutil
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[3]
REG_PATH = REPO_ROOT / "approved_media" / "registry.json"
EP001_REPORT = REPO_ROOT / "exports" / "WIT_S01_EP001_Draft_Animatic" / "build_report.json"


def main() -> None:
    rep = json.loads(EP001_REPORT.read_text(encoding="utf-8"))
    s015 = next(s for s in rep["shots"] if s["shot_id"] == "EP001-S015")
    src = Path(s015["artifact_path"])
    dst_dir = REPO_ROOT / "approved_media" / "EP001_draft"
    dst_dir.mkdir(parents=True, exist_ok=True)
    dst = dst_dir / f"EP001_S015_fahsai_pov_draft_v1{src.suffix}"
    shutil.copy2(src, dst)
    sha = hashlib.sha256(dst.read_bytes()).hexdigest()

    reg = json.loads(REG_PATH.read_text(encoding="utf-8"))
    arts = [a for a in reg.get("artifacts", []) if a.get("asset_id") != "EP001-S015-FAHSAI-POV-DRAFT"]
    arts.append(
        {
            "asset_id": "EP001-S015-FAHSAI-POV-DRAFT",
            "version": "draft-v1",
            "path": dst.relative_to(REPO_ROOT).as_posix(),
            "sha256": sha,
            "parent_episode": "WIT_S01_EP001_Draft_Animatic",
            "parent_shot_id": "EP001-S015",
            "frame_range": [s015["start_frame"], s015["end_frame"]],
            "duration_frames": s015["duration_frames"],
            "fps": 24,
            "resolution": [1080, 1920],
            "provenance": {
                "status": "DRAFT_ONLY",
                "note": "Draft clean shot artifact pinned by SHA-256 for EP002/S028 replay trial; never auto-promoted to release.",
            },
        }
    )
    reg["artifacts"] = arts
    REG_PATH.write_text(json.dumps(reg, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Pinned {dst.name} sha256={sha[:16]}... in approved_media/registry.json")


if __name__ == "__main__":
    main()
