"""P2-F CI · ตรวจ P0 และ Pilot ออฟไลน์ ล็อกซับ/นักพากย์ เทียบเฟรม Stage และพิสูจน์ด้วยกรณีผิด

ใช้ได้ทั้งในเครื่องและ GitHub Actions ไม่เรียก TTS ไม่ใช้คีย์ ไม่อ่าน WAV ส่วนตัว ไม่แก้ไฟล์ใน repo
ยกเว้นเมื่อสั่ง --write-baseline ด้วยมือ (ห้ามใน CI)

    python -B tools/ci/run_ci.py --out ci-out                # ครบทุกชุด
    python -B tools/ci/run_ci.py --out ci-out --only locks,mutations
    python -B tools/ci/run_ci.py --write-baseline --note "เหตุผล + SHA ที่รีวิวแล้ว"
"""
import argparse
from copy import deepcopy
import hashlib
from importlib import metadata
import io
import json
import os
from pathlib import Path
import platform
import shutil
import subprocess
import sys
import tempfile
import time

ROOT = Path(__file__).resolve().parents[2]
S = ROOT / '.agents/skills/wit-production/scripts'
DC = ROOT / 'episodes/S01-story/directors-cut-v2'
PILOT = ROOT / 'production/pilots/hospital_queue'
DEMO = ROOT / 'creative/stage_motion_demo'
BASELINE = Path(__file__).resolve().parent / 'baseline.json'
FPS = 24
STEPS = ('env', 'p0', 'locks', 'frames', 'mutations', 'pilot')
sys.path.insert(0, str(S))

PY = [sys.executable, '-B']
RIG_BUILD = ['node', 'creative/pose_rig/build.mjs']
P0_COMMANDS = [
    ('rig-build', RIG_BUILD),
    ('p0-integration', [*PY, 'tools/test_p0_integration.py']),
    ('narrative-v2-mock', [*PY, 'production/audio/narrative_v2/offline_mock.py']),
    ('tts', [*PY, f'{S}/test_tts.py']),
    ('stage-validate', [*PY, f'{S}/validate_stage_25d.py', '--self-test']),
    ('stage-25d', [*PY, f'{S}/test_stage_25d.py']),
    ('stage-motion-pixels', [*PY, f'{S}/test_stage_motion.py', '--pixels']),
    ('camera-world-motion', ['node', '--test', f'{S}/test_camera_motion.cjs', f'{S}/test_world_motion.cjs']),
    ('reel-direction', [*PY, '.agents/skills/wit-reel-direction/scripts/test_skill.py']),
]
PILOT_COMMANDS = [
    ('pilot-audio', [*PY, PILOT / 'audio/test_audio.py']),
    ('pilot-voice-vm', [*PY, PILOT / 'audio/test_voice_vm.py']),
    ('pilot-delivery', [*PY, S / 'test_delivery.py']),
    ('pilot-review', [*PY, PILOT / 'test_review_delivery.py']),
    ('pilot-signature', [*PY, ROOT / 'production/audio/signature/test_signature.py']),
]


class CheckFailed(Exception):
    pass


