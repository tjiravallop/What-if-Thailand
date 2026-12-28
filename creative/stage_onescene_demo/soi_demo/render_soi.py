"""Render Demo #2 v2: True HD-2D Outdoor Bangkok Soi / BTS + Verlet Cloth + Strict 5-Gate Auto-QA.

Supports --preset preview (540x960) and --preset master (1080x1920), --stills-only,
and enforces:
  Gate 1: 360° World Enclosure
  Gate 2: Zero Illegal 2D Flat Props (only P9 characters are 2D standees)
  Gate 3: Verlet Cloth Deformation & Wet Landing Window
  Gate 4: Double Backward-Seek Bit-Exact Determinism
  Gate 5: Strict EBU R128 Audio (-14.0 ± 0.5 LUFS, True Peak <= -1.0 dBTP)
"""
import argparse
import base64
import hashlib
import io
import os
from pathlib import Path
import subprocess
import sys
import time

from PIL import Image, ImageDraw, ImageFont
from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent
DEMO_ROOT = HERE.parent
ROOT = DEMO_ROOT.parent.parent
SCRIPTS = ROOT / '.agents/skills/wit-production/scripts'
THREE = SCRIPTS / 'vendor/three.min.js'
FLAGS = ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader']
TOTAL_FRAMES = 336  # 14s @ 24fps

KEYFRAMES = [
    (8,   'f008 | 360 Crane Drop (3D Rooftops)'),
    (72,  'f072 | Verlet Cloth Flyer Curl'),
    (114, 'f114 | S-Wave Flutter + Leaves'),
    (144, 'f144 | 3D Taxi Match-Cut Wipe!'),
    (174, 'f174 | Stormy Rain BackSide'),
    (206, 'f206 | Puddle Soak + Ripples'),
    (256, 'f256 | Dolly-Zoom Start (54 deg)'),
    (316, 'f316 | Dolly-Zoom End (3D BTS!)'),
]


def load_page(pw):
    exe = os.getenv('CHROME') or pw.chromium.executable_path
    browser = pw.chromium.launch(args=['--disable-gpu', *FLAGS], executable_path=exe)
    page = browser.new_page()
    page.route('**/*', lambda r: r.abort())
    page.add_script_tag(path=str(THREE))
    for name in ('rig', 'wardrobe', 'scenes'):
        page.add_script_tag(path=str(ROOT / f'creative/pose_rig/output/f3-{name}.js'))
    for mod in ('physics_fx.js', 'props_3d.js', 'camera_rig.js', 'hd2d_post.js'):
        page.add_script_tag(path=str(DEMO_ROOT / 'engine' / mod))
    return browser, page


def load_textures():
    """Load ONLY textures mapped onto 3D surfaces or decals on 3D solids (zero standalone 2D props)."""
    mart_tex = DEMO_ROOT / 'textures'
    soi_tex = HERE / 'textures'
    props = ROOT / 'creative/environments/handoff/props_library'
    sources = {
        'shophouse_left': mart_tex / 'bangkok_street.png',
        'shophouse_right': soi_tex / 'shophouse_right.png',
        'wet_asphalt': soi_tex / 'wet_asphalt.png',
        'leaf': soi_tex / 'leaf.png',
        'bts_sign_asok': props / 'Thai_Signs_BTS/bts_sign_e4_asok.png',
        'prop_pharmacy': props / 'Thai_Signs_Shophouses/thai_shop_pharmacy.png',
        'prop_laundry': props / 'Thai_Signs_Shophouses/thai_shop_laundry_24h.png',
        'prop_boat_noodle': props / 'Thai_Signs_Shophouses/thai_shop_boat_noodle.png',
        'prop_coffee': props / 'Thai_Signs_Shophouses/thai_shop_vintage_coffee.png',
        'sign_soi21': props / 'Thai_Signs_BKK_Streets/bkk_sign_soi_sukhumvit_21.png',
        'sign_asok': props / 'Thai_Signs_BKK_Streets/bkk_sign_asok_intersection.png',
    }
    out = {}
    for key, path in sources.items():
        if not path.is_file():
            raise FileNotFoundError(f'Missing texture asset {key}: {path}')
        out[key] = 'data:image/png;base64,' + base64.b64encode(path.read_bytes()).decode('ascii')
    return out


