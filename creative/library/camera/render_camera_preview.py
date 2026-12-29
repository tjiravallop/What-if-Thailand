#!/usr/bin/env python3
"""Render Camera Library Phase 2 Combined Preview (540x960, 24fps, silent), 8-view QA sheet, and audit.

Reuses read-only OneScene engine & F3 rig from --engine-root WITHOUT copying any engine files.

Usage:
  python3 creative/library/camera/render_camera_preview.py --workers 2
"""
from __future__ import annotations

import argparse
import base64
from concurrent.futures import ProcessPoolExecutor
import hashlib
import io
import json
import os
from pathlib import Path
import subprocess
import time

from PIL import Image, ImageDraw, ImageFont
from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
OUT = HERE / 'output'
FLAGS = ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader']

DEFAULT_ENGINE_ROOT = Path('/home/antigravity/tjiravallop/wit-p3g-camera')

# 12 compact shots covering ALL 10 camera groups + all 4 ADAPT presets (240 frames = 10.0s @ 24fps)
SHOT_SPECS = [
    {'camId': 'CAM-PV-03', 'label': 'Handheld (Subtle)', 'adapter': 'handheld', 'dirLink': 'DIR-CH-03', 'frames': 20, 'opts': {'intensity': 0.42, 'speed': 1.0, 'distance': 2.5}},
    {'camId': 'CAM-PV-03', 'label': 'Panic Run (High)', 'adapter': 'panicRun', 'dirLink': 'DIR-CH-01', 'frames': 20, 'motion': 'run', 'opts': {'intensity': 1.25, 'speed': 1.1, 'distance': 3.5}},
    {'camId': 'CAM-AC-05', 'label': 'Camera Fall', 'adapter': 'cameraFall', 'dirLink': 'DIR-JS-03', 'frames': 20, 'opts': {'intensity': 1.0, 'speed': 1.0, 'distance': 2.5}},
    {'camId': 'CAM-AC-02', 'label': 'Impact Shake (2f Freeze)', 'adapter': 'impactShake', 'dirLink': 'DIR-JS-03', 'frames': 20, 'opts': {'intensity': 1.1, 'impactFrame': 6, 'freezeFrames': 2}},
    {'camId': 'CAM-AC-03', 'label': 'Whip-Cut [ADAPT->READY]', 'adapter': 'whipCut', 'dirLink': 'DIR-RV-03', 'frames': 20, 'opts': {'intensity': 1.0, 'speed': 1.0, 'distance': 2.7}},
    {'camId': 'CAM-OP-01', 'label': 'Dolly Zoom Vertigo', 'adapter': 'dollyZoom', 'dirLink': 'DIR-RV-02', 'frames': 20, 'opts': {'intensity': 1.0, 'distance': 2.2, 'startFov': 46}},
    {'camId': 'CAM-OP-02', 'label': 'Rack Focus (Near->Actor)', 'adapter': 'rackFocus', 'dirLink': 'DIR-RV-02', 'frames': 20, 'showNearProp': True, 'opts': {'intensity': 1.0, 'distance': 2.6}},
    {'camId': 'CAM-PV-01', 'label': 'Reveal / Peek Pillar', 'adapter': 'revealPeek', 'dirLink': 'DIR-MD-01', 'frames': 20, 'showPeekPillar': True, 'opts': {'intensity': 1.0, 'distance': 2.5}},
    {'camId': 'CAM-PV-04', 'label': 'Peephole POV [ADAPT->READY]', 'adapter': 'phonePeepholePOV', 'dirLink': 'DIR-HK-02', 'frames': 20, 'opts': {'mode': 'peephole', 'intensity': 0.5, 'distance': 2.1}},
    {'camId': 'CAM-PV-04', 'label': 'Phone Feed [ADAPT->READY]', 'adapter': 'phonePeepholePOV', 'dirLink': 'DIR-HK-02', 'frames': 20, 'opts': {'mode': 'phone', 'intensity': 0.4, 'distance': 2.3}},
    {'camId': 'CAM-MV-03', 'label': 'Tracking (Actor Move)', 'adapter': 'trackingShot', 'dirLink': 'DIR-CH-01', 'frames': 20, 'motion': 'walk', 'actorYaw': 90, 'opts': {'intensity': 1.0, 'speed': 1.0, 'distance': 2.8}},
    {'camId': 'CAM-AC-04', 'label': 'Top-Down Map [ADAPT->READY]', 'adapter': 'topDownCutaway', 'dirLink': 'DIR-CH-02', 'frames': 20, 'motion': 'walk', 'opts': {'intensity': 1.0, 'distance': 2.4, 'heightM': 5.6}},
]


