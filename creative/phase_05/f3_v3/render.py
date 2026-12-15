"""Local F3 acting study. Start a loopback-only static server for the canvas."""
import base64
import os
import shutil
import subprocess
import tempfile
import threading
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import numpy as np
from playwright.sync_api import sync_playwright
from scipy import signal
from scipy.io import wavfile

ROOT = Path(__file__).resolve().parent
FPS, FRAMES, RATE = 24, 204, 48000


def mix(out):
    rng = np.random.default_rng(731)
    t = np.arange(FRAMES * RATE // FPS) / RATE
    noise = rng.normal(size=(len(t), 2))
    rain = signal.sosfilt(signal.butter(2, [400, 7900], btype='bandpass',
                                        fs=RATE, output='sos'), noise, axis=0)
    bed = .024 * rain + .021 * np.sin(2 * np.pi * 56 * t[:, None])

    def cue(start, samples, pan=0):
        i = round(start * RATE)
        bed[i:i+len(samples)] += samples[:, None] * [1-pan, 1+pan]

    sr, voice = wavfile.read(ROOT / 'art/call.wav')
    speech = signal.resample_poly(voice / 32768., RATE, sr)
    speech = speech / np.max(abs(speech)) * .55
    for delay, volume in [(0, 1), (.087, .2), (.156, .08)]:
        cue(1.0 + delay, speech * volume, -.1)
    for at in [.38, 2.61, 3.92]:
        u = t[:7000]
        cue(at, .13 * rain[:len(u), 0] * np.hanning(len(u)), .5)
    for at, hz in [(3.96, 84), (4.97, 118), (6.8, 96), (7.54, 67)]:
        u = t[:30000]
        cue(at, .25 * np.sin(2*np.pi*hz*(u-.55*u*u)) * np.exp(-u*8))
    for at, hz in [(5.56, 660), (5.72, 880), (5.88, 1110)]:
        u = t[:23000]
        cue(at, .116 * np.sin(2*np.pi*hz*u) * np.exp(-u*7), .25)
    for at, length in [(.55, .35), (1.19, .41), (3.1, .48), (5.12, .38), (7.38, .61)]:
        n = int(length * RATE)
        cloth = signal.sosfilt(signal.butter(2, [240, 1600], btype="bandpass", fs=RATE, output="sos"), noise[:n, 0])
        cue(at, .19 * cloth * np.hanning(n), -.36 if at < 3 or at == 5.12 else .33)
    bed *= (1 - .53 * np.exp(-((t[:,None]-4.64)/.44)**2))
    # Faint metal door resonances, followed by a collective intake of breath.
    for start, pitch in [(6.81, 176), (6.837, 271), (7.49, 75)]:
        u = t[:29200]
        cue(start, .054*np.sin(2*np.pi*pitch*u)*np.exp(-10*u), .29)
    n = int(.89*RATE)
    breath = signal.sosfilt(signal.butter(2, [390, 2050], fs=RATE, btype="bandpass", output="sos"), noise[:n, 1])
    cue(7.29, .22*breath*np.hanning(n)**2, .2)
    bed *= np.clip((8.25 - t[:, None])*60, 0, 1)
    wavfile.write(out, RATE, (np.clip(bed, -.98, .98)*32767).astype('int16'))


def render():
    chrome = os.environ.get('CHROME') or shutil.which('chromium')
    handler = partial(SimpleHTTPRequestHandler, directory=str(ROOT))
    with tempfile.TemporaryDirectory() as tmp, ThreadingHTTPServer(('127.0.0.1', 0), handler) as server, sync_playwright() as pw:
        threading.Thread(target=server.serve_forever, daemon=True).start()
        audio = Path(tmp) / 'mix.wav'
        mix(audio)
        browser = pw.chromium.launch(executable_path=chrome, args=['--disable-gpu'])
        page = browser.new_page()
        page.goto(f'http://127.0.0.1:{server.server_port}/motion.html')
        page.evaluate('ready()')
        dest = ROOT / 'F3_Asok_v3.mp4'
        cmd = ['ffmpeg','-v','error','-y','-f','image2pipe','-framerate',str(FPS),
               '-c:v','mjpeg','-i','pipe:0','-i',str(audio),'-vf',
               'scale=in_range=full:out_range=tv:in_color_matrix=bt601:out_color_matrix=bt709,format=yuv420p',
               '-c:v','libx264','-crf','17','-preset','veryfast','-color_range','tv',
               '-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',
               '-c:a','aac','-b:a','160k','-movflags','+faststart',str(dest)]
        with subprocess.Popen(cmd, stdin=subprocess.PIPE) as enc:
            for i in range(FRAMES):
                enc.stdin.write(base64.b64decode(page.evaluate('i => frame(i)', i)))
            enc.stdin.close()
            if enc.wait():
                raise RuntimeError('Video encoding failed')
        browser.close()
        server.shutdown()


if __name__ == '__main__':
    render()
