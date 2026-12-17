#!/usr/bin/env python3
"""Pre-populate P8 Shot Cache for a slice of shots [start:end) from an episode manifest.
Uses the exact same cache keys & producers as production/p8.py so final `p8.py build` gets 100% cache hits.
"""
from __future__ import annotations

import sys
import time
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO_ROOT))

from playwright.sync_api import sync_playwright

from production.lib.cache import check_cache_hit, compute_shot_cache_key, write_cache_meta
from production.lib.manifest import load_and_validate_manifest
from production.lib.utils import RENDER_CACHE_DIR
from production.p8 import DEFAULT_INTERMEDIATE_CODEC, _LocalRepoServer
from production.producers.custom_html import render_custom_html_shot
from production.producers.f3_rig import render_f3_rig_shot
from production.producers.media_asset import render_media_asset_shot


def main() -> int:
    manifest_path = Path(sys.argv[1])
    i0 = int(sys.argv[2])
    i1 = int(sys.argv[3])
    codec = sys.argv[4] if len(sys.argv) > 4 else DEFAULT_INTERMEDIATE_CODEC

    val = load_and_validate_manifest(manifest_path)
    if not val.ok:
        raise RuntimeError(val.errors)
    manifest = val.normalized_manifest
    subset = manifest["shots"][i0:i1]
    t_wave = time.perf_counter()

    with _LocalRepoServer(REPO_ROOT) as srv, sync_playwright() as pw:
        browser = pw.chromium.launch(headless=True)
        try:
            for shot in subset:
                ckey, deps = compute_shot_cache_key(shot, manifest, codec)
                hit, mpath, meta_path, _ = check_cache_hit(
                    shot, ckey, codec, manifest["fps"], manifest["resolution"], cache_dir=RENDER_CACHE_DIR
                )
                if hit:
                    print(f"  [HIT ] {shot['shot_id']} ({shot['duration_frames']}f)")
                    continue
                t0 = time.perf_counter()
                prod = shot["producer"]
                if prod == "f3_rig":
                    extra = render_f3_rig_shot(shot, manifest, mpath, codec, browser, srv)
                elif prod == "custom_html":
                    extra = render_custom_html_shot(shot, manifest, mpath, codec, browser, srv)
                else:
                    extra = render_media_asset_shot(shot, manifest, mpath, codec)
                dt_ms = (time.perf_counter() - t0) * 1000.0
                write_cache_meta(mpath, meta_path, shot, ckey, codec, deps, dt_ms, extra=extra)
                print(f"  [MISS] {shot['shot_id']} ({shot['duration_frames']}f, {prod}) -> {dt_ms/1000:.1f}s")
        finally:
            browser.close()
    print(f"Wave [{i0}:{i1}] complete in {(time.perf_counter()-t_wave):.1f}s")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
