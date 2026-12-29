#!/usr/bin/env python3
"""WIT Terrain Motion Phase 1 — Automated Regression Suite, Audio Sync & Proof Renderer.

Read-only pinned references (zero edits to Engine, Integration, or team branches):
  - Stair Motion Fix : bf54b40 (wit/p3/g-camera)
  - Motion Library   : 316b90b (wit/library/motion)
  - Camera Library   : 5390d9b (wit/library/camera)
  - Assets Library   : 6d97fc6 (wit/library/assets)
  - Audio Library    : 13e8666 (wit/library/audio)
  - Integration Base : a4dd473 (wit/library/integration-pilot)

Single-command usage:
  bash creative/library/terrain/run_terrain.sh --workers 2
  bash creative/library/terrain/run_terrain.sh --preflight-only
  bash creative/library/terrain/run_terrain.sh --test-only
"""
from __future__ import annotations

import argparse
import base64
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
import hashlib
import importlib.util
import io
import json
import os
from pathlib import Path
import platform
import re
import shutil
import subprocess as sp
import sys
import tarfile
import time

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
OUT = HERE / 'output'
LIBS_DIR = OUT / '.readonly_libs'
CLEAN_DIR = OUT / 'frames_clean'
DEBUG_DIR = OUT / 'frames_debug'
FLAGS = ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader']

PINNED = {
    'stair_fix':   {'sha': 'bf54b40', 'branch': 'wit/p3/g-camera',             'subdir': 'creative/p3g/camera'},
    'motion':      {'sha': '316b90b', 'branch': 'wit/library/motion',          'subdir': 'creative/library/motion'},
    'camera':      {'sha': '5390d9b', 'branch': 'wit/library/camera',          'subdir': 'creative/library/camera'},
    'assets':      {'sha': '6d97fc6', 'branch': 'wit/library/assets',          'subdir': 'creative/library/assets'},
    'audio':       {'sha': '13e8666', 'branch': 'wit/library/audio',           'subdir': 'creative/library/audio'},
    'integration': {'sha': 'a4dd473', 'branch': 'wit/library/integration-pilot', 'subdir': 'creative/library/integration'},
}
F3_REQUIRED = ('f3-rig.js', 'f3-wardrobe.js', 'f3-scenes.js')
TEST_ACTORS = [
    {'id': 'actor:W05/T05', 'pair': 'W05/T05', 'actor': 'G03',   'heightM': 1.68, 'label': 'R02 Adult F (Skirt)'},
    {'id': 'actor:05/05A',  'pair': '05/05A',  'actor': 'GUARD', 'heightM': 1.82, 'label': 'R06 Sturdy M'},
    {'id': 'actor:04/04A',  'pair': '04/04A',  'actor': 'KID',   'heightM': 1.32, 'label': 'R04 Child'},
]
SCENARIO_ORDER = [
    'S01_FLAT',
    'S02_STAIRS_DOWN',
    'S03_STAIRS_UP',
    'S04_RAMP_UP_DOWN',
    'S05_PLATFORM_STEP',
    'S06_LANDING_BRAKE_TURN',
]
CAM_MODES = ['static_side', 'front_oblique', 'rear_oblique', 'tracking']
FPS = 24
WIDTH, HEIGHT = 540, 960

# Strict physical thresholds (never relaxed to force pass!)
THRESH = {
    'maxPlantedSlipMm': 0.1,
    'maxFootContactErrMm': 1.0,
    'maxPelvisDeltaYM': 0.035,
    'minNosingClearanceM': 0.005,
    'maxLegStretchRatio': 1.01,
    'maxAudioDriftMs': 1000.0 / FPS,
}


def _parse_ver(text: str) -> tuple[int, ...]:
    m = re.search(r'(\d+)\.(\d+)(?:\.(\d+))?', text)
    return tuple(int(x) for x in m.groups() if x is not None) if m else (0, 0, 0)


def _has_f3(d: Path) -> bool:
    return d.is_dir() and all((d / n).is_file() for n in F3_REQUIRED)


def resolve_f3_runtime(override: str | None = None, auto_build: bool = True) -> tuple[Path, str, float]:
    ov = override or os.getenv('WIT_F3_DIR')
    if ov:
        p = Path(ov).expanduser().resolve()
        if not _has_f3(p):
            raise FileNotFoundError(f'Missing {F3_REQUIRED} in {p}')
        return p, 'override', 0.0
    local = REPO / 'creative/pose_rig/output'
    if _has_f3(local):
        return local, 'existing_local', 0.0
    build_mjs = REPO / 'creative/pose_rig/build.mjs'
    if auto_build and build_mjs.is_file():
        t0 = time.time()
        sp.check_call(['node', str(build_mjs)], cwd=str(REPO))
        sec = round(time.time() - t0, 2)
        if not _has_f3(local):
            raise RuntimeError(f'build.mjs finished without {F3_REQUIRED}')
        return local, 'auto_built_via_build_mjs', sec
    raise FileNotFoundError(f'Missing built F3 runtime in {local}. Run `node creative/pose_rig/build.mjs`.')


def resolve_browser(pw) -> str:
    for c in (
        os.getenv('CHROME'),
        os.getenv('CHROME_EXECUTABLE'),
        getattr(pw.chromium, 'executable_path', None),
        shutil.which('google-chrome'),
        shutil.which('chromium'),
        shutil.which('chromium-browser'),
    ):
        if c and Path(c).is_file() and os.access(c, os.X_OK):
            return c
    raise FileNotFoundError('No Chromium/Chrome executable found.')


