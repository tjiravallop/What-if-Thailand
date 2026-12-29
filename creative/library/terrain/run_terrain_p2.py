#!/usr/bin/env python3
"""WIT Terrain Motion Phase 2 — Universal Continuous Multi-Segment Terrain Path Suite & Renderer.

Reuses Phase 1 helpers (run_terrain.py) and pinned read-only libraries without editing Engine or team branches:
  - Stair Motion Fix : bf54b40 (wit/p3/g-camera)
  - Motion Library   : 316b90b (wit/library/motion)
  - Camera Library   : 5390d9b (wit/library/camera)
  - Assets Library   : 6d97fc6 (wit/library/assets)
  - Audio Library    : 13e8666 (wit/library/audio)
  - Direction Library: fa1de89 (wit/library/direction)
  - Integration Base : a4dd473 (wit/library/integration-pilot)

Single-command usage:
  bash creative/library/terrain/run_terrain.sh --phase 2 --workers 2
  bash creative/library/terrain/run_terrain.sh --phase 2 --preflight-only
  bash creative/library/terrain/run_terrain.sh --phase 2 --test-only
"""
from __future__ import annotations

import argparse
import base64
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
import hashlib
import json
from pathlib import Path
import shutil
import subprocess as sp
import sys
import time

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
sys.path.insert(0, str(HERE))
import run_terrain as p1  # noqa: E402

OUT_P2 = HERE / 'output/p2'
CLEAN_DIR = OUT_P2 / 'frames_clean'
DEBUG_DIR = OUT_P2 / 'frames_debug'
PATHS_DIR = HERE / 'examples/paths'

PINNED_P2 = {
    **p1.PINNED,
    'direction': {'sha': 'fa1de89', 'branch': 'wit/library/direction', 'subdir': 'creative/library/direction'},
}
PATH_FILES = [
    'p01_flat_stairs_landing_walk.json',
    'p02_stairs_up_turn90_up.json',
    'p03_stairs_down_uturn180_down.json',
    'p04_run_decel_stairs_down.json',
    'p05_ramp_step_stop.json',
]
REQUIRED_DIR_IDS = ['DIR-CH-01', 'DIR-RX-03', 'DIR-ST-02', 'DIR-CT-01']
REQUIRED_CAM_IDS = ['CAM-MV-03', 'CAM-AC-01', 'CAM-QA-01']


def run_preflight_p2(f3_dir_arg: str | None = None, auto_build_f3: bool = True):
    # Reuse Phase 1 preflight checks and add Direction ref fa1de89
    rep, f3_dir, full_shas = p1.run_preflight(f3_dir_arg, auto_build_f3=auto_build_f3)
    try:
        dir_full = sp.check_output(
            ['git', 'rev-parse', '--verify', f'{PINNED_P2["direction"]["sha"]}^{{commit}}'],
            cwd=str(REPO), text=True,
        ).strip()
        full_shas['direction'] = dir_full
        rep['checks']['pinnedRefs']['refs']['direction'] = dir_full[:7]
    except Exception as exc:
        rep['ok'] = False
        rep['errors'].append(f'ref:direction@{PINNED_P2["direction"]["sha"]}: {exc}')
        print(f'PREFLIGHT_P2_FAILED: direction ref missing: {exc}', file=sys.stderr)
        sys.exit(2)
    return rep, f3_dir, full_shas


def open_path_page(pw, f3_dir: Path, adapter_path: Path, contacts_path: Path):
    exe = p1.resolve_browser(pw)
    browser = pw.chromium.launch(args=['--disable-gpu', *p1.FLAGS], executable_path=exe)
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
    page.add_script_tag(path=str(HERE / 'terrain_path.js'))
    page.add_script_tag(path=str(HERE / 'terrain_path_stage.js'))
    return browser, page, errors


