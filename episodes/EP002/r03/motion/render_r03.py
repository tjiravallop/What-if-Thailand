#!/usr/bin/env python3
"""EP002 R03 G5 Full Motion Production Runner (39 Shots · 3,360 Frames @ 24fps).

Render Node Ubuntu 24.04 LTS x86_64 (32 vCPU / 64 GB RAM):
  1. Offline check (timing, 39 shots, assets, P9 actor/motion audit):
       .venv/bin/python episodes/EP002/r03/motion/render_r03.py plan
  2. Contact Sheet (39 shots / 42 key panels):
       .venv/bin/python episodes/EP002/r03/motion/render_r03.py contact-sheet --workers 8
  3. Full Preview 540x960 (140s, real 36 WAVs + SFX + SRT):
       .venv/bin/python episodes/EP002/r03/motion/render_r03.py render --small --workers 12
  4. Full Master 1080x1920 (140s, H.264 BT.709, AAC 48kHz, -14 LUFS, SRT):
       .venv/bin/python episodes/EP002/r03/motion/render_r03.py render --full --workers 12
"""
import argparse
import concurrent.futures as cf
import csv
import functools
import hashlib
import http.server
import json
import os
import re
import shutil
import socketserver
import subprocess as sp
import sys
import tempfile
import threading
import time
from pathlib import Path

MOTION_DIR = Path(__file__).resolve().parent
R03_DIR = MOTION_DIR.parent
EP_DIR = R03_DIR.parent
REPO_ROOT = MOTION_DIR.parents[3]
WIT_SCRIPTS = REPO_ROOT / '.agents/skills/wit-production/scripts'
RIG_DIR = REPO_ROOT / 'creative/pose_rig'
AUDIO_DIR = R03_DIR / 'audio'
LOCKED_CSV = AUDIO_DIR / 'EP002_R03_timing_locked.csv'
AUDIO_EP_JSON = AUDIO_DIR / 'episode.json'
LOCKED_SRT = AUDIO_DIR / 'EP002_R03.srt'
SFX_PLAN_JSON = AUDIO_DIR / 'sfx_plan.json'
DEFAULT_VOICE_DIR = AUDIO_DIR / 'voice'
EP001_REF_MP4 = REPO_ROOT / 'episodes/EP001/v1.4/g6/r2/EP001-G6-R2-Review.mp4'
REF_STILLS_DIR = MOTION_DIR / 'cache/ref_stills'

sys.path.insert(0, str(MOTION_DIR))
sys.path.insert(0, str(WIT_SCRIPTS))

FPS = 24
TOTAL_FRAMES = 3360
SILENT_SHOTS = frozenset({'R03_SC03_SH18', 'R03_SC05_SH27', 'R03_SC06_SH36', 'R03_SC06_SH38', 'R03_SC06_SH39'})

# 42 Contact Sheet panels covering ALL 39 shots + critical mid-shot reveals (SH27 eyes, SH28 beep/flee, SH36 green)
CONTACT_PANELS = [
    ('R03_SC01_SH01', 42, 'SH01 Mirror Hook'),
    ('R03_SC01_SH02', 44, 'SH02 Option B Title'),
    ('R03_SC01_SH03', 56, 'SH03 EP.02 17:55'),
    ('R03_SC01_SH04', 44, 'SH04 BTS 17:50'),
    ('R03_SC01_SH05', 56, 'SH05 3 Bitten'),
    ('R03_SC01_SH06', 44, 'SH06 Phone F0'),
    ('R03_SC02_SH07', 52, 'SH07 2 Rings'),
    ('R03_SC02_SH08', 48, 'SH08 T30 Taxi+01A'),
    ('R03_SC02_SH09', 50, 'SH09 17:55 Charm'),
    ('R03_SC02_SH10', 64, 'SH10 690 + Knock'),
    ('R03_SC02_SH11', 46, 'SH11 Split Hand'),
    ('R03_SC02_SH12', 36, 'SH12 G02 Run'),
    ('R03_SC03_SH13', 84, 'SH13 T28 Pa Jim'),
    ('R03_SC03_SH14', 54, 'SH14 Chat Drop'),
    ('R03_SC03_SH15', 48, 'SH15 Side Driver'),
    ('R03_SC03_SH16', 42, 'SH16 TopDown 3Lane'),
    ('R03_SC03_SH17', 26, 'SH17 2.5D Amb'),
    ('R03_SC03_SH18', 32, 'SH18 Bandage Drop'),
    ('R03_SC04_SH19', 64, 'SH19 T44 G01 085'),
    ('R03_SC04_SH20', 54, 'SH20 T37 Nurse+G03'),
    ('R03_SC04_SH21', 48, 'SH21 G03 Tape'),
    ('R03_SC04_SH22', 56, 'SH22 G03 Exit 135'),
    ('R03_SC04_SH23', 48, 'SH23 G01 Sit 085'),
    ('R03_SC04_SH24', 36, 'SH24 Bin 084'),
    ('R03_SC05_SH25', 45, 'SH25 T32 24A 18:55'),
    ('R03_SC05_SH26', 46, 'SH26 Mirror Loom'),
    ('R03_SC05_SH27', 20, 'SH27A Dark Sil'),
    ('R03_SC05_SH27', 58, 'SH27B White Eyes'),
    ('R03_SC05_SH28', 11, 'SH28A Beep [ติ๊ด!]'),
    ('R03_SC05_SH28', 36, 'SH28B 24A Twist'),
    ('R03_SC05_SH28', 78, 'SH28C T34 Flee'),
    ('R03_SC05_SH29', 48, 'SH29 Green Light'),
    ('R03_SC05_SH30', 48, 'SH30 180° Flee'),
    ('R03_SC05_SH31', 50, 'SH31 Empty 085'),
    ('R03_SC05_SH32', 56, 'SH32 Rewind F-2'),
    ('R03_SC06_SH33', 68, 'SH33 Zoom Tape'),
    ('R03_SC06_SH34', 32, 'SH34 G03 Reveal'),
    ('R03_SC06_SH35', 56, 'SH35 T47 Stagger'),
    ('R03_SC06_SH36', 58, 'SH36 Scan Green'),
    ('R03_SC06_SH37', 50, 'SH37 Shift Queue'),
    ('R03_SC06_SH38', 46, 'SH38 Night Chat'),
    ('R03_SC06_SH39', 24, 'SH39 EP.03 Card'),
]


