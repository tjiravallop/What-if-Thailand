"""One-Scene 2.5D Agent-First CLI with Multi-Worker Chunk Rendering & Strict 7-Gate Auto-QA.

Usage:
  onescene.py --scene scene.json --lint --json
  onescene.py --scene scene.json --dump-layout
  onescene.py --scene scene.json --stills-only --width 360 --extra-frames 30 112 186
  onescene.py --scene scene.json --preset preview --workers auto --version-tag v1
  onescene.py --scene scene.json --beats 2 --workers 2
  onescene.py --scene scene.json --export-wit-shot out_dir/
"""
import argparse
import base64
from concurrent.futures import ProcessPoolExecutor
import hashlib
import io
import json
import math
import os
from pathlib import Path
import shutil
import struct
import subprocess
import sys
import time
import wave

from PIL import Image, ImageDraw, ImageFont
from playwright.sync_api import sync_playwright

SKILL_DIR = Path(__file__).resolve().parent.parent
REPO_ROOT = SKILL_DIR.parents[2]
THREE = REPO_ROOT / '.agents/skills/wit-production/scripts/vendor/three.min.js'
FLAGS = ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader']

PRESETS = {
    'draft': (360, 12),
    'preview': (540, 24),
    'master': (1080, 24),
}


def resolve_asset(scene_dir: Path, rel: str) -> Path:
    p = Path(rel)
    if p.is_absolute():
        return p
    cand1 = scene_dir / rel
    if cand1.is_file():
        return cand1
    cand2 = REPO_ROOT / rel
    if cand2.is_file():
        return cand2
    cand3 = SKILL_DIR / rel
    if cand3.is_file():
        return cand3
    return cand2


def load_scene_assets(scene_path: Path, scene: dict):
    scene_dir = scene_path.parent
    textures, glbs = {}, {}
    for k, rel in (scene.get('textures') or {}).items():
        p = resolve_asset(scene_dir, rel)
        mime = 'image/png' if p.suffix.lower() == '.png' else 'image/jpeg'
        textures[k] = f'data:{mime};base64,' + base64.b64encode(p.read_bytes()).decode('ascii')
    for gp in (scene.get('glbProps') or []):
        p = resolve_asset(scene_dir, gp['path'])
        glbs[gp['id']] = base64.b64encode(p.read_bytes()).decode('ascii')
    return textures, glbs


def extract_audio_envelopes(scene_path: Path, scene: dict, total_frames: int, fps: int) -> dict:
    """Extract normalized per-frame RMS amplitude [0..1] per actorId from PCM WAV voiceCues."""
    scene_dir = scene_path.parent
    raw_env = {}
    for vc in ((scene.get('audio') or {}).get('voiceCues') or []):
        actor_id = vc.get('actorId')
        wav_rel = vc.get('wav')
        if not actor_id or not wav_rel:
            continue
        p = resolve_asset(scene_dir, wav_rel)
        if not p.is_file():
            continue
        with wave.open(str(p), 'rb') as wf:
            ch = wf.getnchannels()
            sw = wf.getsampwidth()
            sr = wf.getframerate()
            nframes = wf.getnframes()
            if sw != 2 or sr <= 0:
                continue
            raw = wf.readframes(nframes)
        samples = struct.unpack(f'<{len(raw) // 2}h', raw)
        if ch > 1:
            mono = [sum(samples[i:i + ch]) / ch for i in range(0, len(samples), ch)]
        else:
            mono = samples
        gain = float(vc.get('gain', 1.0))
        start_f = int(vc.get('frame', 0))
        spf = max(1, int(round(sr / max(1, fps))))
        arr = raw_env.setdefault(actor_id, [0.0] * total_frames)
        num_f = math.ceil(len(mono) / spf)
        for k in range(num_f):
            f_idx = start_f + k
            if f_idx < 0 or f_idx >= total_frames:
                continue
            seg = mono[k * spf:(k + 1) * spf]
            if not seg:
                continue
            rms = math.sqrt(sum(s * s for s in seg) / len(seg)) / 32768.0
            arr[f_idx] = max(arr[f_idx], rms * gain)

    out = {}
    for aid, vals in raw_env.items():
        nz = sorted(v for v in vals if v > 1e-4)
        peak = nz[min(len(nz) - 1, int(len(nz) * 0.95))] if nz else 1.0
        norm = [min(1.0, v / max(1e-4, peak)) for v in vals]
        sm = []
        prev = 0.0
        for v in norm:
            prev = 0.35 * prev + 0.65 * v
            sm.append(round(prev, 4))
        out[aid] = sm
    return out


