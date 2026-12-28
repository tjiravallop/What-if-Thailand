"""Offline P3-D.3 probe. Arguments: main root, work root, reference folder, new output."""
import hashlib
import json
from pathlib import Path
import shutil
import subprocess as sp
import sys
from unittest.mock import patch

import numpy as np
import scipy
from scipy.io import wavfile
from scipy.signal import correlate

main, work, ref, out = [Path(x).resolve() for x in sys.argv[1:5]]
balanced = sys.argv[5:] == ['--balanced']
assert not sys.argv[5:] or balanced
out.mkdir(parents=True, exist_ok=False)
engine = main/'.agents/skills/wit-stage-onescene/engine'
scripts = work/'.agents/skills/wit-production/scripts'
sys.path[:0] = [str(engine), str(scripts)]
import foley_synth as f
import sound
import tts
import effects

F, SPF = 192, 2000
N = F*SPF
results = dict(python=sys.version.split()[0], numpy=np.__version__, scipy=scipy.__version__,
               ffmpeg=sp.check_output(['ffmpeg','-version'],text=True).splitlines()[0])


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def ff(*args):
    return sp.check_output(['ffmpeg','-nostdin','-v','error',*map(str,args)])


def metrics(p):
    r = f.measure_loudness(p)
    i, tp = r['input_i'], r['input_tp']
    return dict(LUFS=i, dBTP=tp, passed=abs(i+14)<=.5 and tp<=-1)


def lag(a,b):
    return int(np.argmax(correlate(a[:,0], b[:,0], mode='full',method='fft'))-len(b)+1)


spec = json.loads((work/'production/audio/signature/r03.json').read_text())
vo = ref/spec['source']
sig = ref/'Signature-R03.wav'
assert sha(vo)==spec['source_sha256'] and sha(sig)==spec['phrase_sha256']
assert spec['owner_choice']=='B'
results['inputs'] = {p.name:sha(p) for p in (vo,sig,engine/'foley_synth.py',scripts/'sound.py')}
results['balanced'] = balanced
original = f._decode_audio(vo)
if balanced:
    # Per-source headroom on an isolated copy. No normalization or master here.
    ff('-i',vo,'-af','acompressor=threshold=0.06:ratio=3:attack=2:release=60:makeup=2.5,alimiter=limit=0.21:attack=2:release=12:level=false:latency=true',
       '-c:a','pcm_s16le',out/'channel.wav')
    vo = out/'channel.wav'
voice = f._decode_audio(vo)
assert lag(voice,original)==0
assert voice.shape==(173760,2) and len(f._decode_audio(sig))==54000
cues = [dict(type='rain',f0=0,f1=F,amp=.044),dict(type='wind',f0=0,f1=F,amp=.030),
        dict(type='footsteps_run',f0=12,f1=49,step_frames=9,amp=.075 if balanced else .115),
        dict(type='paper_flutter',frame=74,amp=.046 if balanced else .085,pan=-.65),
        dict(type='ice_clink',frame=98,amp=.075,pan=.65),
        dict(type='glass_crack',frame=130,amp=.032 if balanced else .125,pan=.4),
        dict(type='whoosh',f0=157,dur_frames=19,amp=.09)]
vc = dict(frame=24,wav_path=str(vo),gain=1.)
start = 24*SPF
stop = start+len(voice)


def bed(seed=88):
    obj=f.FoleyTimeline(F,seed=seed)
    obj.apply_cue_list(cues)
    return obj


obj=bed()
dry=obj.buf.copy()
assert np.array_equal(dry,bed().buf) and not np.array_equal(dry,bed(89).buf)
assert np.max(np.abs(dry))<1
results['dry_sha256']=hashlib.sha256(dry.astype('<f8').tobytes()).hexdigest()
obj.mix_voice_cues([vc])
assert np.array_equal(obj.voice_buf[start:stop],voice)
residual=obj.buf-obj.voice_buf
db=20*np.log10(np.linalg.norm(residual[start:stop])/np.linalg.norm(dry[start:stop]))
assert abs(db+8)<1e-6
assert np.array_equal(residual[:start-3840],dry[:start-3840])
assert np.array_equal(residual[stop+8640:],dry[stop+8640:])
results['duck_dB']=round(float(db),4)
results['onsets']={}
for event in cues[2:]:
    probe=f.FoleyTimeline(F,seed=88)
    probe.apply_cue_list([event])
    target=event.get('frame',event.get('f0'))*SPF
    actual=int(np.flatnonzero(np.any(probe.buf,axis=1))[0])
    assert 0<=actual-target<48
    results['onsets'][event['type']]=[target,actual]