class _QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, fmt, *args):
        pass


class _ThreadingHTTPServer(socketserver.ThreadingMixIn, http.server.HTTPServer):
    daemon_threads = True
    allow_reuse_address = True


def start_repo_server():
    handler = functools.partial(_QuietHandler, directory=str(REPO_ROOT))
    srv = _ThreadingHTTPServer(('127.0.0.1', 0), handler)
    port = srv.server_address[1]
    t = threading.Thread(target=srv.serve_forever, daemon=True)
    t.start()
    return srv, port


def write_atomic_text(dest_dir: Path, filename: str, content: str):
    dest_dir.mkdir(parents=True, exist_ok=True)
    fd, tmp_path = tempfile.mkstemp(dir=dest_dir, prefix='.tmp_')
    try:
        with os.fdopen(fd, 'w', encoding='utf-8') as f:
            f.write(content)
        Path(tmp_path).replace(dest_dir / filename)
    except Exception:
        Path(tmp_path).unlink(missing_ok=True)
        raise


def get_chrome_executable():
    # Per AGENTS.md: os.getenv('CHROME') or shutil.which('chromium'); fallback to Playwright bundled Chromium if None
    return os.getenv('CHROME') or shutil.which('chromium') or None


def ensure_rig_bundles():
    required_files = [RIG_DIR / 'output' / name for name in ('f3-rig.js', 'f3-wardrobe.js', 'f3-scenes.js')]
    src_mtime = max(
        (p.stat().st_mtime for p in (RIG_DIR / 'p9').rglob('*.js') if p.is_file()),
        default=0.0,
    )
    need_build = not all(p.is_file() for p in required_files) or any(p.stat().st_mtime < src_mtime for p in required_files)
    if need_build:
        print('[build] Building fresh F3 Rig + P9 bundles via creative/pose_rig/build.mjs ...', flush=True)
        sp.run(['node', 'build.mjs'], cwd=RIG_DIR, check=True)
    return required_files


def ensure_ep001_ref_stills():
    """Atomically extract the 2 EP001 continuity stills (f1601, f2450) into gitignored cache/ref_stills/."""
    REF_STILLS_DIR.mkdir(parents=True, exist_ok=True)
    if not EP001_REF_MP4.is_file():
        raise FileNotFoundError(f'Missing EP001 continuity source video: {EP001_REF_MP4}')
    out_files = []
    for frame_no in (1601, 2450):
        dest = REF_STILLS_DIR / f'ep001_f{frame_no}.jpg'
        if not dest.is_file():
            fd, tmp = tempfile.mkstemp(dir=REF_STILLS_DIR, prefix=f'.tmp_f{frame_no}_', suffix='.jpg')
            os.close(fd)
            try:
                sp.run([
                    'ffmpeg', '-v', 'error', '-y', '-ss', f'{frame_no / 24.0:.6f}',
                    '-i', str(EP001_REF_MP4), '-frames:v', '1', '-q:v', '2', tmp,
                ], check=True)
                Path(tmp).replace(dest)
            except Exception:
                Path(tmp).unlink(missing_ok=True)
                raise
        out_files.append(dest)
    return out_files