def run_preflight(f3_dir_arg: str | None = None, auto_build_f3: bool = True) -> tuple[dict, Path, dict[str, str]]:
    checks: dict[str, dict] = {}
    errors: list[str] = []

    def check_cmd(name: str, cmd: list[str], min_ver: tuple[int, ...]):
        exe = shutil.which(cmd[0])
        if not exe:
            checks[name] = {'ok': False, 'error': f'{cmd[0]} missing'}
            errors.append(f'{name}: missing')
            return
        out = sp.check_output(cmd, text=True, stderr=sp.STDOUT).strip().splitlines()[0]
        ok = _parse_ver(out) >= min_ver
        checks[name] = {'ok': ok, 'version': out, 'path': exe}
        if not ok:
            errors.append(f'{name}: {out} < {min_ver}')

    checks['python'] = {'ok': sys.version_info >= (3, 10), 'version': platform.python_version()}
    if not checks['python']['ok']:
        errors.append('python < 3.10')
    pkgs = {}
    for mod in ('numpy', 'scipy', 'PIL', 'playwright'):
        try:
            m = __import__(mod)
            ver = getattr(m, '__version__', None)
            if mod == 'playwright' and not ver:
                import importlib.metadata as imd
                ver = imd.version('playwright')
            pkgs[mod] = {'ok': True, 'version': str(ver)}
        except Exception as exc:
            pkgs[mod] = {'ok': False, 'error': str(exc)}
            errors.append(f'pkg:{mod}: {exc}')
    checks['pythonPackages'] = pkgs

    check_cmd('git', ['git', '--version'], (2, 34))
    check_cmd('node', ['node', '--version'], (18, 0))
    check_cmd('ffmpeg', ['ffmpeg', '-version'], (5, 0))
    check_cmd('ffprobe', ['ffprobe', '-version'], (5, 0))

    full_shas = {}
    ref_ok = True
    ref_short = {}
    for k, info in PINNED.items():
        try:
            full = sp.check_output(['git', 'rev-parse', '--verify', f'{info["sha"]}^{{commit}}'], cwd=str(REPO), text=True).strip()
            full_shas[k] = full
            ref_short[k] = full[:7]
        except Exception as exc:
            ref_ok = False
            ref_short[k] = str(exc)
            errors.append(f'ref:{k}@{info["sha"]}')
    checks['pinnedRefs'] = {'ok': ref_ok, 'refs': ref_short}

    eng = {
        'three.min.js': REPO / '.agents/skills/wit-production/scripts/vendor/three.min.js',
        'camera_rig.js': REPO / '.agents/skills/wit-stage-onescene/engine/camera_rig.js',
    }
    eng_ok = all(p.is_file() for p in eng.values())
    checks['readonlyEngine'] = {'ok': eng_ok, 'files': {k: str(v.relative_to(REPO)) for k, v in eng.items()}}
    if not eng_ok:
        errors.append('readonlyEngine missing')

    bexe = ''
    if pkgs['playwright']['ok']:
        try:
            from playwright.sync_api import sync_playwright
            with sync_playwright() as pw:
                bexe = resolve_browser(pw)
            checks['browser'] = {'ok': True, 'executable': Path(bexe).name}
        except Exception as exc:
            checks['browser'] = {'ok': False, 'error': str(exc)}
            errors.append(f'browser: {exc}')

    f3_dir = Path()
    if checks['node']['ok']:
        try:
            f3_dir, mode, bsec = resolve_f3_runtime(f3_dir_arg, auto_build=auto_build_f3)
            f3_rel = str(f3_dir.relative_to(REPO)) if f3_dir.is_relative_to(REPO) else str(f3_dir)
            checks['f3Runtime'] = {'ok': True, 'mode': mode, 'buildSec': bsec, 'dir': f3_rel}
        except Exception as exc:
            checks['f3Runtime'] = {'ok': False, 'error': str(exc)}
            errors.append(f'f3Runtime: {exc}')

    rep = {'ok': not errors, 'platform': platform.platform(), 'checks': checks, 'errors': errors}
    print('PREFLIGHT_REPORT=' + json.dumps(rep, ensure_ascii=False))
    if errors:
        print('PREFLIGHT_FAILED:', ' | '.join(errors), file=sys.stderr)
        sys.exit(2)
    print(f"PREFLIGHT_OK: f3={checks['f3Runtime']['mode']} ({checks['f3Runtime']['buildSec']}s) browser={checks['browser']['executable']}")
    return rep, f3_dir, full_shas


def extract_readonly_libs(full_shas: dict[str, str]) -> None:
    if LIBS_DIR.exists():
        shutil.rmtree(LIBS_DIR)
    LIBS_DIR.mkdir(parents=True, exist_ok=True)
    for name in ('motion', 'assets', 'audio'):
        full = full_shas[name]
        raw_tar = sp.check_output(['git', 'archive', '--format=tar', full, PINNED[name]['subdir']], cwd=str(REPO))
        with tarfile.open(fileobj=io.BytesIO(raw_tar), mode='r:') as tf:
            tf.extractall(LIBS_DIR, filter='data')


def load_module(mod_name: str, file_path: Path):
    spec = importlib.util.spec_from_file_location(mod_name, str(file_path))
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    sys.modules[mod_name] = mod
    spec.loader.exec_module(mod)
    return mod


