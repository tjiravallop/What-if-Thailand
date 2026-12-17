---
name: night-shift-cartoon-reel
description: Turn a Thai topic or script into a cinematic 9:16 cartoon short with moody lighting, wide and close shots, independently animated character details, graphic inserts, Thai and English captions, and continuous Gemini narration. Use for illustrated creative-work stories, visual explainers, and reference-led short-form animation.
---

# Night Shift Cartoon Reel

Use a real turning point to drive the narrative. The sample follows a sound editor who hears a problem, traces it, makes an adjustment, and checks the result on a phone. Work from original characters, artwork, narration, effects and score.

1. Write a Thai cold open and 5–8 short beats. In each beat, show something the listener can recognize before explaining it. Time short Thai and English caption pairs to spoken phrases. Reserve colored highlights for actions or conclusions.
2. Make one original square illustration per beat. Keep one character design and palette across the whole story. Alternate a wide establishing shot, a detail insert and a reverse angle. Keep essential objects near the middle of the frame and keep the art free of lettering. Arrange the panels in an exact, equal-size grid in reading order. The default is 3 columns by 2 rows. Use `--columns` and `--rows` for other grid sizes.
3. Follow `example/scenes.json`. Each scene has `label` (short graphic cue), `thai`, `english`, `narration` (spoken Thai paragraph), and optional `focus` (0 through 1 for camera framing). Tailor the initial question, labels, palette and graphics to the subject. For audio stories, optional `cue: "record"` adds a latch sound and `cue: "listen"` adds a phone playback insert plus the latch sound. Omit those cues on unrelated topics. Use `captions` and `motion` to time phrase cuts and pose changes as described below.
4. Generate narration in one continuous pass, with the same voice and mood throughout. Use Gemini 2.5 Flash TTS at natural speed. Set the mood in `scripts/narrate.py` if the subject changes. The silence-based timing proposes scene cuts. Listen at those cuts and correct the marks JSON if a cut lands inside the wrong paragraph.
5. Render and review the encoded video. Compare central subject framing, contrast, timing of cuts, readability of Thai tone marks and the English subtitle, and voice audibility. The renderer needs a local FFmpeg/ffprobe, pango-view with Cairo and Fontconfig, Python 3.10+, Node.js with GSAP, Pillow, NumPy, and OpenCV. The bundled Thai font is distributed with its OFL.

## Run the sample

From this directory, supply `GEMINI_API_KEY` through the environment and run:

```sh
npm ci --ignore-scripts
python3 -m pip install Pillow numpy opencv-python-headless
python3 scripts/produce.py example/scenes.json example/storyboard.png output/night-shift.mp4
```

A reviewed WAV and its adjacent `.marks.json` can be reused with `--voice output/night-shift.voice.wav` to avoid re-synthesizing. Use `--watermark '@handle'` to change the default `@yourhandle`. The subtitle text, timing markers, and illustrations remain editable. Use the exported 1080 × 1920 H.264/AAC file for delivery.


## Caption and pose timing

- In `captions`, give each entry `at` (fraction of the narrated scene), `thai`, `english`, and `highlight` (true or false). Start at zero, then use distinct values below one. Place each change near a spoken phrase boundary. The camera reframes on the caption changes.
- In `motion`, give each track a `region` of `[center_x, center_y, radius_x, radius_y]` expressed as fractions of that artwork panel. Each pose is `[at, x_pixels, y_pixels, angle_degrees]`. The track begins neutral and holds the last pose. Use small landmark-based shifts for a nod, a wrist action, or a tilt. Leave room between moving parts and rigid objects to prevent the walls or props from bending.
- GSAP samples poses against the final video frame positions. OpenCV moves the selected artwork regions while its blend falls off at their boundaries. Use segmented character art and a bone rig for wide gestures, layering changes, and large rotations.

## Quality, Voice & Anti-Flicker Standards
- **Voice & Neutral Thai Phrasing:** Synthesize narration in one continuous pass (`gemini-2.5-flash-preview-tts`, default temperature, natural `1.0x` speed — never speed up). Spell out Thai numbers and technical terms in words. **Avoid `ครับ`, `คะ`, `ค่ะ` in narration scripts** to reduce TTS pronunciation/tone errors unless explicitly requested. Proof the actual WAV audio and duck BGM to `-16 dB` (`volume=0.13–0.14`) under `-15 LUFS` speech.
- **Typography & Optional Watermark:** Use crisp **Noto Sans Thai** (`font-display: block` for HTML/browser renders), apply an optional watermark only when requested by the user (blank by default), and never display raw video timestamps (`00:00`).
- **Zero-Flicker Rendering:** Prefer lightweight JPEG backgrounds (50–400 KB) over multi-MB PNGs, avoid `mixBlendMode: 'screen'` and full-frame `filter: blur(...)`, use `--gl=angle --concurrency=1` for browser renderers, and verify the exported MP4 with `python3 scripts/verify_flicker.py <output.mp4>` (**0 non-transition flicker frames**).

## Bilingual Support (รองรับ 2 ภาษา: ไทย TH / อังกฤษ EN)
- **Choose Output Language (`TH` or `EN`):** Users may request videos in **Thai (`TH`)** or **English (`EN`)**. Follow the requested language for all on-screen headlines, labels, captions, and voiceover scripts.
- **Voiceover & Typography:** Synthesize narration in the chosen language in one continuous pass with **Gemini 2.5 Flash TTS** (`gemini-2.5-flash-preview-tts`, natural `1.0x` speed, default temperature). For Thai (`TH`), render text with **Noto Sans Thai** and avoid gendered endings (`ครับ`, `คะ`, `ค่ะ`) unless requested; for English (`EN`), use crisp geometric sans-serif typography and concise 3–6 word caption bursts.
