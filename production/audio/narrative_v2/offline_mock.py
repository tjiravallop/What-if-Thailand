"""Offline only. Resolve real WIT metadata and simulate gain envelopes without audio."""
import json
import math
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / '.agents/skills/wit-production/scripts'))
import tts


def read(name):
    return json.loads((HERE / name).read_text(encoding='utf8'))


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def validate(plan):
    # Closed subset of JSON Schema used by the bundled schema. No pip dependencies.
    def check(value, rule, path):
        if 'const' in rule:
            require(value == rule['const'], path)
        if 'enum' in rule:
            require(value in rule['enum'], path)
        kind = rule.get('type')
        if kind == 'object':
            require(type(value) is dict and value.keys() == rule['properties'].keys(), path)
            for k, sub in rule['properties'].items():
                check(value[k], sub, path + '.' + k)
        elif kind == 'array':
            require(type(value) is list and len(value) >= rule['minItems'], path)
            for i, item in enumerate(value):
                check(item, rule['items'], f'{path}[{i}]')
        elif kind == 'integer':
            require(type(value) is int and rule['minimum'] <= value <= rule['maximum'], path)
        elif kind == 'string':
            require(type(value) is str and value.strip(), path)

    check(plan, read('sound_cue.schema.json'), 'plan')
    ids = set()
    for item in plan['voice'] + plan['events'] + plan['silence']:
        length = item['end'] - item['start']
        require(length > 0 and item['end'] <= plan['duration_ms'], 'range')
        if 'id' in item:
            require(item['id'] not in ids, 'duplicate')
            ids.add(item['id'])
        if 'fade_in' in item:
            require(item['fade_in'] + item['fade_out'] <= length, 'fade')
    end = 0
    for v in plan['voice']:
        require(v['start'] >= end, 'overlap')
        end = v['end']
        require(v['emphasis'] in v['left'] + v['right'], 'emphasis')
        require(v['pause_ms'] < end - v['start'], 'pause')
        if v['emotion'] in ('realization', 'payoff'):
            require(350 <= v['pause_ms'] <= 800, 'reveal')
        for gap in plan['silence']:
            require(end <= gap['start'] or v['start'] >= gap['end'], 'voice muted')


def shots(plan, profiles):
    base = profiles['characters']['NARRATOR']['style']
    cursor = 0
    for v in plan['voice']:
        start = round(v['start'] * plan['fps'] / 1000)
        end = round(v['end'] * plan['fps'] / 1000)
        require(end > start, 'sub-frame cue')
        if start > cursor:
            yield dict(id=f'REST_{cursor}', frames=start-cursor, silent_speech=True)
        cursor = end
        gap = v['pause_ms']
        tag = ' <short pause> ' if gap else ' '
        style = (f"{base} Emphasize “{v['emphasis']}”. Pace: {v['pacing']}. "
                 f"Pause {gap/1000:.2f}s after “{v['left']}”. Continuity: {v['link']}.")
        yield dict(id=v['id'], character='NARRATOR', emotion=v['emotion'],
                   style=style, text=v['left'] + '… ' + v['right'],
                   speech=v['left'] + tag + v['right'],
                   frames=end-start)
    total = round(plan['duration_ms'] * plan['fps'] / 1000)
    if cursor < total:
        yield dict(id=f'REST_{cursor}', frames=total-cursor, silent_speech=True)


def ramp(delta, length):
    return 1 if length == 0 else max(0, min(1, delta / length))


def gain(plan, event, t):
    if not event['start'] <= t < event['end']:
        return 0
    level = min(ramp(t-event['start'], event['fade_in']),
                ramp(event['end']-t, event['fade_out']))
    for gap in plan['silence']:
        if gap['start'] <= t < gap['end']:
            return 0
        level *= ramp(max(gap['start']-t, t-gap['end']), gap['ramp_ms'])
    # Hold duck through intra-line pauses to avoid pumping.
    duck = plan['duck']
    depth = max(min(ramp(t-v['start']+duck['attack_ms'], duck['attack_ms']),
                    ramp(v['end']-t+duck['release_ms'], duck['release_ms']))
                for v in plan['voice'])
    return level * 10 ** ((event['gain_db'] + depth * event['duck_db']) / 20)


def test():
    plan = read('hospital_24s.json')
    validate(plan)
    require(plan['duration_ms'] * plan['fps'] == 576000, 'duration')
    require(plan['voice'][0]['start']==0 and plan['voice'][0]['end']==3000, 'cold open')
    require(plan['voice'][1]['start']==3000 and plan['voice'][1]['left']=='ถ้าเกิดว่า'
            and plan['voice'][2]['end']==10000, 'signature')
    profiles = tts.load_profiles(HERE / 'voice_profile_v2.json')
    lines = list(shots(plan, profiles))
    require(sum(q['frames'] for q in lines) == 576, 'TTS timeline')
    require([q['frames'] for q in lines if q.get('silent_speech')] == [12, 6], 'rests')
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        ep = {'shots': lines}
        cues = tts.extract_cues(folder, ep, {}, lines, profiles)
        require(len(cues) == len(plan['voice']) == 7, 'count')
        for v, c in zip(plan['voice'], cues):
            require(c['shot_start'] == round(v['start'] * .024), 'TTS placement')
            payload = tts.build_interactions_payload(c)
            require(c['voice'] == 'Charon' and c['emotion'] == v['emotion'], 'casting')
            require(c['emotion_prompt'] and c['emotion_prompt'] in c['style'] and v['emphasis'] in c['style'], 'style')
            require(v['left'] in c['speech_text'] and v['right'] in c['speech_text'], 'speech')
            require('<short pause>' in c['speech_text'] and 'Charon' in str(payload), 'payload')
        result, rc = tts.run_tts(folder, ep, {}, lines, profiles, dry_run=True,
                                 execute=False, cache_dir=folder/'cache', max_requests=0)
        run = result['run']
        require(run['selected_cues'] == 7, 'selection')
        require(rc == run['requests_made'] == run['generated'] == 0, 'offline')
    events = {e['id']: e for e in plan['events']}
    require(len({e['layer'] for e in events.values()}) == 4, 'layers')
    require(all(gain(plan, e, t) == 0 for e in events.values()
                for t in range(20500, 21000)), 'silence')
    require(all(gain(plan, events[k], 13250) > 0 for k in ('unease', 'warm')), 'crossfade')
    require(math.isclose(gain(plan, events['room'], 1500), 10**(-32/20)), 'duck')
    require(gain(plan, events['foot'], 5699) == 0 < gain(plan, events['foot'], 5750), 'event')
    require(gain(plan, events['room'], 100) < gain(plan, events['room'], 500), 'fade')
    for section, index, patch in [('voice', 1, {'start': 2000}), ('voice', 6, {'pause_ms': 349}),
                                  ('events', 0, {'end': 24001}), ('events', 1, {'fade_in': 400}),
                                  ('silence', 0, {'end': 21100}), ('voice', 0, {'emotion': 'unknown'})]:
        bad = read('hospital_24s.json')
        bad[section][index].update(patch)
        try:
            validate(bad)
        except ValueError:
            continue
        raise AssertionError(patch)
    print('PASS 24s / 576f / 7 Charon cues / 5 layers / 6 invalid plans rejected')
    print('API requests=0 WAV=0. Missing:', [e['asset'] for e in events.values()
                                             if e['source'] == 'missing'])


if __name__ == '__main__':
    test()
