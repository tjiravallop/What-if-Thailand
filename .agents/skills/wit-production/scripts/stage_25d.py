"""Opt-in stage job policy. No Chromium import at plan time."""
import base64
import functools
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess as sp

from validate_stage_25d import validate_episode

ROOT = Path(__file__).resolve().parent
SCRIPT = ROOT / 'stage_25d.js'
PLANNERS = tuple(ROOT / name for name in ('camera_scale.js', 'world_motion.js', 'camera_motion.js'))
THREE = ROOT / 'vendor/three.min.js'
SHA = '170c6789f43217c96b3170f4b42fafe135de7f7cd48497a4218f9757ee1d49fa'
FLAGS = ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader']


def enabled(shot):
    return shot.get('mode') == 'stage_25d'


def validate(ep, series, shots, cat):
    if not any(enabled(q) or 'stage' in q for q in shots):
        return
    validate_episode({**ep, 'series': series, 'shots': shots})
    for q in filter(enabled, shots):
        for a in q['actors']:
            infected = '/Z' in a['pair']
            if a['pair'] not in cat['pairs']:
                raise ValueError(f"{q['id']}: stage needs a catalog P9 pair: {a['id']}")
            if ('face' in a and (a['face'] == 'infected') != infected):
                raise ValueError(f"{q['id']}: actor/face mismatch")


@functools.lru_cache(maxsize=1)
def runtime_key():
    if hashlib.sha256(THREE.read_bytes()).hexdigest() != SHA:
        raise ValueError('stage_25d Three.js checksum mismatch')
    chrome = os.getenv('CHROME') or shutil.which('chromium') or shutil.which('google-chrome')
    if chrome is None:
        from playwright.sync_api import sync_playwright
        with sync_playwright() as pw:
            chrome = pw.chromium.executable_path
    version = sp.check_output([chrome, '--version'], text=True).strip()
    return [SHA, *(hashlib.sha256(p.read_bytes()).hexdigest() for p in (SCRIPT, *PLANNERS)), FLAGS, version]


BTS_LIBRARY = ROOT.parents[3] / 'creative/environments/stage_25d_art/p3/MATERIAL_LIBRARY.json'
BTS_LIBS = (ROOT / 'bts_layout.js', ROOT / 'bts_stage.js')


def bts(q):
    return q['stage']['preset'].startswith('bts_')


BTS_ART = BTS_LIBRARY.parent.parent / 'p3c'
BTS_MAPS = ROOT / 'bts_maps.js'
BTS_SHARED = 'ivory vent hatch body tube seal sill_ribs post rubber paving stud guide cushion grip_ribs diffuser blank pane sukhumvit'.split()


def art_bundle(q, pixels=False):
    """Resolve only referenced records. Verify each unique page before cache lookup or decode."""
    stage = q['stage']
    manifest = json.loads((BTS_ART / 'MATERIAL_MANIFEST.json').read_text())
    if stage['materials'] != manifest['version']:
        raise ValueError('BTS material version mismatch')
    ids = BTS_SHARED.copy()
    if any(k['open'] for keys in stage.get('doors', {}).values() for k in keys):
        ids.append('spill_mask')
    records, pages = {}, {}
    for a in manifest['assets']:
        key = a['assetId']
        if key not in ids:
            continue
        path = (BTS_ART / a['path']).resolve()
        if key in records or not path.is_relative_to(BTS_ART.resolve()) or path.suffix != '.png':
            raise ValueError('Invalid BTS record '+key)
        records[key] = a
        sha = a['sha256']
        if sha not in pages:
            raw = path.read_bytes()
            if hashlib.sha256(raw).hexdigest() != sha:
                raise ValueError('BTS SHA-256 mismatch '+key)
            pages[sha] = base64.b64encode(raw).decode() if pixels else None
    if set(ids) != records.keys():
        raise ValueError('Missing BTS maps '+str(set(ids)-records.keys()))
    return dict(records=records, pages=pages, cutoff=manifest['options']['maskCutoff'])


def load_bts(page, q=None):
    if q and 'visual' in q['stage']:
        from bts_visual import bundle
        payload = bundle(q['stage']['visual'], pixels=True)
        if 'source' in payload:
            page.add_script_tag(content=payload['source'])
            page.evaluate('data => {window.kettleData = data}', payload['data'])
    for lib in BTS_LIBS:
        page.add_script_tag(path=str(lib))
    page.evaluate('library => {window.btsLibrary = library}', json.loads(BTS_LIBRARY.read_text()))
    if q and 'materials' in q['stage']:
        page.add_script_tag(path=str(BTS_MAPS))
        page.evaluate('bundle => {window.btsBundle = bundle}', art_bundle(q, True))


