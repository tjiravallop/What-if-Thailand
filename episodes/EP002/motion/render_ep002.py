#!/usr/bin/env python3
"""EP002 Full Motion Production Runner — Unified P9 + G5 (3346 frames @ 24fps, 1080x1920).

Two-stage VM workflow (Ubuntu 24.04 LTS x86_64, 32 vCPU / 64 GB RAM):
  1. Contact Sheet (20 shots / 28 key panels for owner review before full render):
       .venv/bin/python episodes/EP002/motion/render_ep002.py contact-sheet --workers 8
  2. Full 1080p Parallel Render + Cache/Resume + Real Voice Mix + QC:
       .venv/bin/python episodes/EP002/motion/render_ep002.py render --full --workers 8

Offline check (no browser render):
  python3 episodes/EP002/motion/render_ep002.py plan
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
EP_DIR = MOTION_DIR.parent
REPO_ROOT = MOTION_DIR.parents[2]
WIT_SCRIPTS = REPO_ROOT / '.agents/skills/wit-production/scripts'
RIG_DIR = REPO_ROOT / 'creative/pose_rig'
EPISODE_JSON = MOTION_DIR / 'ep002_episode_locked.json'
LOCKED_CSV = EP_DIR / 'audio/EP002_timing_locked.csv'
DEFAULT_VOICE_DIR = EP_DIR / 'audio/voice'

sys.path.insert(0, str(WIT_SCRIPTS))

# 28 Contact Sheet panels covering ALL 20 shots + critical mid-shot cuts/angles
CONTACT_PANELS = [
    ('SC01_SH01', 90,  'SH01 T19 Overpass Zoom'),
    ('SC01_SH02', 75,  'SH02 T25 Crowd + 17:55'),
    ('SC01_SH03', 35,  'SH03 T30 Crowd Exit'),
    ('SC01_SH03', 92,  'SH03 T30 01A Phone CU'),
    ('SC02_SH04', 24,  'SH04 T30 L:Taxi R:01A'),
    ('SC02_SH04', 68,  'SH04 T30 Window Shut'),
    ('SC02_SH05', 86,  'SH05 RIDE-TH 690 THB'),
    ('SC02_SH06', 66,  'SH06 T30 07A Helmet'),
    ('SC02_SH07', 80,  'SH07 T30 Sidewalk Full'),
    ('SC03_SH08', 95,  'SH08 T28 10A 18:10'),
    ('SC03_SH09', 112, 'SH09 Village Chat x3'),
    ('SC03_SH10', 64,  'SH10 T30 01A Shock'),
    ('SC03_SH11', 120, 'SH11 T19 Gridlock'),
    ('SC04_SH12', 55,  'SH12A T44 HERO Bandage'),
    ('SC04_SH12', 240, 'SH12B T37 Nurse 19A'),
    ('SC04_SH13', 32,  'SH13 T37 21A Wrist'),
    ('SC04_SH13', 155, 'SH13 T37 21A Exits'),
    ('SC04_SH14', 96,  'SH14 T37 HERO Hand CU'),
    ('SC04_SH14', 175, 'SH14 T37 HERO Sweat'),
    ('SC05_SH15', 45,  'SH15A T32 24A Wheel'),
    ('SC05_SH15', 125, 'SH15B T32 Mirror Z'),
    ('SC05_SH15', 205, 'SH15C T31 Rear Z Alone'),
    ('SC05_SH16', 42,  'SH16A T31 Z White Eyes'),
    ('SC05_SH16', 58,  'SH16B T32 24A [Beep]'),
    ('SC05_SH16', 158, 'SH16C T34 24A Flees'),
    ('SC05_SH17', 218, 'SH17 T47 21A + Scanner'),
    ('SC06_SH18', 110, 'SH18 T34 01A + Search'),
    ('SC06_SH19', 240, 'SH19 T14 Night Blackout'),
    ('SC06_SH20', 24,  'SH20 EP003 End Card'),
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


def ensure_rig_bundles():
    required_files = [RIG_DIR / 'output' / name for name in ('f3-rig.js', 'f3-wardrobe.js', 'f3-scenes.js')]
    if not all(p.is_file() for p in required_files):
        print('[build] Building F3 Rig + P9 bundles via creative/pose_rig/build.mjs ...', flush=True)
        sp.run(['node', 'build.mjs'], cwd=RIG_DIR, check=True)
    return required_files


def stamp_srt(frame_idx: int) -> str:
    ms = round(frame_idx * 1000 / 24)
    return f'{ms // 3600000:02}:{ms // 60000 % 60:02}:{ms // 1000 % 60:02},{ms % 1000:03}'


def load_locked_episode():
    ep = json.loads(EPISODE_JSON.read_text(encoding='utf-8-sig'))
    with LOCKED_CSV.open('r', encoding='utf-8-sig', newline='') as f:
        csv_rows = list(csv.DictReader(f))
    if len(csv_rows) != len(ep['shots']):
        raise ValueError(f"Shot count mismatch: CSV={len(csv_rows)} vs JSON={len(ep['shots'])}")
    total = 0
    srt_parts = []
    timeline = []
    sub_idx = 0
    for row, shot in zip(csv_rows, ep['shots']):
        sid = row['shot_id']
        sf = int(row['start_frame_24fps'])
        ef = int(row['end_exclusive'])
        fr = int(row['frames'])
        if shot['id'] != sid or shot['frames'] != fr or shot['start_frame'] != sf or shot['end_exclusive'] != ef:
            raise ValueError(f"Timing lock mismatch on {sid}: CSV=({sf},{ef},{fr}) vs JSON=({shot['start_frame']},{shot['end_exclusive']},{shot['frames']})")
        if sf != total:
            raise ValueError(f"Non-contiguous start frame on {sid}: expected {total}, got {sf}")
        if row['beep_range_reserved']:
            b0, b1 = map(int, row['beep_range_reserved'].split('-'))
            beeps = [tr for tr in ep.get('tracks', []) if 'beep' in tr]
            if not any(tr['at'] == b0 and tr['beep'] == (b1 - b0) for tr in beeps):
                raise ValueError(f"Locked beep mismatch on {sid}: expected {b0}..{b1}")
        prev_end = 0
        for st, sp_f, line in shot.get('captions', []):
            if not (isinstance(st, int) and isinstance(sp_f, int) and prev_end <= st < sp_f <= fr):
                raise ValueError(f"Invalid caption range in {sid}: {st}..{sp_f}")
            sub_idx += 1
            srt_parts.append(f"{sub_idx}\n{stamp_srt(total + st)} --> {stamp_srt(total + sp_f)}\n{line}\n\n")
            prev_end = sp_f
        timeline.append({'id': sid, 'start': sf, 'end': ef})
        total += fr
    if total != 3346:
        raise ValueError(f"Total frames must be locked at 3346, got {total}")
    return ep, total, ''.join(srt_parts), timeline


def probe_video(path: Path, expected_frames: int, w: int, h: int, check_audio: bool = False):
    out = sp.check_output(['ffprobe', '-v', 'error', '-show_streams', '-of', 'json', str(path)])
    streams = json.loads(out)['streams']
    v = next(s for s in streams if s['codec_type'] == 'video')
    if (v['width'], v['height'], v['avg_frame_rate'], int(v['nb_frames'])) != (w, h, '24/1', expected_frames):
        raise ValueError(f"{path.name}: stream mismatch ({v['width']}x{v['height']} {v['avg_frame_rate']} {v['nb_frames']}f != {w}x{h} 24/1 {expected_frames}f)")
    if check_audio:
        a = next(s for s in streams if s['codec_type'] == 'audio')
        if a['channels'] != 2 or abs(float(a['duration']) - expected_frames / 24.0) > 0.08:
            raise ValueError(f"{path.name}: audio mismatch (ch={a['channels']} dur={a['duration']})")
    sp.run(['ffmpeg', '-v', 'error', '-xerror', '-i', str(path), '-f', 'null', '-'], check=True)


def get_chrome_executable():
    # Per AGENTS.md: executable_path=os.getenv('CHROME') or shutil.which('chromium'); fallback to Playwright bundled Chromium if None
    return os.getenv('CHROME') or shutil.which('chromium') or None


def compute_base_hash(rig_files):
    h = hashlib.sha256()
    for p in list(rig_files) + [MOTION_DIR / 'ep002_stage.html', MOTION_DIR / 'ep002_director.js', EPISODE_JSON]:
        h.update(p.read_bytes())
    # Include all 02 Art overlays/effects/props so any art update invalidates cache automatically
    for p in sorted((EP_DIR / 'art').rglob('*')):
        if p.is_file():
            h.update(p.relative_to(EP_DIR).as_posix().encode())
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
            page.goto(f'http://127.0.0.1:{port}/episodes/EP002/motion/ep002_stage.html', wait_until='load')
            page.evaluate('([sid, sc]) => window.EP002Stage.init(sid, sc)', [shot_id, scale_out])
            page.evaluate('([sid, f, tot]) => window.EP002Stage.renderFrame(sid, f, tot)', [shot_id, local_frame, total_frames])
            # Wait one paint tick for iframe CSS/fonts to settle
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
    shot_id, total_frames, width, height, scale_out, cache_dir_str, digest_hex = job
    cache_dir = Path(cache_dir_str)
    cache_dir.mkdir(parents=True, exist_ok=True)
    clip_name = f'{shot_id}-{digest_hex[:16]}.mp4'
    contacts_name = f'{shot_id}-{digest_hex[:16]}.contacts.json'
    qa_name = f'{shot_id}-{digest_hex[:16]}.qa.json'
    clip_path = cache_dir / clip_name
    contacts_path = cache_dir / contacts_name
    qa_path = cache_dir / qa_name

    # Cache hit check (resume-safe)
    if clip_path.is_file() and contacts_path.is_file() and qa_path.is_file():
        try:
            probe_video(clip_path, total_frames, width, height)
            return (
                shot_id, clip_name,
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
                page.goto(f'http://127.0.0.1:{port}/episodes/EP002/motion/ep002_stage.html', wait_until='load')
                page.evaluate('([sid, sc]) => window.EP002Stage.init(sid, sc)', [shot_id, scale_out])

                cmd = [
                    'ffmpeg', '-v', 'error', '-framerate', '24', '-f', 'image2pipe', '-c:v', 'png', '-i', '-',
                    '-an', '-c:v', 'libx264', '-threads', '2', '-crf', '16', '-preset', 'fast',
                    '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709',
                    str(tmp_mp4),
                ]
                with sp.Popen(cmd, stdin=sp.PIPE) as enc:
                    if shot_id == 'SC06_SH20':
                        # Static 48-frame silent end card: render once, pipe 48x
                        page.evaluate('([sid, f, tot]) => window.EP002Stage.renderFrame(sid, f, tot)', [shot_id, 0, total_frames])
                        page.evaluate('() => new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)))')
                        static_png = page.screenshot(type='png')
                        for f_idx in range(total_frames):
                            enc.stdin.write(static_png)
                            shot_qa.append({'localFrame': f_idx, 'heads': [], 'poses': []})
                    else:
                        for f_idx in range(total_frames):
                            res = page.evaluate('([sid, f, tot]) => window.EP002Stage.renderFrame(sid, f, tot)', [shot_id, f_idx, total_frames])
                            png_bytes = page.screenshot(type='png')
                            enc.stdin.write(png_bytes)
                            for ev in res.get('contacts', []):
                                shot_contacts.append(ev)
                            if res.get('qa') is not None:
                                shot_qa.append({'localFrame': f_idx, 'heads': res['qa'].get('heads', []), 'poses': res['qa'].get('poses', [])})
                    enc.stdin.close()
                    if enc.wait() != 0:
                        raise RuntimeError(f'FFmpeg encode failed for {shot_id}')
                browser.close()
            probe_video(tmp_mp4, total_frames, width, height)
            tmp_mp4.replace(clip_path)
            write_atomic_text(cache_dir, contacts_name, json.dumps(shot_contacts, indent=2))
            write_atomic_text(cache_dir, qa_name, json.dumps(shot_qa, separators=(',', ':')))
        return shot_id, clip_name, shot_contacts, shot_qa, round(time.perf_counter() - t0, 2), False
    finally:
        srv.shutdown()
        srv.server_close()


def cmd_plan(args):
    from qc_checks import run_all_qc, print_report
    ep, total, srt_text, timeline = load_locked_episode()
    # Verify all shot assets referenced in ep002_director.js exist on disk
    director_text = (MOTION_DIR / 'ep002_director.js').read_text(encoding='utf-8')
    refs = set(re.findall(r"'(creative/[^']+|episodes/EP002/art/[^']+)'", director_text))
    missing = sorted(r for r in refs if not (REPO_ROOT / r).is_file())
    if missing:
        raise FileNotFoundError(f'Missing asset files in ep002_director.js: {missing}')
    # Verify T14/near.png is NOT referenced for SH19
    if 'T14/near.png' in refs:
        raise ValueError('T14/near.png must NEVER be loaded in EP002 SH19!')
    # Automated actor/motion compatibility audit across ALL 20 shots & transition branches against real F3Scenes
    ensure_rig_bundles()
    audit_js = r"""
