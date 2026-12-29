#!/usr/bin/env python3
"""Render static-camera stair-descent check & Before/After 1x + 0.5x comparison clips (F1032-1135).

Usage:
  python3 creative/p3g/camera/render_stair_compare.py --workers 2
"""
from __future__ import annotations

import argparse
import base64
from concurrent.futures import ProcessPoolExecutor
import json
from pathlib import Path
import subprocess
import time

from PIL import Image, ImageDraw, ImageFont
import render_s19_21 as R

HERE = Path(__file__).resolve().parent
OUT = HERE / 'output'
BEFORE_MP4 = OUT / 'reopen_before' / 'S19-21_BEFORE_de65e5c.mp4'

STATIC_CAM = {
    'eye': [11.20, -0.35, 9.55],
    'target': [5.55, -0.45, 9.55],
    'fov': 56.0,
    'rollDeg': 0.0,
    'hideNearRail': True,
    'hudLabel': 'STATIC SIDE CAM',
}


def worker_static(args):
    frames, out_dir = args
    cam_cfg, route_rows, touch_rows, mat_lib, asok_b64 = R.load_payload()
    odir = Path(out_dir)
    audits = []
    with R.sync_playwright() as pw:
        browser, page, errors = R.open_page(pw)
        page.evaluate('(p) => window.initP3GCameraStage(p)', dict(
            camCfg=cam_cfg,
            routeRows=route_rows,
            touchRows=touch_rows,
            materialLibrary=mat_lib,
            asokSignB64=asok_b64,
            width=cam_cfg['width'],
            height=cam_cfg['height'],
            showHud=False,
        ))
        for f in frames:
            res = page.evaluate('(arg) => window.frameAt(arg.f, arg.cam)', {'f': f, 'cam': STATIC_CAM})
            (odir / f'F{f:04d}.png').write_bytes(base64.b64decode(res['png']))
            audits.append(res['audit'])
        browser.close()
    if errors:
        raise RuntimeError('Static worker errors: ' + ' | '.join(errors[:5]))
    return audits


