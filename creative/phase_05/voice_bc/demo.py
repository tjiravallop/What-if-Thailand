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
out = base / 'output'
out.mkdir(exist_ok=True)
lines = json.loads((base/'lines.json').read_text())
hz = 24000
video = (Path(sys.argv[1]) if len(sys.argv)>1 else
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
    rendered = pm.praat.call(s,'Change gender',125,495,.825,pitch,1.04,
                             np.clip(length/s.duration,.93,1.13))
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
