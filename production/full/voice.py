"""Render eight scratch cues locally with PyThaiTTS 1.0.0, no voice service."""
import json
from pathlib import Path
import wave
import numpy as np
from pythaitts.pretrained.makham.paradee_tts import MakHamTTSParadee

if __name__ == '__main__':
    out = Path(__file__).resolve().parent / 'output'
    voice = out/'cp2'/'voice'
    voice.mkdir(parents=True, exist_ok=True)
    model = MakHamTTSParadee(intra_op_threads=2, speed=.90)
    for b in json.loads((out/'board.json').read_text()):
        spoken = b['line'].replace('กรุงเทพฯ', 'กรุงเทพ').replace('อโศก', 'อะโสก')
        pcm = model.generate(spoken)
        if not len(pcm) or not np.isfinite(pcm).all() or np.max(np.abs(pcm)) < .01:
            raise ValueError('Empty speech '+b['id'])
        # Moderate peaks before levelling each cue. Dither is unnecessary for review.
        level = np.sqrt(np.mean(pcm**2))
        pcm = .84 * np.tanh(pcm * .21 / level)
        with wave.open(str(voice/(b['id']+'.wav')), 'wb') as f:
            f.setparams((1,2,model.sample_rate,0,'NONE','not compressed'))
            f.writeframes((pcm*32767).astype('<i2').tobytes())
        print(b['id'], round(len(pcm)/model.sample_rate, 3), spoken)
