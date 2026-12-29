#!/usr/bin/env python3
"""Library Integration Pilot 01 Orchestrator — Connects all 5 Libraries Read-Only Across Branches.

Pinned Read-Only Refs:
  - Direction : fa1de89 (wit/library/direction)
  - Assets    : 66df1a7 (wit/library/assets)
  - Motion    : d376b10 (wit/library/motion)
  - Camera    : 5390d9b (wit/library/camera)
  - Audio     : 81afe91 (wit/library/audio)

Writes ONLY inside creative/library/integration/ (gitignored output/ for intermediates & MP4).
Run with venv Python containing numpy, scipy, Pillow, playwright:
  /home/antigravity/tjiravallop/wit-p2-ci/.venv/bin/python creative/library/integration/run_pilot.py --workers 2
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
import shutil
import subprocess as sp
import sys
import tarfile
import time

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from playwright.sync_api import sync_playwright
from scipy.io import wavfile

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
OUT = HERE / 'output'
LIBS_DIR = OUT / '.readonly_libs'
FRAMES_DIR = OUT / 'frames'
FLAGS = ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader']

PINNED = {
    'direction': {'sha': 'fa1de89', 'branch': 'wit/library/direction', 'subdir': 'creative/library/direction'},
    'assets':    {'sha': '66df1a7', 'branch': 'wit/library/assets',    'subdir': 'creative/library/assets'},
    'motion':    {'sha': 'd376b10', 'branch': 'wit/library/motion',    'subdir': 'creative/library/motion'},
    'camera':    {'sha': '5390d9b', 'branch': 'wit/library/camera',    'subdir': 'creative/library/camera'},
    'audio':     {'sha': '81afe91', 'branch': 'wit/library/audio',     'subdir': 'creative/library/audio'},
}
DEFAULT_F3_DIR = Path('/home/antigravity/tjiravallop/wit-p3g-camera/creative/pose_rig/output')
FPS = 24
TOTAL_FRAMES = 216
WIDTH, HEIGHT = 540, 960


def extract_readonly_libs() -> dict[str, str]:
    if LIBS_DIR.exists():
        shutil.rmtree(LIBS_DIR)
    LIBS_DIR.mkdir(parents=True, exist_ok=True)
    full_shas = {}
    for name, info in PINNED.items():
        sha = info['sha']
        full = sp.check_output(['git', 'rev-parse', '--verify', f'{sha}^{{commit}}'], cwd=str(REPO), text=True).strip()
        full_shas[name] = full
        raw_tar = sp.check_output(['git', 'archive', '--format=tar', full, info['subdir']], cwd=str(REPO))
        with tarfile.open(fileobj=io.BytesIO(raw_tar), mode='r:') as tf:
            tf.extractall(LIBS_DIR, filter='data')
    return full_shas


def load_module(mod_name: str, file_path: Path):
    spec = importlib.util.spec_from_file_location(mod_name, str(file_path))
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    sys.modules[mod_name] = mod
    spec.loader.exec_module(mod)
    return mod


def resolve_f3_dir() -> Path:
    local = REPO / 'creative/pose_rig/output'
    if (local / 'f3-rig.js').exists():
        return local
    assert (DEFAULT_F3_DIR / 'f3-rig.js').exists(), f'Missing built F3 rig in {local} or {DEFAULT_F3_DIR}'
    return DEFAULT_F3_DIR


def open_page(pw, f3_dir: Path):
    exe = os.getenv('CHROME') or pw.chromium.executable_path
    browser = pw.chromium.launch(args=['--disable-gpu', *FLAGS], executable_path=exe)
    page = browser.new_page()
    errors = []
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.on('console', lambda m: errors.append(m.text) if m.type == 'error' else None)
    page.route('**/*', lambda r: r.abort())
    page.add_script_tag(path=str(REPO / '.agents/skills/wit-production/scripts/vendor/three.min.js'))
    for name in ('rig', 'wardrobe', 'scenes'):
        page.add_script_tag(path=str(f3_dir / f'f3-{name}.js'))
    page.add_script_tag(path=str(REPO / '.agents/skills/wit-stage-onescene/engine/camera_rig.js'))
    page.add_script_tag(path=str(HERE / 'pilot_stage.js'))
    return browser, page, errors


def worker_render(args):
    frames, frames_dir, f3_dir_str = args
    fdir = Path(frames_dir)
    audits = []
    with sync_playwright() as pw:
        browser, page, errors = open_page(pw, Path(f3_dir_str))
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


def measure_acoustic_sync(wav_path: Path, accepted_cues: list[dict], hold_windows: list[list[int]]) -> dict:
    sr, data = wavfile.read(str(wav_path))
    mono = np.mean(data.astype(np.float64) / 32768.0, axis=1) if data.ndim == 2 else data.astype(np.float64) / 32768.0
    max_drift_ms = 0.0
    per_cue = []
    for cue in accepted_cues:
        t0 = float(cue['time_sec'])
        s0 = max(0, int((t0 - 0.04) * sr))
        s1 = min(len(mono), int((t0 + 0.06) * sr))
        seg = np.abs(mono[s0:s1])
        # Find earliest sample exceeding 20% of local peak (transient onset)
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
            'sound_id': cue['sound_id'],
            'expected_s': round(t0, 4),
            'onset_s': round(onset_s, 4),
            'drift_ms': round(drift_ms, 2),
            'drift_frames': round(drift_ms / (1000.0 / FPS), 3),
        })

    # Verify zero footstep energy in hold_windows (allow 0.26s tail decay after any event prior to window start)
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


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--workers', type=int, default=2)
    args = ap.parse_args()

    t0 = time.time()
    OUT.mkdir(parents=True, exist_ok=True)
    FRAMES_DIR.mkdir(parents=True, exist_ok=True)

    # 1. Extract all 5 pinned library branches read-only
    full_shas = extract_readonly_libs()
    f3_dir = resolve_f3_dir()
    print('READONLY_LIBS_OK:', json.dumps({k: v[:7] for k, v in full_shas.items()}))

    # 2. Asset Library Lookup + Cast Collision Guard + Rights Check (66df1a7)
    assets_root = LIBS_DIR / 'creative/library/assets'
    asset_mod = load_module('wit_assets_lib', assets_root / 'library.py')
    w05_record = asset_mod.ROWS_BY_ID['actor:W05/T05']
    cast_check = asset_mod.check_cast_selection('W05/T05', role='G03', episode='EP001')
    assert w05_record['status'] == 'READY', f"Unexpected W05/T05 status: {w05_record['status']}"
    assert cast_check['internalOnly'] is True
    print('ASSET_CHECK_OK:', w05_record['id'], 'rights=', w05_record['rights'], 'cast_verdict=', cast_check['verdict'])

    # 3. Validate selected Direction (fa1de89), Camera (5390d9b), Motion (d376b10) IDs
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

    # 4. Extract REAL motion events + verify backward-seek determinism
    with sync_playwright() as pw:
        browser, page, errors = open_page(pw, f3_dir)
        stage_info = page.evaluate('window.initIntegrationPilotStage({width: 540, height: 960, heightM: 1.68, pair: "W05/T05"})')
        raw_motion = page.evaluate('window.extractPilotEvents()')

        def sha(fr):
            return hashlib.sha256(base64.b64decode(page.evaluate(f'window.renderFrame({fr})')['png'])).hexdigest()[:12]
        h50a = sha(50); sha(195); h50b = sha(50)
        h155a = sha(155); sha(10); h155b = sha(155)
        browser.close()
    assert not errors, errors
    assert h50a == h50b and h155a == h155b, f'Seek nondeterminism: {h50a}/{h50b}, {h155a}/{h155b}'
    print(f'STAGE_AND_SEEK_OK: span={stage_info["spanM"]}m xRange={stage_info["xRangeM"]} events={len(raw_motion["events"])} seek=({h50a},{h155a})')

    # 5. Parallel render all 216 frames (540x960 @ 24fps)
    all_frames = list(range(TOTAL_FRAMES))
    nw = max(1, min(args.workers, 4))
    chunks = [all_frames[i::nw] for i in range(nw)]
    audits = []
    with ProcessPoolExecutor(max_workers=nw) as ex:
        for res in ex.map(worker_render, [(ch, str(FRAMES_DIR), str(f3_dir)) for ch in chunks]):
            audits.extend(res)
    audits.sort(key=lambda a: a['frame'])
    audits_by_f = {a['frame']: a for a in audits}

    # 6. Audio Library Integration (81afe91) — NO old 32 events copied!
    audio_root = LIBS_DIR / 'creative/library/audio'
    sys.path.insert(0, str(audio_root))
    bp = load_module('build_previews', audio_root / 'build_previews.py')
    mas = load_module('motion_audio_selector', audio_root / 'motion_audio_selector.py')
    bmd = load_module('build_motion_demos', audio_root / 'build_motion_demos.py')

    # Synthetic guard probe (verify anti-duplication & hold-window blocker works)
    probe_events = [
        {'frame': 10, 'actor': 'G03', 'type': 'foot_contact', 'surface': 'landing_tile', 'speed_mps': 1.1},
        {'frame': 40, 'actor': 'G03', 'type': 'foot_contact', 'surface': 'landing_tile', 'speed_mps': 1.2},
        {'frame': 42, 'actor': 'G03', 'type': 'foot_contact', 'surface': 'landing_tile', 'speed_mps': 1.2},
    ]
    probe_res = mas.resolve_timeline(probe_events, hold_windows={'G03': [[0, 24]]}, min_step_gap_frames=4)
    assert probe_res['accepted_count'] == 1 and probe_res['rejected_count'] == 2, probe_res

    resolved = mas.resolve_timeline(raw_motion['events'], hold_windows=raw_motion['hold_windows'], min_step_gap_frames=4)
    accepted_cues = resolved['accepted']
    print(f'AUDIO_RESOLVE_OK: accepted={resolved["accepted_count"]} rejected={resolved["rejected_count"]} mode={resolved["hold_windows_mode"]}')

    # Synthesize stems + master WAV (-14 LUFS, 48kHz stereo)
    dur_s = TOTAL_FRAMES / FPS
    rng = np.random.default_rng(2026122901)
    n_samples = int(round(dur_s * bp.SR))
    buf_steps = np.zeros((n_samples, 2))
    buf_brake = np.zeros((n_samples, 2))
    buf_cloth = np.zeros((n_samples, 2))
    cloth_follow_events = []

    for cue in accepted_cues:
        sig = bmd.render_cue(rng, cue)
        pan = float(cue['params'].get('pan', 0.0))
        if cue['type'] == 'foot_contact':
            bp.place(buf_steps, cue['time_sec'], sig, pan=pan)
        else:
            bp.place(buf_brake, cue['time_sec'], sig, pan=pan)
            cloth_cue = {
                'frame': cue['frame'] + 1,
                'time_sec': round((cue['frame'] + 1) / FPS, 3),
                'sound_id': 'FL_CLOTH_MOVEMENT_RUSTLE',
                'params': {'dur_s': 0.22, 'amp': 0.16, 'pan': pan},
            }
            bp.place(buf_cloth, cloth_cue['time_sec'], bmd.render_cue(rng, cloth_cue), pan=pan)
            cloth_follow_events.append(cloth_cue)

    stems_dir = OUT / 'stems'
    st1 = bp.save_normalized(buf_steps, stems_dir / 'stem_01_footsteps.wav')
    st2 = bp.save_normalized(buf_brake, stems_dir / 'stem_02_brake_impact.wav')
    st3 = bp.save_normalized(buf_cloth, stems_dir / 'stem_03_cloth_follow.wav')
    master_wav = OUT / 'pilot01_master.wav'
    master_info = bp.save_normalized(buf_steps + buf_brake + buf_cloth, master_wav)

    # Acoustic sync drift & hold-window silence verification
    sync_check = measure_acoustic_sync(stems_dir / 'stem_01_footsteps.wav', [c for c in accepted_cues if c['type'] == 'foot_contact'], raw_motion['hold_windows']['G03'])
    brake_sync = measure_acoustic_sync(stems_dir / 'stem_02_brake_impact.wav', [c for c in accepted_cues if c['type'] != 'foot_contact'], [])
    all_per_cue = sorted(sync_check['per_cue'] + brake_sync['per_cue'], key=lambda x: x['frame'])
    max_drift_ms = max((c['drift_ms'] for c in all_per_cue), default=0.0)
    max_drift_frames = round(max_drift_ms / (1000.0 / FPS), 3)
    print(f'AUDIO_SYNC_OK: maxDrift={max_drift_ms:.2f}ms ({max_drift_frames:.3f}f) holdViolations={len(sync_check["hold_window_violations"])}')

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

    # 8. Contact sheet & key seam frames
    probe_frames = [0, 24, 42, 60, 76, 88, 100, 110, 126, 142, 162, 196]
    sheet_path = OUT / 'pilot01_contact_sheet.jpg'
    make_contact_sheet(probe_frames, audits_by_f, sheet_path, cols=4, tw=270, th=480)
    for f in (24, 76, 110, 162, 178):
        Image.open(FRAMES_DIR / f'F{f:04d}.png').save(OUT / f'seam_F{f:03d}.png')

    # 9. Compute visual QA summary
    clipped = [a['frame'] for a in audits if a['clip']['clipped']]
    min_clear = min(a['clip']['minClearanceM'] for a in audits)
    max_slip_mm = max(a['plantedSlipMm'] for a in audits)
    max_raw_slip_mm = max(a['rawSlipMm'] for a in audits)
    out_of_frame = [a['frame'] for a in audits if not a['actorInFrame']]
    max_hip_dx = max(abs(audits[i]['hipX'] - audits[i - 1]['hipX']) for i in range(1, len(audits)))

    manifest = {
        'pilotId': 'WIT-LIBRARY-INTEGRATION-PILOT-01',
        'branch': 'wit/library/integration-pilot',
        'baseSha': '34454611e939697471028319316fea24394e624b',
        'internalOnly': True,
        'commercialLicenseApproved': False,
        'libraries': {
            name: {'branch': PINNED[name]['branch'], 'sha': full_shas[name], 'shortSha': full_shas[name][:7]}
            for name in PINNED
        },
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
            },
            'motion': {
                'ids': selected_mots + ['idleBreath'],
                'blendMethod': 'F3Rig.sequence F3 Blend + hem() skirt + planted-foot root lock (adapted from d376b10:transition.cjs/adapter.js)',
                'timeline': [
                    {'frames': [0, 24],   'motion': 'idleBreath', 'cam': 'CAM-MV-03', 'dir': 'DIR-CT-01'},
                    {'frames': [24, 76],  'motion': 'f3.walk',    'cycles': 2, 'blend': 6, 'cam': 'CAM-MV-03', 'dir': 'DIR-CH-01'},
                    {'frames': [76, 110], 'motion': 'f3.run',     'cycles': 2, 'blend': 8, 'cam': 'CAM-AC-01', 'dir': 'DIR-CH-01'},
                    {'frames': [110, 142], 'motion': 'f3.brake',  'cycles': 1, 'blend': 8, 'cam': 'CAM-MV-01', 'dir': 'DIR-RX-03'},
                    {'frames': [142, 178], 'motion': 'f3.turn',   'cycles': 1, 'blend': 8, 'cam': 'CAM-MV-01', 'dir': 'DIR-RX-03'},
                    {'frames': [178, 216], 'motion': 'idleBreath', 'cycles': 1, 'blend': 6, 'cam': 'CAM-FR-02', 'dir': 'DIR-ST-02'},
                ],
            },
            'camera': {
                'stage': 'WIT CAMERA BAY 01 (reused from 5390d9b:test_stage.js)',
                'presets': selected_cams,
                'engineApi': '3445461:.agents/skills/wit-stage-onescene/engine/camera_rig.js',
            },
            'audio': {
                'selector': '81afe91:creative/library/audio/motion_audio_selector.py',
                'surface': raw_motion['surface'],
                'holdWindows': raw_motion['hold_windows'],
                'soundIdsUsed': sorted({c['sound_id'] for c in accepted_cues} | {'FL_CLOTH_MOVEMENT_RUSTLE', 'SYS_MIX_LOUDNORM_14'}),
                'old32EventsReused': False,
                'syntheticGuardProbePass': True,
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
            'stems': [st1, st2, st3],
            'contactSheet': 'output/pilot01_contact_sheet.jpg',
        },
        'qa': {
            'seekDeterminismHashes': {'F050': h50a, 'F155': h155a},
            'travelSpanM': stage_info['spanM'],
            'laneZ_m': stage_info['laneZ'],
            'xRangeM': stage_info['xRangeM'],
            'maxHipStepDxM': round(max_hip_dx, 4),
            'maxPlantedSlipMm': round(max_slip_mm, 4),
            'maxRawSlipBeforeLockMm': round(max_raw_slip_mm, 4),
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
            'audioHoldWindowViolations': sync_check['hold_window_violations'],
            'uncoveredMotionNotes': raw_motion['uncovered_motion_notes'],
        },
        'events': accepted_cues,
        'clothFollowEvents': cloth_follow_events,
        'acousticSync': all_per_cue,
    }
    (HERE / 'manifest.json').write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + '\n', encoding='utf8')

    # 10. Write events_table.md
    ev_lines = [
        '# ตาราง Event → Frame → Sound ID (Pilot 01)',
        '',
        f'- **Surface:** `{raw_motion["surface"]}` · **FPS:** `24` (`[0, {TOTAL_FRAMES})`, `9.00s`)',
        f'- **Hold Windows (`per_actor_dict`):** `{json.dumps(raw_motion["hold_windows"])}` *(ไม่สร้างเสียงก้าวช่วงหยุดนิ่ง)*',
        f'- **Accepted:** `{resolved["accepted_count"]}` · **Rejected:** `{resolved["rejected_count"]}` · **ไม่นำ 32 events เดิมมาวางซ้ำ**',
        '',
        '| # | Frame | Time (s) | Motion | Type | Part | Speed (m/s) | Pan | Sound ID | Status | Sync Drift (ms / f) |',
        '| :-: | :-: | :-: | :--- | :--- | :--- | :-: | :-: | :--- | :-: | :-: |',
    ]
    sync_by_f = {(c['frame'], c['sound_id']): c for c in all_per_cue}
    for i, c in enumerate(accepted_cues, 1):
        sc = sync_by_f.get((c['frame'], c['sound_id']), {'drift_ms': 0.0, 'drift_frames': 0.0})
        ev_lines.append(
            f"| {i} | `F{c['frame']:03d}` | `{c['time_sec']:.3f}` | `{c['motion']}` | `{c['type']}` | `{c['part']}` | "
            f"`{c['params']['speed_mps']:.3f}` | `{c['params']['pan']:+.3f}` | `{c['sound_id']}` | `{c['catalog_status']}` | "
            f"`{sc['drift_ms']:.2f} ms` (`{sc['drift_frames']:.3f}f`) |"
        )
    for cf in cloth_follow_events:
        ev_lines.append(
            f"| + | `F{cf['frame']:03d}` | `{cf['time_sec']:.3f}` | `follow` | `cloth` | `garment` | `—` | `{cf['params']['pan']:+.3f}` | "
            f"`{cf['sound_id']}` | `READY` | `1f follow brake_stop` |"
        )
    if raw_motion['uncovered_motion_notes']:
        ev_lines += ['', '## เหตุการณ์ที่ไม่มี Contract เฉพาะ (ไม่เดาเสียง)']
        for note in raw_motion['uncovered_motion_notes']:
            ev_lines.append(f"- `F{note['frame']:03d}` (`{note['motion']}`): {note['note']}")
    (HERE / 'events_table.md').write_text('\n'.join(ev_lines) + '\n', encoding='utf8')

    print(
        f'PILOT01_OK in {time.time() - t0:.1f}s | '
        f'slip={max_slip_mm:.4f}mm (raw={max_raw_slip_mm:.2f}mm) | '
        f'clipped={len(clipped)} (minClear={min_clear:.3f}m) | '
        f'outOfFrame={len(out_of_frame)} | '
        f'audio={resolved["accepted_count"]} accepted, maxDrift={max_drift_ms:.2f}ms ({max_drift_frames:.3f}f), '
        f'holdViolations={len(sync_check["hold_window_violations"])}'
    )


if __name__ == '__main__':
    main()
