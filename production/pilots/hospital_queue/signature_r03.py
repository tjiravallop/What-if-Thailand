"""Offline H02 alternate for the reviewed 540p P1-D Charon composition."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import tempfile

import numpy as np
from scipy.io import wavfile

from compose import p

RATE = 48000
START = 72 * p.SPF
WINDOW = 27 * p.SPF  # stop in both pauses, 2 frames before the next subtitle
R03 = 'c265c83150b37e45357b49a8fc5e7e09f2ea47233d49abbbc4c31d998fa3ba9d'
BASE = '6f4a31a2520f2390396a4bcc61c9e34767b0b8a99f4122c3321c46653a547f22'
MOVIE = 'd3fcfa66ded28b9ce106620410c822e58ee68d322c762bea6f01d9c0eef6b632'


def locked(path, digest):
    p.require(hashlib.sha256(path.read_bytes()).hexdigest() == digest,
              f'Unexpected take or baseline: {path}')


def pcm(path):
    rate, samples = wavfile.read(path)
    p.require(rate == RATE and samples.dtype == np.int16 and samples.shape[1:] == (2,),
              f'Expected 48 kHz stereo PCM16: {path}')
    return samples


def rms(x):
    return np.mean(x.astype(float)**2)**.5


def build(base, source, dest):
    movie = base / 'Hospital-VO-review.mp4'
    locked(movie, MOVIE)
    locked(base / 'mix.wav', BASE)
    locked(source, R03)
    takes = json.loads(Path(__file__).with_name('charon_sync.json').read_text())['takes']
    for cue, data in takes.items():
        locked(base / 'voice' / (cue+'.wav'), data['sha256'])
    ep = json.loads((base / 'episode.json').read_text())
    h02 = ep['shots'][1]['lines'][0]
    p.require(h02['id'] == 'H02' and h02['delay'] == 0 and ep['shots'][0]['frames'] == 72,
              'Wrong H02 timing')
    voice = pcm(base / 'voice/H02.wav')
    phrase = pcm(source)[:WINDOW].copy()
    fade = np.linspace(0, 1, RATE // 50)[:, None]
    for samples in (voice, phrase):
        p.require(rms(samples[WINDOW-len(fade):WINDOW]) < 60, 'Splice outside pause')
    dest.mkdir(parents=True, exist_ok=False)
    # Store a clean reusable phrase at source level, with a short fade in room tone.
    phrase[-len(fade):] = np.rint(phrase[-len(fade):] * (1-fade))
    wavfile.write(dest / 'Signature-R03.wav', RATE, phrase)
    gain = rms(voice[:WINDOW]) / rms(phrase)
    voice[:WINDOW] = np.rint(phrase * gain)
    wavfile.write(dest / 'H02-R03.wav', RATE, voice)
    original = pcm(base / 'mix.wav')
    result = original.copy()
    # Use normal Studio ducking. Keep only the new phrase from this mix so
    # loudness normalization cannot change other dialogue, FX or pauses.
    with tempfile.TemporaryDirectory(dir=dest) as tmp:
        temp = Path(tmp) / 'mix.wav'
        h02['manual_audio'] = 'H02-R03.wav'

        def resolve(name):
            return dest / name if name == 'H02-R03.wav' else p.studio.local(base, name)

        p.sound.assemble(base, ep, resolve, temp, 576)
        region = slice(START, START + WINDOW)
        result[region] = pcm(temp)[region]
    end = START + WINDOW
    tail = slice(end-len(fade), end)
    result[tail] = np.rint(result[tail]*(1-fade) + original[tail]*fade)
    p.require(np.array_equal(result[:START], original[:START]) and
              np.array_equal(result[end:], original[end:]), 'Changed outside H02 phrase')
    track = dest / 'Hospital-P1D-R03.wav'
    wavfile.write(track, RATE, result)
    p.inspect_pcm(track, 1152000, master=True)
    review = dest / 'Hospital-P1D-R03.mp4'
    subprocess.run(['ffmpeg', '-v', 'error', '-xerror', '-i', movie, '-i', track,
                    '-map', '0:v:0', '-map', '1:a:0', '-c:v', 'copy', '-af', 'volume=-0.4dB',
                    '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', review], check=True)
    p.studio.verify(review, 576, 540, final=True)
    print(f'R03 input gain {20*np.log10(gain):.2f} dB, changed PCM range [{START},{end})')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('base', type=Path, help='Original compose output including voice and bed')
    parser.add_argument('source', type=Path, help='Original R03_SC01_SH02.wav')
    parser.add_argument('dest', type=Path, help='New output directory')
    args = parser.parse_args()
    build(args.base.resolve(), args.source.resolve(), args.dest.resolve())
