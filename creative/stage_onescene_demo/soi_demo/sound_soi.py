"""Synchronized 48 kHz stereo Foley mix for Demo #2 (Outdoor Bangkok Soi / BTS).

Uses the reusable engine/foley_synth.py timeline mastered to -14.0 LUFS / -1.0 dBTP.
"""
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ENGINE = HERE.parent / 'engine'
sys.path.insert(0, str(ENGINE))
from foley_synth import FoleyTimeline  # noqa: E402


def build_audio(dest_wav: Path, total_frames: int = 336, landed_frame: int = 198):
    fx = FoleyTimeline(total_frames=total_frames, fps=24, seed=77)
    # Beat 1-2: Gusty overcast dusk Bangkok wind + paper flutter rustles synced to sway peaks
    fx.add_wind_bed(0, 146, amp=0.18)
    for pf, pan, amp in ((18, -0.25, 0.14), (62, 0.35, 0.15), (96, -0.35, 0.16), (124, 0.28, 0.15), (162, -0.2, 0.12)):
        fx.add_paper_flutter(pf, dur_s=0.28, pan=pan, amp=amp)

    # Beat 3: High-speed Bangkok Taxi Match-Cut Wipe (L -> R Doppler + tire spray!)
    fx.add_whoosh(136, dur_frames=16, pan0=-0.95, pan1=0.95, amp=0.38, with_engine=True)

    # Beat 4: Stormy Bangkok night downpour + puddle landing splash
    fx.add_rain_bed(143, total_frames, amp=0.24)
    fx.add_puddle_plop(landed_frame, pan=0.0, amp=0.36)

    # Beat 5: Hitchcock Dolly-Zoom horror tension riser + lightning thunder + zombie growl
    fx.add_dolly_riser(236, total_frames, amp=0.28)
    fx.add_thunder_rumble(293, dur_s=2.4, amp=0.40)
    fx.add_zombie_growl(298, dur_s=1.35, pan=0.02, amp=0.38)

    return fx.master(Path(dest_wav), target_i=-14.0, target_tp=-1.0)


if __name__ == '__main__':
    out = HERE / 'output' / 'soi_v1_audio.wav'
    build_audio(out)
    print(f'wrote {out}')