def check_dir_and_cam_refs(full_shas: dict[str, str]) -> dict:
    d_json = json.loads(sp.check_output(['git', 'show', f'{full_shas["direction"]}:creative/library/direction/catalog.json'], cwd=str(REPO)))
    dir_ids = {pat['id'] for cat in d_json.get('categories', []) for pat in cat.get('patterns', [])}
    missing_dir = [x for x in REQUIRED_DIR_IDS if x not in dir_ids]
    assert not missing_dir, f'Missing Direction IDs: {missing_dir}'

    c_json = json.loads(sp.check_output(['git', 'show', f'{full_shas["camera"]}:creative/library/camera/cameras.json'], cwd=str(REPO)))
    presets = c_json.get('presets', [])
    cam_ids = {p['id'] for p in presets} if isinstance(presets, list) else set(presets.keys())
    missing_cam = [x for x in REQUIRED_CAM_IDS if x not in cam_ids]
    assert not missing_cam, f'Missing Camera IDs: {missing_cam}'

    print(f'DIR_CAM_OK: dir={REQUIRED_DIR_IDS} cam={REQUIRED_CAM_IDS}')
    return {'directionIds': REQUIRED_DIR_IDS, 'cameraIds': REQUIRED_CAM_IDS}


def audit_seams(tele: list[dict], seam_frames: list[dict]) -> list[dict]:
    out = []
    for sf in seam_frames:
        f = sf['frame']
        win = [tele[k] for k in range(max(0, f - 1), min(len(tele), f + 2))]
        out.append({
            **sf,
            'maxPelvisDeltaYM': round(max(abs(w['pelvisDeltaYM']) for w in win), 5),
            'maxPlantedSlipMm': round(max(w['plantedSlipMm'] for w in win), 6),
            'maxFootContactErrMm': round(max(w['footContactErrorMm'] for w in win), 4),
            'maxStretchRatio': round(max(w['legStretchRatio'] for w in win), 4),
            'anyClamped': any(w['ikClamped'] for w in win),
            'anyReversed': any(w['kneeReversed'] for w in win),
        })
    return out


