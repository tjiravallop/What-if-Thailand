#!/usr/bin/env python3
"""Library Integration Pilot 01 (Hardened) Orchestrator — Connects all 5 Libraries Read-Only Across Branches.

Pinned Read-Only Refs:
  - Direction : fa1de89 (wit/library/direction)
  - Assets    : 6d97fc6 (wit/library/assets)
  - Motion    : 316b90b (wit/library/motion)
  - Camera    : 5390d9b (wit/library/camera)
  - Audio     : 13e8666 (wit/library/audio)

Writes ONLY inside creative/library/integration/ (gitignored output/ for intermediates & MP4)
and builds gitignored creative/pose_rig/output/f3-*.js when needed via creative/pose_rig/build.mjs.

Single-command usage (zero hardcoded user or worktree paths):
  bash creative/library/integration/run_pilot.sh --workers 2
  bash creative/library/integration/run_pilot.sh --preflight-only
  bash creative/library/integration/run_pilot.sh --smoke-frames 0,24,25,26,27,28,29,76,110,162,178,215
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
FRAMES_DIR = OUT / 'frames'
FLAGS = ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader']

PINNED = {
    'direction': {'sha': 'fa1de89', 'branch': 'wit/library/direction', 'subdir': 'creative/library/direction'},
    'assets':    {'sha': '6d97fc6', 'branch': 'wit/library/assets',    'subdir': 'creative/library/assets'},
    'motion':    {'sha': '316b90b', 'branch': 'wit/library/motion',    'subdir': 'creative/library/motion'},
    'camera':    {'sha': '5390d9b', 'branch': 'wit/library/camera',    'subdir': 'creative/library/camera'},
    'audio':     {'sha': '13e8666', 'branch': 'wit/library/audio',     'subdir': 'creative/library/audio'},
}
F3_REQUIRED = ('f3-rig.js', 'f3-wardrobe.js', 'f3-scenes.js')
FPS = 24
TOTAL_FRAMES = 216
WIDTH, HEIGHT = 540, 960


def _parse_ver_tuple(text: str) -> tuple[int, ...]:
    m = re.search(r'(\d+)\.(\d+)(?:\.(\d+))?', text)
    if not m:
        return (0, 0, 0)
    return tuple(int(x) for x in m.groups() if x is not None)


def _has_f3_files(d: Path) -> bool:
    return d.is_dir() and all((d / name).is_file() for name in F3_REQUIRED)


def resolve_f3_runtime(f3_dir_arg: str | None = None, auto_build: bool = True) -> tuple[Path, str, float]:
    """Resolve built F3 runtime JS files without hardcoded personal/worktree paths."""
    override = f3_dir_arg or os.getenv('WIT_F3_DIR')
    if override:
        p = Path(override).expanduser().resolve()
        if not _has_f3_files(p):
            raise FileNotFoundError(f'WIT_F3_DIR/--f3-dir missing {F3_REQUIRED}: {p}')
        return p, 'override', 0.0

    local = REPO / 'creative/pose_rig/output'
    if _has_f3_files(local):
        return local, 'existing_local', 0.0

    build_mjs = REPO / 'creative/pose_rig/build.mjs'
    if auto_build and build_mjs.is_file():
        t0 = time.time()
        sp.check_call(['node', str(build_mjs)], cwd=str(REPO))
        build_sec = round(time.time() - t0, 2)
        if not _has_f3_files(local):
            raise RuntimeError(f'build.mjs ran but {F3_REQUIRED} still missing in {local}')
        return local, 'auto_built_via_build_mjs', build_sec

    raise FileNotFoundError(
        f'Missing built F3 runtime {F3_REQUIRED} in {local}. '
        'Run `node creative/pose_rig/build.mjs` or pass --f3-dir / WIT_F3_DIR.'
    )


def resolve_browser_executable(pw) -> str:
    """Resolve Chromium/Chrome binary portably across CI, devbox, and local machines."""
    candidates = [
        os.getenv('CHROME'),
        os.getenv('CHROME_EXECUTABLE'),
        getattr(pw.chromium, 'executable_path', None),
        shutil.which('google-chrome'),
        shutil.which('chromium'),
        shutil.which('chromium-browser'),
    ]
    for c in candidates:
        if c and Path(c).is_file() and os.access(c, os.X_OK):
            return c
    raise FileNotFoundError(
        'No Chromium/Chrome executable found. Set CHROME=/path/to/chrome or run `playwright install chromium`.'
    )


def run_preflight(f3_dir_arg: str | None = None, auto_build_f3: bool = True) -> tuple[dict, Path, dict[str, str]]:
    """Verify all tools, Python packages, pinned refs, engine assets, browser binary, and F3 runtime."""
    checks: dict[str, dict] = {}
    errors: list[str] = []

    def check_cmd(name: str, cmd: list[str], min_ver: tuple[int, ...] | None = None):
        exe = shutil.which(cmd[0])
        if not exe:
            checks[name] = {'ok': False, 'error': f'{cmd[0]} not found on PATH'}
            errors.append(f'{name}: missing {cmd[0]}')
            return
        try:
            out = sp.check_output(cmd, text=True, stderr=sp.STDOUT).strip().splitlines()[0]
            ver = _parse_ver_tuple(out)
            ok = True if min_ver is None else ver >= min_ver
            checks[name] = {'ok': ok, 'version': out, 'path': exe}
            if not ok:
                errors.append(f'{name}: version {ver} < required {min_ver} ({out})')
        except Exception as exc:
            checks[name] = {'ok': False, 'error': str(exc)}
            errors.append(f'{name}: {exc}')

    # Python version + packages
    py_ok = sys.version_info >= (3, 10)
    checks['python'] = {'ok': py_ok, 'version': platform.python_version(), 'executable': sys.executable}
    if not py_ok:
        errors.append(f'python: {platform.python_version()} < 3.10')

    py_pkgs = {}
    for mod_name in ('numpy', 'scipy', 'PIL', 'playwright'):
        try:
            mod = __import__(mod_name)
            ver = getattr(mod, '__version__', None)
            if mod_name == 'playwright' and not ver:
                import importlib.metadata as imd
                ver = imd.version('playwright')
            py_pkgs[mod_name] = {'ok': True, 'version': str(ver)}
        except Exception as exc:
            py_pkgs[mod_name] = {'ok': False, 'error': str(exc)}
            errors.append(f'python_pkg:{mod_name}: {exc}')
    checks['pythonPackages'] = py_pkgs

    check_cmd('git', ['git', '--version'], (2, 34))
    check_cmd('node', ['node', '--version'], (18, 0))
    check_cmd('ffmpeg', ['ffmpeg', '-version'], (5, 0))
    check_cmd('ffprobe', ['ffprobe', '-version'], (5, 0))

    # Pinned 5-library SHAs resolvable in local git object store
    full_shas: dict[str, str] = {}
    sha_ok = True
    sha_detail: dict[str, str] = {}
    for name, info in PINNED.items():
        try:
            full = sp.check_output(
                ['git', 'rev-parse', '--verify', f'{info["sha"]}^{{commit}}'],
                cwd=str(REPO), text=True, stderr=sp.STDOUT,
            ).strip()
            full_shas[name] = full
            sha_detail[name] = full[:7]
        except Exception as exc:
            sha_ok = False
            sha_detail[name] = f'MISSING ({exc})'
            errors.append(f'git_ref:{name}@{info["sha"]}: not available locally; fetch {info["branch"]}')
    checks['pinnedRefs'] = {'ok': sha_ok, 'refs': sha_detail}

    # Read-only engine files (never copied)
    eng_files = {
        'three.min.js': REPO / '.agents/skills/wit-production/scripts/vendor/three.min.js',
        'camera_rig.js': REPO / '.agents/skills/wit-stage-onescene/engine/camera_rig.js',
    }
    eng_ok = all(p.is_file() for p in eng_files.values())
    checks['readonlyEngine'] = {
        'ok': eng_ok,
        'files': {k: {'exists': p.is_file(), 'relPath': str(p.relative_to(REPO))} for k, p in eng_files.items()},
    }
    if not eng_ok:
        errors.append('readonlyEngine: missing three.min.js or camera_rig.js')

    # Browser executable via Playwright
    browser_exe = ''
    if py_pkgs.get('playwright', {}).get('ok'):
        try:
            from playwright.sync_api import sync_playwright
            with sync_playwright() as pw:
                browser_exe = resolve_browser_executable(pw)
            checks['browser'] = {'ok': True, 'executable': browser_exe}
        except Exception as exc:
            checks['browser'] = {'ok': False, 'error': str(exc)}
            errors.append(f'browser: {exc}')
    else:
        checks['browser'] = {'ok': False, 'error': 'playwright missing'}

    # F3 runtime resolution / build
    f3_dir = Path()
    if checks['node']['ok']:
        try:
            f3_dir, f3_mode, f3_build_sec = resolve_f3_runtime(f3_dir_arg, auto_build=auto_build_f3)
            f3_rel = str(f3_dir.relative_to(REPO)) if f3_dir.is_relative_to(REPO) else str(f3_dir)
            checks['f3Runtime'] = {
                'ok': True,
                'mode': f3_mode,
                'buildSec': f3_build_sec,
                'dir': f3_rel,
                'files': list(F3_REQUIRED),
            }
        except Exception as exc:
            checks['f3Runtime'] = {'ok': False, 'error': str(exc)}
            errors.append(f'f3Runtime: {exc}')
    else:
        checks['f3Runtime'] = {'ok': False, 'error': 'node missing'}

    report = {
        'ok': len(errors) == 0,
        'platform': platform.platform(),
        'checks': checks,
        'errors': errors,
    }
    print('PREFLIGHT_REPORT=' + json.dumps(report, ensure_ascii=False))
    if errors:
        print('PREFLIGHT_FAILED:', ' | '.join(errors), file=sys.stderr)
        sys.exit(2)
    print(f"PREFLIGHT_OK: f3={checks['f3Runtime']['mode']} ({checks['f3Runtime']['buildSec']}s) browser={Path(browser_exe).name}")
    return report, f3_dir, full_shas


def extract_readonly_libs(full_shas: dict[str, str]) -> None:
    if LIBS_DIR.exists():
        shutil.rmtree(LIBS_DIR)
    LIBS_DIR.mkdir(parents=True, exist_ok=True)
    for name, info in PINNED.items():
        full = full_shas[name]
        raw_tar = sp.check_output(['git', 'archive', '--format=tar', full, info['subdir']], cwd=str(REPO))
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
    exe = resolve_browser_executable(pw)
    browser = pw.chromium.launch(args=['--disable-gpu', *FLAGS], executable_path=exe)
    page = browser.new_page()
    errors: list[str] = []
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.on('console', lambda m: errors.append(m.text) if m.type == 'error' else None)
    page.route('**/*', lambda r: r.abort())
    page.add_script_tag(path=str(REPO / '.agents/skills/wit-production/scripts/vendor/three.min.js'))
    for name in ('rig', 'wardrobe', 'scenes'):
        page.add_script_tag(path=str(f3_dir / f'f3-{name}.js'))
    page.add_script_tag(path=str(REPO / '.agents/skills/wit-stage-onescene/engine/camera_rig.js'))
    page.add_script_tag(path=str(adapter_path))
    # Load CommonJS contacts.cjs cleanly via ephemeral module/exports shim
    page.evaluate('window.module = {exports: {}}; window.exports = window.module.exports;')
    page.add_script_tag(path=str(contacts_path))
    page.evaluate('window.WitMotionContacts = window.module.exports; delete window.module; delete window.exports;')
    page.add_script_tag(path=str(HERE / 'pilot_stage.js'))
    return browser, page, errors


def worker_render(args):
    frames, frames_dir, f3_dir_str, adapter_str, contacts_str = args
    from playwright.sync_api import sync_playwright
    fdir = Path(frames_dir)
    audits = []
    with sync_playwright() as pw:
        browser, page, errors = open_page(pw, Path(f3_dir_str), Path(adapter_str), Path(contacts_str))
        page.evaluate('window.initIntegrationPilotStage({width: 540, height: 960, heightM: 1.68, pair: "W05/T05"})')
        for f in frames:
            res = page.evaluate(f'window.renderFrame({f})')
            (fdir / f'F{f:04d}.png').write_bytes(base64.b64decode(res['png']))
            audits.append(res['audit'])
        browser.close()
    if errors:
        raise RuntimeError('Browser errors: ' + ' | '.join(errors[:5]))
    return audits


def make_contact_sheet(probe_frames, audits_by_f, out_path, cols=4, tw=270, th=480):
    from PIL import Image, ImageDraw, ImageFont
    rows = (len(probe_frames) + cols - 1) // cols
    pad, bar = 10, 32
    sheet = Image.new('RGB', (cols * (tw + pad) + pad, rows * (th + bar + pad) + pad), (12, 22, 32))
    draw = ImageDraw.Draw(sheet)
    try:
        font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 11)
    except Exception:
        font = ImageFont.load_default()
    for i, f in enumerate(probe_frames):
        r, c = divmod(i, cols)
        x, y = pad + c * (tw + pad), pad + r * (th + bar + pad)
        im = Image.open(FRAMES_DIR / f'F{f:04d}.png').convert('RGB').resize((tw, th), Image.Resampling.LANCZOS)
        sheet.paste(im, (x, y))
        a = audits_by_f[f]
        draw.rectangle([x, y + th, x + tw, y + th + bar], fill=(20, 34, 48))
        short_m = a['motionId'].replace('f3.', '')
        draw.text((x + 6, y + th + 9), f"F{f:03d} {short_m} | {a['camId']} | {a['plantedSlipMm']:.2f}mm", fill=(238, 244, 248), font=font)
    sheet.save(out_path, quality=92)


def make_seam_strip(frames, audits_by_f, out_path, tw=216, th=384):
    from PIL import Image, ImageDraw, ImageFont
    pad, bar = 8, 34
    n = len(frames)
    strip = Image.new('RGB', (n * (tw + pad) + pad, th + bar + 2 * pad), (12, 22, 32))
    draw = ImageDraw.Draw(strip)
    try:
        font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 11)
    except Exception:
        font = ImageFont.load_default()
    for i, f in enumerate(frames):
        x, y = pad + i * (tw + pad), pad
        im = Image.open(FRAMES_DIR / f'F{f:04d}.png').convert('RGB').resize((tw, th), Image.Resampling.LANCZOS)
        strip.paste(im, (x, y))
        a = audits_by_f[f]
        draw.rectangle([x, y + th, x + tw, y + th + bar], fill=(20, 34, 48))
        ok_tag = 'FINITE' if a.get('jointsFinite') else 'BAD'
        draw.text((x + 6, y + th + 9), f"F{f:03d} {ok_tag} | x={a['hipX']:.2f}m", fill=(160, 240, 180) if a.get('jointsFinite') else (255, 110, 110), font=font)
    strip.save(out_path, quality=92)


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
            drift_ms = 999.0
            onset_s = t0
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

    hold_violations = []
    for a, b in hold_windows:
        tail_guard_s = 0.26
        check_start_s = a / FPS + tail_guard_s
        check_end_s = b / FPS
        if check_end_s <= check_start_s:
            continue
        seg = np.abs(mono[int(check_start_s * sr):int(check_end_s * sr)])
        peak_db = float(20.0 * np.log10(max(1e-9, float(np.max(seg))))) if len(seg) else -180.0
        if peak_db > -50.0:
            hold_violations.append({'window': [a, b], 'peak_dbfs': round(peak_db, 2)})

    return {
        'sample_rate_hz': int(sr),
        'max_drift_ms': round(max_drift_ms, 2),
        'max_drift_frames': round(max_drift_ms / (1000.0 / FPS), 3),
        'within_1_frame': max_drift_ms <= (1000.0 / FPS),
        'hold_window_violations': hold_violations,
        'per_cue': per_cue,
    }


def run_audio_regression_probes(mas, real_events: list[dict], real_holds: dict) -> dict:
    import copy
    # Probe A: Hold window + same-type <4f duplicate
    p_a = mas.resolve_timeline([
        {'frame': 10, 'actor': 'G03', 'type': 'foot_contact', 'surface': 'landing_tile', 'speed_mps': 1.1},
        {'frame': 40, 'actor': 'G03', 'type': 'foot_contact', 'surface': 'landing_tile', 'speed_mps': 1.2},
        {'frame': 42, 'actor': 'G03', 'type': 'foot_contact', 'surface': 'landing_tile', 'speed_mps': 1.2},
    ], hold_windows={'G03': [[0, 24]]}, min_step_gap_frames=4)
    assert p_a['accepted_count'] == 1 and p_a['rejected_count'] == 2, p_a

    # Probe B: Cross-type anti-duplication (turn_pivot priority 0 beats scuff/foot_contact within <4f)
    p_b = mas.resolve_timeline([
        {'frame': 162, 'actor': 'G03', 'type': 'turn_pivot', 'surface': 'landing_tile', 'speed_mps': 0.78, 'foot': 'R', 'part': 'R.toe', 'motion': 'f3.turn'},
        {'frame': 163, 'actor': 'G03', 'type': 'foot_contact', 'surface': 'landing_tile', 'speed_mps': 0.8},
        {'frame': 164, 'actor': 'G03', 'type': 'scuff', 'surface': 'landing_tile', 'speed_mps': 0.8},
    ], hold_windows={'G03': [[0, 24]]}, min_step_gap_frames=4)
    assert p_b['accepted_count'] == 1 and p_b['accepted'][0]['type'] == 'turn_pivot' and p_b['rejected_count'] == 2, p_b

    # Probe C: Shifted turn_pivot F162 -> F197 (proves zero hardcoded frames)
    shifted = copy.deepcopy(real_events)
    for ev in shifted:
        if ev['type'] == 'turn_pivot':
            ev['frame'] = 197
    p_c_open = mas.resolve_timeline(shifted, hold_windows={'G03': [[0, 24]]}, min_step_gap_frames=4)
    piv_open = [c for c in p_c_open['accepted'] if c['type'] == 'turn_pivot']
    assert len(piv_open) == 1 and piv_open[0]['frame'] == 197, p_c_open
    p_c_held = mas.resolve_timeline(shifted, hold_windows=real_holds, min_step_gap_frames=4)
    assert p_c_held['rejected_count'] == 1 and 'BLOCKED_IN_HOLD_WINDOW' in p_c_held['rejected'][0]['reason'], p_c_held

    # Probe D: Dry vs Wet surface token guard (train_floor must NOT match "rain"!)
    for dry_surf in ('landing_tile', 'train_floor', 'concrete_stairs', 'street_asphalt'):
        sid, params = mas.select_sound({'frame': 50, 'actor': 'G03', 'type': 'turn_pivot', 'surface': dry_surf, 'speed_mps': 0.8})
        assert sid != 'FT_SHOE_SCUFF_WET_TILE' and params['wet_surface'] is False, (dry_surf, sid, params)
    wet_sid, wet_params = mas.select_sound({'frame': 50, 'actor': 'G03', 'type': 'turn_pivot', 'surface': 'wet_tile', 'speed_mps': 0.8})
    assert wet_sid == 'FT_SHOE_SCUFF_WET_TILE' and wet_params['wet_surface'] is True, (wet_sid, wet_params)

    return {
        'probeA_holdAndSameTypeDup': True,
        'probeB_crossTypeAntiDup': True,
        'probeC_shiftedF197NoHardcode': True,
        'probeD_dryVsWetTokenGuard': True,
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--workers', type=int, default=2)
    ap.add_argument('--f3-dir', type=str, default=None)
    ap.add_argument('--no-build-f3', action='store_true')
    ap.add_argument('--preflight-only', action='store_true')
    ap.add_argument('--skip-render', action='store_true')
    ap.add_argument('--smoke-frames', type=str, default=None, help='Comma-separated frames for targeted smoke test')
    args = ap.parse_args()

    t0 = time.time()
    OUT.mkdir(parents=True, exist_ok=True)
    FRAMES_DIR.mkdir(parents=True, exist_ok=True)

    # 1. Preflight (tools, versions, pinned SHAs, browser, read-only Engine, F3 runtime)
    preflight, f3_dir, full_shas = run_preflight(args.f3_dir, auto_build_f3=not args.no_build_f3)
    if args.preflight_only:
        return

    import numpy as np
    from PIL import Image
    from playwright.sync_api import sync_playwright

    # 2. Extract all 5 pinned library branches read-only
    extract_readonly_libs(full_shas)
    adapter_path = LIBS_DIR / 'creative/library/motion/adapter.js'
    contacts_path = LIBS_DIR / 'creative/library/motion/contacts.cjs'
    print('READONLY_LIBS_OK:', json.dumps({k: v[:7] for k, v in full_shas.items()}))

    # 3. Asset Library Lookup + Hardened Cast Collision Guard + Rights Check (6d97fc6 — INT-GAP-03)
    assets_root = LIBS_DIR / 'creative/library/assets'
    asset_mod = load_module('wit_assets_lib', assets_root / 'library.py')
    w05_record = asset_mod.ROWS_BY_ID['actor:W05/T05']
    assert w05_record['status'] == 'READY', f"Unexpected W05/T05 status: {w05_record['status']}"
    assert w05_record['rights'] == 'VERIFY_BEFORE_RELEASE', f"Unexpected rights: {w05_record['rights']}"

    cast_check = asset_mod.check_cast_selection('W05/T05', role='G03', episode='EP001')
    assert cast_check['verdict'] == 'BLOCK', cast_check
    assert cast_check['sameEpisodeCollision'] is False, cast_check
    assert cast_check['crossEpisodeReservation'] is True, cast_check
    assert cast_check['internalOnly'] is True and cast_check['castCsvModified'] is False, cast_check
    yum_finding = next(f for f in cast_check['findings'] if f['ruleId'] == 'CAST-01' and f['conflictingActor'] == 'YUM')
    assert yum_finding['collisionScope'] == 'CROSS_EPISODE_RESERVATION', yum_finding
    assert 'EP001' not in yum_finding['conflictingActorEpisodes'], yum_finding
    assert yum_finding['sameEpisodeOverlap'] == [], yum_finding

    ep027_check = asset_mod.check_cast_selection('W05/T05', role='YUM', episode='EP027')
    assert ep027_check['verdict'] == 'BLOCK' and ep027_check['sameEpisodeCollision'] is True, ep027_check
    assert any(f.get('sameEpisodeOverlap') == ['EP027'] for f in ep027_check['findings']), ep027_check
    print(
        f"ASSET_CHECK_OK: {w05_record['id']} rights={w05_record['rights']} "
        f"cast_verdict={cast_check['verdict']} sameEp={cast_check['sameEpisodeCollision']} "
        f"crossEp={cast_check['crossEpisodeReservation']} ep027SameEp={ep027_check['sameEpisodeCollision']}"
    )

    # 4. Validate selected Direction (fa1de89), Camera (5390d9b), Motion (316b90b) IDs
    dir_cat = json.loads((LIBS_DIR / 'creative/library/direction/catalog.json').read_text(encoding='utf8'))
    dir_ids_all = {p['id'] for c in dir_cat['categories'] for p in c['patterns']}
    selected_dirs = ['DIR-CH-01', 'DIR-RX-03', 'DIR-ST-02', 'DIR-CT-01']
    for did in selected_dirs:
        assert did in dir_ids_all, f'Missing DIR ID: {did}'

    cam_cat = json.loads((LIBS_DIR / 'creative/library/camera/cameras.json').read_text(encoding='utf8'))
    cam_ids_all = {p['id'] for p in cam_cat['presets']}
    selected_cams = ['CAM-MV-03', 'CAM-AC-01', 'CAM-MV-01', 'CAM-FR-02']
    for cid in selected_cams:
        assert cid in cam_ids_all, f'Missing CAM ID: {cid}'

    mot_cat = json.loads((LIBS_DIR / 'creative/library/motion/motions.json').read_text(encoding='utf8'))
    mot_ids_all = {m['id'] for m in mot_cat['motions']}
    selected_mots = ['f3.walk', 'f3.run', 'f3.brake', 'f3.turn']
    for mid in selected_mots:
        assert mid in mot_ids_all, f'Missing Motion ID: {mid}'

    # 5. Motion Hardening verification + Real Event Extraction + Seek Determinism (316b90b)
    with sync_playwright() as pw:
        browser, page, errors = open_page(pw, f3_dir, adapter_path, contacts_path)
        stage_info = page.evaluate('window.initIntegrationPilotStage({width: 540, height: 960, heightM: 1.68, pair: "W05/T05"})')
        motion_hardening = page.evaluate('window.verifyMotionHardening()')
        raw_motion = page.evaluate('window.extractPilotEvents()')

        def sha(fr):
            return hashlib.sha256(base64.b64decode(page.evaluate(f'window.renderFrame({fr})')['png'])).hexdigest()[:12]
        h50a = sha(50); sha(195); h50b = sha(50)
        h155a = sha(155); sha(10); h155b = sha(155)
        browser.close()
    assert not errors, errors
    assert motion_hardening['f24To29Finite'] and motion_hardening['f24To29NaNCount'] == 0, motion_hardening
    assert motion_hardening['matchesExplicitWalkTravel'] and motion_hardening['rejectsNaNCycleTravel'], motion_hardening
    assert h50a == h50b and h155a == h155b, f'Seek nondeterminism: {h50a}/{h50b}, {h155a}/{h155b}'
    print(
        f"MOTION_HARDENING_OK: f24To29NaN={motion_hardening['f24To29NaNCount']} "
        f"explicitMatch={motion_hardening['matchesExplicitWalkTravel']} "
        f"rejectsNaN={motion_hardening['rejectsNaNCycleTravel']} "
        f"locked={motion_hardening['lockedFramesCount']} maxSlip={motion_hardening['maxLockedSlipMm']:.6f}mm"
    )
    print(f'STAGE_AND_SEEK_OK: span={stage_info["spanM"]}m xRange={stage_info["xRangeM"]} events={len(raw_motion["events"])} seek=({h50a},{h155a})')

    # 6. Audio Library Integration (13e8666 — INT-GAP-04) — NO old 32 events copied!
    audio_root = LIBS_DIR / 'creative/library/audio'
    sys.path.insert(0, str(audio_root))
    bp = load_module('build_previews', audio_root / 'build_previews.py')
    mas = load_module('motion_audio_selector', audio_root / 'motion_audio_selector.py')
    bmd = load_module('build_motion_demos', audio_root / 'build_motion_demos.py')

    audio_probes = run_audio_regression_probes(mas, raw_motion['events'], raw_motion['hold_windows'])
    resolved = mas.resolve_timeline(raw_motion['events'], hold_windows=raw_motion['hold_windows'], min_step_gap_frames=4)
    accepted_cues = resolved['accepted']
    assert resolved['accepted_count'] == 11 and resolved['rejected_count'] == 0, resolved
    assert resolved['internalOnly'] is True and resolved['commercial_license_approved'] is False, resolved
    pivots = [c for c in accepted_cues if c['type'] == 'turn_pivot']
    assert len(pivots) == 1, pivots
    p162 = pivots[0]
    assert p162['frame'] == 162 and p162['foot'] == 'R' and p162['part'] == 'R.toe' and p162['motion'] == 'f3.turn', p162
    assert p162['sound_id'] == 'FT_LANDING_TILE_RUBBER', p162
    assert p162['params']['articulation'] == 'turn_pivot' and p162['params']['wet_surface'] is False, p162
    print(
        f"AUDIO_RESOLVE_OK: accepted={resolved['accepted_count']} rejected={resolved['rejected_count']} "
        f"mode={resolved['hold_windows_mode']} pivot_f162={p162['sound_id']} (dry, w={p162['params']['weight']})"
    )

    # Synthesize 4 stems + master WAV (-14 LUFS, 48kHz stereo)
    dur_s = TOTAL_FRAMES / FPS
    rng = np.random.default_rng(2026122902)
    n_samples = int(round(dur_s * bp.SR))
    buf_steps = np.zeros((n_samples, 2))
    buf_brake = np.zeros((n_samples, 2))
    buf_cloth = np.zeros((n_samples, 2))
    buf_pivot = np.zeros((n_samples, 2))
    cloth_follow_events = []

    for cue in accepted_cues:
        sig = bmd.render_cue(rng, cue)
        pan = float(cue['params'].get('pan', 0.0))
        if cue['type'] == 'foot_contact':
            bp.place(buf_steps, cue['time_sec'], sig, pan=pan)
        elif cue['type'] == 'brake_stop':
            bp.place(buf_brake, cue['time_sec'], sig, pan=pan)
            cloth_cue = {
                'frame': cue['frame'] + 1,
                'time_sec': round((cue['frame'] + 1) / FPS, 3),
                'sound_id': 'FL_CLOTH_MOVEMENT_RUSTLE',
                'params': {'dur_s': 0.22, 'amp': 0.16, 'pan': pan},
            }
            bp.place(buf_cloth, cloth_cue['time_sec'], bmd.render_cue(rng, cloth_cue), pan=pan)
            cloth_follow_events.append(cloth_cue)
        elif cue['type'] == 'turn_pivot':
            bp.place(buf_pivot, cue['time_sec'], sig, pan=pan)
        else:
            raise ValueError(f"Unhandled event type in Pilot 01: {cue['type']}")

    stems_dir = OUT / 'stems'
    st1 = bp.save_normalized(buf_steps, stems_dir / 'stem_01_footsteps.wav')
    st2 = bp.save_normalized(buf_brake, stems_dir / 'stem_02_brake_impact.wav')
    st3 = bp.save_normalized(buf_cloth, stems_dir / 'stem_03_cloth_follow.wav')
    st4 = bp.save_normalized(buf_pivot, stems_dir / 'stem_04_turn_pivot.wav')
    master_wav = OUT / 'pilot01_master.wav'
    master_info = bp.save_normalized(buf_steps + buf_brake + buf_cloth + buf_pivot, master_wav)

    # Acoustic sync drift per stem + hold-window silence on master WAV
    sync_steps = measure_acoustic_sync(stems_dir / 'stem_01_footsteps.wav', [c for c in accepted_cues if c['type'] == 'foot_contact'], [])
    sync_brake = measure_acoustic_sync(stems_dir / 'stem_02_brake_impact.wav', [c for c in accepted_cues if c['type'] == 'brake_stop'], [])
    sync_pivot = measure_acoustic_sync(stems_dir / 'stem_04_turn_pivot.wav', [c for c in accepted_cues if c['type'] == 'turn_pivot'], [])
    sync_holds = measure_acoustic_sync(master_wav, [], raw_motion['hold_windows']['G03'])
    all_per_cue = sorted(sync_steps['per_cue'] + sync_brake['per_cue'] + sync_pivot['per_cue'], key=lambda x: x['frame'])
    max_drift_ms = max((c['drift_ms'] for c in all_per_cue), default=0.0)
    max_drift_frames = round(max_drift_ms / (1000.0 / FPS), 3)
    assert max_drift_ms <= (1000.0 / FPS), f'Audio drift > 1f: {max_drift_ms}ms ({max_drift_frames}f)'
    assert len(sync_holds['hold_window_violations']) == 0, sync_holds['hold_window_violations']
    print(f"AUDIO_SYNC_OK: maxDrift={max_drift_ms:.2f}ms ({max_drift_frames:.3f}f) holdViolations={len(sync_holds['hold_window_violations'])}")

    # Mode selection: skip-render / smoke-frames / full 216-frame render
    if args.skip_render:
        print(f'SKIP_RENDER_OK in {time.time() - t0:.1f}s | seek=({h50a},{h155a})')
        return

    smoke_mode = args.smoke_frames is not None
    if smoke_mode:
        target_frames = sorted({int(x.strip()) for x in args.smoke_frames.split(',') if x.strip()})
        for f in target_frames:
            if not (0 <= f < TOTAL_FRAMES):
                raise ValueError(f'Smoke frame out of range [0, {TOTAL_FRAMES}): {f}')
    else:
        target_frames = list(range(TOTAL_FRAMES))

    nw = max(1, min(args.workers, 4, len(target_frames)))
    chunks = [target_frames[i::nw] for i in range(nw)]
    audits = []
    with ProcessPoolExecutor(max_workers=nw) as ex:
        for res in ex.map(
            worker_render,
            [(ch, str(FRAMES_DIR), str(f3_dir), str(adapter_path), str(contacts_path)) for ch in chunks],
        ):
            audits.extend(res)
    audits.sort(key=lambda a: a['frame'])
    audits_by_f = {a['frame']: a for a in audits}

    clipped = [a['frame'] for a in audits if a['clip']['clipped']]
    min_clear = min(a['clip']['minClearanceM'] for a in audits)
    max_slip_mm = max(a['plantedSlipMm'] for a in audits)
    out_of_frame = [a['frame'] for a in audits if not a['actorInFrame']]
    assert not clipped, f'Camera clipped frames: {clipped}'
    assert not out_of_frame, f'Actor out of frame: {out_of_frame}'
    assert max_slip_mm < 0.01, f'Planted foot slip too high: {max_slip_mm}mm'

    if smoke_mode:
        strip_frames = [f for f in (24, 25, 26, 27, 28, 29) if f in audits_by_f]
        if strip_frames:
            make_seam_strip(strip_frames, audits_by_f, OUT / 'smoke_F024_029_strip.jpg')
        smoke_report = {
            'mode': 'smoke',
            'framesRendered': target_frames,
            'seekDeterminismHashes': {'F050': h50a, 'F155': h155a},
            'f3Runtime': preflight['checks']['f3Runtime'],
            'motionHardening': motion_hardening,
            'castVerdict': cast_check['verdict'],
            'sameEpisodeCollision': cast_check['sameEpisodeCollision'],
            'crossEpisodeReservation': cast_check['crossEpisodeReservation'],
            'audioAccepted': resolved['accepted_count'],
            'pivotF162SoundId': p162['sound_id'],
            'audioMaxSyncDriftMs': round(max_drift_ms, 2),
            'audioMaxSyncDriftFrames': max_drift_frames,
            'holdWindowViolations': sync_holds['hold_window_violations'],
            'clippedFrames': clipped,
            'actorOutOfFrame': out_of_frame,
            'maxPlantedSlipMm': round(max_slip_mm, 6),
            'elapsedSec': round(time.time() - t0, 1),
        }
        (OUT / 'smoke_report.json').write_text(json.dumps(smoke_report, ensure_ascii=False, indent=2) + '\n', encoding='utf8')
        print(f'SMOKE_OK in {time.time() - t0:.1f}s | frames={len(target_frames)} | seek=({h50a},{h155a}) | slip={max_slip_mm:.6f}mm | maxDrift={max_drift_ms:.2f}ms')
        return

    # 7. Mux final MP4 (540x960, 24fps, 9.00s, H.264 + AAC 48kHz stereo)
    mp4_path = OUT / 'pilot01_5lib_integration_540x960_24fps.mp4'
    sp.check_call([
        'ffmpeg', '-y', '-v', 'error',
        '-framerate', str(FPS), '-start_number', '0', '-i', str(FRAMES_DIR / 'F%04d.png'),
        '-i', str(master_wav),
        '-map', '0:v:0', '-map', '1:a:0',
        '-frames:v', str(TOTAL_FRAMES),
        '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p',
        '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-ac', '2',
        '-movflags', '+faststart', '-shortest',
        str(mp4_path),
    ])
    mp4_sha = hashlib.sha256(mp4_path.read_bytes()).hexdigest()

    # 8. Contact sheet, F024-029 blend strip & key seam frames
    probe_frames = [0, 24, 42, 60, 76, 88, 100, 110, 126, 142, 162, 196]
    make_contact_sheet(probe_frames, audits_by_f, OUT / 'pilot01_contact_sheet.jpg', cols=4, tw=270, th=480)
    make_seam_strip([24, 25, 26, 27, 28, 29], audits_by_f, OUT / 'seam_F024_029_strip.jpg')
    for f in (24, 76, 110, 162, 178):
        Image.open(FRAMES_DIR / f'F{f:04d}.png').save(OUT / f'seam_F{f:03d}.png')

    max_hip_dx = max(abs(audits[i]['hipX'] - audits[i - 1]['hipX']) for i in range(1, len(audits)))
    manifest = {
        'pilotId': 'WIT-LIBRARY-INTEGRATION-PILOT-01-HARDENING',
        'branch': 'wit/library/integration-pilot',
        'baseSha': '34454611e939697471028319316fea24394e624b',
        'baselinePilotSha': '3be0a46505d26eae995aba6c48b90a5e48fb4388',
        'internalOnly': True,
        'commercialLicenseApproved': False,
        'libraries': {
            name: {'branch': PINNED[name]['branch'], 'sha': full_shas[name], 'shortSha': full_shas[name][:7]}
            for name in PINNED
        },
        'preflight': preflight,
        'selectedIds': {
            'direction': selected_dirs,
            'assets': {
                'actorId': w05_record['id'],
                'role': 'G03',
                'pair': 'W05/T05',
                'status': w05_record['status'],
                'rights': w05_record['rights'],
                'heightM': w05_record['size']['G03HeightM'],
                'castCollisionGuard': cast_check,
                'ep027SameEpisodeProbe': {
                    'verdict': ep027_check['verdict'],
                    'sameEpisodeCollision': ep027_check['sameEpisodeCollision'],
                    'crossEpisodeReservation': ep027_check['crossEpisodeReservation'],
                },
            },
            'motion': {
                'ids': selected_mots + ['f3.idleBreath'],
                'adapter': '316b90b:creative/library/motion/adapter.js (WitMotion.compile + projectMaster + native W05 hem)',
                'contacts': '316b90b:creative/library/motion/contacts.cjs (WitMotionContacts.collect, direct turn_pivot)',
                'timeline': [
                    {'frames': [0, 24],   'motion': 'f3.idleBreath', 'cam': 'CAM-MV-03', 'dir': 'DIR-CT-01'},
                    {'frames': [24, 76],  'motion': 'f3.walk',       'cycles': 2, 'blend': 6, 'cam': 'CAM-MV-03', 'dir': 'DIR-CH-01'},
                    {'frames': [76, 110], 'motion': 'f3.run',        'cycles': 2, 'blend': 8, 'cam': 'CAM-AC-01', 'dir': 'DIR-CH-01'},
                    {'frames': [110, 142], 'motion': 'f3.brake',     'cycles': 1, 'blend': 8, 'cam': 'CAM-MV-01', 'dir': 'DIR-RX-03'},
                    {'frames': [142, 178], 'motion': 'f3.turn',      'cycles': 1, 'blend': 8, 'cam': 'CAM-MV-01', 'dir': 'DIR-RX-03'},
                    {'frames': [178, 216], 'motion': 'f3.idleBreath', 'cycles': 1, 'blend': 6, 'cam': 'CAM-FR-02', 'dir': 'DIR-ST-02'},
                ],
            },
            'camera': {
                'stage': 'WIT CAMERA BAY 01 (reused from 5390d9b:test_stage.js)',
                'presets': selected_cams,
                'engineApi': '3445461:.agents/skills/wit-stage-onescene/engine/camera_rig.js',
            },
            'audio': {
                'selector': '13e8666:creative/library/audio/motion_audio_selector.py',
                'surface': raw_motion['surface'],
                'holdWindows': raw_motion['hold_windows'],
                'soundIdsUsed': sorted({c['sound_id'] for c in accepted_cues} | {'FL_CLOTH_MOVEMENT_RUSTLE', 'SYS_MIX_LOUDNORM_14'}),
                'old32EventsReused': False,
                'wetTileFallbackUsedOnDry': False,
                'regressionProbes': audio_probes,
            },
        },
        'deliverable': {
            'mp4': 'output/pilot01_5lib_integration_540x960_24fps.mp4',
            'mp4Sha256': mp4_sha,
            'width': WIDTH,
            'height': HEIGHT,
            'fps': FPS,
            'frames': TOTAL_FRAMES,
            'durationSec': round(dur_s, 3),
            'masterWav': master_info,
            'stems': [st1, st2, st3, st4],
            'contactSheet': 'output/pilot01_contact_sheet.jpg',
            'seamF024To029Strip': 'output/seam_F024_029_strip.jpg',
        },
        'qa': {
            'seekDeterminismHashes': {'F050': h50a, 'F155': h155a},
            'motionHardening': motion_hardening,
            'travelSpanM': stage_info['spanM'],
            'laneZ_m': stage_info['laneZ'],
            'xRangeM': stage_info['xRangeM'],
            'maxHipStepDxM': round(max_hip_dx, 4),
            'maxPlantedSlipMm': round(max_slip_mm, 6),
            'clippedFrames': clipped,
            'minObstacleClearanceM': round(min_clear, 3),
            'actorOutOfFrame': out_of_frame,
            'eventsExtracted': len(raw_motion['events']),
            'audioAccepted': resolved['accepted_count'],
            'audioRejected': resolved['rejected_count'],
            'audioSoundCounts': dict(Counter(c['sound_id'] for c in accepted_cues)),
            'audioMaxSyncDriftMs': round(max_drift_ms, 2),
            'audioMaxSyncDriftFrames': max_drift_frames,
            'audioWithin1Frame': max_drift_ms <= (1000.0 / FPS),
            'audioHoldWindowViolations': sync_holds['hold_window_violations'],
            'uncoveredMotionNotes': raw_motion['uncovered_motion_notes'],
        },
        'events': accepted_cues,
        'clothFollowEvents': cloth_follow_events,
        'acousticSync': all_per_cue,
    }
    (HERE / 'manifest.json').write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + '\n', encoding='utf8')

    # 9. Write events_table.md
    ev_lines = [
        '# ตาราง Event → Frame → Sound ID (Pilot 01 Hardening)',
        '',
        f'- **Surface:** `{raw_motion["surface"]}` (dry) · **FPS:** `24` (`[0, {TOTAL_FRAMES})`, `9.00s`)',
        f'- **Hold Windows (`per_actor_dict`):** `{json.dumps(raw_motion["hold_windows"])}` *(ตรวจความเงียบบน Master WAV แล้ว: `0` violation)*',
        f'- **Accepted:** `{resolved["accepted_count"]}` · **Rejected:** `{resolved["rejected_count"]}` · **Uncovered:** `0` · **ไม่นำ 32 events เดิมมาวางซ้ำ**',
        '- **Motion / Audio Contract:** `WitMotionContacts.collect` (`316b90b`) → `motion_audio_selector.py` (`13e8666`, Direct `turn_pivot`, dry-only token guard)',
        '',
        '| # | Frame | Time (s) | Motion | Type | Part | Speed (m/s) | Pan | Sound ID | Articulation / Wet | Status | Sync Drift (ms / f) |',
        '| :-: | :-: | :-: | :--- | :--- | :--- | :-: | :-: | :--- | :--- | :-: | :-: |',
    ]
    sync_by_f = {(c['frame'], c['sound_id']): c for c in all_per_cue}
    for i, c in enumerate(accepted_cues, 1):
        sc = sync_by_f.get((c['frame'], c['sound_id']), {'drift_ms': 0.0, 'drift_frames': 0.0})
        wet_tag = 'wet' if c['params'].get('wet_surface') else 'dry'
        art_tag = f"{c['params'].get('articulation', c['type'])} / {wet_tag}"
        ev_lines.append(
            f"| {i} | `F{c['frame']:03d}` | `{c['time_sec']:.3f}` | `{c['motion']}` | `{c['type']}` | `{c['part']}` | "
            f"`{c['params']['speed_mps']:.3f}` | `{c['params']['pan']:+.3f}` | `{c['sound_id']}` | `{art_tag}` | `{c['catalog_status']}` | "
            f"`{sc['drift_ms']:.2f} ms` (`{sc['drift_frames']:.3f}f`) |"
        )
    for cf in cloth_follow_events:
        ev_lines.append(
            f"| + | `F{cf['frame']:03d}` | `{cf['time_sec']:.3f}` | `follow` | `cloth` | `garment` | `—` | `{cf['params']['pan']:+.3f}` | "
            f"`{cf['sound_id']}` | `follow` | `READY` | `1f follow brake_stop` |"
        )
    ev_lines += [
        '',
        '## ยืนยันผล `turn_pivot` (`INT-GAP-04`)',
        f"- **`F{p162['frame']:03d}` (`{p162['motion']}`, `{p162['part']}`):** เลือก `{p162['sound_id']}` (`articulation={p162['params']['articulation']}`, `wet_surface={p162['params']['wet_surface']}`, `weight={p162['params']['weight']}`, `gain_db={p162['params']['gain_db']}`) — **ไม่ใช้ `FT_SHOE_SCUFF_WET_TILE`** และ **ไม่เกิดเสียงซ้ำ** (`rejected=0`, cross-type probe PASS, shifted `F197` probe PASS)",
    ]
    (HERE / 'events_table.md').write_text('\n'.join(ev_lines) + '\n', encoding='utf8')

    print(
        f'PILOT01_HARDENING_OK in {time.time() - t0:.1f}s | '
        f'slip={max_slip_mm:.6f}mm | clipped={len(clipped)} (minClear={min_clear:.3f}m) | '
        f'outOfFrame={len(out_of_frame)} | audio={resolved["accepted_count"]} accepted, '
        f'pivotF162={p162["sound_id"]}, maxDrift={max_drift_ms:.2f}ms ({max_drift_frames:.3f}f), '
        f'holdViolations={len(sync_holds["hold_window_violations"])}'
    )


if __name__ == '__main__':
    main()