def lint_scene(scene_path: Path, scene: dict) -> dict:
    errors, warnings = [], []
    scene_dir = scene_path.parent
    total = int(scene.get('totalFrames', 0))
    if total <= 0:
        errors.append('totalFrames must be > 0')
    if scene.get('enclosure') not in ('indoor', 'outdoor', 'transit', 'bts'):
        errors.append("enclosure must be 'indoor', 'outdoor', 'transit', or 'bts'")

    for k, rel in (scene.get('textures') or {}).items():
        if not resolve_asset(scene_dir, rel).is_file():
            errors.append(f'Missing texture {k}: {rel}')
    for gp in (scene.get('glbProps') or []):
        p = resolve_asset(scene_dir, gp['path'])
        if not p.is_file():
            errors.append(f"Missing GLB {gp['id']}: {gp['path']}")
        else:
            raw = p.read_bytes()[:8]
            if len(raw) < 8 or raw[:4] != b'glTF':
                errors.append(f"Invalid GLB magic bytes for {gp['id']}: {p}")

    beats = sorted(scene.get('beats') or [], key=lambda b: b['f0'])
    if not beats:
        errors.append('beats list is empty')
    else:
        if beats[0]['f0'] != 0 or beats[-1]['f1'] != total - 1:
            warnings.append(f"beats span [{beats[0]['f0']}..{beats[-1]['f1']}] vs total [0..{total-1}]")
        for a, b in zip(beats, beats[1:]):
            if b['f0'] != a['f1'] + 1:
                warnings.append(f"beat gap/overlap between {a.get('id')} ({a['f1']}) and {b.get('id')} ({b['f0']})")

    for sub in (scene.get('subtitles') or []):
        y = float((sub.get('style') or {}).get('yFrac', 0.72))
        if not (0.12 <= y <= 0.77):
            errors.append(f"Subtitle yFrac={y} outside Safe-Zone [0.12..0.77]: {sub.get('text')}")

    if scene.get('tts', {}).get('enabled'):
        warnings.append('Paid TTS is explicitly opted-in (scene.tts.enabled=true).')

    return {'ok': len(errors) == 0, 'scene': str(scene_path), 'errors': errors, 'warnings': warnings}


def _open_page(pw):
    exe = os.getenv('CHROME') or pw.chromium.executable_path
    browser = pw.chromium.launch(args=['--disable-gpu', *FLAGS], executable_path=exe)
    page = browser.new_page()
    page.route('**/*', lambda r: r.abort())
    page.add_script_tag(path=str(THREE))
    for name in ('rig', 'wardrobe', 'scenes'):
        rig_js = REPO_ROOT / f'creative/pose_rig/output/f3-{name}.js'
        if rig_js.is_file():
            page.add_script_tag(path=str(rig_js))
    for mod in (
        'engine/toon_3d_core.js', 'engine/glb_loader.js', 'engine/physics_fx.js',
        'engine/camera_rig.js', 'engine/hd2d_post.js',
        'packs/pack_bkk_street.js', 'packs/pack_indoor_room.js', 'packs/pack_thai_mart.js', 'packs/pack_factory_ep003.js',
        'engine/stage_runtime.js',
    ):
        page.add_script_tag(path=str(SKILL_DIR / mod))
    return browser, page


