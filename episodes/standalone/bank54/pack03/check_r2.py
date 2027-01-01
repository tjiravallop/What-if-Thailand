"""Offline checks for Bank54 Pack 03 proposals. Run after 01–09/build.py in order."""
import hashlib
import json
import sys
from pathlib import Path

base = Path(__file__).resolve().parent
sys.path.insert(0, str(base.parents[3] / '.agents/skills/wit-motion-continuity'))
import plan

def load(i, version):
    return json.loads((base / f'{i:02}/BANK54_P03_{i:02}_R{version}.json').read_text())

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
    assert p['mixWindows']==[s['voiceWindow'] for s in p['shots'] if s['spokenText']]
    assert all(x['f1']+1==y['f0'] for x,y in zip(p['shots'],p['shots'][1:]))
    assert all(s['syncEvents']==t['syncEvents'] for s,t in zip(p['shots'],p['takes']))

def names(i,n):
    return {role.split()[0] for role in shot(i,n)['cast']}

assert shot(1,36)['clocks']['real']=='23:55' and shot(1,36)['quotaAfter']==4
assert 'ไรเดอร์' in names(2,40)
bridge=pack[3]['part2']
assert bridge['sourceFrame']+1-bridge['alarmStart']==55*24
assert pack[4]['previous']['sha256']==hashlib.sha256((base/'03/BANK54_P03_03_R2.json').read_bytes()).hexdigest()
assert event(4,8,'bothOut')-event(4,6,'resume')==96
assert all('ภูมิ' in names(4,n) for n in (20,26))
assert names(5,36)=={'บอย'} and shot(5,36)['pictureRefs']==['S15','S24']
assert [label for _,label in shot(5,24)['syncEvents']]==['bleep','credit']*2
assert event(6,39,'bellEnd')-event(6,21,'bellStart')==1440
assert shot(6,23)['motionByActor']['เป้']=='f3.walk'
assert shot(6,38)['voiceWindow'][1]<event(6,39,'bellEnd')
a,b=shot(7,10)['motionSegments']
assert a['f0']==shot(7,10)['f0'] and a['f1']+1==b['f0']==event(7,10,'matchCut') and b['f1']==shot(7,10)['f1']
assert event(7,8,'allowSchedule')<event(7,27,'lockSchedule')<event(7,37,'switchOn')
assert shot(7,16)['voiceWindow'][1]<event(7,16,'tap')
assert names(7,13)=={'แทน'} and shot(7,13)['screenOnlyCast'][0].startswith('เมย์ ')
assert set(shot(8,28)['motionByActor'])=={'เบียร์','ฟ้า'}
assert set(shot(8,31)['motionByActor'])=={'เบียร์','ฟ้า','ก้องถือเทียน'}
assert event(8,31,'vote')-shot(8,31)['f0']==6
assert 'ฟ้า' in names(9,21)
assert event(9,32,'power')-event(9,31,'dark')==28
for n,src in [(3,31),(11,20),(13,34)]:
    current,prior=shot(9,n),shot(8,src)
    assert all(current[k]==prior[k] for k in ('frames','castSlots','motionByActor'))
    assert [(f-current['f0'],v) for f,v in current['syncEvents']]==[(f-prior['f0'],v) for f,v in prior['syncEvents']]
print('PASS • 9 episodes • R2 • HOLD')
