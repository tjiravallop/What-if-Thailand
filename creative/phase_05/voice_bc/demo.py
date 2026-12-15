"""Render the B + C narration offline. Run from this folder."""
from pathlib import Path
import json
import subprocess
import sys

import numpy as np
import parselmouth as pm
from scipy import signal
from scipy.io import wavfile

base = Path(__file__).resolve().parent
v2 = '--v2' in sys.argv
args = [a for a in sys.argv[1:] if a != '--v2']
out = base / 'output' / ('v2' if v2 else '')
out.mkdir(exist_ok=True,parents=True)
lines = json.loads((base/('lines_v2.json' if v2 else 'lines.json')).read_text())
hz = 24000
video = (Path(args[0]) if args else
         base.parent/'motion_15/output/F3_Motion_15_v2_Mobile.mp4')
ff = ['ffmpeg','-v','error','-y']


def synthesize():
    from pythaitts.pretrained.makham import MakHamTTSParadee
    voice = MakHamTTSParadee(intra_op_threads=3)
    for i, (_, _, _, text) in enumerate(lines):
        voice.synthesize(text, out/f'ref{i}.wav')


def delivery(path, length, pitch):
    s = pm.Sound(str(path))
    samples = s.values[0]
    # Retain the consonants and a short tail, remove model padding.
    active = np.flatnonzero(abs(samples)>.105*np.max(abs(samples)))
    start = max(0,active[0]-1840)
    end = min(len(samples),active[-1]+415)
    s = pm.Sound(samples[start:end], sampling_frequency=hz)
    rendered = pm.praat.call(s,'Change gender',125,495,.81 if v2 else .825,pitch,1.04,
                             np.clip(length/s.duration,.82 if v2 else .93,1.13))
    if v2:
        # Preserve lexical tone while gently lowering the end of the phrase.
        m = pm.praat.call(rendered,'To Manipulation',.008,62,310)
        tier = pm.praat.call(m,'Extract pitch tier')
        for j in range(1,pm.praat.call(tier,'Get number of points')+1):
            t = pm.praat.call(tier,'Get time from index',j)
            scale = np.interp(t/rendered.duration,[0,.36,.72,1],[1.035,1,.98,.85])
            pm.praat.call(tier,'Multiply frequencies',t-.0001,t+.0001,scale)
        pm.praat.call([tier,m],'Replace pitch tier')
        rendered = pm.praat.call(m,'Get resynthesis (overlap-add)')
    a = rendered.values[0].copy()
    a = signal.sosfilt(signal.butter(2,76,'highpass',fs=hz,output='sos'),a)
    a += .24*signal.sosfilt(signal.butter(2,[2100,5700],'bandpass',fs=hz,output='sos'),a)
    a[:240]*=np.linspace(0,1,240)
    a[-360:]*=np.linspace(1,0,360)
    a /= np.sqrt(np.mean(a**2)) + 1e-8
    return .73*np.tanh(a*.23)


def narration():
    track = np.zeros(hz*15)
    for i,(start,end,pitch,text) in enumerate(lines):
        audio = delivery(out/f'ref{i}.wav',end-start,pitch)
        if text == 'แต่':
            tail = min(len(audio),round(.058*hz))
            audio[-tail:] *= np.linspace(1,0,tail)**2
        k=round(start*hz)
        if k+len(audio)>len(track) or np.any(track[k:k+len(audio)]):
            raise ValueError(f'Line {i} overlaps another line or exceeds 15 seconds')
        track[k:k+len(audio)] = audio
        print(i,round(start,2),round(start+len(audio)/hz,2),text)
    wavfile.write(out/'Asok_BC.wav',hz,np.rint(32767*track).astype('int16'))
    return track


def scene(track):
    raw = subprocess.check_output(ff+['-i',str(video),'-vn','-ac','2','-ar','48000',
                                      '-f','f32le','-'])
    bed = np.frombuffer(raw,dtype='<f4').reshape(-1,2)[:720000]
    speech = signal.resample_poly(track,2,1)
    t = np.arange(len(speech))/48000
    gain = np.interp(t,[0,2.6,2.96,3.34,3.75,5.39,5.85,6.28,7.89,8.26,8.84,12.8,13.4,14.66,15],
        [.28,.28,.57,.57,.22,.21,.54,.19,.19,.59,.23,.23,.09,.12,.42])
    if v2:
        gain = np.interp(t,[0,4.36,4.55,4.79,6.38,6.67,6.95,9.15,9.5,9.77,13.2,14.7,15],
                         [.2,.2,.4,.2,.2,.42,.17,.17,.41,.18,.11,.1,.34])
    mix = bed*gain[:,None]+speech[:,None]
    mix *= .88/max(abs(mix).max(),.8)
    wavfile.write(out/'mix.wav',48000,(mix*32767).astype('int16'))
    subprocess.run(ff+['-i',str(video),'-i',str(out/'mix.wav'),'-map','0:v:0','-map','1:a:0',
                       '-c:v','copy','-c:a','aac','-b:a','192k','-movflags','+faststart',
                       '-t','15',str(out/'Asok_BC.mp4')],check=True)


if __name__=='__main__':
    import os
    if not os.getenv('REUSE_TAKES'):
        synthesize()
    take = narration()
    if video.is_file():
        scene(take)