def encode_mp4(pattern: Path, start_num: int, count: int, out_mp4: Path, in_fps: int = 24, out_fps: int = 24):
    out_frames = int(round(count * out_fps / in_fps))
    subprocess.check_call([
        'ffmpeg', '-y', '-v', 'error',
        '-framerate', str(in_fps),
        '-start_number', str(start_num),
        '-i', str(pattern),
        '-r', str(out_fps),
        '-frames:v', str(out_frames),
        '-an',
        '-c:v', 'libx264',
        '-preset', 'medium',
        '-crf', '18',
        '-pix_fmt', 'yuv420p',
        '-movflags', '+faststart',
        str(out_mp4),
    ])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--start', type=int, default=1032)
    ap.add_argument('--end', type=int, default=1135)
    ap.add_argument('--workers', type=int, default=2)
    args = ap.parse_args()

    t0 = time.time()
    frames = list(range(args.start, args.end + 1))
    n_frames = len(frames)

    # 1. Render static side-camera frames
    static_dir = OUT / 'reopen_static_frames'
    static_dir.mkdir(parents=True, exist_ok=True)
    nw = max(1, min(args.workers, 4, n_frames))
    chunks = [frames[i::nw] for i in range(nw)]
    static_audits = []
    with ProcessPoolExecutor(max_workers=nw) as ex:
        for res in ex.map(worker_static, [(ch, str(static_dir)) for ch in chunks]):
            static_audits.extend(res)
    static_audits.sort(key=lambda a: a['frame'])
    (OUT / 's19_20_static_cam_audit.json').write_text(json.dumps(static_audits, indent=2), encoding='utf8')

    encode_mp4(static_dir / 'F%04d.png', args.start, n_frames, OUT / 'S19_20_static_cam_walk_1x.mp4', in_fps=24, out_fps=24)
    encode_mp4(static_dir / 'F%04d.png', args.start, n_frames, OUT / 'S19_20_static_cam_walk_0.5x.mp4', in_fps=12, out_fps=24)

    # 2. Extract BEFORE frames from backup de65e5c MP4 and compose labeled side-by-side BEFORE vs AFTER
    assert BEFORE_MP4.exists(), f'Missing BEFORE clip: {BEFORE_MP4}'
    before_dir = OUT / 'reopen_before_frames'
    before_dir.mkdir(parents=True, exist_ok=True)
    subprocess.check_call([
        'ffmpeg', '-y', '-v', 'error',
        '-i', str(BEFORE_MP4),
        '-frames:v', str(n_frames),
        '-start_number', str(args.start),
        str(before_dir / 'F%04d.png'),
    ])

    after_dir = OUT / 'frames'
    sbs_dir = OUT / 'reopen_sbs_frames'
    sbs_dir.mkdir(parents=True, exist_ok=True)
    try:
        font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 18)
    except Exception:
        font = ImageFont.load_default()

    for f in frames:
        im_b = Image.open(before_dir / f'F{f:04d}.png').convert('RGB')
        im_a = Image.open(after_dir / f'F{f:04d}.png').convert('RGB')
        canvas = Image.new('RGB', (1080, 960), (11, 28, 41))
        canvas.paste(im_b, (0, 0))
        canvas.paste(im_a, (540, 0))
        draw = ImageDraw.Draw(canvas)
        # Clean center divider & top badges
        draw.line([(540, 0), (540, 960)], fill=(235, 240, 245), width=2)
        draw.rectangle([10, 10, 528, 44], fill=(120, 24, 24))
        draw.text((20, 17), f'BEFORE (de65e5c) | F{f} | STEP_FLOOR snap', fill=(255, 242, 242), font=font)
        draw.rectangle([552, 10, 1070, 44], fill=(18, 92, 54))
        draw.text((562, 17), f'AFTER (Fix) | F{f} | Continuous Pelvis + 2-Bone IK', fill=(240, 255, 245), font=font)
        canvas.save(sbs_dir / f'F{f:04d}.png')

    encode_mp4(sbs_dir / 'F%04d.png', args.start, n_frames, OUT / 'S19_20_before_after_1x.mp4', in_fps=24, out_fps=24)
    encode_mp4(sbs_dir / 'F%04d.png', args.start, n_frames, OUT / 'S19_20_before_after_0.5x.mp4', in_fps=12, out_fps=24)

    # 3. Step-transition proof sheet (static side cam + real cam across 4 step boundaries)
    trans_f = [1039, 1040, 1054, 1055, 1105, 1106, 1113, 1114]
    aud_map = {a['frame']: a for a in static_audits}
    tw, th, pad, bar = 270, 480, 10, 32
    sheet = Image.new('RGB', (4 * (tw + pad) + pad, 4 * (th + bar + pad) + pad), (12, 22, 32))
    sd = ImageDraw.Draw(sheet)
    try:
        sfont = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 13)
    except Exception:
        sfont = ImageFont.load_default()
    rows_spec = [
        ('STATIC', static_dir, trans_f[:4]),
        ('REAL', after_dir, trans_f[:4]),
        ('STATIC', static_dir, trans_f[4:]),
        ('REAL', after_dir, trans_f[4:]),
    ]
    for r_idx, (tag, fdir, flist) in enumerate(rows_spec):
        for c_idx, f in enumerate(flist):
            x = pad + c_idx * (tw + pad)
            y = pad + r_idx * (th + bar + pad)
            im = Image.open(fdir / f'F{f:04d}.png').convert('RGB').resize((tw, th), Image.Resampling.LANCZOS)
            sheet.paste(im, (x, y))
            a = aud_map[f]
            sd.rectangle([x, y + th, x + tw, y + th + bar], fill=(20, 34, 48))
            sd.text((x + 6, y + th + 8), f'{tag} F{f} | pelvY={a["pelvisWorldY"]:+.3f} | err={a["footDeltaM"]:+.3f}', fill=(238, 244, 248), font=sfont)
    sheet_path = OUT / 'S19_20_stairfix_transition_sheet.jpg'
    sheet.save(sheet_path, quality=92)

    print(f'STAIR_COMPARE_OK ({n_frames}f) in {time.time() - t0:.1f}s -> 4 MP4s + {sheet_path.name}')


if __name__ == '__main__':
    main()
