"""Offline checks for Bank54 Pack 02 proposals. Run after 01–09/build.py in order."""
import hashlib
import json
import sys
from pathlib import Path

base = Path(__file__).resolve().parent
sys.path.insert(0, str(base.parents[3] / '.agents/skills/wit-motion-continuity'))
import plan

def load(i, version):
    return json.loads((base / f'{i:02}/BANK54_P02_{i:02}_R{version}.json').read_text())

def shot(i, n):
    return pack[i]['shots'][n-1]

def event(i, n, key):
    return next(frame for frame, name in shot(i, n)['syncEvents'] if name == key)

pack = {i:load(i, 2) for i in range(1,10)}
for i, p in pack.items():
    d = base / f'{i:02}'
    old = load(i, 1)
    assert p['version']=='R2' and p['gate']=='HOLD' and not p['tts']['enabled']
    assert p['fps']==24 and p['totalFrames']==old['totalFrames']
    plan.validate(p['id'], p['shots'], p['totalFrames'])
    for filename, key in [('original.json','originalSHA256'), ('shots.psv','sourceSHA256')]:
        assert hashlib.sha256((d/filename).read_bytes()).hexdigest()==p[key]
    assert p['originalSHA256']==old['originalSHA256']
    assert [s['spokenText'] for s in p['shots'] if s['spokenText']]==(d/'voice.txt').read_text().splitlines()
    for a,s,t in zip(old['shots'],p['shots'],p['takes'],strict=True):
        assert all(s[k]==a[k] for k in ('id','f0','f1','tc'))
        assert not s['renderReady'] and s['takeId']==t['id'] and s['spokenText']==t['spokenText']
        assert all(any(role.startswith(actor+' ') for role in s['cast']) for actor in s['motionByActor'])
        if s['spokenText']:
            assert s['voice']=='Charon' and t['normalizedPreview']==s['spokenText']
            assert s['voiceWindow'][1]-s['voiceWindow'][0]+1==s['voiceBudgetFrames']
        assert all(s['f0']<=f<=s['f1'] for f,_ in s['syncEvents'])
    print(p['id'],len(p['shots']),len(p['mixWindows']),p['totalFrames'])

assert not shot(1,36)['spokenText'] and shot(1,36)['frames']==72
assert shot(2,39)['pictureRefs']==['S21','S05']
assert shot(3,41)['storyTime']=='16:28'
assert all(len(shot(4,n)['cast'])==2 for n in (1,30,37))
assert shot(5,1)['acting']==shot(5,29)['acting']
assert shot(6,16)['motionByActor']=={'เอก':'wave'}
assert event(7,39,'reject')-shot(7,39)['f0']==8
assert event(8,17,'out')<event(8,17,'restore')<event(8,17,'rx')
assert pack[9]['previous']['sha256']==hashlib.sha256((base/'08/BANK54_P02_08_R2.json').read_bytes()).hexdigest()
assert 'T43' in shot(9,23)['environmentLayers']
assert shot(9,27)['pictureRefs']==['S09','S10']
for i, expected in [(8,[72,0,0]),(9,[0,72,0])]:
    assert [t['rx']-t['release'] for t in pack[i]['radioTiming']]==expected
assert event(9,23,'lightArrive')<event(9,32,'rx')