def _render_chunk_worker(args):
    scene_path, width, fps, frames_list, frames_dir = args
    scene = json.loads(Path(scene_path).read_text(encoding='utf8'))
    textures, glbs = load_scene_assets(Path(scene_path), scene)
    envelopes = extract_audio_envelopes(Path(scene_path), scene, int(scene['totalFrames']), fps)
    out_dir = Path(frames_dir)
    with sync_playwright() as pw:
        browser, page = _open_page(pw)
        page.evaluate('(p) => window.initOneScene(p)', dict(
            scene=scene, width=width, totalFrames=scene['totalFrames'], fps=fps,
            textures=textures, glbs=glbs, voiceEnvelopes=envelopes,
        ))
        for f in frames_list:
            png = base64.b64decode(page.evaluate(f'window.frameAt({f})')['png'])
            (out_dir / f'f{f:04d}.png').write_bytes(png)
        browser.close()
    return len(frames_list)


def make_contact_sheet(frames_map, keyframes, out_path):
    cols = 4
    rows = (len(keyframes) + cols - 1) // cols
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
    for idx, (f, label) in enumerate(keyframes):
        r, c = divmod(idx, cols)
        x = pad + c * (w + pad)
        y = pad + r * (h + bar + pad)
        sheet.paste(frames_map[f], (x, y))
        draw.rectangle([x, y + h, x + w, y + h + bar], fill=(22, 34, 46))
        draw.text((x + 10, y + h + (bar - font_size) // 2), label, fill=(240, 246, 250), font=font)
    sheet.save(out_path, quality=92)


def check_gates_meta(meta):
    checks = [
        ('Gate 1', '360 Enclosure', meta['enclosure']['passed'], meta['enclosure']),
        ('Gate 2', 'Zero 2D Props', meta['propAudit']['passed'], meta['propAudit']),
        ('Gate 3', 'Physics & Rain Splash', meta['physics']['passed'], meta['physics']),
        ('Gate 4', 'Facade Alignment', meta['facadeAudit']['passed'], meta['facadeAudit']),
        ('Gate 7', 'Subtitle Safe-Zone', meta['subtitleAudit']['passed'], meta['subtitleAudit']),
    ]
    for gid, label, ok, detail in checks:
        print(f'[{gid}] {label}: {"PASS" if ok else "FAIL"} {json.dumps(detail, ensure_ascii=False)}', flush=True)
        if not ok:
            raise RuntimeError(f'{gid} ({label}) FAIL: {detail}')


def export_wit_shot(scene_path: Path, scene: dict, mp4_path: Path, wav_path: Path, export_dir: Path):
    export_dir.mkdir(parents=True, exist_ok=True)
    shutil.copy2(mp4_path, export_dir / mp4_path.name)
    shutil.copy2(wav_path, export_dir / wav_path.name)
    manifest = {
        'id': scene.get('id', 'onescene_shot'),
        'mode': 'onescene_hd2d',
        'frames': scene['totalFrames'],
        'fps': scene.get('fps', 24),
        'video': mp4_path.name,
        'audio': wav_path.name,
        'source_scene': str(scene_path),
        'subtitles': scene.get('subtitles', []),
    }
    mf = export_dir / 'wit_shot_manifest.json'
    mf.write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding='utf8')
    print(f'  exported wit-production bridge -> {mf}', flush=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--scene', type=Path, required=True)
    ap.add_argument('--preset', choices=('draft', 'preview', 'master'), default='preview')
    ap.add_argument('--width', type=int, default=None)
    ap.add_argument('--fps', type=int, default=None)
    ap.add_argument('--workers', default='auto')
    ap.add_argument('--beats', default=None, help='Comma-separated beat IDs for partial re-render')
    ap.add_argument('--frames', default=None, help='start:end inclusive range for partial re-render')
    ap.add_argument('--out', type=Path, default=None)
    ap.add_argument('--version-tag', default='v1')
    ap.add_argument('--stills-only', action='store_true')
    ap.add_argument('--extra-frames', type=int, nargs='*', default=[])
    ap.add_argument('--lint', action='store_true')
    ap.add_argument('--json', action='store_true')
    ap.add_argument('--dump-layout', action='store_true')
    ap.add_argument('--export-wit-shot', type=Path, default=None)
    ap.add_argument('--tts', action='store_true', help='Explicit opt-in for paid TTS voice generation')
    args = ap.parse_args()

    scene = json.loads(args.scene.read_text(encoding='utf8'))
    if args.lint:
        res = lint_scene(args.scene, scene)
        print(json.dumps(res, indent=2, ensure_ascii=False))
        sys.exit(0 if res['ok'] else 1)

    p_w, p_fps = PRESETS[args.preset]
    width = args.width or p_w
    fps = args.fps or p_fps
    out_dir = args.out or (args.scene.parent / 'output')
    out_dir.mkdir(parents=True, exist_ok=True)
    tag = args.version_tag
    total = int(scene['totalFrames'])
    t0 = time.monotonic()

    lint = lint_scene(args.scene, scene)
    if not lint['ok']:
        raise RuntimeError(f'Lint FAIL: {lint["errors"]}')

    if args.tts:
        print('  [TTS] --tts flag provided: hook ready for explicit external voice WAV generation.', flush=True)

    textures, glbs = load_scene_assets(args.scene, scene)
    envelopes = extract_audio_envelopes(args.scene, scene, total, fps)
    with sync_playwright() as pw:
        browser, page = _open_page(pw)
        page.on('pageerror', lambda e: print(f'PAGE ERROR: {e}', flush=True))
        meta = page.evaluate('(p) => window.initOneScene(p)', dict(
            scene=scene, width=width, totalFrames=total, fps=fps,
            textures=textures, glbs=glbs, voiceEnvelopes=envelopes,
        ))
        if args.dump_layout:
            kfs = [int(k['f']) for k in (scene.get('keyframes') or [{'f': 0}])]
            rep = {f'f{f:03d}': page.evaluate(f'window.dumpLayout({f})') for f in kfs}
            print(json.dumps(rep, indent=2, ensure_ascii=False))
            browser.close()
            return

        check_gates_meta(meta)
        # Gate 5: Double backward-seek bit-exact determinism
        def _hash(fr):
            return hashlib.sha256(base64.b64decode(page.evaluate(f'window.frameAt({fr})')['png'])).hexdigest()[:12]
        p1, j1 = 30, min(total - 1, 280)
        p2, j2 = min(total - 1, 186), 12
        a1 = _hash(p1); _hash(j1); b1 = _hash(p1)
        a2 = _hash(p2); _hash(j2); b2 = _hash(p2)
        if a1 != b1 or a2 != b2:
            raise RuntimeError(f'Gate 5 Seek Determinism FAIL: ({a1}!={b1}, {a2}!={b2})')
        print(f'[Gate 5] Seek Determinism: PASS (f{p1}->f{j1}->f{p1}={a1}, f{p2}->f{j2}->f{p2}={a2})', flush=True)

        keyframes = [(int(k['f']), k['label']) for k in (scene.get('keyframes') or [])]
        if not keyframes:
            keyframes = [(int(i * (total - 1) / 7), f'f{int(i*(total-1)/7):03d}') for i in range(8)]
        sheet_path = out_dir / f'{scene["id"]}_{tag}_contact_sheet.jpg'

        if args.stills_only:
            imgs = {}
            for f, _ in keyframes:
                png = base64.b64decode(page.evaluate(f'window.frameAt({f})')['png'])
                imgs[f] = Image.open(io.BytesIO(png)).convert('RGB')
            make_contact_sheet(imgs, keyframes, sheet_path)
            for ef in args.extra_frames:
                png = base64.b64decode(page.evaluate(f'window.frameAt({ef})')['png'])
                (out_dir / f'probe_{tag}_f{ef:03d}.png').write_bytes(png)
            print(f'stills done in {time.monotonic()-t0:.1f}s -> {sheet_path}', flush=True)
            browser.close()
            return
        browser.close()

    # Determine target frame subset (full vs --beats / --frames)
    frames_dir = out_dir / f'frames_{tag}'
    frames_dir.mkdir(parents=True, exist_ok=True)
    if args.frames:
        a, b = map(int, args.frames.split(':'))
        target_frames = list(range(a, b + 1))
    elif args.beats:
        wanted = set(args.beats.split(','))
        target_frames = []
        for bt in scene['beats']:
            if str(bt.get('id')) in wanted:
                target_frames.extend(range(bt['f0'], bt['f1'] + 1))
        target_frames = sorted(set(target_frames))
    else:
        step = max(1, 24 // fps)
        target_frames = list(range(0, total, step))

    # Multi-worker parallel chunk render
    if args.workers == 'auto':
        n_workers = min(4, max(1, os.cpu_count() or 1))
    else:
        n_workers = max(1, int(args.workers))
    n_workers = min(n_workers, max(1, len(target_frames)))

    print(f'  rendering {len(target_frames)} frames at {width}p ({fps}fps) with {n_workers} worker(s)...', flush=True)
    chunk_size = (len(target_frames) + n_workers - 1) // n_workers
    chunks = [target_frames[i:i + chunk_size] for i in range(0, len(target_frames), chunk_size)]
    jobs = [(str(args.scene), width, fps, ch, str(frames_dir)) for ch in chunks]
    if n_workers == 1:
        _render_chunk_worker(jobs[0])
    else:
        with ProcessPoolExecutor(max_workers=n_workers) as ex:
            counts = list(ex.map(_render_chunk_worker, jobs))
        print(f'  parallel workers completed: {counts} ({time.monotonic()-t0:.1f}s)', flush=True)

    # Build contact sheet from rendered frames
    imgs = {}
    for f, _ in keyframes:
        fp = frames_dir / f'f{f:04d}.png'
        if fp.is_file():
            imgs[f] = Image.open(fp).convert('RGB')
    if len(imgs) == len(keyframes):
        make_contact_sheet(imgs, keyframes, sheet_path)

    # Audio synthesis + optional VO ducking + Gate 6 strict check
    sys.path.insert(0, str(SKILL_DIR / 'engine'))
    import foley_synth
    fx = foley_synth.FoleyTimeline(total_frames=total, fps=24, seed=int(scene.get('audio', {}).get('seed', 88)))
    fx.apply_cue_list(scene.get('audio', {}).get('cues', []))
    voice_cues = scene.get('audio', {}).get('voiceCues', [])
    if voice_cues:
        resolved = [{**vc, 'wav_path': str(resolve_asset(args.scene.parent, vc['wav']))} for vc in voice_cues]
        fx.mix_voice_cues(resolved, duck_db=float(scene.get('audio', {}).get('duckDb', -8.0)))
    audio_wav = out_dir / f'{scene["id"]}_{tag}_audio.wav'
    fx.master(audio_wav, target_i=-14.0, target_tp=-1.0)
    stats = foley_synth.measure_loudness(audio_wav)
    g6_ok = (-14.5 <= stats['input_i'] <= -13.5) and (stats['input_tp'] <= -1.0)
    print(f"[Gate 6] Strict Audio: {'PASS' if g6_ok else 'FAIL'} "
          f"(I={stats['input_i']:.2f} LUFS, TP={stats['input_tp']:.2f} dBTP, LRA={stats['input_lra']:.2f})", flush=True)
    if not g6_ok:
        raise RuntimeError(f'Gate 6 FAIL: {stats}')

    mp4_path = out_dir / f'{scene["id"]}_{tag}_{width}p.mp4'
    subprocess.run([
        'ffmpeg', '-y',
        '-framerate', str(fps), '-pattern_type', 'glob', '-i', str(frames_dir / 'f*.png'),
        '-i', str(audio_wav),
        '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '18',
        '-c:a', 'aac', '-b:a', '192k', '-ar', '48000',
        '-shortest', '-movflags', '+faststart',
        str(mp4_path),
    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    print(f'full render done in {time.monotonic()-t0:.1f}s -> {mp4_path}', flush=True)

    if args.export_wit_shot:
        export_wit_shot(args.scene, scene, mp4_path, audio_wav, args.export_wit_shot)


if __name__ == '__main__':
    main()
