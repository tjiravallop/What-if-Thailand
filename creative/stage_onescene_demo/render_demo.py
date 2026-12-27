"""Render the 1-Scene 2.5D Thai Convenience Store Demo v2 (contact sheet + audio + MP4)."""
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

ROOT = Path(__file__).resolve().parents[2]
DEMO = Path(__file__).resolve().parent
SCRIPTS = ROOT / '.agents/skills/wit-production/scripts'
THREE = SCRIPTS / 'vendor/three.min.js'
FLAGS = ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader']
TOTAL_FRAMES = 336  # 14s @ 24fps

KEYFRAMES = [
    (0,   'f000 | 08:00 Morning Fly-In'),
    (74,  'f074 | 08:02 Counter Orbit'),
    (118, 'f118 | Zoom Clock (Time-Lapse)'),
    (158, 'f158 | 17:45 News Alert + Shock'),
    (204, 'f204 | 21:00 Cooler + Car Lights'),
    (246, 'f246 | 21:30 Blackout + Zombies'),
    (298, 'f298 | Zombie Glass Lunge!'),
    (332, 'f332 | Pull-Back Reveal'),
]


def load_page(pw):
    exe = os.getenv('CHROME') or pw.chromium.executable_path
    browser = pw.chromium.launch(args=['--disable-gpu', *FLAGS], executable_path=exe)
    page = browser.new_page()
    page.route('**/*', lambda r: r.abort())
    page.add_script_tag(path=str(THREE))
    for name in ('rig', 'wardrobe', 'scenes'):
        page.add_script_tag(path=str(ROOT / f'creative/pose_rig/output/f3-{name}.js'))
    return browser, page


def make_contact_sheet(frames_map, out_path):
    cols, rows = 4, 2
    sample = next(iter(frames_map.values()))
    w, h = sample.size
    pad = 12
    bar = 38
    sheet = Image.new('RGB', (cols * (w + pad) + pad, rows * (h + bar + pad) + pad), (15, 22, 30))
    draw = ImageDraw.Draw(sheet)
    font_size = 17 if w <= 400 else 22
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


def verify_seek_determinism(page, probe_frame=158, jump_frame=300):
    a = hashlib.sha256(_render_png(page, probe_frame)).hexdigest()
    _render_png(page, jump_frame)
    b = hashlib.sha256(_render_png(page, probe_frame)).hexdigest()
    if a != b:
        raise RuntimeError(f'Backward seek mismatch at f{probe_frame}: {a[:12]} != {b[:12]}')
    print(f'  seek determinism OK (f{probe_frame} -> f{jump_frame} -> f{probe_frame}: {a[:12]})', flush=True)


def load_textures():
    tex_dir = DEMO / 'textures'
    props_dir = ROOT / 'creative/environments/handoff/props_library'
    sources = {
        'snacks': tex_dir / 'snacks.png',
        'cooler': tex_dir / 'cooler.png',
        'counter_wall': tex_dir / 'counter_wall.png',
        'steamer': tex_dir / 'steamer.png',
        'bangkok_street': tex_dir / 'bangkok_street.png',
        'prop_pharmacy': props_dir / 'Thai_Signs_Shophouses/thai_shop_pharmacy.png',
        'prop_laundry': props_dir / 'Thai_Signs_Shophouses/thai_shop_laundry_24h.png',
        'prop_noodle_cart': props_dir / 'Thai_Props_StreetLife/thai_noodle_food_cart.png',
        'prop_streetlight': props_dir / 'Thai_Props_Utility/thai_pole_streetlight.png',
    }
    out = {}
    for key, path in sources.items():
        if not path.is_file():
            raise FileNotFoundError(f'Missing texture asset {key}: {path}')
        data = base64.b64encode(path.read_bytes()).decode('ascii')
        out[key] = f'data:image/png;base64,{data}'
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', type=Path, default=DEMO / 'output')
    ap.add_argument('--width', type=int, default=540)
    ap.add_argument('--version-tag', default='v3')
    ap.add_argument('--stills-only', action='store_true')
    ap.add_argument('--extra-frames', type=int, nargs='*', default=[])
    args = ap.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    tag = args.version_tag
    t0 = time.monotonic()
    textures = load_textures()

    with sync_playwright() as pw:
        browser, page = load_page(pw)
        page.evaluate((DEMO / 'stage_onescene.js').read_text(encoding='utf8'),
                      dict(width=args.width, totalFrames=TOTAL_FRAMES, textures=textures))
        verify_seek_determinism(page)

        sheet_path = args.out / f'mart_{tag}_contact_sheet.jpg'
        if args.stills_only:
            imgs = {}
            for f, _ in KEYFRAMES:
                png = _render_png(page, f)
                imgs[f] = Image.open(io.BytesIO(png)).convert('RGB')
            make_contact_sheet(imgs, sheet_path)
            for ef in args.extra_frames:
                (args.out / f'probe_f{ef:03d}.png').write_bytes(_render_png(page, ef))
            print(f'stills done in {time.monotonic()-t0:.1f}s -> {sheet_path}')
        else:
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

            # Build synchronized procedural Foley mix (-14 LUFS)
            sys.path.insert(0, str(DEMO))
            import sound_demo
            audio_wav = args.out / f'mart_{tag}_audio.wav'
            sound_demo.build_audio(audio_wav)
            print(f'  audio mastered -> {audio_wav}', flush=True)

            mp4_path = args.out / f'mart_onescene_{tag}_540p.mp4'
            subprocess.run([
                'ffmpeg', '-y',
                '-framerate', '24', '-i', str(frames_dir / 'f%04d.png'),
                '-i', str(audio_wav),
                '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '18',
                '-c:a', 'aac', '-b:a', '192k', '-ar', '48000',
                '-shortest', '-movflags', '+faststart',
                str(mp4_path),
            ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            print(f'full render done in {time.monotonic()-t0:.1f}s -> {mp4_path}')
            return
        browser.close()


if __name__ == '__main__':
    main()