def load_locked_r03():
    ep = json.loads(AUDIO_EP_JSON.read_text(encoding='utf-8-sig'))
    sfx_plan = json.loads(SFX_PLAN_JSON.read_text(encoding='utf-8-sig'))
    srt_text = LOCKED_SRT.read_text(encoding='utf-8-sig')
    with LOCKED_CSV.open('r', encoding='utf-8-sig', newline='') as f:
        csv_rows = list(csv.DictReader(f))

    # Collapse multi-line shots (SH08, SH28) to unique 39 shots in order
    csv_shots = []
    seen = set()
    for row in csv_rows:
        sid = row['shot'].strip()
        if sid in seen:
            continue
        seen.add(sid)
        csv_shots.append({
            'id': sid,
            'start': int(row['shot_start_frame']),
            'end': int(row['shot_end_frame_exclusive']),
            'frames': int(row['shot_frames']),
        })

    if len(csv_shots) != 39 or len(ep['shots']) != 39:
        raise ValueError(f'Expected 39 shots: CSV={len(csv_shots)}, episode.json={len(ep["shots"])}')

    total = 0
    timeline = []
    for c_sh, j_sh in zip(csv_shots, ep['shots']):
        sid = c_sh['id']
        if (
            j_sh['id'] != sid
            or j_sh['frames'] != c_sh['frames']
            or j_sh['target_start_frame'] != c_sh['start']
            or j_sh['target_end_frame_exclusive'] != c_sh['end']
        ):
            raise ValueError(f'Timing lock mismatch on {sid}: CSV={c_sh} vs JSON={j_sh["target_start_frame"]}..{j_sh["target_end_frame_exclusive"]}')
        if c_sh['start'] != total:
            raise ValueError(f'Non-contiguous start on {sid}: expected {total}, got {c_sh["start"]}')
        if sid in SILENT_SHOTS and not j_sh.get('silent_speech'):
            raise ValueError(f'{sid} must remain 100% silent_speech=true')
        timeline.append(c_sh)
        total += c_sh['frames']

    if total != TOTAL_FRAMES:
        raise ValueError(f'Locked total frames must be {TOTAL_FRAMES}, got {total}')

    # Verify locked 8-frame beep at f2288 in sfx_plan.json
    beep_cues = [c for c in sfx_plan.get('special_cues', []) if c.get('id') == 'CENSOR_BEEP_SH28']
    if not beep_cues or beep_cues[0]['start_frame'] != 2288 or beep_cues[0]['frames'] != 8:
        raise ValueError('Locked CENSOR_BEEP_SH28 must be at frame 2288 (8 frames)')

    return ep, sfx_plan, srt_text, timeline


def _parse_srt_ms(ts: str) -> int:
    hh, mm, ss_ms = ts.strip().split(':')
    ss, ms = ss_ms.split(',')
    return (int(hh) * 3600 + int(mm) * 60 + int(ss)) * 1000 + int(ms)


def _fmt_srt_ms(ms: int) -> str:
    ms = max(0, int(round(ms)))
    return f'{ms // 3600000:02}:{ms // 60000 % 60:02}:{ms // 1000 % 60:02},{ms % 1000:03}'


def slice_srt_text(srt_text: str, start_frame: int, end_frame: int) -> str:
    """Shift and filter locked EP002_R03.srt entries for a partial [start_frame, end_frame) clip."""
    t0_ms = round(start_frame * 1000 / FPS)
    t1_ms = round(end_frame * 1000 / FPS)
    out = []
    idx = 0
    for block in re.split(r'\r?\n\r?\n+', srt_text.strip()):
        lines = [ln.strip() for ln in block.splitlines() if ln.strip()]
        if len(lines) < 3 or '-->' not in lines[1]:
            continue
        a_s, b_s = lines[1].split('-->')
        a = _parse_srt_ms(a_s)
        b = _parse_srt_ms(b_s)
        if b <= t0_ms or a >= t1_ms:
            continue
        na = max(0, a - t0_ms)
        nb = min(t1_ms - t0_ms, b - t0_ms)
        if nb <= na:
            continue
        idx += 1
        body = '\n'.join(lines[2:])
        out.append(f'{idx}\n{_fmt_srt_ms(na)} --> {_fmt_srt_ms(nb)}\n{body}\n\n')
    return ''.join(out)


def probe_video(path: Path, expected_frames: int, w: int, h: int, check_audio: bool = False):
    out = sp.check_output(['ffprobe', '-v', 'error', '-show_streams', '-of', 'json', str(path)])
    streams = json.loads(out)['streams']
    v = next(s for s in streams if s['codec_type'] == 'video')
    if (v['width'], v['height'], v['avg_frame_rate'], int(v['nb_frames'])) != (w, h, '24/1', expected_frames):
        raise ValueError(f"{path.name}: stream mismatch ({v['width']}x{v['height']} {v['avg_frame_rate']} {v['nb_frames']}f != {w}x{h} 24/1 {expected_frames}f)")
    if check_audio:
        a = next(s for s in streams if s['codec_type'] == 'audio')
        if a['channels'] != 2 or int(a['sample_rate']) != 48000 or abs(float(a['duration']) - expected_frames / 24.0) > 0.12:
            raise ValueError(f"{path.name}: audio mismatch (ch={a['channels']} sr={a['sample_rate']} dur={a['duration']})")
    sp.run(['ffmpeg', '-v', 'error', '-xerror', '-i', str(path), '-f', 'null', '-'], check=True)


def compute_base_hash(rig_files):
    h = hashlib.sha256()
    for p in list(rig_files) + [
        MOTION_DIR / 'r03_stage.html',
        MOTION_DIR / 'r03_director.js',
        REPO_ROOT / '.agents/skills/wit-production/scripts/camera_scale.js',
        LOCKED_CSV,
        LOCKED_SRT,
    ]:
        h.update(p.read_bytes())
    return h.hexdigest()