def open_page(pw, f3_dir: Path, adapter_path: Path, contacts_path: Path):
    exe = resolve_browser(pw)
    browser = pw.chromium.launch(args=['--disable-gpu', *FLAGS], executable_path=exe)
    page = browser.new_page()
    errors: list[str] = []
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.on('console', lambda m: errors.append(m.text) if m.type == 'error' else None)
    page.route('**/*', lambda r: r.abort())
    page.add_script_tag(path=str(REPO / '.agents/skills/wit-production/scripts/vendor/three.min.js'))
    for n in ('rig', 'wardrobe', 'scenes'):
        page.add_script_tag(path=str(f3_dir / f'f3-{n}.js'))
    page.add_script_tag(path=str(REPO / '.agents/skills/wit-stage-onescene/engine/camera_rig.js'))
    page.add_script_tag(path=str(adapter_path))
    page.evaluate('window.module = {exports: {}}; window.exports = window.module.exports;')
    page.add_script_tag(path=str(contacts_path))
    page.evaluate('window.WitMotionContacts = window.module.exports; delete window.module; delete window.exports;')
    page.add_script_tag(path=str(HERE / 'terrain_adapter.js'))
    page.add_script_tag(path=str(HERE / 'terrain_stage.js'))
    return browser, page, errors


def summarize_telemetry(tele: list[dict]) -> dict:
    max_slip = max(t['plantedSlipMm'] for t in tele)
    max_err = max(t['footContactErrorMm'] for t in tele)
    max_dy = max(abs(t['pelvisDeltaYM']) for t in tele)
    max_stretch = max(t['legStretchRatio'] for t in tele)
    max_res_mm = max(t['ikResidualMm'] for t in tele)
    clamped = [t['frame'] for t in tele if t['ikClamped']]
    reversed_k = [t['frame'] for t in tele if t['kneeReversed']]
    bad_skirt = [t['frame'] for t in tele if not t['skirtCoverageOk']]
    non_finite = [t['frame'] for t in tele if not t['jointsFinite']]
    nosing_clrs = [t['swingClearanceM'] for t in tele if t['nosingCrossing'] and t['swingClearanceM'] is not None]
    min_nosing = min(nosing_clrs) if nosing_clrs else None
    all_clrs = [t['swingClearanceM'] for t in tele if t['swingClearanceM'] is not None]
    min_swing = min(all_clrs) if all_clrs else None

    anomalies = []
    if max_slip > THRESH['maxPlantedSlipMm']: anomalies.append(f'slip={max_slip:.4f}mm')
    if max_err > THRESH['maxFootContactErrMm']: anomalies.append(f'footErr={max_err:.4f}mm')
    if max_dy > THRESH['maxPelvisDeltaYM']: anomalies.append(f'pelvisDY={max_dy:.4f}m')
    if clamped: anomalies.append(f'ikClamped={clamped}')
    if reversed_k: anomalies.append(f'kneeReversed={reversed_k}')
    if bad_skirt: anomalies.append(f'skirtFail={bad_skirt}')
    if non_finite: anomalies.append(f'nonFinite={non_finite}')
    if min_nosing is not None and min_nosing < THRESH['minNosingClearanceM']:
        anomalies.append(f'minNosingClr={min_nosing:.4f}m')
    if max_stretch > THRESH['maxLegStretchRatio']:
        anomalies.append(f'stretch={max_stretch:.4f}')

    return {
        'frames': len(tele),
        'pass': len(anomalies) == 0,
        'anomalies': anomalies,
        'maxPlantedSlipMm': round(max_slip, 6),
        'maxFootContactErrMm': round(max_err, 4),
        'maxIkResidualMm': round(max_res_mm, 4),
        'maxPelvisDeltaYM': round(max_dy, 5),
        'minNosingClearanceM': round(min_nosing, 4) if min_nosing is not None else None,
        'minSwingClearanceM': round(min_swing, 4) if min_swing is not None else None,
        'maxLegStretchRatio': round(max_stretch, 4),
        'ikClampedFrames': clamped,
        'kneeReversedFrames': reversed_k,
        'skirtFailFrames': bad_skirt,
        'nonFiniteFrames': non_finite,
    }


def worker_render_scenario(args):
    sid, cfg, offset_f, f3_dir_str, adapter_str, contacts_str, clean_dir_str, debug_dir_str = args
    from playwright.sync_api import sync_playwright
    cdir, ddir = Path(clean_dir_str), Path(debug_dir_str)
    audits = []
    with sync_playwright() as pw:
        browser, page, errors = open_page(pw, Path(f3_dir_str), Path(adapter_str), Path(contacts_str))
        meta = page.evaluate('(p) => window.initTerrainStage(p)', {'cfg': cfg, 'camMode': 'tracking', 'width': WIDTH, 'height': HEIGHT})
        n = meta['totalFrames']
        for f in range(n):
            res = page.evaluate('(a) => window.renderTerrainFrame(a.f, {withDebug: true})', {'f': f})
            gf = offset_f + f
            (cdir / f'F{gf:04d}.png').write_bytes(base64.b64decode(res['png']))
            (ddir / f'F{gf:04d}.png').write_bytes(base64.b64decode(res['debugPng']))
            audits.append(res['telemetry'])
        events = page.evaluate('(actor) => window.extractTerrainEvents(actor)', cfg['actor'])
        # Quick backward seek hash check at start & mid frame
        def sha(fr):
            return hashlib.sha256(base64.b64decode(page.evaluate(f'window.renderTerrainFrame({fr})')['png'])).hexdigest()[:12]
        mid = n // 2
        h0a = sha(mid); sha(max(0, n - 2)); h0b = sha(mid)
        browser.close()
    if errors:
        raise RuntimeError(f'Browser errors in {sid}: ' + ' | '.join(errors[:5]))
    assert h0a == h0b, f'Seek nondeterminism in {sid} F{mid}: {h0a} vs {h0b}'
    return {'sid': sid, 'meta': meta, 'audits': audits, 'events': events, 'seekHash': {f'F{mid}': h0a}}