def visual(q):
    key = dict(mode=q['mode'], stage=q['stage'], runtime=runtime_key())
    if bts(q):
        if 'visual' in q['stage']:
            from bts_visual import bundle
            key['visual'] = bundle(q['stage']['visual'])
        key['bts'] = [hashlib.sha256(p.read_bytes()).hexdigest() for p in (*BTS_LIBS, BTS_LIBRARY)]
        if 'materials' in q['stage']:
            key['maps'] = [hashlib.sha256(BTS_MAPS.read_bytes()).hexdigest(), art_bundle(q)]
    return key


def subtitle_filter(folder, tmp, shots, font, legacy, width):
    """Split SRT by shot, leaving pre-existing 2D caption style untouched."""
    from qc_checks import parse_srt
    srt = (folder / 'captions.srt').read_text(encoding='utf8').strip()
    stage_ranges = []
    offset = 0
    for shot in shots:
        if enabled(shot):
            stage_ranges.append(range(offset, offset + shot['frames']))
        offset += shot['frames']
    groups = [[], []]
    for block in srt.split('\n\n'):
        cue, = parse_srt(block)
        first = round(cue['t0'] * 24)
        groups[any(first in r for r in stage_ranges)].append(block)
    filters = []
    if groups[0]:
        (tmp / 'legacy.srt').write_text('\n\n'.join(groups[0]) + '\n', encoding='utf8')
        filters.append(legacy.replace('captions.srt', 'legacy.srt'))
    if groups[1]:
        if any(c in font for c in ",\r\n"):
            raise ValueError('invalid stage font')
        header = f"""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
ScaledBorderAndShadow: yes
WrapStyle: 2
[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Safe,{font},62,&H00FFFFFF,&H00FFFFFF,&H00291C0B,&H00000000,-1,0,0,0,100,100,0,0,1,5,0,5,120,300,0,1
[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
        def stamp(seconds):
            # Round down so the first eligible 24 fps frame always includes the cue.
            cs = round(seconds * 24) * 100 // 24
            return f"{cs//360000}:{cs//6000%60:02}:{cs//100%60:02}.{cs%100:02}"

        qa = json.loads((folder / 'qa.json').read_text(encoding='utf8'))
        events = []
        for block in groups[1]:
            cue, = parse_srt(block)
            text = r'\N'.join(cue['lines'])
            tail = r',Safe,,0,0,0,,{\pos(450,1135)}' + text + '\n'
            events.append(f"Dialogue: 0,{stamp(cue['t0'])},{stamp(cue['t1'])}" + tail)
            mask = header + 'Dialogue: 0,0:00:00.00,0:00:01.00' + tail
            check_mask(tmp, mask, width, cue, qa)
        (tmp / 'stage.ass').write_text(header + ''.join(events), encoding='utf8')
        filters.append('subtitles=stage.ass')
    return ','.join(filters)


def check_mask(tmp, mask, width, cue, qa):
    from PIL import Image
    height = width * 16 // 9
    (tmp / 'mask.ass').write_text(mask, encoding='utf8')
    raw = sp.check_output([
        'ffmpeg', '-v', 'error', '-f', 'lavfi', '-i',
        f'color=black@0:s={width}x{height},format=rgba',
        '-vf', "subtitles=mask.ass:alpha=1,alphaextract",
        '-frames:v', '1', '-f', 'rawvideo', '-pix_fmt', 'gray', '-'
    ], cwd=tmp)
    box = Image.frombytes('L', (width, height), raw).getbbox()
    if not box:
        raise ValueError('stage subtitle missing from mask')
    l, t, r, b = [n * 1080 / width for n in box]
    if l < 120 or t < 1050 or r > 780 or b > 1220:
        raise ValueError(f'stage subtitle outside safe box: {box}')
    print('stage subtitle bounds', (l,t,r,b))
    for rec in qa:
        if round(cue['t0']*24) <= rec['frame'] < round(cue['t1']*24):
            for h in rec['heads']:
                if l < h['x1'] and r > h['x0'] and t < h['y1'] and b > h['y0']:
                    raise ValueError(f"stage subtitle overlaps {h['actor']} at {rec['frame']}")