def _render_contact_worker(job):
    from playwright.sync_api import sync_playwright
    panel_idx, shot_id, local_frame, total_frames, label, out_png_str, width, height, scale_out = job
    out_png = Path(out_png_str)
    srv, port = start_repo_server()
    try:
        chrome = get_chrome_executable()
        with sync_playwright() as pw:
            browser = pw.chromium.launch(headless=True, args=['--disable-gpu'], executable_path=chrome)
            page = browser.new_page(viewport={'width': width, 'height': height})
            page.goto(f'http://127.0.0.1:{port}/episodes/EP002/r03/motion/r03_stage.html', wait_until='load')
            page.evaluate('([sid, sc]) => window.EP002R03Stage.init(sid, sc)', [shot_id, scale_out])
            page.evaluate('([sid, f, tot]) => window.EP002R03Stage.renderFrame(sid, f, tot)', [shot_id, local_frame, total_frames])
            page.evaluate('() => new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)))')
            png_bytes = page.screenshot(type='png')
            browser.close()
        fd, tmp = tempfile.mkstemp(dir=out_png.parent, prefix='.tmp_panel_')
        try:
            with os.fdopen(fd, 'wb') as f:
                f.write(png_bytes)
            Path(tmp).replace(out_png)
        except Exception:
            Path(tmp).unlink(missing_ok=True)
            raise
        return panel_idx, shot_id, local_frame, label, str(out_png)
    finally:
        srv.shutdown()
        srv.server_close()


def _render_shot_worker(job):
    from playwright.sync_api import sync_playwright
    shot_id, f_start, f_end, total_frames, width, height, scale_out, cache_dir_str, digest_hex = job
    n_render = f_end - f_start
    cache_dir = Path(cache_dir_str)
    cache_dir.mkdir(parents=True, exist_ok=True)
    tag = f'{shot_id}_{f_start}_{f_end}-{digest_hex[:14]}'
    clip_name = f'{tag}.mp4'
    contacts_name = f'{tag}.contacts.json'
    qa_name = f'{tag}.qa.json'
    clip_path = cache_dir / clip_name
    contacts_path = cache_dir / contacts_name
    qa_path = cache_dir / qa_name

    if clip_path.is_file() and contacts_path.is_file() and qa_path.is_file():
        try:
            probe_video(clip_path, n_render, width, height)
            return (
                shot_id, f_start, clip_name,
                json.loads(contacts_path.read_text(encoding='utf-8')),
                json.loads(qa_path.read_text(encoding='utf-8')),
                0.0, True,
            )
        except Exception:
            pass

    t0 = time.perf_counter()
    srv, port = start_repo_server()
    shot_contacts = []
    shot_qa = []
    try:
        chrome = get_chrome_executable()
        with tempfile.TemporaryDirectory(dir=cache_dir, prefix=f'.work_{shot_id}_') as tmp:
            tmp_mp4 = Path(tmp) / clip_name
            with sync_playwright() as pw:
                browser = pw.chromium.launch(headless=True, args=['--disable-gpu'], executable_path=chrome)
                page = browser.new_page(viewport={'width': width, 'height': height})
                page.goto(f'http://127.0.0.1:{port}/episodes/EP002/r03/motion/r03_stage.html', wait_until='load')
                page.evaluate('([sid, sc]) => window.EP002R03Stage.init(sid, sc)', [shot_id, scale_out])

                cmd = [
                    'ffmpeg', '-v', 'error', '-framerate', '24', '-f', 'image2pipe', '-c:v', 'png', '-i', '-',
                    '-an', '-c:v', 'libx264', '-threads', '2', '-crf', '16', '-preset', 'fast',
                    '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709',
                    str(tmp_mp4),
                ]
                with sp.Popen(cmd, stdin=sp.PIPE) as enc:
                    for lf in range(f_start, f_end):
                        res = page.evaluate('([sid, f, tot]) => window.EP002R03Stage.renderFrame(sid, f, tot)', [shot_id, lf, total_frames])
                        png_bytes = page.screenshot(type='png')
                        enc.stdin.write(png_bytes)
                        for ev in res.get('contacts', []):
                            shot_contacts.append(ev)
                        if res.get('qa') is not None:
                            shot_qa.append({'localFrame': lf, 'heads': res['qa'].get('heads', []), 'poses': res['qa'].get('poses', [])})
                    enc.stdin.close()
                    if enc.wait() != 0:
                        raise RuntimeError(f'FFmpeg encode failed for {shot_id}')
                browser.close()
            probe_video(tmp_mp4, n_render, width, height)
            tmp_mp4.replace(clip_path)
            write_atomic_text(cache_dir, contacts_name, json.dumps(shot_contacts, indent=2))
            write_atomic_text(cache_dir, qa_name, json.dumps(shot_qa, separators=(',', ':')))
        return shot_id, f_start, clip_name, shot_contacts, shot_qa, round(time.perf_counter() - t0, 2), False
    finally:
        srv.shutdown()
        srv.server_close()


