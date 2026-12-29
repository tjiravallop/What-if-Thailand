#!/usr/bin/env python3
"""Render and audit P3-G S19-21 continuous 8-second camera blocking clip (540x960, 24fps, silent).

Usage:
  python3 creative/p3g/camera/render_s19_21.py --stills-only
  python3 creative/p3g/camera/render_s19_21.py --workers 2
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

THREE_JS = REPO / '.agents/skills/wit-production/scripts/vendor/three.min.js'
BTS_LAYOUT_JS = REPO / '.agents/skills/wit-production/scripts/bts_layout.js'
BTS_STAGE_JS = REPO / '.agents/skills/wit-production/scripts/bts_stage.js'
CAMERA_RIG_JS = REPO / '.agents/skills/wit-stage-onescene/engine/camera_rig.js'
STAGE_JS = HERE / 's19_21_stage.js'

CAM_JSON = HERE / 's19_21_cameras.json'
ROUTE_JSON = HERE / 'data/g03_route.json'
TOUCH_JSON = HERE / 'data/g03_s20_touch.json'
MAT_LIB_JSON = REPO / 'creative/environments/stage_25d_art/p3/MATERIAL_LIBRARY.json'
ASOK_SIGN_PNG = REPO / 'creative/environments/handoff/props_library/Thai_Signs_BTS/bts_sign_e4_asok.png'


def load_payload():
    cam_cfg = json.loads(CAM_JSON.read_text(encoding='utf8'))
    route_rows = json.loads(ROUTE_JSON.read_text(encoding='utf8'))['rows']
    touch_rows = json.loads(TOUCH_JSON.read_text(encoding='utf8')) if TOUCH_JSON.exists() else []
    mat_lib = json.loads(MAT_LIB_JSON.read_text(encoding='utf8'))
    asok_b64 = base64.b64encode(ASOK_SIGN_PNG.read_bytes()).decode('ascii')
    return cam_cfg, route_rows, touch_rows, mat_lib, asok_b64


def open_page(pw):
    exe = os.getenv('CHROME') or pw.chromium.executable_path
    browser = pw.chromium.launch(args=['--disable-gpu', *FLAGS], executable_path=exe)
    page = browser.new_page()
    errors = []
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.on('console', lambda m: errors.append(m.text) if m.type == 'error' else None)
    page.route('**/*', lambda r: r.abort())
    page.add_script_tag(path=str(THREE_JS))
    for name in ('rig', 'wardrobe', 'scenes'):
        page.add_script_tag(path=str(REPO / f'creative/pose_rig/output/f3-{name}.js'))
    for p in (BTS_LAYOUT_JS, BTS_STAGE_JS, CAMERA_RIG_JS, STAGE_JS):
        page.add_script_tag(path=str(p))
    return browser, page, errors


def worker_render(args):
    frames, frames_dir, show_hud = args
    cam_cfg, route_rows, touch_rows, mat_lib, asok_b64 = load_payload()
    fdir = Path(frames_dir)
    audits = []
    with sync_playwright() as pw:
        browser, page, errors = open_page(pw)
        page.evaluate('(p) => window.initP3GCameraStage(p)', dict(
            camCfg=cam_cfg,
            routeRows=route_rows,
            touchRows=touch_rows,
            materialLibrary=mat_lib,
            asokSignB64=asok_b64,
            width=cam_cfg['width'],
            height=cam_cfg['height'],
            showHud=show_hud,
        ))
        for f in frames:
            res = page.evaluate(f'window.frameAt({f})')
            (fdir / f'F{f:04d}.png').write_bytes(base64.b64decode(res['png']))
            audits.append(res['audit'])
        browser.close()
    if errors:
        raise RuntimeError('Browser console errors: ' + ' | '.join(errors[:5]))
    return audits


def make_contact_sheet(images_by_f, probe_frames, audits_by_f, out_path, cols=4, tw=270, th=480):
    rows = (len(probe_frames) + cols - 1) // cols
    pad, bar = 10, 34
    sheet = Image.new('RGB', (cols * (tw + pad) + pad, rows * (th + bar + pad) + pad), (12, 22, 32))
    draw = ImageDraw.Draw(sheet)
    try:
        font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 13)
    except Exception:
        font = ImageFont.load_default()
    for idx, f in enumerate(probe_frames):
        r, c = divmod(idx, cols)
        x = pad + c * (tw + pad)
        y = pad + r * (th + bar + pad)
        im = images_by_f[f].resize((tw, th), Image.Resampling.LANCZOS)
        sheet.paste(im, (x, y))
        a = audits_by_f[f]
        tw_val = a.get('s20TouchWeight', 0.0)
        lbl = f"{a['shot']} F{f} | dY={a['footDeltaM']:+.2f} | dot={a['chestDotCam']:+.2f}"
        if tw_val > 0:
            lbl = f"{a['shot']} F{f} | touch={tw_val:.2f} | dot={a['chestDotCam']:+.2f}"
        draw.rectangle([x, y + th, x + tw, y + th + bar], fill=(20, 34, 48))
        draw.text((x + 6, y + th + 9), lbl, fill=(238, 244, 248), font=font)
    sheet.save(out_path, quality=92)


def summarize_audit(audits):
    foot_deltas = [abs(a['footDeltaM']) for a in audits]
    big_delta = [a['frame'] for a in audits if abs(a['footDeltaM']) > 0.08]
    door_fail = [a['frame'] for a in audits if not a['doorClearanceOk']]
    s20_chest = [a['frame'] for a in audits if a['shot'] == 'S20' and a['chestFacingCam']]
    s21_chest = [a['frame'] for a in audits if a['shot'] == 'S21' and a['chestFacingCam']]
    s21_back = [a['frame'] for a in audits if a['shot'] == 'S21' and a['chestDotCam'] < -0.2]
    touch_active = [a['frame'] for a in audits if a.get('s20TouchWeight', 0) > 0]
    touch_contact = [a['frame'] for a in audits if a.get('s20TouchContact', False)]
    stair_audits = sorted([a for a in audits if a['frame'] < 1164 and 'pelvisWorldY' in a], key=lambda x: x['frame'])
    max_pelv_dy = 0.0
    for idx in range(1, len(stair_audits)):
        if stair_audits[idx]['frame'] == stair_audits[idx - 1]['frame'] + 1:
            max_pelv_dy = max(max_pelv_dy, abs(stair_audits[idx]['pelvisWorldY'] - stair_audits[idx - 1]['pelvisWorldY']))
    return {
        'frameCount': len(audits),
        'maxAbsFootDeltaM': round(max(foot_deltas) if foot_deltas else 0.0, 4),
        'maxPelvisDeltaYM_S19_20': round(max_pelv_dy, 4),
        'framesWithFootDeltaOver8cm': big_delta,
        'doorClearanceFailFrames': door_fail,
        's20ChestFacingCamFrames': s20_chest,
        's21ChestFacingCamFrames': s21_chest,
        's21BackTurnedFrames': s21_back,
        's20TouchActiveFrames': touch_active,
        's20TouchContactFrames': touch_contact,
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--stills-only', action='store_true')
    ap.add_argument('--update-range', nargs=2, type=int, metavar=('START', 'END'),
                    help='Re-render only inclusive [START, END] into existing frames dir and rebuild MP4/sheets')
    ap.add_argument('--workers', type=int, default=2)
    ap.add_argument('--hud', action='store_true')
    ap.add_argument('--tag', default='')
    args = ap.parse_args()

    OUT.mkdir(parents=True, exist_ok=True)
    cam_cfg, route_rows, touch_rows, mat_lib, asok_b64 = load_payload()
    probe_frames = cam_cfg['probeFrames']
    sfx = f'_{args.tag}' if args.tag else ''
    t0 = time.time()

    if args.stills_only:
        pdir = OUT / f'probes{sfx}'
        pdir.mkdir(parents=True, exist_ok=True)
        audits = worker_render((probe_frames, str(pdir), args.hud))
        audits.sort(key=lambda x: x['frame'])
        imgs = {f: Image.open(pdir / f'F{f:04d}.png').convert('RGB') for f in probe_frames}
        audits_by_f = {a['frame']: a for a in audits}
        sheet_path = OUT / f'S19-21_contact_sheet{sfx}.jpg'
        make_contact_sheet(imgs, probe_frames, audits_by_f, sheet_path)
        summary = summarize_audit(audits)
        (OUT / f's19_21_stills_audit{sfx}.json').write_text(
            json.dumps({'summary': summary, 'frames': audits}, indent=2), encoding='utf8'
        )
        print(f'STILLS_OK in {time.time() - t0:.1f}s -> {sheet_path}')
        print('SUMMARY:', json.dumps(summary))
        return

    fdir = OUT / f'frames{sfx}'
    fdir.mkdir(parents=True, exist_ok=True)
    all_frames = list(range(cam_cfg['codeRange'][0], cam_cfg['codeRange'][1]))
    assert len(all_frames) == 192

    # Double backward-seek determinism test first (checks S19 + S20 peak touch F1127)
    with sync_playwright() as pw:
        browser, page, errors = open_page(pw)
        page.evaluate('(p) => window.initP3GCameraStage(p)', dict(
            camCfg=cam_cfg, routeRows=route_rows, touchRows=touch_rows,
            materialLibrary=mat_lib, asokSignB64=asok_b64,
            width=cam_cfg['width'], height=cam_cfg['height'], showHud=args.hud,
        ))
        def sha(fr):
            return hashlib.sha256(base64.b64decode(page.evaluate(f'window.frameAt({fr})')['png'])).hexdigest()[:12]
        h1a = sha(1086); sha(1200); h1b = sha(1086)
        h2a = sha(1127); sha(1188); h2b = sha(1127)
        browser.close()
    assert h1a == h1b, f'Seek nondeterminism F1086: {h1a} != {h1b}'
    assert h2a == h2b, f'Seek nondeterminism F1127: {h2a} != {h2b}'
    print(f'SEEK_DETERMINISM_OK F1086={h1a} F1127={h2a}')

    audit_path = OUT / f's19_21_audit{sfx}.json'
    if args.update_range:
        r0, r1 = args.update_range
        target_frames = [f for f in all_frames if r0 <= f <= r1]
        assert audit_path.exists(), f'Missing existing audit file for --update-range: {audit_path}'
        for f in all_frames:
            if f not in target_frames:
                assert (fdir / f'F{f:04d}.png').exists(), f'Missing cached frame F{f:04d}.png'
        prev_audits = {a['frame']: a for a in json.loads(audit_path.read_text(encoding='utf8'))['frames']}
    else:
        target_frames = all_frames
        prev_audits = {}

    # Parallel multi-worker frame rendering (only target_frames!)
    nw = max(1, min(args.workers, 4, len(target_frames)))
    chunks = [target_frames[i::nw] for i in range(nw)]
    new_audits = []
    with ProcessPoolExecutor(max_workers=nw) as ex:
        for res in ex.map(worker_render, [(ch, str(fdir), args.hud) for ch in chunks]):
            new_audits.extend(res)
    for a in new_audits:
        prev_audits[a['frame']] = a
    audits = [prev_audits[f] for f in all_frames]

    # Encode silent 24fps 540x960 MP4 (NO audio stream: -an)
    mp4_path = OUT / f'S19-21_camera_540x960_24fps_silent{sfx}.mp4'
    subprocess.check_call([
        'ffmpeg', '-y', '-v', 'error',
        '-framerate', '24',
        '-start_number', '1032',
        '-i', str(fdir / 'F%04d.png'),
        '-frames:v', '192',
        '-an',
        '-c:v', 'libx264',
        '-preset', 'medium',
        '-crf', '18',
        '-pix_fmt', 'yuv420p',
        '-movflags', '+faststart',
        str(mp4_path),
    ])

    audits_by_f = {a['frame']: a for a in audits}
    imgs = {f: Image.open(fdir / f'F{f:04d}.png').convert('RGB') for f in probe_frames}
    sheet_path = OUT / f'S19-21_contact_sheet{sfx}.jpg'
    make_contact_sheet(imgs, probe_frames, audits_by_f, sheet_path)

    # Dedicated S20 touch proof strip (F1125-F1129: plant, 3-frame touch F1126-1128, release F1129)
    touch_frames = [1125, 1126, 1127, 1128, 1129]
    touch_imgs = {f: Image.open(fdir / f'F{f:04d}.png').convert('RGB') for f in touch_frames}
    touch_strip = OUT / f'S20_touch_F1125_1129_strip{sfx}.jpg'
    make_contact_sheet(touch_imgs, touch_frames, audits_by_f, touch_strip, cols=5, tw=270, th=480)

    summary = summarize_audit(audits)
    summary['seekHashes'] = {'F1086': h1a, 'F1127': h2a}
    summary['reRenderedFrames'] = len(target_frames)
    audit_path.write_text(json.dumps({'summary': summary, 'frames': audits}, indent=2), encoding='utf8')
    print(f'RENDER_OK ({len(target_frames)}/192 frames re-rendered) in {time.time() - t0:.1f}s -> {mp4_path}')
    print('SUMMARY:', json.dumps(summary))


if __name__ == '__main__':
    main()