def worker_render_path(args):
    pid, cfg, offset_f, f3_dir_str, adapter_str, contacts_str, clean_dir_str, debug_dir_str = args
    from playwright.sync_api import sync_playwright
    cdir, ddir = Path(clean_dir_str), Path(debug_dir_str)
    audits = []
    with sync_playwright() as pw:
        browser, page, errors = open_path_page(pw, Path(f3_dir_str), Path(adapter_str), Path(contacts_str))
        meta = page.evaluate('(p) => window.initTerrainPathStage(p)', {'cfg': cfg, 'camMode': 'tracking', 'width': p1.WIDTH, 'height': p1.HEIGHT})
        n = meta['totalFrames']
        for f in range(n):
            res = page.evaluate('(a) => window.renderPathFrame(a.f, {withDebug: true})', {'f': f})
            gf = offset_f + f
            (cdir / f'F{gf:04d}.png').write_bytes(base64.b64decode(res['png']))
            (ddir / f'F{gf:04d}.png').write_bytes(base64.b64decode(res['debugPng']))
            audits.append(res['telemetry'])
        events = page.evaluate('(actor) => window.extractPathEvents(actor)', cfg['actor'])
        def sha(fr):
            return hashlib.sha256(base64.b64decode(page.evaluate(f'window.renderPathFrame({fr})')['png'])).hexdigest()[:12]
        mid = n // 2
        h0a = sha(mid); sha(max(0, n - 2)); h0b = sha(mid)
        browser.close()
    if errors:
        raise RuntimeError(f'Browser errors in {pid}: ' + ' | '.join(errors[:5]))
    assert h0a == h0b, f'Seek nondeterminism in {pid} F{mid}: {h0a} vs {h0b}'
    return {'pid': pid, 'meta': meta, 'audits': audits, 'events': events, 'seekHash': {f'F{mid}': h0a}}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--workers', type=int, default=2)
    ap.add_argument('--f3-dir', type=str, default=None)
    ap.add_argument('--no-build-f3', action='store_true')
    ap.add_argument('--preflight-only', action='store_true')
    ap.add_argument('--test-only', action='store_true')
    ap.add_argument('--skip-p1-reg', action='store_true')
    args = ap.parse_args()

    t0 = time.time()
    OUT_P2.mkdir(parents=True, exist_ok=True)
    CLEAN_DIR.mkdir(parents=True, exist_ok=True)
    DEBUG_DIR.mkdir(parents=True, exist_ok=True)

    # 1. Preflight
    preflight, f3_dir, full_shas = run_preflight_p2(args.f3_dir, auto_build_f3=not args.no_build_f3)
    if args.preflight_only:
        return

    import numpy as np
    from playwright.sync_api import sync_playwright

    # 2. Extract read-only libs & validate Direction/Camera/Assets
    p1.extract_readonly_libs(full_shas)
    adapter_path = p1.LIBS_DIR / 'creative/library/motion/adapter.js'
    contacts_path = p1.LIBS_DIR / 'creative/library/motion/contacts.cjs'
    schema = json.loads((HERE / 'schema.json').read_text(encoding='utf8'))
    path_presets = schema['pathPresets']
    dir_cam = check_dir_and_cam_refs(full_shas)

    asset_mod = p1.load_module('wit_assets_lib', p1.LIBS_DIR / 'creative/library/assets/library.py')
    actor_records = {}
    for a in p1.TEST_ACTORS:
        rec = asset_mod.ROWS_BY_ID[a['id']]
        assert rec['status'] == 'READY', rec
        actor_records[a['pair']] = {'id': rec['id'], 'status': rec['status'], 'rights': rec['rights'], 'heightM': a['heightM'], 'label': a['label']}
    print('ASSETS_OK:', [r['id'] for r in actor_records.values()])

    # Load all 5 standalone JSON path examples & verify against schema.pathPresets
    path_cfgs = {}
    for fn in PATH_FILES:
        c = json.loads((PATHS_DIR / fn).read_text(encoding='utf8'))
        pid = c['id']
        assert pid in path_presets, f'{pid} missing from schema.json pathPresets'
        assert c['segments'] == path_presets[pid]['segments'], f'{fn} segments drift from schema.json'
        path_cfgs[pid] = c
    path_order = list(path_cfgs.keys())
    print('PATH_JSONS_OK:', path_order)

    # 3. Phase 1 regression check
    p1_reg_ok = True
    p1_reg_summary = 'skipped'
    if not args.skip_p1_reg:
        cmd = [sys.executable, str(HERE / 'run_terrain.py'), '--test-only', '--no-build-f3']
        if args.f3_dir:
            cmd += ['--f3-dir', args.f3_dir]
        sp.check_call(cmd, cwd=str(REPO))
        p1_rep = json.loads((p1.OUT / 'test_only_report.json').read_text(encoding='utf8'))
        p1_reg_ok = all(p1_rep['matrix'][s][a]['pass'] for s in p1_rep['matrix'] for a in p1_rep['matrix'][s]) and p1_rep['ep001Regression']['pass']
        p1_reg_summary = f'18/18 matrix pass={p1_reg_ok}, ep001={p1_rep["ep001Regression"]["pass"]}'
        print('PHASE1_REGRESSION:', p1_reg_summary)

    # 4. Phase 2 Quantitative Suite (validator + leadFoot + 15 runs + seams + 4-cam invariance)
    validation_rejects = {}
    matrix_results = {}
    seam_reports = {}
    cam_invariance = {}
    lead_foot_check = {}
    cam_compare_tiles = []
    actor_compare_tiles = []

    with sync_playwright() as pw:
        browser, page, errors = open_path_page(pw, f3_dir, adapter_path, contacts_path)

        base_ok = path_cfgs['P01_FLAT_STAIRS_LANDING_WALK']
        bad_cases = [
            ('stairs_with_run_gait', {**base_ok, 'segments': [{**base_ok['segments'][1], 'gait': 'run'}]}),
            ('uturn180_missing_laneOffsetM', {**base_ok, 'segments': [{'type': 'landing', 'surface': 'landing_tile', 'lengthM': 1.2, 'turnDeg': 180}]}),
            ('missing_surface', {**base_ok, 'segments': [{'type': 'flat', 'lengthM': 1.0}]}),
            ('spiral_turn45_disabled', {**base_ok, 'segments': [{'type': 'landing', 'surface': 'landing_tile', 'lengthM': 1.2, 'turnDeg': 45}]}),
            ('endTarget_mismatch', {**base_ok, 'endTarget': [99.0, 0.0, 0.0]}),
        ]
        for bname, bcfg in bad_cases:
            fn = 'buildSegments' if bname == 'endTarget_mismatch' else 'validatePathConfig'
            threw = page.evaluate('''([c, fn]) => { try { WitTerrainPath[fn](c); return false } catch (e) { return String(e) } }''', [bcfg, fn])
            assert threw is not False, f'Path validator ({fn}) accepted invalid config {bname}'
            validation_rejects[bname] = threw

        # leadFoot R vs L check
        for lf, expected_side in (('R', -1), ('L', 1)):
            lcfg = {**path_cfgs['P01_FLAT_STAIRS_LANDING_WALK'], 'leadFoot': lf}
            meta = page.evaluate('(p) => window.initTerrainPathStage(p)', {'cfg': lcfg, 'camMode': 'tracking', 'width': p1.WIDTH, 'height': p1.HEIGHT})
            assert meta['firstFootSide'] == expected_side, f'leadFoot={lf} got side={meta["firstFootSide"]}'
            lead_foot_check[lf] = {'firstFootSide': meta['firstFootSide'], 'ok': True}

        # 5 paths x 3 actors = 15 continuous quantitative runs + seam audits
        for pid in path_order:
            matrix_results[pid] = {}
            seam_reports[pid] = {}
            for a in p1.TEST_ACTORS:
                cfg = {**path_cfgs[pid], 'pair': a['pair'], 'actor': a['actor'], 'heightM': a['heightM']}
                meta = page.evaluate('(p) => window.initTerrainPathStage(p)', {'cfg': cfg, 'camMode': 'tracking', 'width': p1.WIDTH, 'height': p1.HEIGHT})
                tele = page.evaluate('() => window.auditPathTrack("tracking")')
                summary = p1.summarize_telemetry(tele)
                matrix_results[pid][a['pair']] = summary
                seam_reports[pid][a['pair']] = audit_seams(tele, meta['seamFrames'])
                status = 'PASS' if summary['pass'] else f"FAIL({summary['anomalies']})"
                print(f"  P2_MATRIX {pid:30s} | {a['pair']:7s} ({a['heightM']:.2f}m) | {status} | f={summary['frames']} slip={summary['maxPlantedSlipMm']:.4f}mm dY={summary['maxPelvisDeltaYM']*1000:.1f}mm clr={summary['minNosingClearanceM']}m str={summary['maxLegStretchRatio']} rev={len(summary['kneeReversedFrames'])} clmp={len(summary['ikClampedFrames'])}")

        # 4-camera world-space invariance on P02 (90° L-turn) & P03 (180° switchback U-turn)
        for pid in ('P02_STAIRS_UP_TURN90_UP', 'P03_STAIRS_DOWN_UTURN180_DOWN'):
            cfg = path_cfgs[pid]
            page.evaluate('(p) => window.initTerrainPathStage(p)', {'cfg': cfg, 'camMode': 'tracking', 'width': p1.WIDTH, 'height': p1.HEIGHT})
            ref_tele = page.evaluate('() => window.auditPathTrack("static_side")')
            max_delta = 0.0
            per_cam = {}
            for cm in p1.CAM_MODES:
                ct = page.evaluate('(m) => window.auditPathTrack(m)', cm)
                csum = p1.summarize_telemetry(ct)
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
            cam_invariance[pid] = {'maxWorldDeltaM': round(max_delta, 9), 'invariant': max_delta < 1e-9, 'cameras': per_cam}
            print(f"  P2_CAM_INV {pid}: maxWorldDeltaM={max_delta:.9f} invariant={max_delta < 1e-9}")

        # 4-camera & 3-actor comparison tiles on P03 U-turn mid frame
        if not args.test_only:
            p03 = path_cfgs['P03_STAIRS_DOWN_UTURN180_DOWN']
            meta3 = page.evaluate('(p) => window.initTerrainPathStage(p)', {'cfg': p03, 'camMode': 'tracking', 'width': p1.WIDTH, 'height': p1.HEIGHT})
            uf = meta3['totalFrames'] // 2
            for cm in p1.CAM_MODES:
                r = page.evaluate('(a) => window.renderPathFrame(a.f, {camMode: a.cm, withDebug: false})', {'f': uf, 'cm': cm})
                cam_compare_tiles.append((base64.b64decode(r['png']), f"P03 F{uf:03d} | {cm} | err={r['telemetry']['footContactErrorMm']:.2f}mm"))
            for a in p1.TEST_ACTORS:
                acfg = {**p03, 'pair': a['pair'], 'actor': a['actor'], 'heightM': a['heightM']}
                ameta = page.evaluate('(p) => window.initTerrainPathStage(p)', {'cfg': acfg, 'camMode': 'tracking', 'width': p1.WIDTH, 'height': p1.HEIGHT})
                af = ameta['totalFrames'] // 2
                r = page.evaluate('(a) => window.renderPathFrame(a.f, {camMode: "tracking", withDebug: false})', {'f': af})
                actor_compare_tiles.append((base64.b64decode(r['png']), f"{a['pair']} ({a['heightM']:.2f}m) | {a['label']}"))

        browser.close()
    assert not errors, errors

    all_matrix_pass = all(matrix_results[pid][a['pair']]['pass'] for pid in path_order for a in p1.TEST_ACTORS)
    all_cam_pass = all(cam_invariance[pid]['invariant'] and all(c['pass'] for c in cam_invariance[pid]['cameras'].values()) for pid in cam_invariance)
    print(f'P2_QUANT_SUMMARY: p1Reg={p1_reg_ok} matrix={all_matrix_pass} camInv={all_cam_pass}')

    if args.test_only:
        (OUT_P2 / 'test_only_p2_report.json').write_text(json.dumps({
            'phase1Regression': {'ok': p1_reg_ok, 'summary': p1_reg_summary},
            'leadFootCheck': lead_foot_check,
            'validationRejects': validation_rejects,
            'matrix': matrix_results,
            'seams': seam_reports,
            'cameraInvariance': cam_invariance,
        }, ensure_ascii=False, indent=2) + '\n', encoding='utf8')
        assert p1_reg_ok and all_matrix_pass and all_cam_pass, 'Phase 2 quantitative threshold failed!'
        print(f'P2_TEST_ONLY_OK in {time.time() - t0:.1f}s')
        return

    assert p1_reg_ok and all_matrix_pass and all_cam_pass, 'Refusing to render proofs while quantitative checks fail!'

    # 5. Precompute offsets & render all 5 paths in parallel (clean + debug single pass)
    offsets = {}
    jobs = []
    cursor = 0
    with sync_playwright() as pw:
        browser, page, errors = open_path_page(pw, f3_dir, adapter_path, contacts_path)
        for pid in path_order:
            meta = page.evaluate('(p) => window.initTerrainPathStage(p)', {'cfg': path_cfgs[pid], 'camMode': 'tracking', 'width': p1.WIDTH, 'height': p1.HEIGHT})
            offsets[pid] = {'start': cursor, 'frames': meta['totalFrames'], 'end': cursor + meta['totalFrames'], 'seams': meta['seamFrames']}
            jobs.append((pid, path_cfgs[pid], cursor, str(f3_dir), str(adapter_path), str(contacts_path), str(CLEAN_DIR), str(DEBUG_DIR)))
            cursor += meta['totalFrames']
        browser.close()
    total_frames = cursor
    print(f'P2_SHOWCASE_TIMELINE: totalFrames={total_frames} ({total_frames / p1.FPS:.2f}s)')

    nw = max(1, min(args.workers, 3))
    rendered = {}
    with ProcessPoolExecutor(max_workers=nw) as ex:
        for res in ex.map(worker_render_path, jobs):
            rendered[res['pid']] = res

    # 6. Combine events & resolve via existing Audio Library 13e8666 (zero edits!)
    all_events = []
    all_holds = []
    seek_hashes = {}
    for pid in path_order:
        off = offsets[pid]['start']
        r = rendered[pid]
        seek_hashes[pid] = r['seekHash']
        for ev in r['events']['events']:
            all_events.append({**ev, 'frame': ev['frame'] + off, 'pathId': pid})
        for a, b in r['events']['hold_windows'].get('G03', []):
            all_holds.append([a + off, b + off])

    audio_root = p1.LIBS_DIR / 'creative/library/audio'
    sys.path.insert(0, str(audio_root))
    bp = p1.load_module('build_previews', audio_root / 'build_previews.py')
    mas = p1.load_module('motion_audio_selector', audio_root / 'motion_audio_selector.py')
    bmd = p1.load_module('build_motion_demos', audio_root / 'build_motion_demos.py')

    resolved = mas.resolve_timeline(all_events, hold_windows={'G03': all_holds}, min_step_gap_frames=4)
    accepted = resolved['accepted']
    assert resolved['rejected_count'] == 0, resolved['rejected']
    for c in accepted:
        assert c['sound_id'] != 'FT_SHOE_SCUFF_WET_TILE', f'Wet sound leaked onto dry path: {c}'
    counts = dict(Counter(c['sound_id'] for c in accepted))
    type_counts = dict(Counter(c['type'] for c in accepted))
    print(f"P2_AUDIO_OK: accepted={resolved['accepted_count']} rejected={resolved['rejected_count']} types={type_counts} sounds={counts}")

    dur_s = total_frames / p1.FPS
    rng = np.random.default_rng(2026122909)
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
            raise ValueError(f'Unhandled cue type: {cue["type"]}')

    stems_dir = OUT_P2 / 'stems'
    bp.save_normalized(buf_steps, stems_dir / 'stem_01_footsteps.wav')
    bp.save_normalized(buf_brake, stems_dir / 'stem_02_brake.wav')
    bp.save_normalized(buf_pivot, stems_dir / 'stem_03_pivot.wav')
    master_wav = OUT_P2 / 'terrain_p2_master.wav'
    bp.save_normalized(buf_steps + buf_brake + buf_pivot, master_wav)

    sync_steps = p1.measure_acoustic_sync(stems_dir / 'stem_01_footsteps.wav', [c for c in accepted if c['type'] == 'foot_contact'], [])
    sync_brake = p1.measure_acoustic_sync(stems_dir / 'stem_02_brake.wav', [c for c in accepted if c['type'] == 'brake_stop'], [])
    sync_pivot = p1.measure_acoustic_sync(stems_dir / 'stem_03_pivot.wav', [c for c in accepted if c['type'] == 'turn_pivot'], [])
    sync_holds = p1.measure_acoustic_sync(master_wav, [], all_holds)
    all_sync = sorted(sync_steps['per_cue'] + sync_brake['per_cue'] + sync_pivot['per_cue'], key=lambda x: x['frame'])
    max_drift_ms = max((c['drift_ms'] for c in all_sync), default=0.0)
    max_drift_f = round(max_drift_ms / (1000.0 / p1.FPS), 3)
    print(f"P2_SYNC_OK: maxDrift={max_drift_ms:.2f}ms ({max_drift_f:.3f}f) holdViolations={len(sync_holds['hold_window_violations'])}")

    # 7. Encode 3 MP4 deliverables
    mp4_1x = OUT_P2 / 'terrain_p2_showcase_1x_540x960_24fps.mp4'
    mp4_dbg = OUT_P2 / 'terrain_p2_debug_overlay_1x_540x960_24fps.mp4'
    mp4_05 = OUT_P2 / 'terrain_p2_uturn_transitions_0.5x_540x960_24fps.mp4'

    for src_dir, out_mp4 in ((CLEAN_DIR, mp4_1x), (DEBUG_DIR, mp4_dbg)):
        sp.check_call([
            'ffmpeg', '-y', '-v', 'error',
            '-framerate', str(p1.FPS), '-start_number', '0', '-i', str(src_dir / 'F%04d.png'),
            '-i', str(master_wav),
            '-map', '0:v:0', '-map', '1:a:0',
            '-frames:v', str(total_frames),
            '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p',
            '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-ac', '2',
            '-movflags', '+faststart', '-shortest',
            str(out_mp4),
        ])

    # 0.5x slow-motion clip reusing P02 (90° turn) + P03 (180° U-turn) + P04 (run->decel->stairs) PNGs
    t_start = offsets['P02_STAIRS_UP_TURN90_UP']['start']
    t_count = (
        offsets['P02_STAIRS_UP_TURN90_UP']['frames']
        + offsets['P03_STAIRS_DOWN_UTURN180_DOWN']['frames']
        + offsets['P04_RUN_DECEL_STAIRS_DOWN']['frames']
    )
    sp.check_call([
        'ffmpeg', '-y', '-v', 'error',
        '-framerate', '12', '-start_number', str(t_start), '-i', str(CLEAN_DIR / 'F%04d.png'),
        '-r', str(p1.FPS), '-frames:v', str(t_count * 2), '-an',
        '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p',
        '-movflags', '+faststart',
        str(mp4_05),
    ])

    # 8. Contact Sheet (12 key frames across all 5 paths) + 4-cam/3-actor compare sheet
    cs_specs = [
        ('P01_FLAT_STAIRS_LANDING_WALK', 0.25),
        ('P01_FLAT_STAIRS_LANDING_WALK', 0.72),
        ('P02_STAIRS_UP_TURN90_UP', 0.24),
        ('P02_STAIRS_UP_TURN90_UP', 0.50),
        ('P02_STAIRS_UP_TURN90_UP', 0.78),
        ('P03_STAIRS_DOWN_UTURN180_DOWN', 0.20),
        ('P03_STAIRS_DOWN_UTURN180_DOWN', 0.48),
        ('P03_STAIRS_DOWN_UTURN180_DOWN', 0.80),
        ('P04_RUN_DECEL_STAIRS_DOWN', 0.18),
        ('P04_RUN_DECEL_STAIRS_DOWN', 0.46),
        ('P05_RAMP_STEP_STOP', 0.35),
        ('P05_RAMP_STEP_STOP', 0.78),
    ]
    cs_tiles = []
    for pid, frac in cs_specs:
        s0, n = offsets[pid]['start'], offsets[pid]['frames']
        gf = s0 + int(n * frac)
        short = pid.split('_')[0] + ' ' + pid.split('_')[1]
        cs_tiles.append((CLEAN_DIR / f'F{gf:04d}.png', f'{short} F{gf:03d}'))
    p1.make_grid(cs_tiles, OUT_P2 / 'terrain_p2_contact_sheet.jpg', cols=4, tw=270, th=480)
    p1.make_grid(cam_compare_tiles + actor_compare_tiles, OUT_P2 / 'terrain_p2_camera_compare.jpg', cols=4, tw=270, th=480)

    # Export 4 sample debug PNGs for visual inspection
    shutil.copy2(DEBUG_DIR / f"F{offsets['P02_STAIRS_UP_TURN90_UP']['start'] + int(offsets['P02_STAIRS_UP_TURN90_UP']['frames'] * 0.50):04d}.png", OUT_P2 / 'debug_P02_turn90.png')
    shutil.copy2(DEBUG_DIR / f"F{offsets['P03_STAIRS_DOWN_UTURN180_DOWN']['start'] + int(offsets['P03_STAIRS_DOWN_UTURN180_DOWN']['frames'] * 0.48):04d}.png", OUT_P2 / 'debug_P03_uturn.png')
    shutil.copy2(DEBUG_DIR / f"F{offsets['P04_RUN_DECEL_STAIRS_DOWN']['start'] + int(offsets['P04_RUN_DECEL_STAIRS_DOWN']['frames'] * 0.46):04d}.png", OUT_P2 / 'debug_P04_decel.png')
    shutil.copy2(DEBUG_DIR / f"F{offsets['P05_RAMP_STEP_STOP']['start'] + int(offsets['P05_RAMP_STEP_STOP']['frames'] * 0.72):04d}.png", OUT_P2 / 'debug_P05_step.png')

    # 9. Write manifest_p2.json & events_table_p2.md
    manifest = {
        'id': 'WIT-TERRAIN-MOTION-PHASE-2',
        'branch': 'wit/library/terrain',
        'baseSha': '27b1d12b0b0705013c882a6b474384b3fa0f8418',
        'internalOnly': True,
        'commercialLicenseApproved': False,
        'pinnedRefs': {k: {'branch': PINNED_P2[k]['branch'], 'sha': full_shas[k], 'shortSha': full_shas[k][:7]} for k in PINNED_P2},
        'directionAndCameraChecks': dir_cam,
        'preflight': preflight,
        'phase1Regression': {'ok': p1_reg_ok, 'summary': p1_reg_summary},
        'testActors': actor_records,
        'thresholds': p1.THRESH,
        'leadFootCheck': lead_foot_check,
        'validationRejects': validation_rejects,
        'matrixResults': matrix_results,
        'seamAudits': seam_reports,
        'cameraInvariance': cam_invariance,
        'showcaseTimeline': offsets,
        'seekDeterminismHashes': seek_hashes,
        'pathExamples': [f'examples/paths/{fn}' for fn in PATH_FILES],
        'audio': {
            'selector': '13e8666:creative/library/audio/motion_audio_selector.py',
            'accepted': resolved['accepted_count'],
            'rejected': resolved['rejected_count'],
            'eventTypeCounts': type_counts,
            'soundCounts': counts,
            'maxDriftMs': round(max_drift_ms, 2),
            'maxDriftFrames': max_drift_f,
            'within1Frame': max_drift_ms <= p1.THRESH['maxAudioDriftMs'],
            'holdWindowViolations': sync_holds['hold_window_violations'],
        },
        'deliverables': {
            'showcase1xMp4': str(mp4_1x.relative_to(HERE)),
            'showcase1xSha256': hashlib.sha256(mp4_1x.read_bytes()).hexdigest(),
            'uturnTransitions05xMp4': str(mp4_05.relative_to(HERE)),
            'debugOverlay1xMp4': str(mp4_dbg.relative_to(HERE)),
            'contactSheet': 'output/p2/terrain_p2_contact_sheet.jpg',
            'cameraAndActorCompare': 'output/p2/terrain_p2_camera_compare.jpg',
            'totalFrames': total_frames,
            'durationSec': round(dur_s, 3),
        },
        'events': all_events,
        'acousticSync': all_sync,
    }
    (HERE / 'manifest_p2.json').write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + '\n', encoding='utf8')

    ev_lines = [
        '# ตาราง Universal Terrain Path Events → Frame → Sound ID (Phase 2)',
        '',
        f'- **Total Duration:** `{dur_s:.2f}s` (`{total_frames}` frames @ `24 fps`) · **Accepted:** `{resolved["accepted_count"]}` · **Rejected:** `{resolved["rejected_count"]}` · **Max Drift:** `{max_drift_ms:.2f} ms` (`{max_drift_f:.3f}f`) · **Hold Violations:** `{len(sync_holds["hold_window_violations"])}`',
        f'- **Event Types:** `{type_counts}` · **Sounds:** `{counts}`',
        '',
        '| # | Global F | Path | Seg# | Type | Part | Surface | Step | Slope° | Ground Y (m) | Sound ID | Drift |',
        '| :-: | :-: | :--- | :-: | :--- | :--- | :--- | :-: | :-: | :-: | :--- | :-: |',
    ]
    sync_map = {(s['frame'], s['sound_id']): s for s in all_sync}
    ev_by_f = {(e['frame'], e['type']): e for e in all_events}
    for i, c in enumerate(accepted, 1):
        raw = ev_by_f.get((c['frame'], c['type']), {})
        sc = sync_map.get((c['frame'], c['sound_id']), {'drift_ms': 0.0, 'drift_frames': 0.0})
        pid_short = raw.get('pathId', '-').split('_')[0]
        ev_lines.append(
            f"| {i} | `F{c['frame']:03d}` | `{pid_short}` | `{raw.get('segment_idx', '-')}` | `{c['type']}` | `{c['part']}` | "
            f"`{c['params']['surface']}` | `{raw.get('step_index', '-')}` | `{raw.get('slope_angle', 0):.1f}°` | "
            f"`{raw.get('ground_height', 0):.2f}` | `{c['sound_id']}` | `{sc['drift_ms']:.2f}ms ({sc['drift_frames']:.3f}f)` |"
        )
    (HERE / 'events_table_p2.md').write_text('\n'.join(ev_lines) + '\n', encoding='utf8')

    print(
        f'TERRAIN_P2_OK in {time.time() - t0:.1f}s | '
        f'p1Reg={p1_reg_ok} matrix={all_matrix_pass} camInv={all_cam_pass} | '
        f'totalFrames={total_frames} ({dur_s:.2f}s) | audio={resolved["accepted_count"]} accepted, maxDrift={max_drift_ms:.2f}ms'
    )


if __name__ == '__main__':
    main()