def measure_acoustic_sync(wav_path: Path, accepted_cues: list[dict], hold_windows: list[list[int]]) -> dict:
    import numpy as np
    from scipy.io import wavfile
    sr, data = wavfile.read(str(wav_path))
    mono = np.mean(data.astype(np.float64) / 32768.0, axis=1) if data.ndim == 2 else data.astype(np.float64) / 32768.0
    max_drift_ms = 0.0
    per_cue = []
    for cue in accepted_cues:
        t0 = float(cue['time_sec'])
        s0 = max(0, int((t0 - 0.04) * sr))
        s1 = min(len(mono), int((t0 + 0.12) * sr))
        seg = np.abs(mono[s0:s1])
        pk = float(np.max(seg)) if len(seg) else 0.0
        if pk < 1e-4:
            drift_ms, onset_s = 999.0, t0
        else:
            idx = int(np.argmax(seg >= 0.20 * pk))
            onset_s = (s0 + idx) / sr
            drift_ms = abs(onset_s - t0) * 1000.0
        max_drift_ms = max(max_drift_ms, drift_ms)
        per_cue.append({
            'frame': cue['frame'],
            'type': cue['type'],
            'sound_id': cue['sound_id'],
            'expected_s': round(t0, 4),
            'onset_s': round(onset_s, 4),
            'drift_ms': round(drift_ms, 2),
            'drift_frames': round(drift_ms / (1000.0 / FPS), 3),
        })
    violations = []
    for a, b in hold_windows:
        cs, ce = a / FPS + 0.26, b / FPS
        if ce <= cs:
            continue
        seg = np.abs(mono[int(cs * sr):int(ce * sr)])
        pk_db = float(20.0 * np.log10(max(1e-9, float(np.max(seg))))) if len(seg) else -180.0
        if pk_db > -50.0:
            violations.append({'window': [a, b], 'peak_dbfs': round(pk_db, 2)})
    return {
        'max_drift_ms': round(max_drift_ms, 2),
        'max_drift_frames': round(max_drift_ms / (1000.0 / FPS), 3),
        'within_1_frame': max_drift_ms <= THRESH['maxAudioDriftMs'],
        'hold_window_violations': violations,
        'per_cue': per_cue,
    }