p=f.FoleyTimeline(F)
p.apply_cue_list([dict(type='cloth',frame=1)])
p.mix_voice_cues([dict(frame=1,wav_path=str(out/'missing.wav'))])
assert not p.buf.any()
p.mix_voice_cues([dict(vc,frame=191)])
assert np.array_equal(p.buf[-SPF:],voice[:SPF])
p=f.FoleyTimeline(F)
p.mix_voice_cues([vc])
p.mix_voice_cues([vc])
assert np.allclose(p.buf[start:stop],voice*(2+10**(-8/20)))
results['repeat_call_multiplier']=round(2+10**(-8/20),5)
one=obj.master(out/'one.wav')
# A separate unmastered track, never feed one.wav into Studio.
wavfile.write(out/'dry.wav',48000,dry.astype('<f4'))
if vo.parent != out:
    shutil.copyfile(vo,out/vo.name)
ep=dict(series=dict(fps=24),target_lufs=-14,target_tp=-1.5,auto_contacts=True,
        shots=[dict(id='AUDIT',frames=F,character='NARRATOR',voice='Charon',delay=24,
                    speech='ถ้าเกิดว่า… ซอมบี้ระบาดในประเทศไทย',manual_audio=vo.name)],
        tracks=[dict(at=0,file='dry.wav')])
profiles=tts.load_profiles()
sel=tts.extract_cues(out,ep,ep['series'],ep['shots'],profiles)
assert len(sel)==1 and sel[0]['manual_reason']=='manual_audio_field' and sel[0]['voice']=='Charon'
assert sel[0]['model']=='gemini-3.8-flash-tts'
assert tts.compute_cache_key(sel[0])==tts.compute_cache_key(dict(sel[0],delay=60))
studio=out/'studio.wav'
sound.assemble(out,ep,lambda name:out/name,studio,F)
# Separate contact and censor probes with an identity output tap before mastering.
tap=[]
def capture(src,*args,**kwargs):
    tap.append(wavfile.read(src)[1])
with patch.object(sound,'normalize_loudness',capture):
    for tracks in ([],[dict(at=12,beep=4)]):
        with patch.object(effects,'effect',wraps=effects.effect) as fx:
            sound.assemble(out,dict(ep,tracks=tracks),lambda name:out/name,out/'tap.wav',F,
                           draft=True,contacts=[dict(frame=12,fx='step')])
            assert fx.call_count==(0 if tracks else 1)
assert np.any(tap[0][12*SPF:13*SPF]) and np.any(tap[1][12*SPF:16*SPF])
assert not tap[1][:12*SPF].any() and not tap[1][16*SPF:].any()
# Measure the actual Studio bed ratio during the verified R03 gap.
# Account for the fixed pre-normalization scale with a pre-speech control.
with patch.object(sound,'normalize_loudness',capture):
    sound.assemble(out,ep,lambda name:out/name,out/'probe.wav',F)
def relative(i,j):
    # Project onto the dry bus, to isolate its gain from uncorrelated VO.
    a,b=dry[i:j].ravel(),tap[-1][i:j].astype(float).ravel()
    return np.dot(a,b)/np.dot(a,a)
def ratio(i,j):
    return round(float(20*np.log10(relative(i,j)/relative(12000,22000))),2)
results['studio_duck_estimate_db']={'speech_1.2_1.8':ratio(57600,86400),
                                    'pause_2.20_2.40':ratio(105600,115200)}

