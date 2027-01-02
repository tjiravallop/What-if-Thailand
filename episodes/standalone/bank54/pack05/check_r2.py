"""Run from the repository. Offline review only. Check R1 preservation and R2 timing."""
import json
import hashlib
from pathlib import Path
import subprocess
import sys

base = Path(__file__).resolve().parent
sys.path.insert(0, str(base.parents[3]/'.agents/skills/wit-motion-continuity'))
import plan

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

episodes = []
for d in sorted(base.glob('0?')):
    old = json.loads(next(d.glob('*_R1.json')).read_text())
    out = next(d.glob('*_R2.json'))
    docs = [out, d/'SCRIPT.md', d/'voice.txt']
    before = list(map(digest, docs))
    subprocess.run([sys.executable, 'build.py'], cwd=d, check=True)
    assert before == list(map(digest, docs)), d
    p = json.loads(out.read_text())
    assert p['version']=='R2' and p['gate']=='HOLD' and not p['tts']['enabled']
    assert p['originalSHA256']==old['originalSHA256']==digest(d/'original.json')
    assert p['sourceSHA256']==digest(d/'shots.psv')
    shots = p['shots']
    plan.validate(p['id'], shots, p['totalFrames'])
    assert len(shots)==len(old['shots'])
    assert [s['spokenText'] for s in shots if s['spokenText']]==(d/'voice.txt').read_text().splitlines()
    assert p['mixWindows']==[s['voiceWindow'] for s in shots if s['spokenText']]
    for s,t in zip(shots,p['takes'],strict=True):
        assert s['takeId']==t['id'] and not s['renderReady']
        assert all(s[k]==t[k] for k in ('f0','f1','spokenText','syncEvents'))
        if s['spokenText']:
            a,b=s['voiceWindow']
            assert s['f0']<=a<=b<=s['f1'] and b-a+1==t['voiceBudgetFrames']
            assert t['normalizedPreview']==s['spokenText'] and t['voice']=='Charon'
    episodes.append(p)
assert len(episodes)==9
def shot(ep,n):
    return episodes[ep-1]['shots'][n-1]
assert '22/22A' in str(shot(1,18)['cast'])
assert shot(2,37)['frames']==120 and shot(2,37)['f0']-shot(2,31)['f0']==360
assert '21/21A' in str(shot(3,50)['cast'])
for n in (20,24,28):
    x=shot(4,n)
    left,right=x['cuts']
    assert left['f1']+1==right['f0']<x['syncEvents'][-1][0]
assert shot(5,10)['motionStatus']=='MANUAL'
assert len(episodes[5]['timeLinks'])==3
assert all(shot(7,i)['freezeSource']['frame']==1692 for i in range(42,48))
assert shot(8,27)['voiceWindow'][1]<shot(8,27)['syncEvents'][0][0]
assert shot(8,49)['cast']==shot(9,1)['cast']
assert shot(9,51)['receiptReplayOf']=='S37'
print('PASS',sum(len(p['shots']) for p in episodes),sum(len(p['mixWindows']) for p in episodes),sum(p['totalFrames'] for p in episodes))
