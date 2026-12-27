"""P2-H. Offline, opt-in Charon signature review. Never modify a source episode."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import sys
import tempfile

import numpy as np
from scipy.io import wavfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / '.agents/skills/wit-production/scripts'))
import tts

SPEC = json.loads((HERE/'r03.json').read_text(encoding='utf8'))
N, PAD = 54000, 960


def check(condition, reason):
    if not condition:
        raise ValueError(reason)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def save(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2)+'\n', encoding='utf8')


def external(path):
    check(not path.resolve().is_relative_to(ROOT), 'keep library and output outside repo')
    check(not path.exists(), 'use a fresh directory')


def pcm(path):
    rate, x = wavfile.read(path)
    check(rate == 48000 and x.dtype == np.int16 and x.shape[1:] == (2,), 'need stereo PCM16 48k')
    return x


def rms(x):
    return float(np.sqrt(np.mean(x.astype(float)**2)))


def quiet(x):
    return len(x) >= PAD and max(rms(channel) for channel in x.T) < 60


def register(source, library, rights):
    external(library)
    check(rights.strip(), 'provide evidence reference for permitted reuse')
    check(digest(source) == SPEC['source_sha256'], 'wrong R03 source')
    phrase = pcm(source)[:N].copy()
    check(len(phrase) == N and rms(phrase) > 60 and quiet(phrase[-PAD:]), 'R03 pause')
    phrase[-PAD:] = np.rint(phrase[-PAD:] * (1-np.linspace(0, 1, PAD)[:, None]))
    with tempfile.TemporaryDirectory() as tmp:
        rendered = Path(tmp)/'Signature-R03.wav'
        wavfile.write(rendered, 48000, phrase)
        check(digest(rendered)==SPEC['phrase_sha256'], 'different from approved B')
        library.mkdir(parents=True)
        path = library/rendered.name
        shutil.copyfile(rendered, path)
    save(library/'entry.json', dict(SPEC, phrase_sha256=digest(path),
                                     rights_reference=rights, rights='operator_attested'))
    return digest(path)


def read_library(library, checksum):
    entry = json.loads((library/'entry.json').read_text(encoding='utf8'))
    for k in ('id', 'version', 'source_sha256', 'voice', 'phrase', 'sample_rate',
              'channels', 'samples', 'fade_samples'):
        check(entry[k] == SPEC[k], 'wrong library version: '+k)
    check(entry['rights']=='operator_attested' and entry['rights_reference'].strip(), 'rights')
    path = library/'Signature-R03.wav'
    check(digest(path) == entry['phrase_sha256'] == checksum == SPEC['phrase_sha256'], 'phrase checksum')
    x = pcm(path)
    check(len(x) == N and quiet(x[-PAD:]) and rms(x)>60, 'invalid phrase')
    return x


def compare(library, checksum, episode, cue_id, take, out):
    external(out)
    phrase = read_library(library, checksum)
    root = episode.resolve().parent
    ep = json.loads(episode.read_text(encoding='utf-8-sig'))
    series = ep['series']
    check(isinstance(series, dict) and series.get('fps',24)==24, 'inline Studio series 24fps')
    profiles = tts.load_profiles(episode_dir=root, series_cfg=series, ep_cfg=ep)
    cues = tts.extract_cues(root, ep, series, ep['shots'], profiles)
    matches = [c for c in cues if c['id']==cue_id]
    check(len(matches)==1, 'unknown cue')
    cue = matches[0]
    check(cue['voice']=='Charon' and cue['speech_text'].strip().startswith(SPEC['phrase']),
          'expected Charon opening')
    shot = next(q for q in ep['shots'] if q['id']==cue['shot_id'])
    lines = shot.get('lines') or [shot]
    check(len(lines)==1, 'multi-line shot needs separate timing review')
    original = lines[0]
    resolved = Path(cue['manual_src']) if cue['manual_src'] else root/cue['out_rel']
    check(take.samefile(resolved), 'take does not match Studio selection')
    if cue_id=='H02' and shot['id']=='HQ02':
        sync = HERE.parents[1]/'pilots/hospital_queue/charon_sync.json'
        expected = json.loads(sync.read_text(encoding='utf8'))['takes']['H02']['sha256']
        check(digest(take)==expected, 'wrong Pilot A take')
    a = pcm(take)
    check(len(a) <= (shot['frames']-(cue['delay'] or 0))*2000, 'take overflow')
    info = dict(cue=cue_id, shot=shot['id'], episode_sha256=digest(episode),
                original_sha256=digest(take), signature=SPEC['id'], version=SPEC['version'],
                phrase_sha256=checksum, samples=len(a), default='A', approved_reference='B', release=False)
    out.mkdir(parents=True)

    def keep(reason):
        save(out/'review.json', dict(info, result='KEEP_A', reason=reason))
        return 'KEEP_A: '+reason

    if len(a) <= N+PAD or not quiet(a[N-PAD:N]) or not quiet(a[N:N+PAD]):
        return keep('no safe pause around sample 54000')
    if rms(a[:N]) <= 60 or rms(a[N:]) <= 60:
        return keep('missing opening or continuation')
    # Match only this take. No fixed H02 gain, retiming or overlap.
    gain = rms(a[:N])/rms(phrase)
    new = np.rint(phrase.astype(float)*gain)
    if np.max(np.abs(new)) >= 32767:
        return keep('peak headroom')
    b = a.copy()
    b[:N] = new
    wavfile.write(out/'B.wav', 48000, b)
    check(np.array_equal(pcm(out/'B.wav')[N:], a[N:]), 'changed continuation')
    shutil.copyfile(take, out/'A.wav')
    # Standalone review folder. Leave all other Studio cues and source files alone.
    save(out/'voice_profiles.json', profiles)
    for tag in ('A', 'B'):
        line = dict(original, id=cue_id, manual_audio=tag+'.wav')
        if shot.get('lines'):
            review_shot = dict(shot, lines=[line])
        else:
            review_shot = line
        review = dict(series=series, shots=[review_shot], status='P2H_REVIEW_ONLY')
        selected = tts.extract_cues(out, review, series, [review_shot], profiles)
        check(len(selected)==1 and selected[0]['manual_reason']=='manual_audio_field'
              and selected[0]['voice']=='Charon', 'manual selection')
        review['tts_lock'] = dict(allow_generate=[], cues={cue_id:{
            k:selected[0][k] for k in ('character','voice','cache_key')}})
        with tempfile.TemporaryDirectory() as tmp:
            result, rc = tts.run_tts(out, review, series, [review_shot], profiles,
                                     execute=False, dry_run=True, max_requests=0,
                                     cache_dir=Path(tmp))
        run = result['run']
        check(rc==run['requests_made']==run['generated']==0 and run['manual_kept']==1,
              'manual dry run failed')
        save(out/('review-'+tag+'.json'), review)
    if cue_id=='H02' and shot['id']=='HQ02':
        info['default'] = SPEC['owner_choice']
    save(out/'review.json', dict(info, result='AB_REVIEW_ONLY', gain_db=20*np.log10(gain),
         pause_rms=[rms(a[N-PAD:N]), rms(a[N:N+PAD])], b_sha256=digest(out/'B.wav'),
         restore={'manual_audio':original.get('manual_audio'), 'present':'manual_audio' in original}))
    return 'AB_REVIEW_ONLY'


def decide(folder, choice, note):
    """Write a cue-specific receipt only. Never change a Studio project."""
    report = json.loads((folder/'review.json').read_text(encoding='utf8'))
    check(report['result']=='AB_REVIEW_ONLY' and choice in ('A','B'), 'no comparison')
    check(note.strip(), 'record owner decision and listening notes')
    path = folder/(choice+'.wav')
    key = 'b_sha256' if choice=='B' else 'original_sha256'
    check(digest(path)==report[key], 'review file changed')
    receipt = dict(cue=report['cue'], episode_sha256=report['episode_sha256'],
                   original_sha256=report['original_sha256'], choice=choice,
                   selected_sha256=report[key], note=note, release=False,
                   selected_plan='review-'+choice+'.json', restore=report['restore'])
    with (folder/'decision.json').open('x',encoding='utf8') as f:
        json.dump(receipt,f,indent=2,ensure_ascii=False)
    return 'Recorded only for '+report['cue']


def main():
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest='mode', required=True)
    reg = sub.add_parser('register')
    reg.add_argument('source', type=Path)
    reg.add_argument('library', type=Path)
    reg.add_argument('--rights', required=True)
    ab = sub.add_parser('compare')
    ab.add_argument('library', type=Path)
    ab.add_argument('checksum')
    ab.add_argument('episode', type=Path)
    ab.add_argument('cue_id')
    ab.add_argument('take', type=Path)
    ab.add_argument('out', type=Path)
    decision = sub.add_parser('decide')
    decision.add_argument('folder', type=Path)
    decision.add_argument('choice', choices=['A','B'])
    decision.add_argument('--note', required=True)
    args = vars(parser.parse_args())
    fn = {'register':register, 'compare':compare, 'decide':decide}[args.pop('mode')]
    print(fn(**args))


if __name__=='__main__':
    main()
