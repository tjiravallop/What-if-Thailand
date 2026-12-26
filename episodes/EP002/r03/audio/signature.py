"""SH02 only. No network without --execute. Preserve the locked voice directory."""
import argparse
import json
import math
import re
import subprocess
import sys
import wave
from pathlib import Path

D = Path(__file__).resolve().parent
sys.path.insert(0, str(D.parents[3] / '.agents/skills/wit-production/scripts'))
import tts

ID = 'R03_SC01_SH02'
WAV = ID + '.wav'
stage = D / 'voice/signature_v1'
old = D / 'voice' / WAV
take = stage / 'voice' / WAV
review = stage / 'review.wav'


def meter(path):
    proc = subprocess.run(['ffmpeg', '-nostdin', '-hide_banner', '-i', str(path),
                           '-af', 'loudnorm=I=-14:TP=-1.5:print_format=json',
                           '-f', 'null', '-'], capture_output=True, text=True, check=True)
    data = json.loads(proc.stderr[proc.stderr.rindex('{'):])
    levels = tuple(float(data[k]) for k in ('input_i', 'input_tp'))
    if not all(map(math.isfinite, levels)):
        raise SystemExit(f'Invalid loudness: {path}')
    return levels


def prepare(reference):
    with wave.open(str(take)) as src:
        duration = src.getnframes() / src.getframerate()
    print(f'SH02 {duration:.6f}s')
    if not 0 < duration <= 3:
        raise SystemExit('HOLD: outside 72 frames. Keep raw take for edit, no truncation.')
    i, tp = meter(take)
    gain = min(reference + 3 - i, -1.6 - tp)
    subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', str(take),
                    '-af', f'volume={gain}dB', '-ar', '48000', '-ac', '2',
                    '-c:a', 'pcm_s16le', str(review)], check=True)
    new_i, new_tp = meter(review)
    print(f'Delta {new_i-reference:+.2f} LU, peak {new_tp:.2f} dBTP')
    if new_tp > -1.5:
        raise SystemExit('HOLD: peak')
    log = subprocess.run(['ffmpeg', '-nostdin', '-i', str(review), '-af',
                          'silencedetect=noise=-42dB:d=0.12', '-f', 'null', '-'],
                         capture_output=True, text=True, check=True).stderr
    print('Silence candidates (s):', re.findall(r'silence_duration: ([\d.]+)', log))
    print('Review pause after ถ้าเกิดว่า (0.30s) and Thai delivery:', review)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--execute', action='store_true')
    parser.add_argument('--reference', type=Path, default=old)
    args = parser.parse_args()
    ep = json.loads((D / 'episode.json').read_text(encoding='utf8'))
    shots = ep['shots']
    q = shots[1]
    if (len(shots), sum(s['frames'] for s in shots), shots[0]['frames'],
            q['id'], q['frames'], q['voice']) != (39, 3360, 72, ID, 72, 'Charon'):
        raise SystemExit('Timeline or casting changed')
    if args.execute:
        reference = meter(args.reference)
        if take.exists():
            return prepare(reference[0])
    profiles = tts.load_profiles(None, series_cfg=ep['series'], episode_dir=D, ep_cfg=ep)
    result, rc = tts.run_tts(stage, ep, ep['series'], [q], profiles,
                             execute=args.execute, dry_run=not args.execute,
                             only_cues={ID}, max_requests=1, max_retries=0,
                             max_cost_usd=0.01, fps=24)
    tts.print_tts_summary(result)
    if rc or result['run']['selected_cues'] != 1:
        raise SystemExit(rc or 1)
    if args.execute:
        prepare(reference[0])


if __name__ == '__main__':
    main()