def open_page(pw, engine_root: Path):
    exe = os.getenv('CHROME') or pw.chromium.executable_path
    browser = pw.chromium.launch(args=['--disable-gpu', *FLAGS], executable_path=exe)
    page = browser.new_page()
    errors = []
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.on('console', lambda m: errors.append(m.text) if m.type == 'error' else None)
    page.route('**/*', lambda r: r.abort())
    page.add_script_tag(path=str(REPO / '.agents/skills/wit-production/scripts/vendor/three.min.js'))
    for name in ('rig', 'wardrobe', 'scenes'):
        page.add_script_tag(path=str(engine_root / f'creative/pose_rig/output/f3-{name}.js'))
    page.add_script_tag(path=str(engine_root / '.agents/skills/wit-stage-onescene/engine/camera_rig.js'))
    page.add_script_tag(path=str(HERE / 'camera_adapters.js'))
    page.add_script_tag(path=str(HERE / 'test_stage.js'))
    return browser, page, errors


def worker_render(args):
    jobs, frames_dir, engine_root_str = args
    fdir = Path(frames_dir)
    engine_root = Path(engine_root_str)
    audits = []
    with sync_playwright() as pw:
        browser, page, errors = open_page(pw, engine_root)
        page.evaluate('window.initCameraLibStage({width: 540, height: 960})')
        for g_idx, spec, local_f in jobs:
            res = page.evaluate('(a) => window.renderShotFrame(a.spec, a.f)', {'spec': spec, 'f': local_f})
            (fdir / f'F{g_idx:04d}.png').write_bytes(base64.b64decode(res['png']))
            a = res['audit']
            a['globalFrame'] = g_idx
            audits.append(a)
        browser.close()
    if errors:
        raise RuntimeError('Browser errors: ' + ' | '.join(errors[:5]))
    return audits


