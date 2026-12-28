"""Offline internal 192f fixture. Run from repository root with reference and new output."""
import hashlib
import json
from pathlib import Path
import subprocess as sp
import sys
import time

import numpy as np
from scipy.io import wavfile
from scipy.signal import correlate

sys.path.insert(0, 'production/audio/signature')
import signature as sig
import unified_audio as u
from sound import decode

ref, out = map(Path, sys.argv[1:])
spec = sig.SPEC
source, phrase = ref/spec['source'], ref/'Signature-R03.wav'
pilot = ref/'Hospital-P1D-R03.mp4'
assert sig.digest(source) == spec['source_sha256'] and spec['owner_choice'] == 'B'
assert sig.digest(phrase) == spec['phrase_sha256']
for line in (ref/'SHA256SUMS').read_text().splitlines():
    digest, name = line.split()
    assert sig.digest(ref/name) == digest
out.mkdir(exist_ok=False)


def ff(*args):
    return sp.check_output(['ffmpeg','-nostdin','-v','error',*args])


def hashes(p):
    return [l for l in ff('-threads','2','-i',p,'-map','0:v','-f','framehash','-hash','sha256','-').splitlines()
            if l.startswith(b'0,')]


def lag(a, b):
    return int(np.argmax(correlate(a[:,0], b[:,0], method='fft'))-len(b)+1)


def build(tag, take):
    balanced = tag != 'baseline'
    if balanced:
        channel = out/(tag+'.wav')
        ff('-i',take,'-af','acompressor=threshold=0.06:ratio=3:attack=2:release=60:makeup=2.5,'
           'alimiter=limit=0.21:attack=2:release=12:level=false:latency=true',
           '-c:a','pcm_s16le',channel)
    else:
        channel = take
    cues = [dict(type='rain',f0=0,f1=192,amp=.044), dict(type='wind',f0=0,f1=192,amp=.030),
            dict(type='footsteps_run',f0=12,f1=49,step_frames=9,amp=.115),
            dict(type='paper_flutter',frame=74,amp=.085,pan=-.65),
            dict(type='ice_clink',frame=98,amp=.075,pan=.65),
            dict(type='glass_crack',frame=130,amp=.125,pan=.4),
            dict(type='whoosh',f0=157,dur_frames=19,amp=.09)]
    gains = dict(footsteps_run=.075/.115,paper_flutter=.046/.085,glass_crack=.032/.125)
    ep = dict(target_tp=-1.5, shots=[dict(id='R03',frames=192,delay=24,manual_audio=channel.name,
                          sha256=sig.digest(channel))],
              foley=dict(cues=cues,seed=88,gains=gains if balanced else {}))
    dest = out/tag
    qc = u.render(channel.parent, ep, dest, review=not balanced)
    print(tag, qc, flush=True)
    if balanced:
        ff('-ss','16','-i',pilot,'-i',dest/'master.m4a','-map','0:v','-map','1:a',
           '-c','copy',dest/'review.mp4')
    return ep


def verify(tag, take, ep):
    d = out/tag
    voice = decode(d/'voice.wav')
    x = decode(take)
    assert len(voice) == 384000 and len(x) == 173760
    assert lag(voice,x) == 48000
    assert np.array_equal(voice[48000:221760], decode(out/(tag+'.wav')))
    master = decode(d/'master.wav')
    audio = decode(d/'master.m4a')
    video = d/'review.mp4'
    print(tag, 'AAC samples, lag',len(audio),lag(audio,master),'mux',u.meter(video))
    assert len(audio) == 384000 and lag(audio,master) == 0
    assert u.meter(video)['within'] and np.array_equal(audio,decode(video))
    env = np.repeat(np.load(d/'duck.npy'),80)
    for start,end in [(57600,86400),(105600,115200)]:
        rain = u.raw(dict(ep,foley=dict(seed=88,cues=ep['foley']['cues'][:1])),[],192)[0][start:end]
        print('rain dB',start,20*np.log10(np.linalg.norm(rain*env[start:end,None])/np.linalg.norm(rain)))
    return hashes(video)


frames = hashes(pilot)
assert len(frames) == 576
print('pilot',len(frames),u.meter(pilot),u.meter(pilot.with_suffix('.wav')))
print('quiet peak',np.max(abs(decode(pilot)[492*2000:504*2000])))
build('baseline',source)
a = build('A',source)
start = time.monotonic()
x, y = sig.pcm(source), sig.pcm(phrase)
n = sig.N
assert sig.quiet(x[n-960:n]) and sig.quiet(x[n:n+960])
z = x.copy()
new = np.rint(y.astype(float)*sig.rms(x[:n])/sig.rms(y))
assert np.max(np.abs(new)) < 32767
z[:n] = new
take = out/'splice.wav'
wavfile.write(take,48000,z)
assert np.array_equal(sig.pcm(take)[n:], x[n:])
b = build('B',take)
print('swap seconds incl QC and mux',time.monotonic()-start)
ha = verify('A',source,a)
hb = verify('B',take,b)
assert ha == hb and len(ha) == 192
assert [l.split(b',')[-1] for l in ha] == [l.split(b',')[-1] for l in frames[384:]]
assert [int(l.split(b',')[2]) for l in ha] == list(range(192))
print('192/192')