def cmd_plan(args):
    from qc_checks import run_all_qc, print_report

    ep, sfx_plan, srt_text, timeline = load_locked_r03()
    ensure_rig_bundles()
    ensure_ep001_ref_stills()

    # Verify all static image assets referenced in r03_director.js exist on disk
    director_text = (MOTION_DIR / 'r03_director.js').read_text(encoding='utf-8')
    refs = set(re.findall(r"'(creative/[^']+|episodes/EP002/[^']+)'", director_text))
    missing = sorted(r for r in refs if not (REPO_ROOT / r).is_file())
    if missing:
        raise FileNotFoundError(f'Missing asset files referenced in r03_director.js: {missing}')

    # Verify all 39 shot IDs exist in r03_director.js switch cases
    for sh in timeline:
        if f"case '{sh['id']}':" not in director_text:
            raise ValueError(f"Shot {sh['id']} missing from r03_director.js!")

    # Automated Node P9 actor/motion compatibility audit across ALL 39 shots
    audit_js = r"""
const fs = require('fs'), vm = require('vm');
const r = require('./creative/pose_rig/output/f3-rig.js');
const w = require('./creative/pose_rig/output/f3-wardrobe.js');
const ctx = {globalThis:{},console,Math,Object,Array,Map,Set,Promise,Number,String,Error,JSON,parseInt,F3Rig:r,F3Wardrobe:w};
ctx.globalThis = ctx;
vm.runInNewContext(fs.readFileSync('./creative/pose_rig/output/f3-scenes.js','utf8'), ctx);
const S = ctx.F3Scenes;
const pairs = ['26/26A','W08/T08','W16/T16','01/01A','10/10A','13/13A','19/19A','24/24A'];
const motions = ['freeze','talk','wave','shrug','scroll','drive','sit','whip','flee','f3.walk','f3.walkBrisk','f3.walkHeavy','f3.hurtStagger','point'];
let checked = 0;
for (const pair of pairs) {
  for (const mot of motions) {
    const res = S.resolveMotion(mot) || mot;
    for (const ang of [0, 45, 135, 180, 270, 315]) {
      const fr = S.sample(res, 0.35, pair, {face: 'worry'});
      S.project(fr, ang);
      checked++;
    }
  }
}
// Also verify all 5 zombie 0/180 modes in work @ 9a917a7
for (const mot of ['zIdleTwitch','zWalkDrag','zWalkLurch','zRunChase','zBiteLunge']) {
  const res = S.resolveMotion(mot) || mot;
  for (const ang of [0, 180]) {
    const fr = S.sample(res, 0.35, '01/Z01', {});
    S.project(fr, ang);
    checked++;
  }
}
console.log(`actor_motion_audit: PASS (${pairs.length} human pairs + Z01 5-mode, ${checked} poses verified, 0 errors)`);
"""
    audit_out = sp.check_output(['node', '-e', audit_js], cwd=REPO_ROOT, text=True).strip()
    print(f'[plan] {audit_out}')
    print(f'[plan] PASS: 39 shots | {TOTAL_FRAMES} frames ({TOTAL_FRAMES/FPS:.2f}s) | {len(refs)} assets verified | 0 missing')
    print(f'[plan] Locked silent-speech shots: {sorted(SILENT_SHOTS)} | Censor beep: f2288 (8f)')

    sub_style = {'FontSize': 13, 'Bold': -1, 'Outline': 2, 'Shadow': 0, 'MarginV': 54, 'MarginL': 18, 'MarginR': 34}
    tracks_for_qc = [{'at': 2288, 'beep': 8}]
    report = run_all_qc(srt_text, timeline, tracks_for_qc, None, sub_style, True, width=1080, height=1920, fps=24)
    print_report(report)