def make_contact_sheet(frames_map, out_path):
    cols, rows = 4, 2
    sample = next(iter(frames_map.values()))
    w, h = sample.size
    pad, bar = 12, 38
    sheet = Image.new('RGB', (cols * (w + pad) + pad, rows * (h + bar + pad) + pad), (15, 22, 30))
    draw = ImageDraw.Draw(sheet)
    font_size = 14 if w <= 400 else 20
    try:
        font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', font_size)
    except OSError:
        font = ImageFont.load_default()
    for idx, (f, label) in enumerate(KEYFRAMES):
        r, c = divmod(idx, cols)
        x = pad + c * (w + pad)
        y = pad + r * (h + bar + pad)
        sheet.paste(frames_map[f], (x, y))
        draw.rectangle([x, y + h, x + w, y + h + bar], fill=(22, 34, 46))
        draw.text((x + 10, y + h + (bar - font_size) // 2), label, fill=(240, 246, 250), font=font)
    sheet.save(out_path, quality=92)


def _render_png(page, f):
    return base64.b64decode(page.evaluate(f'frameAt({f})')['png'])


def verify_seek_pair(page, probe_frame, jump_frame):
    a = hashlib.sha256(_render_png(page, probe_frame)).hexdigest()
    _render_png(page, jump_frame)
    b = hashlib.sha256(_render_png(page, probe_frame)).hexdigest()
    if a != b:
        raise RuntimeError(f'Gate 4 FAIL: Backward seek mismatch at f{probe_frame}: {a[:12]} != {b[:12]}')
    return a[:12]


def check_gates_1_to_3(meta):
    enc = meta['enclosure']
    pa = meta['propAudit']
    cl = meta['cloth']
    leaves_min = min(meta['leavesPeakBendM'])
    land_pos = meta['landingPos']

    g1_ok = bool(enc['passed'])
    print(f"[Gate 1] 360 Enclosure: {'PASS' if g1_ok else 'FAIL'} "
          f"(skydome={enc['hasSkydome360']}, skyline={enc['skylineCount']}, rooftops={enc['rooftopCount']})", flush=True)
    if not g1_ok:
        raise RuntimeError(f'Gate 1 FAIL: {enc}')

    g2_ok = bool(pa['passed'])
    print(f"[Gate 2] Zero 2D Prop Lint: {'PASS' if g2_ok else 'FAIL'} "
          f"(solid3D={pa['solid3DPropCount']}, standees={pa['characterStandeeCount']}, illegal={pa['illegalFlatProps']})", flush=True)
    if not g2_ok:
        raise RuntimeError(f'Gate 2 FAIL: {pa}')

    slap_gap = int(cl['settledFrame']) - int(cl['firstTouchFrame'])
    g3_ok = (
        cl['peakMidAirBendM'] >= 0.045
        and cl['rmsMidAirBendM'] >= 0.014
        and cl['settledBendM'] <= 0.020
        and 176 <= int(cl['firstTouchFrame']) <= 214
        and slap_gap >= 3
        and bool(cl['facingUpAtLand'])
        and abs(land_pos[0]) < 1.6
        and leaves_min >= 0.020
    )
    print(f"[Gate 3] Verlet Cloth & Landing: {'PASS' if g3_ok else 'FAIL'} "
          f"(peakBend={cl['peakMidAirBendM']:.4f}m, rms={cl['rmsMidAirBendM']:.4f}m, "
          f"settledBend={cl['settledBendM']:.4f}m, touch=f{cl['firstTouchFrame']}, "
          f"settled=f{cl['settledFrame']} [gap={slap_gap}f], faceUp={cl['facingUpAtLand']}, "
          f"landPos={[round(v, 3) for v in land_pos]}, minLeafBend={leaves_min:.4f}m)", flush=True)
    if not g3_ok:
        raise RuntimeError(f'Gate 3 FAIL: {cl}, landPos={land_pos}, leaves={meta["leavesPeakBendM"]}')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--preset', choices=('preview', 'master'), default='preview')
    ap.add_argument('--width', type=int, default=None)
    ap.add_argument('--out', type=Path, default=HERE / 'output')
    ap.add_argument('--version-tag', default='v2')
    ap.add_argument('--stills-only', action='store_true')
    ap.add_argument('--extra-frames', type=int, nargs='*', default=[])
    args = ap.parse_args()
    width = args.width or (540 if args.preset == 'preview' else 1080)
    args.out.mkdir(parents=True, exist_ok=True)
    tag = args.version_tag
    t0 = time.monotonic()
    textures = load_textures()

    with sync_playwright() as pw:
        browser, page = load_page(pw)
        page.on('pageerror', lambda e: print(f'PAGE ERROR: {e}', flush=True))
        page.evaluate((HERE / 'stage_soi.js').read_text(encoding='utf8'),
                      dict(width=width, totalFrames=TOTAL_FRAMES, textures=textures))
        meta = page.evaluate('window.demoMeta')
        check_gates_1_to_3(meta)
        land_f = int(meta['landedFrame'])

        h1 = verify_seek_pair(page, 110, 300)
        h2 = verify_seek_pair(page, 196, 8)
        print(f'[Gate 4] Seek Determinism: PASS (f110->f300->f110={h1}, f196->f008->f196={h2})', flush=True)

        sheet_path = args.out / f'soi_{tag}_contact_sheet.jpg'
        if args.stills_only:
            imgs = {}
            for f, _ in KEYFRAMES:
                imgs[f] = Image.open(io.BytesIO(_render_png(page, f))).convert('RGB')
            make_contact_sheet(imgs, sheet_path)
            for ef in args.extra_frames:
                (args.out / f'probe_{tag}_f{ef:03d}.png').write_bytes(_render_png(page, ef))
            print(f'stills done in {time.monotonic()-t0:.1f}s -> {sheet_path}', flush=True)
            browser.close()
            return

        frames_dir = args.out / f'frames_{tag}'
        frames_dir.mkdir(parents=True, exist_ok=True)
        kf_set = {f for f, _ in KEYFRAMES}
        imgs = {}
        for f in range(TOTAL_FRAMES):
            png = _render_png(page, f)
            (frames_dir / f'f{f:04d}.png').write_bytes(png)
            if f in kf_set:
                imgs[f] = Image.open(io.BytesIO(png)).convert('RGB')
            if (f + 1) % 48 == 0:
                print(f'  rendered {f+1}/{TOTAL_FRAMES} ({time.monotonic()-t0:.1f}s)', flush=True)
        make_contact_sheet(imgs, sheet_path)
        browser.close()

    sys.path.insert(0, str(HERE))
    sys.path.insert(0, str(DEMO_ROOT / 'engine'))
    import sound_soi
    import foley_synth
    audio_wav = args.out / f'soi_{tag}_audio.wav'
    sound_soi.build_audio(audio_wav, total_frames=TOTAL_FRAMES, landed_frame=land_f)
    stats = foley_synth.measure_loudness(audio_wav)
    g5_ok = (-14.5 <= stats['input_i'] <= -13.5) and (stats['input_tp'] <= -1.0)
    print(f"[Gate 5] Strict Audio: {'PASS' if g5_ok else 'FAIL'} "
          f"(I={stats['input_i']:.2f} LUFS, TP={stats['input_tp']:.2f} dBTP, LRA={stats['input_lra']:.2f})", flush=True)
    if not g5_ok:
        raise RuntimeError(f'Gate 5 FAIL: {stats}')

    mp4_path = args.out / f'soi_onescene_{tag}_{width}p.mp4'
    subprocess.run([
        'ffmpeg', '-y',
        '-framerate', '24', '-i', str(frames_dir / 'f%04d.png'),
        '-i', str(audio_wav),
        '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '18',
        '-c:a', 'aac', '-b:a', '192k', '-ar', '48000',
        '-shortest', '-movflags', '+faststart',
        str(mp4_path),
    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    print(f'full render done in {time.monotonic()-t0:.1f}s -> {mp4_path}', flush=True)


if __name__ == '__main__':
    main()