for src in (one,studio):
    aac=src.with_suffix('.m4a')
    ff('-i',src,'-c:a','aac','-b:a','192k','-ar','48000',aac)
    x=f._decode_audio(src)
    y=f._decode_audio(aac)
    assert len(x)==N
    results[src.stem]=dict(wav=metrics(src),aac=metrics(aac),wav_samples=len(x),
                           aac_decoded_samples=len(y),voice_lag_samples=lag(x,voice)-start,
                           aac_lag_vs_pcm=lag(y,x),sha256=sha(src))
if balanced:
    for route in ('one','studio'):
        r=results[route]
        assert r['wav']['passed'] and r['aac']['passed'],r
        assert r['voice_lag_samples']==r['aac_lag_vs_pcm']==0 and r['aac_decoded_samples']==N
# Exercise real CLI exporter, Studio audio reader, and P2-I stream-copy helper.
sys.path.insert(0,str(engine.parent/'scripts'))
import onescene
import trial_25d
for kind in ('rain','wind','tea_pour','ice_clink','electric_zap','lamp_creak',
             'zombie_growl','glass_crack','footsteps_run','thunder','whoosh',
             'dolly_riser','puddle_plop','paper_flutter'):
    unit=f.FoleyTimeline(96,seed=88)
    unit.apply_cue_list([dict(type=kind,f0=1,f1=73,frame=1)])
    assert np.isfinite(unit.buf).all() and unit.buf.any(),kind
results['nonzero_types']=14
foot=f.FoleyTimeline(F)
foot.apply_cue_list([dict(type='footsteps_run',f0=12,f1=49,step_frames=9)])
for fr in (12,21,30,39,48):
    assert np.any(foot.buf[fr*SPF]) and not np.any(foot.buf[fr*SPF-1])
assert np.linalg.norm(foot.buf[24000:30000,0])>np.linalg.norm(foot.buf[24000:30000,1])
assert np.linalg.norm(foot.buf[96000:102000,0])<np.linalg.norm(foot.buf[96000:102000,1])
# A real approved phrase as-is, separately decoded on both paths.
v=f.FoleyTimeline(F)
v.mix_voice_cues([dict(frame=72,wav_path=str(sig))])
assert np.array_equal(v.voice_buf[144000:198000],sound.decode(sig))
assert sha(sig)==spec['phrase_sha256'] and sha(ref/spec['source'])==spec['source_sha256']
ff('-f','lavfi','-i','testsrc2=s=160x90:r=24:d=8','-i',one,
   '-map','0:v','-map','1:a','-c:v','libx264','-pix_fmt','yuv420p',
   '-c:a','aac','-b:a','192k',out/'A.mp4')
onescene.export_wit_shot(out/'fixture.json',dict(id='audit',totalFrames=F,fps=24),
                         out/'A.mp4',one,out/'bridge')
manifest=json.loads((out/'bridge/wit_shot_manifest.json').read_text())
assert sha(out/'bridge'/manifest['audio'])==sha(one)
assert len(sound.decode(out/'bridge'/manifest['audio']))==N
trial_25d.mux(out,'A.mp4','studio.wav','B.mp4')
def hashes(p):
    return ff('-i',p,'-map','0:v','-f','framehash','-hash','sha256','-')
ha=hashes(out/'A.mp4')
assert ha==hashes(out/'B.mp4')
results['same_picture_frames']=sum(l.startswith(b'0,') for l in ha.splitlines())
assert results['same_picture_frames']==F
for tag,route in [('A','one'),('B','studio')]:
    mp4=out/(tag+'.mp4')
    audio_bytes=ff('-i',mp4,'-map','0:a','-c:a','copy','-f','adts','-')
    assert audio_bytes==ff('-i',out/(route+'.m4a'),'-c:a','copy','-f','adts','-')
    results[route]['mp4']=metrics(mp4)
    assert results[route]['mp4']==results[route]['aac']

# Studio review encoder rate in addition to the common P2-I/OneScene rate.
review = out/'studio224.m4a'
ff('-i',studio,'-c:a','aac','-b:a','224k','-ar','48000',review)
results['studio']['aac224']=metrics(review)
if balanced:
    assert results['studio']['aac224']['passed']

print(json.dumps(results,indent=2))
(out/'results.json').write_text(json.dumps(results,indent=2)+'\n')
