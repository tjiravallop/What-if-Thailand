"""Offline validation after building folders 01 through 09 in order."""
import hashlib
import json
import sys
from pathlib import Path
base = Path(__file__).resolve().parent
sys.path.insert(0, str(base.parents[3]/'.agents/skills/wit-motion-continuity'))
import plan

pack = {}
for i in range(1, 10):
    d = base / f'{i:02}'
    old, p = [json.loads(next(d.glob(f'BANK*_R{v}.json')).read_text()) for v in (1, 2)]
    pack[i] = p
    assert p['version']=='R2' and p['gate']=='HOLD' and not p['tts']['enabled']
    assert old['originalSHA256']==p['originalSHA256'] and p['fps']==24
    plan.validate(p['id'],p['shots'],p['totalFrames'])
    for filename,key in [('original.json','originalSHA256'),('shots.psv','sourceSHA256')]:
        assert hashlib.sha256((d/filename).read_bytes()).hexdigest()==p[key]
    assert [s['spokenText'] for s in p['shots'] if s['spokenText']]==(d/'voice.txt').read_text().splitlines()
    assert p['mixWindows']==[s['voiceWindow'] for s in p['shots'] if s['spokenText']]
    cursor=0
    for a,s,t in zip(old['shots'],p['shots'],p['takes'],strict=True):
        assert a['id']==s['id'] and s['f0']==cursor
        cursor=s['f1']+1
        assert not s['renderReady'] and s['takeId']==t['id'] and s['spokenText']==t['spokenText']
        assert set(s['motionByActor']) <= {role.split()[0] for role in s['cast']}
        if s['spokenText']:
            assert s['voice']=='Charon' and t['normalizedPreview']==s['spokenText']
            assert s['voiceWindow'][1]-s['voiceWindow'][0]+1==s['voiceBudgetFrames']
        assert s['syncEvents']==t['syncEvents'] and all(s['f0']<=f<=s['f1'] for f,_ in s['syncEvents'])
    assert cursor==p['totalFrames']
    print(p['id'],len(p['shots']),len(p['mixWindows']),cursor)

def shot(i,n):
    return pack[i]['shots'][n-1]

for i,n in [(1,31),(3,12)]:
    s=shot(i,n)
    assert s['voiceWindow'][0]>s['syncEvents'][-1][0]
assert shot(2,53)['f1']+1-shot(2,53)['syncEvents'][-1][0]==20
assert shot(4,39)['f1']+1-shot(4,36)['f0']==240
assert 'สายวัน' in shot(5,44)['storyTime']
assert shot(6,43)['syncEvents'][1][0]>shot(6,43)['syncEvents'][0][0]
assert shot(7,49)['voiceWindow'][1]<shot(7,49)['syncEvents'][0][0]
assert 'โต้ง' not in ''.join(shot(8,n)['spokenText'] for n in range(29,41))
assert pack[8]['handoff']==pack[9]['handoffIn']
assert pack[9]['callEndFrame']==600
assert sum(len(p['shots']) for p in pack.values())==471