def make_grid(imgs, labels, out_path, cols=4, tw=270, th=480):
    rows = (len(imgs) + cols - 1) // cols
    pad, bar = 10, 30
    sheet = Image.new('RGB', (cols * (tw + pad) + pad, rows * (th + bar + pad) + pad), (12, 22, 32))
    draw = ImageDraw.Draw(sheet)
    try:
        font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 12)
    except Exception:
        font = ImageFont.load_default()
    for i, (im, lbl) in enumerate(zip(imgs, labels)):
        r, c = divmod(i, cols)
        x, y = pad + c * (tw + pad), pad + r * (th + bar + pad)
        sheet.paste(im.resize((tw, th), Image.Resampling.LANCZOS), (x, y))
        draw.rectangle([x, y + th, x + tw, y + th + bar], fill=(20, 34, 48))
        draw.text((x + 6, y + th + 8), lbl, fill=(238, 244, 248), font=font)
    sheet.save(out_path, quality=92)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--workers', type=int, default=2)
    ap.add_argument('--engine-root', default=str(DEFAULT_ENGINE_ROOT))
    args = ap.parse_args()

    engine_root = Path(args.engine_root).resolve()
    assert (engine_root / '.agents/skills/wit-stage-onescene/engine/camera_rig.js').exists(), f'Missing camera_rig.js in {engine_root}'
    OUT.mkdir(parents=True, exist_ok=True)
    fdir = OUT / 'preview_frames'
    fdir.mkdir(parents=True, exist_ok=True)
    t0 = time.time()

    # 1. Run Parameter Sensitivity Test + Backward-Seek Determinism + CAM-QA-04 8-view Seam Audit
    with sync_playwright() as pw:
        browser, page, errors = open_page(pw, engine_root)
        page.evaluate('window.initCameraLibStage({width: 540, height: 960})')

        param_report = page.evaluate('window.runParamSensitivityTest()')

        # Backward-seek determinism check
        s_whip = SHOT_SPECS[4]
        h1a = hashlib.sha256(base64.b64decode(page.evaluate('(a) => window.renderShotFrame(a.s, a.f)', {'s': s_whip, 'f': 10})['png'])).hexdigest()[:12]
        page.evaluate('(a) => window.renderShotFrame(a.s, a.f)', {'s': SHOT_SPECS[11], 'f': 15})
        h1b = hashlib.sha256(base64.b64decode(page.evaluate('(a) => window.renderShotFrame(a.s, a.f)', {'s': s_whip, 'f': 10})['png'])).hexdigest()[:12]
        assert h1a == h1b, f'Determinism failed: {h1a} != {h1b}'

        # CAM-QA-04: 8-View Seam Inspector (0..315 deg in 45 deg increments)
        qa8_imgs, qa8_labels, qa8_audits = [], [], []
        qa8_spec = {'camId': 'CAM-QA-04', 'label': '8-View P9 Seam QA', 'adapter': 'orbit8ViewQA', 'frames': 8, 'opts': {'distance': 2.55}}
        for v in range(8):
            res = page.evaluate('(a) => window.renderShotFrame(a.s, a.f)', {'s': qa8_spec, 'f': v})
            qa8_imgs.append(Image.open(io.BytesIO(base64.b64decode(res['png']))).convert('RGB'))
            qa8_labels.append(f"CAM-QA-04 | {v*45:03d} deg | relYaw={res['audit']['actorRelYaw']:+.0f}")
            qa8_audits.append(res['audit'])
        browser.close()
    assert not errors, errors
    qa8_sheet = OUT / 'CAM_QA_04_8view_seam_sheet.jpg'
    make_grid(qa8_imgs, qa8_labels, qa8_sheet, cols=4, tw=270, th=480)

    # 2. Parallel render all 12 shots (240 frames = 10.0s @ 24fps)
    jobs = []
    g_idx = 0
    for spec in SHOT_SPECS:
        for lf in range(spec['frames']):
            jobs.append((g_idx, spec, lf))
            g_idx += 1

    nw = max(1, min(args.workers, 4))
    chunks = [jobs[i::nw] for i in range(nw)]
    audits = []
    with ProcessPoolExecutor(max_workers=nw) as ex:
        for res in ex.map(worker_render, [(ch, str(fdir), str(engine_root)) for ch in chunks]):
            audits.extend(res)
    audits.sort(key=lambda a: a['globalFrame'])

    # Encode combined silent 540x960 24fps MP4
    mp4_path = OUT / 'camera_library_phase2_preview_540x960_24fps.mp4'
    subprocess.check_call([
        'ffmpeg', '-y', '-v', 'error',
        '-framerate', '24',
        '-start_number', '0',
        '-i', str(fdir / 'F%04d.png'),
        '-frames:v', str(len(jobs)),
        '-an',
        '-c:v', 'libx264', '-preset', 'medium', '-crf', '18',
        '-pix_fmt', 'yuv420p', '-movflags', '+faststart',
        str(mp4_path),
    ])

    # Mid-frame contact sheet (1 representative frame from each of the 12 shots)
    mid_imgs, mid_labels = [], []
    offset = 0
    for spec in SHOT_SPECS:
        mf = offset + spec['frames'] // 2
        mid_imgs.append(Image.open(fdir / f'F{mf:04d}.png').convert('RGB'))
        mid_labels.append(f"{spec['camId']} | {spec['label'][:24]}")
        offset += spec['frames']
    sheet_path = OUT / 'camera_phase2_contact_sheet.jpg'
    make_grid(mid_imgs, mid_labels, sheet_path, cols=4, tw=270, th=480)

    clipped = [a['globalFrame'] for a in audits if a['clip']['clipped']]
    min_clear = min(a['clip']['minClearanceM'] for a in audits)
    summary = {
        'totalFrames': len(jobs),
        'durationSec': round(len(jobs) / 24.0, 2),
        'seekDeterminismHash': h1a,
        'clippedFrames': clipped,
        'minObstacleClearanceM': round(min_clear, 3),
        'qa8ViewCount': len(qa8_audits),
        'qa8AllInFrame': all(a['actorInFrame'] for a in qa8_audits),
        'paramSensitivity': param_report,
    }
    (OUT / 'camera_phase2_audit.json').write_text(json.dumps({'summary': summary, 'frames': audits}, indent=2), encoding='utf8')
    print(f'PHASE2_PREVIEW_OK ({len(jobs)}f, {summary["durationSec"]}s) in {time.time() - t0:.1f}s -> {mp4_path}')
    print('SUMMARY:', json.dumps({k: v for k, v in summary.items() if k != 'paramSensitivity'}))


if __name__ == '__main__':
    main()
