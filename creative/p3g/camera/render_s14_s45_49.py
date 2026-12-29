#!/usr/bin/env python3
"""Render & verify P3-G Phase 2 (S14 + S45-49) with real 1f84135 card GLB & 88d5a3c replay.py --version v4.

Usage:
  python3 creative/p3g/camera/render_s14_s45_49.py --stills-only
  python3 creative/p3g/camera/render_s14_s45_49.py --workers 2
"""
from __future__ import annotations

import argparse
import base64
from concurrent.futures import ProcessPoolExecutor
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import time

from PIL import Image, ImageDraw, ImageFont
from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
OUT = HERE / 'output' / 'phase2'
FLAGS = ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader']

THREE_JS = REPO / '.agents/skills/wit-production/scripts/vendor/three.min.js'
BTS_LAYOUT_JS = REPO / '.agents/skills/wit-production/scripts/bts_layout.js'
BTS_STAGE_JS = REPO / '.agents/skills/wit-production/scripts/bts_stage.js'
GLB_LOADER_JS = REPO / '.agents/skills/wit-stage-onescene/engine/glb_loader.js'
STAGE_JS = HERE / 's14_s45_49_stage.js'

CAM_JSON = HERE / 's14_s45_49_cameras.json'
REFS_DIR = HERE / 'output/refs_p2'
PROP_DIR = REFS_DIR / 'prop_card'
PROP_GLB = PROP_DIR / 'prop_g03_card_yellow_tape.glb'
PROP_JSON = PROP_DIR / 'prop_g03_card_yellow_tape.json'
MAT_LIB_JSON = REPO / 'creative/environments/stage_25d_art/p3/MATERIAL_LIBRARY.json'
ASOK_SIGN_PNG = REPO / 'creative/environments/handoff/props_library/Thai_Signs_BTS/bts_sign_e4_asok.png'
REPLAY_PY = REFS_DIR / 'replay_88d5a3c.py'


def ensure_staged_refs():
    PROP_DIR.mkdir(parents=True, exist_ok=True)
    for dst, ref in [
        (PROP_GLB, '1f84135:creative/p3g/art/prop_g03_card_yellow_tape/prop_g03_card_yellow_tape.glb'),
        (PROP_JSON, '1f84135:creative/p3g/art/prop_g03_card_yellow_tape/prop_g03_card_yellow_tape.json'),
        (REPLAY_PY, '88d5a3c:creative/p3g/motion/replay.py'),
    ]:
        if not dst.exists():
            dst.write_bytes(subprocess.check_output(['git', 'show', ref], cwd=str(REPO)))


def load_payload():
    ensure_staged_refs()
    cam_cfg = json.loads(CAM_JSON.read_text(encoding='utf8'))
    prop_spec = json.loads(PROP_JSON.read_text(encoding='utf8'))
    card_glb_b64 = base64.b64encode(PROP_GLB.read_bytes()).decode('ascii')
    mat_lib = json.loads(MAT_LIB_JSON.read_text(encoding='utf8'))
    asok_b64 = base64.b64encode(ASOK_SIGN_PNG.read_bytes()).decode('ascii')
    return cam_cfg, prop_spec, card_glb_b64, mat_lib, asok_b64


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
    for p in (BTS_LAYOUT_JS, BTS_STAGE_JS, GLB_LOADER_JS, STAGE_JS):
        page.add_script_tag(path=str(p))
    return browser, page, errors