const fs = require('fs'), vm = require('vm');
const r = require('./creative/pose_rig/output/f3-rig.js');
const w = require('./creative/pose_rig/output/f3-wardrobe.js');
const ctx = {globalThis:{},console,Math,Object,Array,Map,Set,Promise,Number,String,Error,JSON,parseInt,F3Rig:r,F3Wardrobe:w};
ctx.globalThis = ctx;
vm.runInNewContext(fs.readFileSync('./creative/pose_rig/output/f3-scenes.js','utf8'), ctx);
const S = ctx.F3Scenes;
const code = fs.readFileSync('episodes/EP002/motion/ep002_director.js', 'utf8');
const calls = [...code.matchAll(/drawP9\(\{([\s\S]*?)\}/g)];
let checked = 0;
const errs = [];
for (const [idx, m] of calls.entries()) {
  const body = m[1];
  const pairM = body.match(/pair:\s*'([^']+)'/);
  if (!pairM) { errs.push(`drawP9 #${idx+1}: missing pair`); continue; }
  const pair = pairM[1];
  const isZ = pair.includes('/Z');
  const motions = [...body.matchAll(/['"]([a-zA-Z0-9_.]+)['"]/g)].map(x=>x[1]).filter(s => S.index[s] || (S.resolveMotion && S.resolveMotion(s)));
  if (!motions.length) { errs.push(`drawP9 #${idx+1} (${pair}): no motion found`); continue; }
  for (const mot of [...new Set(motions)]) {
    const resolved = S.resolveMotion(mot) || mot;
    for (const ph of [0, 0.5, 1]) {
      try {
        const fr = S.sample(resolved, ph, pair, {face: isZ ? undefined : 'worry'});
        S.project(fr, 90);
        checked++;
      } catch (e) {
        errs.push(`drawP9 #${idx+1} (${pair}, motion=${mot} -> ${resolved}, ph=${ph}): ${e.message}`);
      }
    }
  }
}
if (errs.length) { console.error(errs.join('\n')); process.exit(1); }
console.log(`actor_motion_audit: PASS (${calls.length} drawP9 sites, ${checked} sampled frames, 0 errors)`);
"""
    audit_out = sp.check_output(['node', '-e', audit_js], cwd=REPO_ROOT, text=True).strip()
    print(f'[plan] {audit_out}')
    print(f'[plan] PASS: {len(ep["shots"])} shots | {total} frames ({total/24:.3f}s) | {len(refs)} assets verified | 0 missing')
    sub_style = ep['series'].get('subStyle', {})
    report = run_all_qc(srt_text, timeline, ep.get('tracks'), None, sub_style, ep['series'].get('burnSubs', True), width=1080, height=1920, fps=24)
    print_report(report)


def cmd_contact_sheet(args):
    from PIL import Image, ImageDraw
    ep, total, _, _ = load_locked_episode()
    ensure_rig_bundles()
    shot_map = {s['id']: s for s in ep['shots']}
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
    print(f'[contact-sheet] Rendering {len(jobs)} panels ({pw_w}x{pw_h}) with {workers} workers ...', flush=True)
    if workers > 1:
        with cf.ProcessPoolExecutor(max_workers=workers) as pool:
            results = list(pool.map(_render_contact_worker, jobs))
    else:
        results = [_render_contact_worker(j) for j in jobs]
    results.sort(key=lambda r: r[0])

    # Assemble labeled grid Contact Sheet JPG (5 columns)
    cols = 5 if len(results) >= 10 else min(4, len(results))
    rows = (len(results) + cols - 1) // cols
    tw, th = 360, 640
    header_h = 28
    sheet = Image.new('RGB', (cols * tw, rows * (th + header_h)), (14, 17, 26))
    for i, (idx, sid, lf, label, png_path) in enumerate(results):
        im = Image.open(png_path).convert('RGB').resize((tw, th), Image.Resampling.LANCZOS)
        c, r = i % cols, i // cols
        x0, y0 = c * tw, r * (th + header_h)
        draw = ImageDraw.Draw(sheet)
        draw.rectangle([x0, y0, x0 + tw, y0 + header_h], fill=(22, 28, 42))
        draw.text((x0 + 8, y0 + 7), f'{i+1:02d}. {label} (f{lf})', fill=(248, 250, 252))
        sheet.paste(im, (x0, y0 + header_h))

    jpg_name = 'EP002_contact_sheet_20shots.jpg' if not args.shots else 'EP002_spot_check.jpg'
    jpg_path = out_dir / jpg_name
    sheet.save(jpg_path, quality=90)

    # Also build clean offline HTML review gallery
    cards = []
    for i, (idx, sid, lf, label, png_path) in enumerate(results):
        rel = Path(png_path).relative_to(out_dir).as_posix()
        cards.append(f'<figure><img src="{rel}" loading="lazy"><figcaption><b>{i+1:02d}. {label}</b> · {sid} f{lf}/{shot_map[sid]["frames"]}</figcaption></figure>')
    html = (
        '<!DOCTYPE html><html lang="th"><head><meta charset="utf-8"><title>EP002 Contact Sheet (20 Shots)</title>'
        '<style>body{background:#0b0e18;color:#f8fafc;font-family:sans-serif;padding:20px}'
        '.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));gap:16px}'
        'figure{margin:0;background:#141a2b;border:1px solid #2b354f;border-radius:10px;overflow:hidden}'
        'img{width:100%;display:block}figcaption{padding:8px 10px;font-size:13px;color:#cbd5e1}</style></head>'
        f'<body><h2>EP002 Full Motion Contact Sheet ({len(results)} panels · 20 shots · 3346f locked)</h2>'
        f'<div class="grid">{"".join(cards)}</div></body></html>'
    )
    write_atomic_text(out_dir, 'EP002_contact_sheet.html', html)
    print(f'[contact-sheet] DONE in {time.perf_counter() - t0:.2f}s -> {jpg_path} ({sheet.size[0]}x{sheet.size[1]})')


def stage_opening_r02(src: Path, dst: Path):
    # Pin the owner's approved recording to the waveform beats in the director.
    if not src.is_file():
        raise FileNotFoundError(f'Missing opening R02: {src} (use --sh02-wav)')
    if hashlib.sha256(src.read_bytes()).hexdigest() != '258cd1a5f2546ccefd21af124bf3c27de4cd8d6f6191ac2198cda7a36b02c027':
        raise ValueError(f'{src}: expected approved SC01_SH02_R02_review.wav')
    with tempfile.TemporaryDirectory(dir=dst.parent) as td:
        tmp = Path(td) / dst.name
        sp.run(['ffmpeg', '-v', 'error', '-i', str(src), '-af',
                'atrim=end_sample=324000,afade=t=out:st=6.725:d=0.025',
                '-ar', '48000', '-ac', '2', str(tmp)], check=True)
        tmp.replace(dst)


def stage_voice_wavs(ep, voice_src_dir: Path, sh02_wav: Path):
    """Copy real approved WAVs into gitignored episodes/EP002/motion/voice/ for sound.py."""
    expected_cids = []
    for sh in ep['shots']:
        if sh.get('lines'):
            for ln in sh['lines']:
                expected_cids.append(ln['id'])
        elif sh.get('speech') or sh.get('text'):
            expected_cids.append(sh['id'])

    voice_dst = MOTION_DIR / 'voice'
    voice_dst.mkdir(parents=True, exist_ok=True)
    missing = []
    copied = 0
    for cid in expected_cids:
        if cid == 'SC01_SH02':
            if (voice_dst / 'manual' / f'{cid}.wav').exists():
                raise ValueError('Manual SC01_SH02 override would mask approved R02')
            stage_opening_r02(sh02_wav, voice_dst / f'{cid}.wav')
            copied += 1
            continue
        src = voice_src_dir / f'{cid}.wav'
        if not src.is_file():
            # Also check manual subfolder
            src_m = voice_src_dir / 'manual' / f'{cid}.wav'
            if src_m.is_file():
                src = src_m
            else:
                missing.append(cid)
                continue
        dst = voice_dst / f'{cid}.wav'
        shutil.copy2(src, dst)
        copied += 1
    if missing:
        raise FileNotFoundError(
            f'Missing {len(missing)} real voice WAVs in {voice_src_dir}: {missing[:8]} '
            '(pass --voice-dir <path> or --guide for silent/guide test)'
        )
    print(f'[audio] Staged {copied}/{len(expected_cids)} real voice WAVs from {voice_src_dir}', flush=True)


def cmd_render(args):
    from qc_checks import run_all_qc, print_report

    ep, total, srt_text, timeline = load_locked_episode()
    rig_files = ensure_rig_bundles()
    base_hash = compute_base_hash(rig_files)

    w = 1080 if args.full else 540
    h = 1920 if args.full else 960
    scale_out = 1.0 if args.full else 0.5
    out_dir = MOTION_DIR / 'output' / str(w)
    cache_dir = MOTION_DIR / 'cache' / f'shots_{w}'
    out_dir.mkdir(parents=True, exist_ok=True)
    cache_dir.mkdir(parents=True, exist_ok=True)

    write_atomic_text(out_dir, 'EP002_captions.srt', srt_text)
    write_atomic_text(out_dir, 'timeline.json', json.dumps(timeline, indent=2))

    # Stage real audio early (fail fast before spending render time if audio path is wrong!)
    if not args.guide and not args.video_only:
        stage_voice_wavs(ep, Path(args.voice_dir).resolve(), Path(args.sh02_wav).resolve())

    allow = {s.strip() for s in args.shots.split(',') if s.strip()} if args.shots else None
    jobs = []
    shot_offsets = {}
    for sh in ep['shots']:
        shot_offsets[sh['id']] = sh['start_frame']
        if allow and sh['id'] not in allow:
            continue
        sh_hash = hashlib.sha256(f"{base_hash}:{sh['id']}:{sh['frames']}:{w}x{h}".encode()).hexdigest()
        jobs.append((sh['id'], sh['frames'], w, h, scale_out, str(cache_dir), sh_hash))

    t_all = time.perf_counter()
    workers = max(1, min(args.workers, len(jobs)))
    print(f'[render] Starting {len(jobs)} shots ({w}x{h}, 24fps) with {workers} parallel workers (Cache/Resume enabled) ...', flush=True)
    if workers > 1:
        with cf.ProcessPoolExecutor(max_workers=workers) as pool:
            results = list(pool.map(_render_shot_worker, jobs))
    else:
        results = [_render_shot_worker(j) for j in jobs]

    all_contacts = []
    all_qa = []
    clip_paths = []
    reused_n = 0
    for sid, clip_name, sh_contacts, sh_qa, sec, reused in results:
        status = 'REUSE' if reused else f'RENDER ({sec:.2f}s)'
        if reused:
            reused_n += 1
        print(f'  [{status}] {sid} -> {clip_name}', flush=True)
        clip_paths.append(cache_dir / clip_name)
        base_off = shot_offsets[sid]
        for ev in sh_contacts:
            all_contacts.append({**ev, 'shot': sid, 'frame': base_off + ev['localFrame']})
        for rec in sh_qa:
            all_qa.append({'shot': sid, 'frame': base_off + rec['localFrame'], 'heads': rec.get('heads', []), 'poses': rec.get('poses', [])})

    print(f'[render] Video stage done in {time.perf_counter() - t_all:.2f}s (reused {reused_n}/{len(results)} cached shots)', flush=True)
    if allow:
        print('[render] Partial --shots render finished; skipping full episode mux.')
        return

    write_atomic_text(out_dir, 'contacts.json', json.dumps(all_contacts, indent=2))
    write_atomic_text(out_dir, 'qa.json', json.dumps(all_qa, separators=(',', ':')))

    # 1. Concatenate all 20 shot clips losslessly into silent master
    silent_mp4 = out_dir / f'EP002_silent_{w}p.mp4'
    with tempfile.TemporaryDirectory(dir=out_dir, prefix='.concat_') as tmp:
        T = Path(tmp)
        parts_txt = T / 'parts.txt'
        parts_txt.write_text(''.join(f"file '{p.resolve()}'\n" for p in clip_paths), encoding='utf-8')
        tmp_silent = T / silent_mp4.name
        sp.run(['ffmpeg', '-v', 'error', '-f', 'concat', '-safe', '0', '-i', str(parts_txt), '-c', 'copy', str(tmp_silent)], check=True)
        probe_video(tmp_silent, total, w, h)
        tmp_silent.replace(silent_mp4)
    print(f'[concat] Verified {silent_mp4} ({total} frames)', flush=True)

    if args.video_only:
        return

    # 2. Mix real voices + locked censor beep (2433..2441) + reusable SFX + -14 LUFS loudnorm via sound.py
    from sound import assemble

    def _local(name):
        p = (MOTION_DIR / name).resolve()
        if not (p.is_relative_to(MOTION_DIR) and p.is_file()):
            raise FileNotFoundError(f'Missing local audio asset: {name}')
        return p

    burn = ep['series'].get('burnSubs', True) and (not args.no_burn_subs)
    font_name = ep['series'].get('font', 'Noto Sans Thai')
    sub_style = ep['series'].get('subStyle', {'FontSize': 13, 'Bold': -1, 'Outline': 2, 'Shadow': 0, 'MarginV': 54, 'MarginL': 14, 'MarginR': 14})
    out_name = f'EP002_guide_{w}p.mp4' if args.guide else f'EP002_master_{w}p.mp4'

    with tempfile.TemporaryDirectory(dir=out_dir, prefix='.mux_') as tmp:
        T = Path(tmp)
        mix_wav = T / 'mix.wav'
        assemble(MOTION_DIR, ep, _local, mix_wav, total, draft=args.guide, contacts=all_contacts, shots=ep['shots'])
        vf = []
        if burn and (out_dir / 'EP002_captions.srt').stat().st_size > 0:
            avail_fonts = sp.check_output(['fc-list', ':lang=th', 'family'], text=True)
            if font_name not in avail_fonts:
                print(f'[WARN] Font "{font_name}" not in fc-list; falling back to Noto Sans Thai via fontsdir or system Thai font', flush=True)
            style_parts = [f'FontName={font_name}'] + [f'{k}={sub_style[k]}' for k in ('FontSize', 'Bold', 'Outline', 'Shadow', 'MarginV', 'MarginL', 'MarginR') if k in sub_style]
            vf = ['-vf', f"subtitles=EP002_captions.srt:force_style='{','.join(style_parts)}'"]

        tmp_master = T / out_name
        sp.run([
            'ffmpeg', '-v', 'error', '-i', silent_mp4.name, '-i', str(mix_wav), *vf,
            '-c:v', 'libx264', '-crf', '17', '-preset', 'fast', '-pix_fmt', 'yuv420p',
            '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709',
            '-c:a', 'aac', '-b:a', '224k', '-movflags', '+faststart', str(tmp_master),
        ], cwd=out_dir, check=True)
        probe_video(tmp_master, total, w, h, check_audio=True)
        mix_wav.replace(out_dir / ('EP002_guide.wav' if args.guide else 'EP002_mix.wav'))
        tmp_master.replace(out_dir / out_name)

    final_mp4 = out_dir / out_name
    # 3. Post-render EBU R128 loudness check + Unified QA report + SHA256SUMS
    lvl = sp.run(
        ['ffmpeg', '-hide_banner', '-nostats', '-i', str(final_mp4), '-vn', '-af', 'ebur128=peak=true', '-f', 'null', '-'],
        capture_output=True, text=True, check=True,
    )
    summary = lvl.stderr.split('Summary:')[-1].strip()
    print('[loudness]\n' + summary, flush=True)

    report = run_all_qc(srt_text, timeline, ep.get('tracks'), all_qa, sub_style, burn, width=1080, height=1920, fps=24)
    write_atomic_text(out_dir, 'qa_report.json', json.dumps(report, ensure_ascii=False, indent=2))
    print_report(report)

    # Write SHA256SUMS for deliverables
    sums = []
    for fname in (out_name, silent_mp4.name, 'EP002_captions.srt', 'timeline.json', 'qa_report.json'):
        fp = out_dir / fname
        if fp.is_file():
            digest = hashlib.sha256(fp.read_bytes()).hexdigest()
            sums.append(f'{digest}  {fname}\n')
    write_atomic_text(out_dir, 'SHA256SUMS', ''.join(sums))
    print(f'[DONE] Master ready -> {final_mp4} ({total} frames / {total/24:.3f}s)')


def main():
    p = argparse.ArgumentParser(description='EP002 Full Motion Production Runner (Unified P9 + G5)')
    sub = p.add_subparsers(dest='cmd', required=True)

    sub.add_parser('plan', help='Validate locked 3346f timeline, assets, and Thai caption/beep QA (offline)')

    cs = sub.add_parser('contact-sheet', help='Command 1 (VM): Render Contact Sheet across all 20 shots + key angles')
    cs.add_argument('--workers', type=int, default=8, help='Parallel Chromium workers (default 8 on 32 vCPU VM)')
    cs.add_argument('--shots', help='Optional comma-separated shot IDs for targeted Dev spot-check')

    rn = sub.add_parser('render', help='Command 2 (VM): Full 1080p parallel render + Cache/Resume + real voice mix + QC')
    rn.add_argument('--full', action='store_true', help='Render full 1080x1920 (default 540x960 preview)')
    rn.add_argument('--workers', type=int, default=8, help='Parallel shot workers (default 8 on 32 vCPU VM)')
    rn.add_argument('--voice-dir', default=str(DEFAULT_VOICE_DIR), help='Directory containing approved 23 real voice WAVs')
    rn.add_argument('--sh02-wav', default=str(EP_DIR / 'audio/SC01_SH02_R02_review.wav'))
    rn.add_argument('--guide', action='store_true', help='Mix without voice WAVs (guide test only)')
    rn.add_argument('--video-only', action='store_true', help='Stop after silent video concat')
    rn.add_argument('--no-burn-subs', action='store_true', help='Skip burning Thai subtitles')
    rn.add_argument('--shots', help='Optional comma-separated shot IDs for partial re-render')

    args = p.parse_args()
    if args.cmd == 'plan':
        cmd_plan(args)
    elif args.cmd == 'contact-sheet':
        cmd_contact_sheet(args)
    elif args.cmd == 'render':
        cmd_render(args)


if __name__ == '__main__':
    main()