def cmd_contact_sheet(args):
    from PIL import Image, ImageDraw

    ep, _, _, timeline = load_locked_r03()
    ensure_rig_bundles()
    ensure_ep001_ref_stills()
    shot_map = {s['id']: s for s in timeline}

    out_dir = MOTION_DIR / 'output/contact_sheet'
    panels_dir = out_dir / 'panels'
    panels_dir.mkdir(parents=True, exist_ok=True)

    selected = CONTACT_PANELS
    if args.shots:
        allow = {s.strip() for s in args.shots.split(',') if s.strip()}
        selected = [p for p in CONTACT_PANELS if p[0] in allow]
        if not selected:
            raise ValueError(f'No matching panels for --shots {args.shots}')

    pw_w, pw_h, sc = 540, 960, 0.5
    jobs = []
    for idx, (sid, lf, label) in enumerate(selected):
        tot_f = shot_map[sid]['frames']
        lf_clamped = min(lf, tot_f - 1)
        out_png = panels_dir / f'{idx:02d}_{sid}_f{lf_clamped:03d}.png'
        jobs.append((idx, sid, lf_clamped, tot_f, label, str(out_png), pw_w, pw_h, sc))

    t0 = time.perf_counter()
    workers = max(1, min(args.workers, len(jobs)))
    print(f'[contact-sheet] Rendering {len(jobs)} panels across 39 shots ({pw_w}x{pw_h}) with {workers} workers ...', flush=True)
    if workers > 1:
        with cf.ProcessPoolExecutor(max_workers=workers) as pool:
            results = list(pool.map(_render_contact_worker, jobs))
    else:
        results = [_render_contact_worker(j) for j in jobs]
    results.sort(key=lambda r: r[0])

    # Assemble 6-column Contact Sheet JPG (7 rows x 6 cols = 42 panels)
    cols = 6 if len(results) >= 12 else min(4, len(results))
    rows = (len(results) + cols - 1) // cols
    tw, th = 320, 568
    header_h = 28
    sheet = Image.new('RGB', (cols * tw, rows * (th + header_h)), (10, 14, 22))
    for i, (idx, sid, lf, label, png_path) in enumerate(results):
        im = Image.open(png_path).convert('RGB').resize((tw, th), Image.Resampling.LANCZOS)
        c, r = i % cols, i // cols
        x0, y0 = c * tw, r * (th + header_h)
        draw = ImageDraw.Draw(sheet)
        draw.rectangle([x0, y0, x0 + tw, y0 + header_h], fill=(20, 28, 42))
        draw.text((x0 + 8, y0 + 7), f'{i+1:02d}. {label} (f{lf})', fill=(248, 250, 252))
        sheet.paste(im, (x0, y0 + header_h))

    jpg_name = 'EP002_R03_contact_sheet_39shots.jpg' if not args.shots else 'EP002_R03_spot_check.jpg'
    jpg_path = out_dir / jpg_name
    sheet.save(jpg_path, quality=90)
    if not args.shots:
        # Also save tracked review copy in motion folder for quick GitHub/00 inspection
        shutil.copy2(jpg_path, MOTION_DIR / 'EP002_R03_contact_sheet_39shots.jpg')

    cards = []
    for i, (idx, sid, lf, label, png_path) in enumerate(results):
        rel = Path(png_path).relative_to(out_dir).as_posix()
        cards.append(f'<figure><img src="{rel}" loading="lazy"><figcaption><b>{i+1:02d}. {label}</b> · {sid} f{lf}/{shot_map[sid]["frames"]}</figcaption></figure>')
    html = (
        '<!DOCTYPE html><html lang="th"><head><meta charset="utf-8"><title>EP002 R03 Contact Sheet (39 Shots)</title>'
        '<style>body{background:#0b0e18;color:#f8fafc;font-family:sans-serif;padding:20px}'
        '.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(240px,1fr));gap:14px}'
        'figure{margin:0;background:#141a2b;border:1px solid #2b354f;border-radius:10px;overflow:hidden}'
        'img{width:100%;display:block}figcaption{padding:8px 10px;font-size:13px;color:#cbd5e1}</style></head>'
        f'<body><h2>EP002 R03 G5 Contact Sheet ({len(results)} panels · 39 shots · 3,360f locked)</h2>'
        f'<div class="grid">{"".join(cards)}</div></body></html>'
    )
    write_atomic_text(out_dir, 'EP002_R03_contact_sheet.html', html)
    print(f'[contact-sheet] DONE in {time.perf_counter() - t0:.2f}s -> {jpg_path} ({sheet.size[0]}x{sheet.size[1]})')