def worker_render_tasks(args):
    tasks, out_dir = args
    cam_cfg, prop_spec, card_glb_b64, mat_lib, asok_b64 = load_payload()
    odir = Path(out_dir)
    audits = []
    canonical = None
    with sync_playwright() as pw:
        browser, page, errors = open_page(pw)
        init_res = page.evaluate('(p) => window.initP3GPhase2Stage(p)', dict(
            camCfg=cam_cfg,
            propSpec=prop_spec,
            cardGlbB64=card_glb_b64,
            materialLibrary=mat_lib,
            asokSignB64=asok_b64,
            width=cam_cfg['width'],
            height=cam_cfg['height'],
        ))
        canonical = init_res['f2940CanonicalAudit']
        for shot_key, f, fname, opts in tasks:
            res = page.evaluate('([sk, fr, op]) => window.renderPhase2Frame(sk, fr, op)', [shot_key, f, opts or {}])
            (odir / fname).write_bytes(base64.b64decode(res['png']))
            audits.append(res['audit'])
        browser.close()
    if errors:
        raise RuntimeError('Browser console errors: ' + ' | '.join(errors[:5]))
    return audits, canonical


def make_grid(entries, out_path, cols=3, tw=270, th=480):
    rows = (len(entries) + cols - 1) // cols
    pad, bar = 10, 36
    sheet = Image.new('RGB', (cols * (tw + pad) + pad, rows * (th + bar + pad) + pad), (12, 22, 32))
    draw = ImageDraw.Draw(sheet)
    try:
        font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 12)
    except Exception:
        font = ImageFont.load_default()
    for idx, (img_path, label) in enumerate(entries):
        r, c = divmod(idx, cols)
        x = pad + c * (tw + pad)
        y = pad + r * (th + bar + pad)
        im = Image.open(img_path).convert('RGB').resize((tw, th), Image.Resampling.LANCZOS)
        sheet.paste(im, (x, y))
        draw.rectangle([x, y + th, x + tw, y + th + bar], fill=(20, 34, 48))
        draw.text((x + 6, y + th + 10), label, fill=(238, 244, 248), font=font)
    sheet.save(out_path, quality=92)


def make_f742_vs_s46_compare(f742_path, s46_path, f742_aud, s46_aud, out_path):
    """Side-by-side full-frame + zoomed yellow-tape fold comparison of S14 F742 vs S46 steady frame."""
    im1 = Image.open(f742_path).convert('RGB')
    im2 = Image.open(s46_path).convert('RGB')
    W, H = im1.size
    canvas = Image.new('RGB', (W * 2 + 30, H + 66), (12, 22, 32))
    canvas.paste(im1, (10, 10))
    canvas.paste(im2, (W + 20, 10))
    draw = ImageDraw.Draw(canvas)
    try:
        font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 14)
    except Exception:
        font = ImageFont.load_default()
    # Crosshair on foldCenter for both images (subtle cyan ring)
    for ox, aud in [(10, f742_aud), (W + 20, s46_aud)]:
        fx, fy = aud['foldCenterScreenNorm']
        px, py = ox + int(fx * W), 10 + int(fy * H)
        draw.ellipse([px - 14, py - 14, px + 14, py + 14], outline=(0, 235, 255), width=2)
    f1 = f742_aud['foldCenterScreenNorm']
    f2 = s46_aud['foldCenterScreenNorm']
    draw.text((14, H + 18), f"S14 F742 (uncropped) | fold=({f1[0]*100:.1f}%, {f1[1]*100:.1f}%) | flipPass={f742_aud['flipCheckPass']}", fill=(235, 245, 250), font=font)
    draw.text((W + 24, H + 18), f"S46 F3012 (steady>=18f) | fold=({f2[0]*100:.1f}%, {f2[1]*100:.1f}%) | flipPass={s46_aud['flipCheckPass']}", fill=(235, 245, 250), font=font)
    draw.text((14, H + 40), "Target S46: near X45% Y48%, 28 deg fold pointing down-left, NO horizontal flip", fill=(160, 220, 190), font=font)
    canvas.save(out_path, quality=94)


