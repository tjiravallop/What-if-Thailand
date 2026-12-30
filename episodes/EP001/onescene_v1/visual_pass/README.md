# EP001 V5.1 • Visual Pass 01

Internal review only. Base shot list 47b18b5, camera and acting edits in film.js. This pass uses P9 projected actors, 2.5D art layers and a subset of the 03 production sampler channels. It does not replace the OneScene engine. S14, S19–21, S45–49 are decoded from the original rough cut and re-encoded. Hand targets, contact, crowd depth and facial transitions are provisional. No TTS calls. The default audio is the existing rough bed and temporary procedural effects.

## Rebuild

Set WORK to a writable parent directory with these read-only inputs. Use Python 3.12, Pillow, NumPy, SciPy, Playwright, system Chromium, FFmpeg with libass and Noto Sans Thai.

- scratch/f at 3445461 with creative/pose_rig/output built via node build.mjs inside creative/pose_rig.
- input/episodes/EP001/art_production and input/creative/environments/handoff (T14–T25 and props_library) from 9f4f617.
- input/episodes/EP001/onescene_v1/production/motion from 51a818e.
- input/orig.mp4 from project Drive 1LCl188ApItt9aN8iUp_H20cZmmcEeYCJ. Verify SHA-256 24a709a19e9381a387ac1c929535c142107bb4890a1ffcb6f5956b3109c73c9a.

Run in order from this directory. Reload after the opening because the phone feed uses its frame 98.

    python render.py 1 2 3 4 5
    python render.py $(seq 6 44)
    python sound.py
    python finish.py open
    python finish.py
    python review.py

Resume with selected shot numbers. Rerun S22, S23 and S27 if the S03 thumbnail changes. S02 uses the twelve source frames from S13 when available. The WAV option USE_V51=1 requires a separately verified 135s input/EP001_V5_1_Voice_Full.wav from 04. Check timing manually before using it. Review outputs under shared/downloads. Keep renders and keys outside Git.