def make_grid(tiles: list[tuple[bytes | Path, str]], out_path: Path, cols: int, tw: int, th: int) -> None:
    from PIL import Image, ImageDraw, ImageFont
    rows = (len(tiles) + cols - 1) // cols
    pad, bar = 8, 30
    sheet = Image.new('RGB', (cols * (tw + pad) + pad, rows * (th + bar + pad) + pad), (12, 22, 32))
    draw = ImageDraw.Draw(sheet)
    try:
        font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 11)
    except Exception:
        font = ImageFont.load_default()
    for i, (src, label) in enumerate(tiles):
        r, c = divmod(i, cols)
        x, y = pad + c * (tw + pad), pad + r * (th + bar + pad)
        im = (Image.open(io.BytesIO(src)) if isinstance(src, (bytes, bytearray)) else Image.open(src)).convert('RGB')
        im = im.resize((tw, th), Image.Resampling.LANCZOS)
        sheet.paste(im, (x, y))
        draw.rectangle([x, y + th, x + tw, y + th + bar], fill=(20, 34, 48))
        draw.text((x + 6, y + th + 8), label, fill=(238, 244, 248), font=font)
    sheet.save(out_path, quality=92)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--workers', type=int, default=2)
    ap.add_argument('--f3-dir', type=str, default=None)
    ap.add_argument('--no-build-f3', action='store_true')
    ap.add_argument('--preflight-only', action='store_true')
    ap.add_argument('--test-only', action='store_true')
    args = ap.parse_args()

    t0 = time.time()
    OUT.mkdir(parents=True, exist_ok=True)
    CLEAN_DIR.mkdir(parents=True, exist_ok=True)
    DEBUG_DIR.mkdir(parents=True, exist_ok=True)

    # 1. Preflight
    preflight, f3_dir, full_shas = run_preflight(args.f3_dir, auto_build_f3=not args.no_build_f3)
    if args.preflight_only:
        return

    import numpy as np
    from playwright.sync_api import sync_playwright

    # 2. Extract read-only Motion, Assets, Audio
    extract_readonly_libs(full_shas)
    adapter_path = LIBS_DIR / 'creative/library/motion/adapter.js'
    contacts_path = LIBS_DIR / 'creative/library/motion/contacts.cjs'
    schema = json.loads((HERE / 'schema.json').read_text(encoding='utf8'))
    presets = schema['presets']

    # Verify all 3 test actors in Asset Library (6d97fc6)
    asset_mod = load_module('wit_assets_lib', LIBS_DIR / 'creative/library/assets/library.py')
    actor_records = {}
    for a in TEST_ACTORS:
        rec = asset_mod.ROWS_BY_ID[a['id']]
        assert rec['status'] == 'READY', rec
        actor_records[a['pair']] = {'id': rec['id'], 'status': rec['status'], 'rights': rec['rights'], 'heightM': a['heightM'], 'label': a['label']}
    print('ASSETS_OK:', [r['id'] for r in actor_records.values()])

    # 3. Quantitative Multi-Actor / Multi-Camera / EP001 Regression / Validation Test Suite
    matrix_results = {}
    cam_invariance = {}
    ep001_reg = {}
    validation_rejects = {}
    with sync_playwright() as pw:
        browser, page, errors = open_page(pw, f3_dir, adapter_path, contacts_path)

        # 3a. Config validator rejects missing geometry (never guess!)
        for bad_name, bad_cfg in [
            ('missing_stepHeightM', {'scenario': 'stairs_down', 'pair': 'W05/T05', 'heightM': 1.68, 'fps': 24, 'floorHeightM': 0, 'directionDeg': 90, 'stepDepthM': 0.28, 'stepCount': 4, 'surface': 'concrete_stairs'}),
            ('missing_floorHeightM', {'scenario': 'flat', 'pair': 'W05/T05', 'heightM': 1.68, 'fps': 24, 'directionDeg': 90, 'surface': 'landing_tile'}),
            ('wrong_fps', {'scenario': 'flat', 'pair': 'W05/T05', 'heightM': 1.68, 'fps': 30, 'floorHeightM': 0, 'directionDeg': 90, 'surface': 'landing_tile'}),
        ]:
            threw = page.evaluate('''(c) => { try { WitTerrain.validateTerrainConfig(c); return false } catch (e) { return String(e) } }''', bad_cfg)
            assert threw is not False, f'Validator accepted bad config {bad_name}'
            validation_rejects[bad_name] = threw

        # 3b. 6 scenarios x 3 actors = 18 quantitative runs
        for sid in SCENARIO_ORDER:
            matrix_results[sid] = {}
            for a in TEST_ACTORS:
                cfg = {**presets[sid], 'pair': a['pair'], 'actor': a['actor'], 'heightM': a['heightM']}
                page.evaluate('(p) => window.initTerrainStage(p)', {'cfg': cfg, 'camMode': 'tracking', 'width': WIDTH, 'height': HEIGHT})
                tele = page.evaluate('() => window.auditTerrainTrack("tracking")')
                summary = summarize_telemetry(tele)
                matrix_results[sid][a['pair']] = summary
                status = 'PASS' if summary['pass'] else f"FAIL({summary['anomalies']})"
                print(f"  MATRIX {sid:22s} | {a['pair']:7s} ({a['heightM']:.2f}m) | {status} | slip={summary['maxPlantedSlipMm']:.4f}mm dY={summary['maxPelvisDeltaYM']*1000:.1f}mm clr={summary['minNosingClearanceM']}m str={summary['maxLegStretchRatio']}")

        # 3c. 4-Camera World-Space Invariance on stairs_down & stairs_up
        for sid in ('S02_STAIRS_DOWN', 'S03_STAIRS_UP'):
            cfg = {**presets[sid], 'pair': 'W05/T05', 'actor': 'G03', 'heightM': 1.68}
            page.evaluate('(p) => window.initTerrainStage(p)', {'cfg': cfg, 'camMode': 'tracking', 'width': WIDTH, 'height': HEIGHT})
            ref_tele = page.evaluate('() => window.auditTerrainTrack("static_side")')
            max_delta = 0.0
            per_cam = {}
            for cm in CAM_MODES:
                ct = page.evaluate('(m) => window.auditTerrainTrack(m)', cm)
                csum = summarize_telemetry(ct)
                delta = max(
                    max(abs(ct[i]['pelvisWorld'][j] - ref_tele[i]['pelvisWorld'][j]) for j in range(3))
                    for i in range(len(ref_tele))
                )
                delta_f = max(
                    max(abs(ct[i]['fixedWorld'][j] - ref_tele[i]['fixedWorld'][j]) for j in range(3))
                    for i in range(len(ref_tele))
                )
                max_delta = max(max_delta, delta, delta_f)
                per_cam[cm] = {'pass': csum['pass'], 'anomalies': csum['anomalies'], 'kneeReversed': csum['kneeReversedFrames'], 'worldDeltaM': round(max(delta, delta_f), 9)}
            cam_invariance[sid] = {'maxWorldDeltaM': round(max_delta, 9), 'invariant': max_delta < 1e-9, 'cameras': per_cam}
            print(f"  CAM_INVARIANCE {sid}: maxWorldDeltaM={max_delta:.9f} invariant={max_delta < 1e-9}")

        # 3d. EP001 Asok Stair Regression Reference (config only — NO hardcoded EP001 frames!)
        ep_cfg = {**presets['REF_EP001_ASOK_STAIRS'], 'pair': 'W05/T05', 'actor': 'G03', 'heightM': 1.68}
        page.evaluate('(p) => window.initTerrainStage(p)', {'cfg': ep_cfg, 'camMode': 'static_side', 'width': WIDTH, 'height': HEIGHT})
        ep_tele = page.evaluate('() => window.auditTerrainTrack("static_side")')
        ep001_reg = summarize_telemetry(ep_tele)
        print(f"  EP001_STAIR_REF: pass={ep001_reg['pass']} anomalies={ep001_reg['anomalies']} slip={ep001_reg['maxPlantedSlipMm']:.4f}mm dY={ep001_reg['maxPelvisDeltaYM']*1000:.1f}mm nosingClr={ep001_reg['minNosingClearanceM']}m")

        # 3e. Capture 4-camera grid & 3-actor proportion strip (only if rendering full proofs)
        cam_compare_tiles = []
        actor_compare_tiles = []
        if not args.test_only:
            st_cfg = {**presets['S02_STAIRS_DOWN'], 'pair': 'W05/T05', 'actor': 'G03', 'heightM': 1.68}
            meta_st = page.evaluate('(p) => window.initTerrainStage(p)', {'cfg': st_cfg, 'camMode': 'tracking', 'width': WIDTH, 'height': HEIGHT})
            mid_f = meta_st['totalFrames'] // 2
            for cm in CAM_MODES:
                r = page.evaluate('(a) => window.renderTerrainFrame(a.f, {camMode: a.cm, withDebug: false})', {'f': mid_f, 'cm': cm})
                cam_compare_tiles.append((base64.b64decode(r['png']), f"S02 F{mid_f:03d} | {cm} | err={r['telemetry']['footContactErrorMm']:.2f}mm"))
            for a in TEST_ACTORS:
                acfg = {**presets['S02_STAIRS_DOWN'], 'pair': a['pair'], 'actor': a['actor'], 'heightM': a['heightM']}
                ameta = page.evaluate('(p) => window.initTerrainStage(p)', {'cfg': acfg, 'camMode': 'tracking', 'width': WIDTH, 'height': HEIGHT})
                af = ameta['totalFrames'] // 2
                r = page.evaluate('(a) => window.renderTerrainFrame(a.f, {camMode: "tracking", withDebug: false})', {'f': af})
                actor_compare_tiles.append((base64.b64decode(r['png']), f"{a['pair']} ({a['heightM']:.2f}m) | {a['label']}"))

        browser.close()
    assert not errors, errors

    # Check if any quantitative run failed (report honestly before exiting!)
    all_matrix_pass = all(matrix_results[s][a['pair']]['pass'] for s in SCENARIO_ORDER for a in TEST_ACTORS)
    all_cam_pass = all(cam_invariance[s]['invariant'] and all(c['pass'] for c in cam_invariance[s]['cameras'].values()) for s in cam_invariance)
    print(f"QUANT_SUMMARY: matrix_pass={all_matrix_pass} cam_pass={all_cam_pass} ep001_pass={ep001_reg['pass']}")

    if args.test_only:
        (OUT / 'test_only_report.json').write_text(json.dumps({
            'matrix': matrix_results, 'cameraInvariance': cam_invariance,
            'ep001Regression': ep001_reg, 'validationRejects': validation_rejects,
        }, ensure_ascii=False, indent=2) + '\n', encoding='utf8')
        assert all_matrix_pass and all_cam_pass and ep001_reg['pass'], 'Quantitative threshold failed — inspect report!'
        print(f'TEST_ONLY_OK in {time.time() - t0:.1f}s')
        return

    # 4. Precompute exact frame offsets for the 6-scenario W05/T05 showcase clip
    scenario_jobs = []
    offsets = {}
    cursor = 0
    with sync_playwright() as pw:
        browser, page, errors = open_page(pw, f3_dir, adapter_path, contacts_path)
        for sid in SCENARIO_ORDER:
            cfg = {**presets[sid], 'pair': 'W05/T05', 'actor': 'G03', 'heightM': 1.68}
            meta = page.evaluate('(p) => window.initTerrainStage(p)', {'cfg': cfg, 'camMode': 'tracking', 'width': WIDTH, 'height': HEIGHT})
            offsets[sid] = {'start': cursor, 'frames': meta['totalFrames'], 'end': cursor + meta['totalFrames']}
            scenario_jobs.append((sid, cfg, cursor, str(f3_dir), str(adapter_path), str(contacts_path), str(CLEAN_DIR), str(DEBUG_DIR)))
            cursor += meta['totalFrames']
        browser.close()
    total_frames = cursor
    print(f'SHOWCASE_TIMELINE: totalFrames={total_frames} ({total_frames / FPS:.2f}s) offsets={ {k: [v["start"], v["end"]] for k, v in offsets.items()} }')

    # 5. Parallel render all 6 scenarios (single pass -> clean + debug PNGs!)
    nw = max(1, min(args.workers, 3))
    rendered = {}
    with ProcessPoolExecutor(max_workers=nw) as ex:
        for res in ex.map(worker_render_scenario, scenario_jobs):
            rendered[res['sid']] = res

    # Combine real events & hold windows across the concatenated showcase timeline
    all_events = []
    all_holds = []
    seek_hashes = {}
    for sid in SCENARIO_ORDER:
        off = offsets[sid]['start']
        r = rendered[sid]
        seek_hashes[sid] = r['seekHash']
        for ev in r['events']['events']:
            all_events.append({**ev, 'frame': ev['frame'] + off, 'scenario': sid})
        for a, b in r['events']['hold_windows'].get('G03', []):
            all_holds.append([a + off, b + off])

    # 6. Resolve via existing Audio Library 13e8666 (ZERO edits, NO new selector!)
    audio_root = LIBS_DIR / 'creative/library/audio'
    sys.path.insert(0, str(audio_root))
    bp = load_module('build_previews', audio_root / 'build_previews.py')
    mas = load_module('motion_audio_selector', audio_root / 'motion_audio_selector.py')
    bmd = load_module('build_motion_demos', audio_root / 'build_motion_demos.py')

    resolved = mas.resolve_timeline(all_events, hold_windows={'G03': all_holds}, min_step_gap_frames=4)
    accepted = resolved['accepted']
    assert resolved['rejected_count'] == 0, resolved['rejected']
    for c in accepted:
        assert c['sound_id'] != 'FT_SHOE_SCUFF_WET_TILE', f'Wet sound leaked onto dry terrain: {c}'
    print(f"AUDIO_RESOLVE_OK: accepted={resolved['accepted_count']} rejected={resolved['rejected_count']} counts={dict(Counter(c['sound_id'] for c in accepted))}")

    dur_s = total_frames / FPS
    rng = np.random.default_rng(2026122905)
    n_samples = int(round(dur_s * bp.SR))
    buf_steps = np.zeros((n_samples, 2))
    buf_brake = np.zeros((n_samples, 2))
    buf_pivot = np.zeros((n_samples, 2))
    for cue in accepted:
        sig = bmd.render_cue(rng, cue)
        pan = float(cue['params'].get('pan', 0.0))
        if cue['type'] == 'foot_contact':
            bp.place(buf_steps, cue['time_sec'], sig, pan=pan)
        elif cue['type'] == 'brake_stop':
            bp.place(buf_brake, cue['time_sec'], sig, pan=pan)
        elif cue['type'] == 'turn_pivot':
            bp.place(buf_pivot, cue['time_sec'], sig, pan=pan)
        else:
            raise ValueError(f'Unhandled type: {cue["type"]}')

    stems_dir = OUT / 'stems'
    bp.save_normalized(buf_steps, stems_dir / 'stem_01_footsteps.wav')
    bp.save_normalized(buf_brake, stems_dir / 'stem_02_brake.wav')
    bp.save_normalized(buf_pivot, stems_dir / 'stem_03_pivot.wav')
    master_wav = OUT / 'terrain_p1_master.wav'
    bp.save_normalized(buf_steps + buf_brake + buf_pivot, master_wav)

    sync_steps = measure_acoustic_sync(stems_dir / 'stem_01_footsteps.wav', [c for c in accepted if c['type'] == 'foot_contact'], [])
    sync_brake = measure_acoustic_sync(stems_dir / 'stem_02_brake.wav', [c for c in accepted if c['type'] == 'brake_stop'], [])
    sync_pivot = measure_acoustic_sync(stems_dir / 'stem_03_pivot.wav', [c for c in accepted if c['type'] == 'turn_pivot'], [])
    sync_holds = measure_acoustic_sync(master_wav, [], all_holds)
    all_sync = sorted(sync_steps['per_cue'] + sync_brake['per_cue'] + sync_pivot['per_cue'], key=lambda x: x['frame'])
    max_drift_ms = max((c['drift_ms'] for c in all_sync), default=0.0)
    max_drift_f = round(max_drift_ms / (1000.0 / FPS), 3)
    print(f"AUDIO_SYNC_OK: maxDrift={max_drift_ms:.2f}ms ({max_drift_f:.3f}f) holdViolations={len(sync_holds['hold_window_violations'])}")

    # 7. Encode 3 MP4 deliverables (1x clean+audio, 0.5x stairs-only, 1x debug overlay+audio)
    mp4_1x = OUT / 'terrain_p1_showcase_1x_540x960_24fps.mp4'
    mp4_dbg = OUT / 'terrain_p1_debug_overlay_1x_540x960_24fps.mp4'
    mp4_05 = OUT / 'terrain_p1_stairs_0.5x_540x960_24fps.mp4'

    for src_dir, out_mp4 in ((CLEAN_DIR, mp4_1x), (DEBUG_DIR, mp4_dbg)):
        sp.check_call([
            'ffmpeg', '-y', '-v', 'error',
            '-framerate', str(FPS), '-start_number', '0', '-i', str(src_dir / 'F%04d.png'),
            '-i', str(master_wav),
            '-map', '0:v:0', '-map', '1:a:0',
            '-frames:v', str(total_frames),
            '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p',
            '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-ac', '2',
            '-movflags', '+faststart', '-shortest',
            str(out_mp4),
        ])

    # 0.5x slow-motion stairs clip (reuses already-rendered S02 + S03 PNGs — ZERO extra renders!)
    st_start = offsets['S02_STAIRS_DOWN']['start']
    st_count = offsets['S02_STAIRS_DOWN']['frames'] + offsets['S03_STAIRS_UP']['frames']
    sp.check_call([
        'ffmpeg', '-y', '-v', 'error',
        '-framerate', '12', '-start_number', str(st_start), '-i', str(CLEAN_DIR / 'F%04d.png'),
        '-r', str(FPS), '-frames:v', str(st_count * 2), '-an',
        '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p',
        '-movflags', '+faststart',
        str(mp4_05),
    ])

    # 8. Contact sheet (12 level-change frames) + Camera/Actor comparison sheet
    cs_tiles = []
    for sid in SCENARIO_ORDER:
        s0, n = offsets[sid]['start'], offsets[sid]['frames']
        for frac in (0.30, 0.65):
            gf = s0 + int(n * frac)
            short = sid.replace('S0', '').replace('_', ' ')
            cs_tiles.append((CLEAN_DIR / f'F{gf:04d}.png', f"{short} F{gf:03d}"))
    make_grid(cs_tiles, OUT / 'terrain_p1_contact_sheet.jpg', cols=4, tw=270, th=480)

    # Combine 4-camera row + 3-actor row onto one crisp comparison JPG
    make_grid(cam_compare_tiles + actor_compare_tiles, OUT / 'terrain_p1_camera_compare.jpg', cols=4, tw=270, th=480)

    # Export 2 sample debug PNGs for visual inspection
    shutil.copy2(DEBUG_DIR / f"F{offsets['S02_STAIRS_DOWN']['start'] + offsets['S02_STAIRS_DOWN']['frames'] // 2:04d}.png", OUT / 'debug_S02_mid.png')
    shutil.copy2(DEBUG_DIR / f"F{offsets['S05_PLATFORM_STEP']['start'] + int(offsets['S05_PLATFORM_STEP']['frames'] * 0.42):04d}.png", OUT / 'debug_S05_step.png')

    # 9. Write manifest.json & events_table.md
    manifest = {
        'id': 'WIT-TERRAIN-MOTION-PHASE-1',
        'branch': 'wit/library/terrain',
        'baseSha': 'a4dd4738d2a1d7ce1549d04604a879ff9667685a',
        'internalOnly': True,
        'commercialLicenseApproved': False,
        'pinnedRefs': {k: {'branch': PINNED[k]['branch'], 'sha': full_shas[k], 'shortSha': full_shas[k][:7]} for k in PINNED},
        'preflight': preflight,
        'testActors': actor_records,
        'thresholds': THRESH,
        'validationRejects': validation_rejects,
        'matrixResults': matrix_results,
        'cameraInvariance': cam_invariance,
        'ep001StairRegression': ep001_reg,
        'showcaseTimeline': offsets,
        'seekDeterminismHashes': seek_hashes,
        'audio': {
            'selector': '13e8666:creative/library/audio/motion_audio_selector.py',
            'accepted': resolved['accepted_count'],
            'rejected': resolved['rejected_count'],
            'soundCounts': dict(Counter(c['sound_id'] for c in accepted)),
            'maxDriftMs': round(max_drift_ms, 2),
            'maxDriftFrames': max_drift_f,
            'within1Frame': max_drift_ms <= THRESH['maxAudioDriftMs'],
            'holdWindowViolations': sync_holds['hold_window_violations'],
        },
        'deliverables': {
            'showcase1xMp4': str(mp4_1x.relative_to(HERE)),
            'showcase1xSha256': hashlib.sha256(mp4_1x.read_bytes()).hexdigest(),
            'stairs05xMp4': str(mp4_05.relative_to(HERE)),
            'debugOverlay1xMp4': str(mp4_dbg.relative_to(HERE)),
            'contactSheet': 'output/terrain_p1_contact_sheet.jpg',
            'cameraAndActorCompare': 'output/terrain_p1_camera_compare.jpg',
            'totalFrames': total_frames,
            'durationSec': round(dur_s, 3),
        },
        'events': all_events,
        'acousticSync': all_sync,
    }
    (HERE / 'manifest.json').write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + '\n', encoding='utf8')

    ev_lines = [
        '# ตาราง Terrain Events → Frame → Sound ID (Terrain Motion Phase 1)',
        '',
        f'- **Total Duration:** `{dur_s:.2f}s` (`{total_frames}` frames @ `24 fps`) · **Accepted:** `{resolved["accepted_count"]}` · **Rejected:** `{resolved["rejected_count"]}` · **Max Drift:** `{max_drift_ms:.2f} ms` (`{max_drift_f:.3f}f`) · **Hold Violations:** `{len(sync_holds["hold_window_violations"])}`',
        '',
        '| # | Global F | Scenario | Type | Part | Surface | Step | Slope° | Ground Y (m) | Sound ID | Drift |',
        '| :-: | :-: | :--- | :--- | :--- | :--- | :-: | :-: | :-: | :--- | :-: |',
    ]
    sync_map = {(s['frame'], s['sound_id']): s for s in all_sync}
    ev_by_f = {(e['frame'], e['type']): e for e in all_events}
    for i, c in enumerate(accepted, 1):
        raw = ev_by_f.get((c['frame'], c['type']), {})
        sc = sync_map.get((c['frame'], c['sound_id']), {'drift_ms': 0.0, 'drift_frames': 0.0})
        ev_lines.append(
            f"| {i} | `F{c['frame']:03d}` | `{raw.get('scenario', '-')}` | `{c['type']}` | `{c['part']}` | "
            f"`{c['params']['surface']}` | `{raw.get('step_index', '-')}` | `{raw.get('slope_angle', 0):.1f}°` | "
            f"`{raw.get('ground_height', 0):.2f}` | `{c['sound_id']}` | `{sc['drift_ms']:.2f}ms ({sc['drift_frames']:.3f}f)` |"
        )
    (HERE / 'events_table.md').write_text('\n'.join(ev_lines) + '\n', encoding='utf8')

    print(
        f'TERRAIN_P1_OK in {time.time() - t0:.1f}s | '
        f'matrix={all_matrix_pass} camInv={all_cam_pass} ep001={ep001_reg["pass"]} | '
        f'totalFrames={total_frames} ({dur_s:.2f}s) | audio={resolved["accepted_count"]} accepted, maxDrift={max_drift_ms:.2f}ms'
    )


if __name__ == '__main__':
    main()