def encode_mp4(frame_paths, out_mp4):
    lst = out_mp4.with_suffix('.concat.txt')
    lines = []
    for p in frame_paths:
        lines.append(f"file '{p.resolve()}'")
        lines.append("duration 0.0416666667")
    lines.append(f"file '{frame_paths[-1].resolve()}'")
    lst.write_text('\n'.join(lines) + '\n', encoding='utf8')
    subprocess.check_call([
        'ffmpeg', '-y', '-v', 'error',
        '-f', 'concat', '-safe', '0', '-i', str(lst),
        '-r', '24', '-frames:v', str(len(frame_paths)),
        '-an', '-c:v', 'libx264', '-preset', 'medium', '-crf', '18',
        '-pix_fmt', 'yuv420p', '-movflags', '+faststart',
        str(out_mp4),
    ])
    lst.unlink(missing_ok=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--stills-only', action='store_true')
    ap.add_argument('--s48-choice', choices=['dolly', 'locked'], default='dolly')
    ap.add_argument('--workers', type=int, default=2)
    ap.add_argument('--tag', default='')
    args = ap.parse_args()

    OUT.mkdir(parents=True, exist_ok=True)
    cam_cfg = json.loads(CAM_JSON.read_text(encoding='utf8'))
    sfx = f'_{args.tag}' if args.tag else ''
    t0 = time.time()

    if args.stills_only:
        pdir = OUT / f'probes{sfx}'
        pdir.mkdir(parents=True, exist_ok=True)
        tasks = []
        for sk in ('S14', 'S45', 'S46', 'S48_locked', 'S48_dolly', 'S49'):
            for f in cam_cfg['shots'][sk]['probeFrames']:
                tasks.append((sk, f, f'{sk}_F{f:04d}.png', {}))
        # Extra S46 steady F3012 + F2940 macro close-up right on buckle contact!
        tasks.append(('S46', 3012, 'S46_F3012.png', {}))
        tasks.append(('S45', 2940, 'F2940_buckle_closeup.png', {
            'hideForeground': True,
            'overrideCam': {'eye': [0.34, 1.12, 0.22], 'tgt': [0.148, 1.112, 0.016], 'fov': 20.0, 'rollDeg': 0.0, 'focusDist': 0.28},
        }))
        audits, canonical = worker_render_tasks((tasks, str(pdir)))
        by_key = {(a['shot'], a['frame']): a for a in audits}
        # Save key proof sheets
        make_grid([(pdir / f'S14_F{f:04d}.png', f"S14 F{f} fold={by_key[('S14',f)]['foldCenterScreenNorm']}") for f in cam_cfg['shots']['S14']['probeFrames']], OUT / f'S14_probes{sfx}.jpg', cols=3)
        make_grid([(pdir / f'S45_F{f:04d}.png', f"S45 F{f} surf={by_key[('S45',f)]['f2940LiveSurfaceDistMm']}mm") for f in cam_cfg['shots']['S45']['probeFrames']], OUT / f'S45_probes{sfx}.jpg', cols=3)
        make_grid([(pdir / f'S46_F{f:04d}.png', f"S46 F{f} fold={by_key[('S46',f)]['foldCenterScreenNorm']}") for f in cam_cfg['shots']['S46']['probeFrames']], OUT / f'S46_probes{sfx}.jpg', cols=3)
        # S48 Locked vs Dolly side-by-side compare at F3072, F3132, F3174, F3191
        s48_entries = []
        for f in (3072, 3132, 3174, 3191):
            al = by_key[('S48_locked', f)]
            ad = by_key[('S48_dolly', f)]
            s48_entries.append((pdir / f'S48_locked_F{f:04d}.png', f"LOCKED F{f} sh={al['shoulderSpanPx']}px eyeY={al['eyeLineNormY']}"))
            s48_entries.append((pdir / f'S48_dolly_F{f:04d}.png', f"DOLLY  F{f} sh={ad['shoulderSpanPx']}px eyeY={ad['eyeLineNormY']}"))
        make_grid(s48_entries, OUT / f'S48_locked_vs_dolly{sfx}.jpg', cols=4)
        make_grid([(pdir / f'S49_F{f:04d}.png', f"S49 F{f} yaw={by_key[('S49',f)].get('headYawDeg','BLK')}") for f in cam_cfg['shots']['S49']['probeFrames']], OUT / f'S49_probes{sfx}.jpg', cols=3)
        make_f742_vs_s46_compare(pdir / 'S14_F0742.png', pdir / 'S46_F3012.png', by_key[('S14', 742)], by_key[('S46', 3012)], OUT / f'F742_vs_S46_compare{sfx}.jpg')

        # Verify pure black F3239
        im_blk = Image.open(pdir / 'S49_F3239.png').convert('RGB')
        non_black = sum(1 for b in im_blk.tobytes() if b != 0)
        report = {
            'f2940CanonicalAudit': canonical,
            's49F3239NonBlackPixels': non_black,
            'probes': audits,
        }
        (OUT / f'phase2_stills_audit{sfx}.json').write_text(json.dumps(report, indent=2), encoding='utf8')
        print(f'PHASE2_STILLS_OK in {time.time() - t0:.1f}s -> {OUT}')
        print('F2940_CANONICAL:', json.dumps(canonical['rawSpec']['distToBuckleCenterMm']), 'mm raw center ->', json.dumps(canonical['adjustedStage']['distToBuckleSurfaceMm']), 'mm adj surf')
        print('F2940_LIVE_SURF_MM:', by_key[('S45', 2940)]['f2940LiveSurfaceDistMm'])
        print('F742_FOLD:', by_key[('S14', 742)]['foldCenterScreenNorm'], 'S46_F3012_FOLD:', by_key[('S46', 3012)]['foldCenterScreenNorm'])
        print('S49_F3239_NON_BLACK:', non_black)
        return

    # =========================================================================
    # FULL PHASE 2 RENDER:
    #   1) S14 [708, 768) 60f -> save real uncropped F736.png..F742.png + S14 MP4
    #   2) S47 [3024, 3072) 48f -> call 88d5a3c replay.py --version v4 on S14 F736..F742!
    #   3) S45 [2892, 2952) 60f + S46 [2952, 3024) 72f + S48 [3072, 3192) 120f + S49 [3192, 3240) 48f
    #   4) Assemble S14_60f MP4 + S45_49_348f continuous MP4 + S48 locked-vs-dolly proof + F742 vs S46 + F2940 close-up
    # =========================================================================
    fdir = OUT / f'frames{sfx}'
    fdir.mkdir(parents=True, exist_ok=True)
    s48_key = 'S48_dolly' if args.s48_choice == 'dolly' else 'S48_locked'

    tasks = []
    for f in range(708, 768):
        tasks.append(('S14', f, f'S14_F{f:04d}.png', {}))
    for f in range(2892, 2952):
        tasks.append(('S45', f, f'F{f:04d}.png', {}))
    for f in range(2952, 3024):
        tasks.append(('S46', f, f'F{f:04d}.png', {}))
    for f in range(3072, 3192):
        tasks.append((s48_key, f, f'F{f:04d}.png', {}))
    for f in range(3192, 3240):
        tasks.append(('S49', f, f'F{f:04d}.png', {}))
    # Also render S48 comparison opposite variant probes + F2940 macro close-up
    other_s48 = 'S48_locked' if s48_key == 'S48_dolly' else 'S48_dolly'
    for f in (3072, 3090, 3132, 3174, 3191):
        tasks.append((other_s48, f, f'{other_s48}_F{f:04d}.png', {}))
    tasks.append(('S45', 2940, 'F2940_buckle_closeup.png', {
        'hideForeground': True,
        'overrideCam': {'eye': [0.34, 1.12, 0.22], 'tgt': [0.148, 1.112, 0.016], 'fov': 20.0, 'rollDeg': 0.0, 'focusDist': 0.28},
    }))

    nw = max(1, min(args.workers, 4))
    chunks = [tasks[i::nw] for i in range(nw)]
    all_audits = []
    canonical = None
    with ProcessPoolExecutor(max_workers=nw) as ex:
        for res_audits, res_can in ex.map(worker_render_tasks, [(ch, str(fdir)) for ch in chunks]):
            all_audits.extend(res_audits)
            if canonical is None:
                canonical = res_can

    # Copy real uncropped F736.png .. F742.png into dedicated S14 evidence folder (F736.png naming for replay.py!)
    s14_ev_dir = OUT / f's14_evidence_F736_742{sfx}'
    if s14_ev_dir.exists():
        shutil.rmtree(s14_ev_dir)
    s14_ev_dir.mkdir(parents=True)
    ev_hashes = {}
    for f in range(736, 743):
        src = fdir / f'S14_F{f:04d}.png'
        dst = s14_ev_dir / f'F{f}.png'
        shutil.copy2(src, dst)
        ev_hashes[f'F{f}'] = hashlib.sha256(dst.read_bytes()).hexdigest()

    # Run EXACT 88d5a3c replay.py --version v4 INPUT OUTPUT into fresh S47 output dir!
    s47_out_dir = OUT / f's47_replay_v4{sfx}'
    if s47_out_dir.exists():
        shutil.rmtree(s47_out_dir)
    assert REPLAY_PY.exists(), f'Missing replay script: {REPLAY_PY}'
    replay_stdout = subprocess.check_output(
        [sys.executable, str(REPLAY_PY), '--version', 'v4', str(s14_ev_dir), str(s47_out_dir)],
        text=True,
    )
    replay_lines = [ln.strip() for ln in replay_stdout.strip().splitlines() if ln.strip()]
    assert len(replay_lines) == 48, f'Expected 48 S47 frames, got {len(replay_lines)}'
    # Verify byte-for-byte F3024-3030 == F736-742 and F3031-3071 == F742 (41 holds)
    for i, f_s47 in enumerate(range(3024, 3072)):
        expected_src = f'F{736 + i}' if i < 7 else 'F742'
        actual_sha = hashlib.sha256((s47_out_dir / f'F{f_s47}.png').read_bytes()).hexdigest()
        assert actual_sha == ev_hashes[expected_src], f'S47 mismatch at F{f_s47}'

    # Encode S14 standalone silent MP4 (60f, 2.5s)
    s14_mp4 = OUT / f'S14_camera_540x960_24fps_silent{sfx}.mp4'
    encode_mp4([fdir / f'S14_F{f:04d}.png' for f in range(708, 768)], s14_mp4)

    # Encode S45-49 continuous silent MP4 (348f = 14.5s: S45 60f + S46 72f + S47 48f + S48 120f + S49 48f)
    s45_49_paths = (
        [fdir / f'F{f:04d}.png' for f in range(2892, 3024)]
        + [s47_out_dir / f'F{f}.png' for f in range(3024, 3072)]
        + [fdir / f'F{f:04d}.png' for f in range(3072, 3240)]
    )
    assert len(s45_49_paths) == 348
    s45_49_mp4 = OUT / f'S45-49_camera_540x960_24fps_silent{sfx}.mp4'
    encode_mp4(s45_49_paths, s45_49_mp4)

    # Build proof contact sheets & comparisons
    by_key = {(a['shot'], a['frame']): a for a in all_audits}
    make_f742_vs_s46_compare(fdir / 'S14_F0742.png', fdir / 'F3012.png', by_key[('S14', 742)], by_key[('S46', 3012)], OUT / f'F742_vs_S46_compare{sfx}.jpg')

    s48_entries = []
    for f in (3072, 3132, 3174, 3191):
        p_dolly = fdir / (f'F{f:04d}.png' if s48_key == 'S48_dolly' else f'S48_dolly_F{f:04d}.png')
        p_locked = fdir / (f'F{f:04d}.png' if s48_key == 'S48_locked' else f'S48_locked_F{f:04d}.png')
        al = by_key[('S48_locked', f)]
        ad = by_key[('S48_dolly', f)]
        s48_entries.append((p_locked, f"LOCKED F{f} sh={al['shoulderSpanPx']}px eyeY={al['eyeLineNormY']}"))
        s48_entries.append((p_dolly, f"DOLLY  F{f} sh={ad['shoulderSpanPx']}px eyeY={ad['eyeLineNormY']}"))
    make_grid(s48_entries, OUT / f'S48_locked_vs_dolly{sfx}.jpg', cols=4)

    s49_entries = [(fdir / f'F{f:04d}.png', f"S49 F{f} yaw={by_key[('S49',f)].get('headYawDeg','BLK')}") for f in (3192, 3210, 3226, 3227, 3238, 3239)]
    make_grid(s49_entries, OUT / f'S49_pole_and_black_proof{sfx}.jpg', cols=3)

    overview_entries = [
        (fdir / 'S14_F0724.png', 'S14 F724 split'),
        (fdir / 'S14_F0742.png', 'S14 F742 evidence'),
        (fdir / 'S14_F0744.png', 'S14 F744 finger'),
        (fdir / 'F2926.png', 'S45 F2926 taut'),
        (fdir / 'F2940.png', f"S45 F2940 surf={by_key[('S45',2940)]['f2940LiveSurfaceDistMm']}mm"),
        (fdir / 'F2940_buckle_closeup.png', 'S45 F2940 macro'),
        (fdir / 'F2962.png', 'S46 F2962 swing'),
        (fdir / 'F3012.png', 'S46 F3012 steady'),
        (s47_out_dir / 'F3031.png', 'S47 F3031 hold F742'),
        (fdir / 'F3132.png', f'{s48_key} F3132 chin'),
        (fdir / 'F3174.png', f'{s48_key} F3174 edge'),
        (fdir / 'F3227.png', 'S49 F3227 chin hold'),
    ]
    make_grid(overview_entries, OUT / f'Phase2_S14_S45_49_contact_sheet{sfx}.jpg', cols=4)

    im_blk = Image.open(fdir / 'F3239.png').convert('RGB')
    non_black = sum(1 for b in im_blk.tobytes() if b != 0)
    assert non_black == 0, f'S49 F3239 not pure black: {non_black} non-black pixels'

    s46_steady_frames = [a['frame'] for a in all_audits if a['shot'] == 'S46' and a.get('cardSteady')]
    audit_out = {
        's48SelectedVariant': s48_key,
        'f2940CanonicalAudit': canonical,
        'f2940LiveSurfaceDistMm': by_key[('S45', 2940)]['f2940LiveSurfaceDistMm'],
        'f2940LiveCenterDistMm': by_key[('S45', 2940)]['f2940LiveCenterDistMm'],
        's14EvidenceSha256': ev_hashes,
        's47ReplayV4VerifiedFrames': len(replay_lines),
        's46SteadyFrameCount': len(s46_steady_frames),
        's46SteadyRange': [min(s46_steady_frames), max(s46_steady_frames)],
        's14F742FoldNorm': by_key[('S14', 742)]['foldCenterScreenNorm'],
        's46F3012FoldNorm': by_key[('S46', 3012)]['foldCenterScreenNorm'],
        's49F3239NonBlackPixels': non_black,
        's48Compare': {
            f: {
                'lockedShoulderPx': by_key[('S48_locked', f)]['shoulderSpanPx'],
                'dollyShoulderPx': by_key[('S48_dolly', f)]['shoulderSpanPx'],
                'lockedEyeY': by_key[('S48_locked', f)]['eyeLineNormY'],
                'dollyEyeY': by_key[('S48_dolly', f)]['eyeLineNormY'],
            } for f in (3072, 3132, 3174, 3191)
        },
        'frames': sorted(all_audits, key=lambda x: (x['shot'], x['frame'])),
    }
    (OUT / f'phase2_audit{sfx}.json').write_text(json.dumps(audit_out, indent=2), encoding='utf8')
    print(f'PHASE2_RENDER_OK in {time.time() - t0:.1f}s -> {s14_mp4.name}, {s45_49_mp4.name}')
    print('SUMMARY:', json.dumps({k: v for k, v in audit_out.items() if k != 'frames'}))


if __name__ == '__main__':
    main()
