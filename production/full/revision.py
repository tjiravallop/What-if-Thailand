"""Prepare an offline comparison of CP1 against the timed, mixed CP2 review."""
import json
from pathlib import Path
from playwright.sync_api import sync_playwright
from production.lib.utils import find_chromium
from production.lib.overlay import render_overlay_segments
from production.lib.audio import mix_master_audio
from production.lib.cache import compute_shot_cache_key
from production.lib.manifest import load_and_validate_manifest
from .director import OUT, read, save, sha256_file, sha256_json
from .master import CP2, MANIFEST
from .bundle import encode, write_review


def delta(before, after):
    """Distinguish visual rendering from remux-only changes by shot id."""
    def index(manifest):
        return {s['shot_id']: (compute_shot_cache_key(s,manifest,'ffv1')[0],s['start_frame'])
                for s in manifest['shots']}
    a,b = index(before),index(after)
    return dict(render=[sid for sid in b if sid not in a or a[sid][0]!=b[sid][0]],
                reuse=[sid for sid in b if sid in a and a[sid][0]==b[sid][0]],
                moved=[sid for sid in b if sid in a and a[sid][1]!=b[sid][1]],
                removed=[sid for sid in a if sid not in b],
                changed=[k for k in ('audio','subtitles','overlays') if before.get(k)!=after.get(k)])


def overlay_images(current):
    """Embed the master's real, font-shaped overlays at native canvas size."""
    with sync_playwright() as api:
        browser = api.chromium.launch(executable_path=find_chromium(),args=['--disable-gpu'])
        segments = render_overlay_segments(current,browser,cache_dir=OUT/'cache')
        browser.close()
    pictures = {}
    for seg in segments:
        sid = next((s['shot_id'] for s in current['shots'] if s['start_frame']<=seg['start_frame']<s['end_frame']),None)
        key = sid if seg['state']['subtitles'] else 'blank'
        pictures[key] = 'data:image/png;base64,'+encode(Path(seg['png_path']).read_bytes())
    if set(pictures)!={'blank',*(s['shot_id'] for s in current['shots'])}:
        raise ValueError('Expected one caption per shot')
    return pictures


def review():
    old = load_and_validate_manifest(OUT/'manifest.json')
    new = load_and_validate_manifest(MANIFEST)
    if not old.ok or not new.ok:
        raise ValueError(old.errors+new.errors)
    previous, current = old.normalized_manifest,new.normalized_manifest
    changes = delta(previous,current)
    # One renderer can represent both versions only when the underlying art is identical.
    if changes['render'] or changes['removed'] or changes['moved']:
        raise ValueError('The CP1/CP2 comparison requires matching visual sources')
    sound = CP2/'review.wav'
    audio = mix_master_audio(current,sound)
    if audio['overruns']:
        raise ValueError(audio['overruns'])
    board = read(OUT/'board.json')
    manifest = read(MANIFEST)
    captions = manifest['subtitles']
    rev = 'R02'
    for b, sub in zip(board,captions,strict=True):
        b['previous'] = b['revision']
        local = [x for x in current['audio']['cues'] if x.get('shot_id')==b['id']]
        samples = sha256_file(CP2/'voice'/(b['id']+'.wav'))
        b['revision'] = rev+'-'+sha256_json([b['previous'],sub,local,samples,sha256_file(sound)])[:12]
    save(CP2/'board.json',board)
    save(CP2/'revision.json',dict(changes,from_revision='R01',to_revision=rev,
                                  audio_sha256=sha256_file(sound)))
    # Extract the immutable CP1 engine and inline pool, without loading outside assets.
    base = (OUT/'P8_Review.html').read_text()
    old_data = json.loads(base.split('<script>const project=',1)[1].split('</script>',1)[0])
    write_review(CP2/'P8_Review_R02.html',
                 dict(manifest=manifest,board=board,files=old_data['files'],revision=rev,
                      previous=old_data['manifest']['subtitles'],overlays=overlay_images(current),
                      track='data:audio/wav;base64,'+encode(sound.read_bytes())))
    print(changes, audio['peak_linear'],audio['rms_dbfs'])


if __name__=='__main__':
    review()