def cmd_render(args):
    from mix_audio_r03 import assemble_r03_audio
    from qc_checks import run_all_qc, print_report

    ep, sfx_plan, srt_text, timeline = load_locked_r03()
    rig_files = ensure_rig_bundles()
    ensure_ep001_ref_stills()
    base_hash = compute_base_hash(rig_files)

    is_full = bool(args.full) and not bool(args.small)
    w, h, scale_out = (1080, 1920, 1.0) if is_full else (540, 960, 0.5)

    # Resolve frame window [start_frame, end_frame) either from --shots or --start/--end
    if args.shots:
        allow = [s.strip() for s in args.shots.split(',') if s.strip()]
        picked = [sh for sh in timeline if sh['id'] in allow]
        if not picked:
            raise ValueError(f'No shots matched --shots {args.shots}')
        start_frame = picked[0]['start']
        end_frame = picked[-1]['end']
        # Verify contiguous when muxing audio/subs
        if sum(s['frames'] for s in picked) != (end_frame - start_frame):
            raise ValueError('--shots must be contiguous for audio/subtitle muxing')
        clip_tag = args.name or f"{picked[0]['id']}_to_{picked[-1]['id']}"
    else:
        start_frame = max(0, args.start)
        end_frame = min(TOTAL_FRAMES, args.end)
        if end_frame <= start_frame:
            raise ValueError(f'Invalid range [{start_frame}, {end_frame})')
        clip_tag = args.name or ('EP002_R03_master' if (start_frame == 0 and end_frame == TOTAL_FRAMES and is_full)
                                 else ('EP002_R03_preview' if (start_frame == 0 and end_frame == TOTAL_FRAMES)
                                       else f'EP002_R03_f{start_frame:04d}_f{end_frame:04d}'))

    n_total = end_frame - start_frame
    is_whole_ep = (start_frame == 0 and end_frame == TOTAL_FRAMES)

    out_dir = MOTION_DIR / 'output' / (f'{w}p' if is_whole_ep else f'slices_{w}p')
    cache_dir = MOTION_DIR / 'cache' / f'shots_{w}'
    out_dir.mkdir(parents=True, exist_ok=True)
    cache_dir.mkdir(parents=True, exist_ok=True)

    # Build shot slice jobs overlapping [start_frame, end_frame)
    jobs = []
    shot_meta = {}
    for sh in timeline:
        if sh['end'] <= start_frame or sh['start'] >= end_frame:
            continue
        lf0 = max(0, start_frame - sh['start'])
        lf1 = min(sh['frames'], end_frame - sh['start'])
        sh_hash = hashlib.sha256(f"{base_hash}:{sh['id']}:{lf0}:{lf1}:{sh['frames']}:{w}x{h}".encode()).hexdigest()
        jobs.append((sh['id'], lf0, lf1, sh['frames'], w, h, scale_out, str(cache_dir), sh_hash))
        shot_meta[sh['id']] = sh

    # Fail fast if real voice WAVs are missing when not using --guide
    voice_dir = Path(args.voice_dir).resolve()
    if not args.guide and not args.video_only:
        with LOCKED_CSV.open('r', encoding='utf-8-sig', newline='') as f:
            rows = list(csv.DictReader(f))
        missing_v = []
        for row in rows:
            cid = row['cue_id'].strip()
            if not cid:
                continue
            vs, ve = int(row['voice_start_frame']), int(row['voice_end_frame'])
            if ve <= start_frame or vs >= end_frame:
                continue
            if not (voice_dir / f'{cid}.wav').is_file() and not (voice_dir / 'manual' / f'{cid}.wav').is_file():
                missing_v.append(cid)
        if missing_v:
            raise FileNotFoundError(
                f'Missing {len(missing_v)} real voice WAVs in {voice_dir}: {missing_v[:8]} '
                '(place real 36 WAVs in episodes/EP002/r03/audio/voice/ or pass --guide for Dev test)'
            )

    t_all = time.perf_counter()
    workers = max(1, min(args.workers, len(jobs)))
    print(f'[render] {clip_tag}: {len(jobs)} shot slices | {n_total}f ({n_total/FPS:.2f}s) | {w}x{h} @ 24fps | {workers} workers', flush=True)
    if workers > 1:
        with cf.ProcessPoolExecutor(max_workers=workers) as pool:
            results = list(pool.map(_render_shot_worker, jobs))
    else:
        results = [_render_shot_worker(j) for j in jobs]

    clip_paths = []
    all_contacts = []
    all_qa = []
    reused_n = 0
    for sid, lf0, clip_name, sh_contacts, sh_qa, sec, reused in results:
        if reused:
            reused_n += 1
        print(f'  [{"REUSE" if reused else f"RENDER {sec:.2f}s"}] {sid} -> {clip_name}', flush=True)
        clip_paths.append(cache_dir / clip_name)
        base_off = shot_meta[sid]['start']
        for ev in sh_contacts:
            all_contacts.append({**ev, 'shot': sid, 'frame': base_off + ev['localFrame']})
        for rec in sh_qa:
            all_qa.append({'shot': sid, 'frame': base_off + rec['localFrame'], 'heads': rec.get('heads', []), 'poses': rec.get('poses', [])})

    print(f'[render] Video stage done in {time.perf_counter() - t_all:.2f}s (reused {reused_n}/{len(results)} cached)', flush=True)

    # Atomic concat of shot clips into silent video
    silent_mp4 = out_dir / f'{clip_tag}_silent_{w}p.mp4'
    with tempfile.TemporaryDirectory(dir=out_dir, prefix='.concat_') as tmp:
        T = Path(tmp)
        parts_txt = T / 'parts.txt'
        parts_txt.write_text(''.join(f"file '{p.resolve()}'\n" for p in clip_paths), encoding='utf-8')
        tmp_silent = T / silent_mp4.name
        sp.run(['ffmpeg', '-v', 'error', '-f', 'concat', '-safe', '0', '-i', str(parts_txt), '-c', 'copy', str(tmp_silent)], check=True)
        probe_video(tmp_silent, n_total, w, h)
        tmp_silent.replace(silent_mp4)
    print(f'[concat] Verified {silent_mp4} ({n_total}f)', flush=True)

    if args.video_only:
        return

    # Write sliced/locked SRT + timeline + contacts atomically
    srt_slice = srt_text if is_whole_ep else slice_srt_text(srt_text, start_frame, end_frame)
    srt_name = f'{clip_tag}.srt'
    write_atomic_text(out_dir, srt_name, srt_slice)
    write_atomic_text(out_dir, f'{clip_tag}_contacts.json', json.dumps(all_contacts, indent=2))

    # Mix 48kHz stereo -14 LUFS audio
    mix_wav = out_dir / f'{clip_tag}_{"guide" if args.guide else "mix"}.wav'
    assemble_r03_audio(mix_wav, voice_dir=voice_dir, start_frame=start_frame, end_frame=end_frame, guide=args.guide, contacts=all_contacts)

    # Burn Thai subtitles + encode final H.264 BT.709 + AAC 48kHz + faststart
    burn = not args.no_burn_subs
    sub_style = {'FontSize': 13, 'Bold': -1, 'Outline': 2, 'Shadow': 0, 'MarginV': 54, 'MarginL': 18, 'MarginR': 34}
    out_mp4_name = f'{clip_tag}_{"guide_" if args.guide else ""}{w}p.mp4'
    final_mp4 = out_dir / out_mp4_name

    with tempfile.TemporaryDirectory(dir=out_dir, prefix='.mux_') as tmp:
        T = Path(tmp)
        vf = []
        if burn and (out_dir / srt_name).stat().st_size > 0:
            fonts_dir = (REPO_ROOT / 'creative/phase_05/f3_v3/art').resolve()
            style_parts = ['FontName=Noto Sans Thai'] + [f'{k}={v}' for k, v in sub_style.items()]
            vf = ['-vf', f"subtitles={srt_name}:fontsdir={fonts_dir}:force_style='{','.join(style_parts)}'"]
        tmp_out = T / out_mp4_name
        sp.run([
            'ffmpeg', '-v', 'error', '-i', silent_mp4.name, '-i', str(mix_wav), *vf,
            '-c:v', 'libx264', '-crf', '17', '-preset', 'fast', '-pix_fmt', 'yuv420p',
            '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709',
            '-c:a', 'aac', '-ar', '48000', '-ac', '2', '-b:a', '224k', '-movflags', '+faststart', str(tmp_out),
        ], cwd=out_dir, check=True)
        probe_video(tmp_out, n_total, w, h, check_audio=True)
        tmp_out.replace(final_mp4)

    # EBU R128 loudness summary
    lvl = sp.run(
        ['ffmpeg', '-hide_banner', '-nostats', '-i', str(final_mp4), '-vn', '-af', 'ebur128=peak=true', '-f', 'null', '-'],
        capture_output=True, text=True, check=True,
    )
    print('[loudness]\n' + lvl.stderr.split('Summary:')[-1].strip(), flush=True)

    if is_whole_ep:
        write_atomic_text(out_dir, 'timeline.json', json.dumps(timeline, indent=2))
        qc_frames = []
        for rec in all_qa:
            heads_box = []
            for h in rec.get('heads', []):
                if 'x0' in h and 'x1' in h and 'y0' in h and 'y1' in h:
                    heads_box.append(h)
                else:
                    cx, cy, r = h.get('x', 0), h.get('y', 0), h.get('r', 16)
                    heads_box.append({
                        'actor': h.get('actor') or h.get('id', '?'),
                        'layer': h.get('layer', 'hero'),
                        'sil': bool(h.get('sil', False)),
                        'x0': cx - r, 'x1': cx + r, 'y0': cy - r, 'y1': cy + r,
                    })
            qc_frames.append({**rec, 'heads': heads_box})
        write_atomic_text(out_dir, 'qa.json', json.dumps(qc_frames, separators=(',', ':')))
        report = run_all_qc(srt_text, timeline, [{'at': 2288, 'beep': 8}], qc_frames, sub_style, burn, width=1080, height=1920, fps=24)
        write_atomic_text(out_dir, 'qa_report.json', json.dumps(report, ensure_ascii=False, indent=2))
        print_report(report)
        sums = []
        for fn in (out_mp4_name, silent_mp4.name, srt_name, 'timeline.json', 'qa_report.json'):
            fp = out_dir / fn
            if fp.is_file():
                sums.append(f'{hashlib.sha256(fp.read_bytes()).hexdigest()}  {fn}\n')
        write_atomic_text(out_dir, 'SHA256SUMS', ''.join(sums))

    print(f'[DONE] Ready -> {final_mp4} ({n_total}f / {n_total/FPS:.2f}s)', flush=True)