def require(ok, message):
    if not ok:
        raise CheckFailed(message)


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def run(argv, log=None, env=None, cwd=ROOT):
    t0 = time.monotonic()
    proc = subprocess.run([str(a) for a in argv], cwd=cwd, env=env, text=True,
                          stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    if log:
        log.parent.mkdir(parents=True, exist_ok=True)
        log.write_text(proc.stdout, encoding='utf8')
    return proc.returncode, round(time.monotonic() - t0, 1), proc.stdout


# ---------------------------------------------------------------- environment

def chrome_path():
    """ตรึง Chromium: ใช้ CHROME ถ้ากำหนด ไม่งั้นใช้ตัวที่มากับ Playwright เสมอ (ไม่ใช้ Chrome ของเครื่อง)"""
    if os.getenv('CHROME'):
        return os.environ['CHROME']
    # แยก process เพื่อไม่ให้ event loop ของ Playwright ค้างซ้อนกับรอบเรนเดอร์
    code = 'from playwright.sync_api import sync_playwright as s\nwith s() as p: print(p.chromium.executable_path)'
    return subprocess.check_output([sys.executable, '-c', code], text=True).strip()


def first_line(argv):
    try:
        out = subprocess.run(argv, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                             check=True, timeout=10).stdout
        return out.strip().splitlines()[0] if out.strip() else ''
    except (OSError, subprocess.SubprocessError) as exc:
        return f'missing ({exc.__class__.__name__})'


def environment():
    chrome = chrome_path()
    pkgs = {}
    for name in ('playwright', 'numpy', 'scipy', 'Pillow'):
        try:
            pkgs[name] = metadata.version(name)
        except metadata.PackageNotFoundError:
            pkgs[name] = None
    fonts = first_line(['fc-list', ':lang=th', 'family'])
    import stage_25d as stage
    env = dict(
        git_sha=first_line(['git', '-C', str(ROOT), 'rev-parse', 'HEAD']),
        python=platform.python_version(), packages=pkgs,
        node=first_line(['node', '--version']), ffmpeg=first_line(['ffmpeg', '-version']),
        chromium=first_line([chrome, '--version']), chromium_path=chrome,
        thai_font=fonts, os=platform.platform(), machine=platform.machine(),
        stage_flags=stage.FLAGS, three_sha=stage.SHA,
        runner='github-actions' if os.getenv('GITHUB_ACTIONS') == 'true' else 'local')
    # Fingerprint = สิ่งแวดล้อมที่กำหนดพิกเซล ไม่รวมโค้ด Engine เพื่อให้โค้ดเปลี่ยนแล้วฟ้องเป็นภาพต่าง
    env['fingerprint'] = sha256(json.dumps(
        [env['chromium'], pkgs['playwright'], env['stage_flags'], env['three_sha'], env['machine']]).encode())[:16]
    return env


def check_env(env):
    from playwright.sync_api import sync_playwright, Error
    chrome = env['chromium_path']
    version = env['chromium']
    require(version and not version.startswith('missing'), f'Chrome --version failed: {chrome} ({version})')
    # A working --version alone does not prove that the selected binary can launch.
    try:
        with sync_playwright() as pw:
            browser = pw.chromium.launch(executable_path=chrome, timeout=15000,
                                         args=['--disable-gpu', *env['stage_flags']])
            browser.close()
    except Error as exc:
        raise CheckFailed(f'Chrome launch failed: {chrome}: {str(exc)[:500]}') from exc
    return f"{env['runner']} · {version} · Python {env['python']} · {env['node']} · fp {env['fingerprint']}"


# ---------------------------------------------------------------- locks

def build_bundles(tmp):
    out = Path(tmp)
    for argv in ([*PY, DC / 'build.py', '--out', out], [*PY, PILOT / 'build.py', '--out', out / 'pilot']):
        code, _, log = run(argv)
        require(code == 0, f'build failed: {argv[2]}\n{log[-2000:]}')
    code, _, log = run([*PY, S / 'studio.py', 'plan', out / 'EP002'],
                       env={**os.environ, 'WIT_VOICE_PROFILES': '', 'PYTHONDONTWRITEBYTECODE': '1'})
    require(code == 0, f'studio plan failed\n{log[-2000:]}')
    return out


def caption_frames(srt_bytes):
    from qc_checks import parse_srt
    return [[round(c['t0'] * FPS), round(c['t1'] * FPS), c['text']] for c in parse_srt(srt_bytes.decode('utf8'))]


def cast_map(bundle):
    import tts
    ep = json.loads((bundle / 'episode.json').read_text(encoding='utf8'))
    profiles = tts.load_profiles(episode_dir=bundle)
    with tempfile.TemporaryDirectory() as tmp:
        cues = tts.extract_cues(Path(tmp), ep, ep['series'], ep['shots'], profiles)
    return {c['id']: [c['character'], c['voice']] for c in cues}


def studio_srt(bundle):
    """SRT ที่ Studio สร้างจริงจาก episode.json (ไม่ใช่สำเนาที่ DC build วางไว้)"""
    return (bundle / 'output' / '540' / 'captions.srt').read_bytes()


def snapshot_locks(out):
    """ค่าที่ล็อก: ซับเป็นเฟรม (EP002 DC + Pilot) และนักพากย์ 36 คิว"""
    ep_srt = studio_srt(out / 'EP002')
    require(ep_srt == (out / 'EP002.srt').read_bytes() == (out / 'EP002' / 'captions.srt').read_bytes(),
            'EP002 SRT round trip (DC build ≠ Studio plan)')
    pilot_srt = (out / 'pilot' / 'pilot.srt').read_bytes()
    return dict(
        captions=dict(EP002=caption_frames(ep_srt), pilot=caption_frames(pilot_srt)),
        srt_sha=dict(EP002=sha256(ep_srt), pilot=sha256(pilot_srt)),
        cast=cast_map(out / 'EP002'))


def compare_locks(got, want):
    problems = []
    for name, cues in want['captions'].items():
        have = got['captions'].get(name, [])
        if len(have) != len(cues):
            problems.append(f'{name}: {len(have)} ซับ ≠ ล็อก {len(cues)}')
        for i, (a, b) in enumerate(zip(have, cues), 1):
            if a != b:
                problems.append(f'{name} วรรค {i}: {a[0]}–{a[1]} ≠ ล็อก {b[0]}–{b[1]} ({b[2][:24]!r})')
                break
    for cid, who in want['cast'].items():
        if got['cast'].get(cid) != who:
            problems.append(f'นักพากย์ {cid}: {got["cast"].get(cid)} ≠ ล็อก {who}')
    extra = set(got['cast']) - set(want['cast'])
    if extra:
        problems.append(f'คิวเสียงเกินจากล็อก: {sorted(extra)}')
    return problems


def check_locks(baseline, out_dir):
    with tempfile.TemporaryDirectory() as tmp:
        got = snapshot_locks(build_bundles(tmp))
    (out_dir / 'locks.json').write_text(json.dumps(got, ensure_ascii=False, indent=1), encoding='utf8')
    problems = compare_locks(got, baseline['locks'])
    require(not problems, '\n'.join(problems))
    c = got['captions']
    return f"EP002 {len(c['EP002'])} วรรค · Pilot {len(c['pilot'])} วรรค · นักพากย์ {len(got['cast'])} คิว ตรงล็อก"


# ---------------------------------------------------------------- frames

def camera_examples():
    ep = json.loads((DEMO / 'episode.json').read_text(encoding='utf8'))
    shots = ep['shots']
    yield from ((q['stage']['camera']['preset'], q) for q in shots)
    for preset in ('orbit', 'fps', '3ps'):
        q = deepcopy(shots[0])
        q['stage']['camera'] = dict(target='visitor', preset=preset, shake='gait')
        yield preset, q


def render_frames(out_dir, width=270):
    """เจ็ดกล้อง × (f11, เฟรมท้าย) ผ่าน seek ไปแล้วกลับ ต้องได้ภาพเดิมทุกครั้ง"""
    import stage_25d as stage
    from PIL import Image
    from playwright.sync_api import sync_playwright
    series = json.loads((DEMO / 'episode.json').read_text(encoding='utf8'))['series']
    frames_dir = out_dir / 'frames'
    frames_dir.mkdir(parents=True, exist_ok=True)
    result = {}
    with sync_playwright() as pw:
        browser = pw.chromium.launch(args=['--disable-gpu', *stage.FLAGS], executable_path=chrome_path())
        page = browser.new_page()
        page.route('**/*', lambda route: route.abort())
        for path in (stage.THREE, *stage.PLANNERS):
            page.add_script_tag(path=str(path))
        for name in ('rig', 'wardrobe', 'scenes'):
            page.add_script_tag(path=str(ROOT / f'creative/pose_rig/output/f3-{name}.js'))
        for preset, q in camera_examples():
            page.evaluate(stage.SCRIPT.read_text(), dict(shot=q, series=series, width=width))
            last = q['frames'] - 1
            seen = {}
            for f in (11, last, 11):  # ไป-กลับ ตรวจว่า seek ไม่สะสมสถานะ
                png = __import__('base64').b64decode(page.evaluate(f'frameAt({f})')['png'])
                img = Image.open(io.BytesIO(png)).convert('RGBA')
                digest = sha256(img.tobytes() + repr(img.size).encode())
                require(seen.setdefault(f, digest) == digest, f'{preset} f{f}: seek ไปกลับได้ภาพไม่เท่าเดิม')
                img.save(frames_dir / f'{preset}_f{f:03}.png')
            for f, digest in seen.items():
                result[f'{preset}_f{f:03}'] = digest
            page.evaluate("window.dispatchEvent(new Event('pagehide'))")
        browser.close()
    return result


def diff_image(a_path, b_path, dst):
    from PIL import Image, ImageChops
    a, b = Image.open(a_path).convert('RGB'), Image.open(b_path).convert('RGB')
    if a.size != b.size:
        return dict(size=[a.size, b.size])
    d = ImageChops.difference(a, b)
    px = list(d.getdata())
    changed = sum(1 for p in px if max(p) > 0)
    d.point(lambda v: min(255, v * 8)).save(dst)
    return dict(changed_px=changed, total_px=len(px), max_delta=max(max(p) for p in px))


def check_frames(baseline, env, out_dir):
    got = render_frames(out_dir)
    (out_dir / 'frames.json').write_text(json.dumps(dict(fingerprint=env['fingerprint'], frames=got), indent=1))
    ref = baseline.get('frames', {}).get(env['fingerprint'])
    require(ref is not None,
            f"ไม่มีภาพฐานสำหรับสภาพแวดล้อม {env['fingerprint']} ({env['chromium']}) ห้ามสร้างอัตโนมัติ "
            'ตรวจภาพใน artifact แล้วให้ 00 เพิ่มด้วย --write-baseline ด้วยมือ')
    ref_dir = Path(__file__).resolve().parent / 'baseline_frames' / env['fingerprint']
    problems = []
    for key, digest in ref['frames'].items():
        if got.get(key) != digest:
            info = {}
            src = ref_dir / f'{key}.png'
            if src.is_file():
                info = diff_image(src, out_dir / 'frames' / f'{key}.png', out_dir / 'frames' / f'{key}.diff.png')
            problems.append(f'{key}: hash ต่างจากฐาน {info}')
    missing = set(got) - set(ref['frames'])
    if missing:
        problems.append(f'เฟรมใหม่ไม่มีในฐาน: {sorted(missing)}')
    require(not problems, '\n'.join(problems))
    return f'{len(got)} เฟรม (7 กล้อง × f11/ท้าย) ตรงฐาน {env["fingerprint"]} และ seek ไปกลับคงที่'


# ---------------------------------------------------------------- mutations

def expect_caught(name, action):
    """กรณีผิดต้องถูกจับ: action ต้องคืนรายการปัญหาไม่ว่าง หรือโยน exception"""
    try:
        problems = action()
    except Exception as exc:  # noqa: BLE001 — ตัวตรวจต้นทางโยนได้หลายแบบ
        return dict(name=name, caught=True, how=f'{exc.__class__.__name__}: {str(exc)[:160]}')
    return dict(name=name, caught=bool(problems), how='; '.join(problems)[:200] or 'ไม่ถูกจับ')


def check_mutations(baseline, out_dir):
    from validate_stage_25d import validate_episode
    want = baseline['locks']
    results = []
    with tempfile.TemporaryDirectory() as tmp:
        out = build_bundles(tmp)
        good = snapshot_locks(out)
        require(not compare_locks(good, want), 'ชุดดีไม่ผ่านก่อนทดลองกรณีผิด')

        def fork(name):
            dst = Path(tmp) / name
            shutil.copytree(out / 'EP002', dst)
            return dst

        def taxi_voice():
            b = fork('taxi')
            prof = json.loads((b / 'voice_profiles.json').read_text(encoding='utf8'))
            require(prof['characters']['TAXI']['voice'] == 'Fenrir', 'fixture: TAXI ไม่ใช่ Fenrir')
            prof['characters']['TAXI']['voice'] = 'Orus'
            (b / 'voice_profiles.json').write_text(json.dumps(prof, ensure_ascii=False), encoding='utf8')
            return compare_locks({**good, 'cast': cast_map(b)}, want)

        def subtitle_shift():
            b = fork('sub')
            ep = json.loads((b / 'episode.json').read_text(encoding='utf8'))
            ep['shots'][2]['captions'][0][0] += 1  # SH03 เลื่อนเข้าซับช้าไปหนึ่งเฟรม
            (b / 'episode.json').write_text(json.dumps(ep, ensure_ascii=False), encoding='utf8')
            code, _, log = run([*PY, S / 'studio.py', 'plan', b],
                               env={**os.environ, 'WIT_VOICE_PROFILES': '', 'PYTHONDONTWRITEBYTECODE': '1'})
            require(code == 0, f'studio plan ล้มก่อนเทียบ: {log[-300:]}')
            got = deepcopy(good)
            got['captions']['EP002'] = caption_frames(studio_srt(b))
            return compare_locks(got, want)

        def chair_walk():
            ep = json.loads((out / 'pilot' / 'HQ02' / 'episode.json').read_text(encoding='utf8'))
            a = ep['shots'][0]['actors'][0]
            a.update(motion='walk', at=[-2.43, 0, -3], waypoints=[dict(f=64, at=[-2.43, 0, 1])])
            validate_episode(ep)
            return []

        for name, action in (('เปลี่ยนเสียง TAXI เป็น Orus', taxi_voice),
                             ('เลื่อนซับ SH03 หนึ่งเฟรม', subtitle_shift),
                             ('พยาบาลเดินทะลุเก้าอี้ HQ02', chair_walk)):
            results.append(expect_caught(name, action))
        results.append(dict(name='ชุดดีหลังทดลอง', caught=False,
                            how='; '.join(compare_locks(snapshot_locks(out), want)) or 'ผ่าน'))
    (out_dir / 'mutations.json').write_text(json.dumps(results, ensure_ascii=False, indent=1), encoding='utf8')
    missed = [r['name'] for r in results[:-1] if not r['caught']]
    require(not missed, f'กรณีผิดหลุด: {missed}')
    require(results[-1]['how'] == 'ผ่าน', f"ชุดดีไม่ผ่าน: {results[-1]['how']}")
    return f'จับได้ {len(results) - 1}/{len(results) - 1} กรณีผิด และชุดดีผ่าน'


# ---------------------------------------------------------------- p0

def check_commands(suite, commands, out_dir, env_vars):
    rows, failed = [], []
    for i, (name, argv) in enumerate(commands, 1):
        code, secs, _ = run(argv, log=out_dir / 'logs' / f'{i:02}-{name}.log', env=env_vars)
        rows.append(dict(name=name, code=code, seconds=secs, cmd=' '.join(str(a) for a in argv)))
        if code:
            failed.append(name)
    (out_dir / f'{suite}.json').write_text(json.dumps(rows, indent=1), encoding='utf8')
    require(not failed, f'คำสั่ง {suite} ล้ม: {failed} (ดู logs/)')
    return f'{len(rows)}/{len(rows)} คำสั่ง {suite} ผ่าน'


# ---------------------------------------------------------------- baseline

def write_baseline(note, out_dir):
    require(not os.getenv('CI'), 'ห้ามเขียนภาพฐานใน CI — ต้องรีวิวและสั่งด้วยมือเท่านั้น')
    require(note and len(note) > 10, 'ต้องใส่ --note ระบุเหตุผลและ SHA ที่รีวิวแล้ว')
    env = environment()
    with tempfile.TemporaryDirectory() as tmp:
        locks = snapshot_locks(build_bundles(tmp))
    frames = render_frames(out_dir)
    data = json.loads(BASELINE.read_text(encoding='utf8')) if BASELINE.is_file() else {}
    data['locks'] = locks
    data.setdefault('frames', {})[env['fingerprint']] = dict(
        frames=frames, chromium=env['chromium'], playwright=env['packages']['playwright'],
        git_sha=env['git_sha'], note=note)
    data['history'] = data.get('history', []) + [dict(git_sha=env['git_sha'], fingerprint=env['fingerprint'], note=note)]
    BASELINE.write_text(json.dumps(data, ensure_ascii=False, indent=1) + '\n', encoding='utf8')
    ref_dir = BASELINE.parent / 'baseline_frames' / env['fingerprint']
    ref_dir.mkdir(parents=True, exist_ok=True)
    for key in frames:
        shutil.copy2(out_dir / 'frames' / f'{key}.png', ref_dir / f'{key}.png')
    print(f'baseline written: {BASELINE.relative_to(ROOT)} ({len(frames)} frames, fingerprint {env["fingerprint"]})')


# ---------------------------------------------------------------- main

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', type=Path, default=None)
    ap.add_argument('--only', default=','.join(STEPS))
    ap.add_argument('--write-baseline', action='store_true')
    ap.add_argument('--note', default='')
    args = ap.parse_args()
    out_dir = (args.out or Path(tempfile.mkdtemp(prefix='wit-ci-'))).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    os.environ['CHROME'] = chrome_path()  # ตรึงให้ทุกคำสั่งลูกใช้ Chromium ตัวเดียวกัน
    if args.write_baseline:
        write_baseline(args.note, out_dir)
        return 0
    steps = [s.strip() for s in args.only.split(',') if s.strip()]
    require(steps and set(steps) <= set(STEPS), f'--only ต้องเป็น {STEPS}')
    baseline = json.loads(BASELINE.read_text(encoding='utf8'))
    env = environment()
    (out_dir / 'env.json').write_text(json.dumps(env, ensure_ascii=False, indent=1), encoding='utf8')
    child_env = {**os.environ, 'PYTHONDONTWRITEBYTECODE': '1'}
    jobs = dict(env=lambda: check_env(env),
                p0=lambda: check_commands('p0', P0_COMMANDS, out_dir, child_env),
                pilot=lambda: check_commands('pilot', PILOT_COMMANDS, out_dir, child_env),
                locks=lambda: check_locks(baseline, out_dir),
                frames=lambda: check_frames(baseline, env, out_dir),
                mutations=lambda: check_mutations(baseline, out_dir))
    report = []
    # P0 already builds the rig first. Partial runs need that same prerequisite once.
    rig_step = None if 'p0' in steps else next(
        (s for s in ('locks', 'frames', 'mutations') if s in steps), None)
    for step in STEPS:
        if step not in steps:
            continue
        t0 = time.monotonic()
        try:
            if step == rig_step:
                code, _, _ = run(RIG_BUILD, log=out_dir / 'logs/01-rig-build.log', env=child_env)
                require(code == 0, 'rig-build failed (ดู logs/01-rig-build.log)')
            report.append(dict(step=step, ok=True, detail=jobs[step]()))
        except CheckFailed as exc:
            report.append(dict(step=step, ok=False, detail=str(exc)))
        except Exception as exc:  # noqa: BLE001
            report.append(dict(step=step, ok=False, detail=f'{exc.__class__.__name__}: {exc}'))
        report[-1]['seconds'] = round(time.monotonic() - t0, 1)
        print(f"[{'PASS' if report[-1]['ok'] else 'FAIL'}] {step} ({report[-1]['seconds']}s) {report[-1]['detail']}", flush=True)
        if not report[-1]['ok'] and step == 'env':
            break
    ok = all(r['ok'] for r in report)
    summary = dict(ok=ok, git_sha=env['git_sha'], runner=env['runner'], fingerprint=env['fingerprint'], steps=report)
    (out_dir / 'report.json').write_text(json.dumps(summary, ensure_ascii=False, indent=1), encoding='utf8')
    md = [f"## P2-F CI · {'ผ่าน' if ok else 'ไม่ผ่าน'} · `{env['git_sha'][:7]}` · {env['runner']}", '',
          '| ชุด | ผล | เวลา | รายละเอียด |', '|---|---|---|---|']
    md += [f"| {r['step']} | {'✅' if r['ok'] else '❌'} | {r['seconds']}s | {r['detail'].replace(chr(10), '<br>')} |" for r in report]
    (out_dir / 'report.md').write_text('\n'.join(md) + '\n', encoding='utf8')
    if os.getenv('GITHUB_STEP_SUMMARY'):
        with open(os.environ['GITHUB_STEP_SUMMARY'], 'a', encoding='utf8') as fh:
            fh.write('\n'.join(md) + '\n')
    print(f'report: {out_dir}')
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
