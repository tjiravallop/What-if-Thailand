---
name: ink-neon-cinemagraph-reel
description: Create 9:16 vertical hand-inked Anime Cinemagraph Reels (1080x1920, 24fps output at 12fps
  anime-on-2s cadence, 10-15s seamless loop). Combines a rich hand-inked architectural
  or street-scene illustration (slate-blue/dusk ink palette) with selective glowing neon trails, pulsing
  signs/hearts, subtle electric sparks, drifting dusk dust motes, and dreamy Lo-Fi ambient soundscapes
  (-15 LUFS). Use when asked for an ink-and-neon cinemagraph, anime aesthetic loop, or lofi living illustration
  Reel.
---

# Hand-Inked & Neon Anime Cinemagraph Reel (9:16, 12fps-on-2s Loop)

Build a **9:16 vertical (`1080×1920`, `24 fps` output stepped at authentic `12 fps` anime-on-2s cadence, `10–15s` seamless loop)** living illustration Reel — keeping 90% of the hand-inked architectural/street artwork still while animating selective luminous elements (neon wire pulses, blinking hearts/signs, tiny junction sparks, and drifting dusk motes) over a dreamy Lo-Fi ambient soundscape.

## 1. Visual & Aesthetic Recipe

- **Hand-Inked Base Illustration (`1080×1920`):**
  - Generate (or load) a detailed 9:16 hand-drawn ink & watercolor/gouache anime background illustration (e.g., Bangkok utility pole & tangled wires, Tokyo alley vending machine, Chiang Mai lantern eaves, Kyoto train crossing, neon noodle stall) in a cohesive twilight palette: **slate-blue shadows (`#334155` / `#1e293b`), soft dusk mauve/rose sky (`#d8a7b1` / `#f4c6c6`), crisp dark ink linework (`#141824`), and clean negative space**.
  - Center-crop and resize cleanly to exact `1080×1920` (`Image.Resampling.LANCZOS`).
- **Selective 12fps Cinemagraph Motion Layers (Python Pillow + NumPy):**
  - Render `TOTAL_ANIM_FRAMES = int(DUR * 12)` frames and duplicate each frame twice (`24 fps` output) for crisp anime-on-2s texture.
  - **Glowing Neon Light Trails:** Trace 4–8 real architectural lines/cables (`CABLES` polylines aligned to the artwork) and send luminous rose-pink / cyan / amber light packets gliding along them with soft Gaussian bloom (`ImageFilter.GaussianBlur`).
  - **Pulsing / Blinking Focal Motif:** Animate 1–2 signature glowing elements on the scene (e.g., blinking neon hearts on junction boxes, flickering shop lantern, warm window glow, or crossing signal) on a clean loopable phase (`2π * frame / TOTAL_ANIM_FRAMES`).
  - **Subtle Micro-Life:** Add tiny intermittent electric/firefly sparks at key nodes (`SPARK_NODES`) and 20–30 slow-drifting dusk dust motes (`MOTES`) with sinusoidal loopable drift so the loop seam is invisible.
  - **Watermark:** Place subtle `@yourhandle` (or requested handle) in crisp micro-type at a quiet corner — never display raw timestamps (`00:00`).

## 2. Dreamy Lo-Fi Ambient Soundscape (`48 kHz` Stereo, `-15 LUFS`)

- Synthesize a seamless loopable `tmp/ambient.wav` in Python NumPy matching the scene's atmosphere:
  - **Warm Lo-Fi Chord Pad:** Soft detuned sine/triangle seventh chords (e.g., `Fmaj7 ↔ Em7`) with gentle stereo pan drift.
  - **Environmental Micro-Texture:** Subtle scene-appropriate ambience (e.g., soft 60Hz/120Hz utility-pole hum, distant rain hiss, night crickets, or vinyl warmth).
  - **Crystalline Pulse Pings:** Delicate bell/chime transients synced to the neon cable surges.
- Normalize cleanly with FFmpeg `loudnorm=I=-15:TP=-1.5:LRA=11` to AAC `48 kHz 192 kbps`.
- *(Note: Cinemagraphs are normally music/ambient-only; if voiceover is ever requested, strictly use Gemini 2.5 Flash TTS locked to one voice/tone at natural `1.0x` speed — never speed up audio with `atempo`.)*

## 3. Build, Render & Visual QA

1. Generate the 9:16 base hand-inked illustration and inspect it first so cable/sign coordinates match the actual artwork.
2. Run the Python Pillow + NumPy render script piping RGB24 frames directly to FFmpeg (`-r 24`, `H.264 yuv420p`, `crf 17`) and mux with `tmp/ambient.wav` (`-15 LUFS`, `+faststart`) into `<topic>_cinemagraph.mp4`.
3. Extract an 8-frame `tmp/storyboard.jpg` and visually verify that:
   - The base artwork is crisp and full-bleed `1080×1920`.
   - Neon pulses follow real wires/structures cleanly with tasteful bloom (not obscuring the ink art).
   - Loop start and end blend smoothly, and `ffprobe` + `volumedetect` pass.

Use the watermark the user specifies in the request, or their own `VIDEO_HANDLE` setting when available. Apply that value to the watermark layer in the generated composition. Leave the watermark blank if the user supplies no value or requests a video without a watermark. `@yourhandle` is an example placeholder.

## Example prompt

สร้างคลิป Cinemagraph ภาพวาดลายเส้นหมึก+แสงนีออน เสาไฟกรุงเทพฯ ยามเย็น

## Quality, Typography & Anti-Flicker Standards
- **Typography & Optional Watermark:** Use crisp **Noto Sans Thai** for any Thai titles or labels (`font-display: block` in HTML/browser renders), apply an optional watermark only when requested by the user (blank by default), and never display raw video timestamps (`00:00`).
- **Zero-Flicker Verification:** Avoid `mixBlendMode: 'screen'` or heavy full-frame blurs that cause compositor flashes, and run `python3 scripts/verify_flicker.py <output.mp4>` on the final MP4 to confirm **0 non-transition flicker frames** before delivery.

## Bilingual Support (รองรับ 2 ภาษา: ไทย TH / อังกฤษ EN)
- **Choose Output Language (`TH` or `EN`):** Users may request videos in **Thai (`TH`)** or **English (`EN`)**. Follow the requested language for all on-screen headlines, labels, captions, and voiceover scripts.
- **Voiceover & Typography:** Synthesize narration in the chosen language in one continuous pass with **Gemini 2.5 Flash TTS** (`gemini-2.5-flash-preview-tts`, natural `1.0x` speed, default temperature). For Thai (`TH`), render text with **Noto Sans Thai** and avoid gendered endings (`ครับ`, `คะ`, `ค่ะ`) unless requested; for English (`EN`), use crisp geometric sans-serif typography and concise 3–6 word caption bursts.