def main():
    p = argparse.ArgumentParser(description='EP002 R03 G5 Full Motion Runner (39 Shots · 3,360 Frames)')
    sub = p.add_subparsers(dest='cmd', required=True)

    sub.add_parser('plan', help='Offline check: 39 shots, 3,360f G3 lock, assets, P9 compatibility & SRT QA')

    cs = sub.add_parser('contact-sheet', help='Render Contact Sheet across all 39 shots (42 key panels)')
    cs.add_argument('--workers', type=int, default=8)
    cs.add_argument('--shots', help='Optional comma-separated shot IDs')

    rn = sub.add_parser('render', help='Parallel render with Cache/Resume, real 36 WAVs + SFX + SRT')
    rn.add_argument('--small', action='store_true', help='Render 540x960 preview (default if --full not set)')
    rn.add_argument('--full', action='store_true', help='Render full 1080x1920 Master (H.264 BT.709, AAC 48kHz)')
    rn.add_argument('--workers', type=int, default=8, help='Parallel Chromium workers (12 recommended on 32 vCPU VM)')
    rn.add_argument('--start', type=int, default=0, help='Start frame inclusive [start, end)')
    rn.add_argument('--end', type=int, default=TOTAL_FRAMES, help='End frame exclusive [start, end)')
    rn.add_argument('--shots', help='Optional contiguous comma-separated shot IDs (e.g. R03_SC01_SH01,R03_SC01_SH02,R03_SC01_SH03)')
    rn.add_argument('--name', help='Optional output filename stem')
    rn.add_argument('--voice-dir', default=str(DEFAULT_VOICE_DIR), help='Directory with 36 real voice WAVs')
    rn.add_argument('--guide', action='store_true', help='Use guide cadence audio on Dev when real WAVs are not local')
    rn.add_argument('--video-only', action='store_true', help='Stop after silent video concat')
    rn.add_argument('--no-burn-subs', action='store_true', help='Skip burning Thai subtitles')

    args = p.parse_args()
    if args.cmd == 'plan':
        cmd_plan(args)
    elif args.cmd == 'contact-sheet':
        cmd_contact_sheet(args)
    elif args.cmd == 'render':
        cmd_render(args)


if __name__ == '__main__':
    main()
