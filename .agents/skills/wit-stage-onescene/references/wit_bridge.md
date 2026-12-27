# Bridging `wit-stage-onescene` with `wit-production`

## Export Bundle (`--export-wit-shot`)
Running `onescene.py --scene scene.json --preset preview --export-wit-shot <dir>` outputs:
- Rendered MP4 (`<id>_<tag>_<width>p.mp4`)
- Mastered 48 kHz stereo WAV (`<id>_<tag>_audio.wav`, `-14 LUFS / <= -1.0 dBTP`)
- `wit_shot_manifest.json` containing shot id, frame count, fps, media filenames, and subtitle timing list.

## Voice-Driven Timing & Auto-Ducking
- Place approved WAV takes in `voices/*.wav` and list them under `audio.voiceCues`:
  ```json
  "voiceCues": [{"frame": 12, "wav": "voices/SC01_L01.wav", "gain": 1.0}]
  ```
- `foley_synth.py` automatically ducks the Foley/rain bed by `audio.duckDb` (default `-8.0 dB`) with smooth 80 ms attack / 180 ms release around every voice cue before final two-pass mastering.

## Paid TTS Policy
- By default (`scene.tts.enabled: false` and no `--tts` flag), zero external TTS API calls occur.
- Only invoke paid TTS explicitly when the owner asks and passes `--tts`.

## P2-E CI Compatibility
- Every render path is 100% deterministic (verified by Gate 5 double backward-seek SHA-256), safe to plug into `wit/p2/ci` regression checks.
