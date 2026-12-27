---
name: live-code-cozy-reel
description: Create 9:16 vertical nostalgic live-code pixel/3D-shader Reels (1080x1920, 30fps) from a
  short Thai or English topic such as ลอยกระทง or คริสต์มาส. Autonomously designs the scene, dynamic lighting,
  particles, scrolling real source code pane, telemetry HUD, and free nostalgic lo-fi audio, then renders
  a ready-to-post MP4.
---

# Live-Code Cozy Pixel & 3D-Shader Reel

End-to-end autonomous pipeline that turns a short topic (1–3 words in Thai or English, e.g., `คริสต์มาส`, `ลอยกระทง`, `สงกรานต์`, `ฝนตกตอนกลางคืน`, `tokyo midnight`) into a finished **9:16 (`1080×1920`, `30 fps`, `15–20s`) MP4 Reel** in the nostalgic "live-code cozy terminal art" aesthetic:

- **Top bar (4%):** Deep charcoal header with warm dot + live monospace timer (`t 03.50s`).
- **Main artwork viewport (62%):** Low-res pixel/block or 3D-to-pixel/ASCII animated scene with real-time multi-source warm/cool lighting, soft glow/bloom, ambient particles, and subtle micro-animations.
- **Viewport telemetry HUD:** Bottom-left handle/tag + 3 live scene-reactive metrics (e.g., `lanterns 48   ripples 0.84   candles 64`).
- **Editor status bar (3.5%):** Script filename (`<topic_slug>.js` or `.py`) on the left, `• running · 30 fps` on the right.
- **Scrolling live-code pane (30.5%):** Smoothly auto-scrolling real source code that drives the scene, with line numbers, top fade gradient, and understated warm syntax highlighting.
- **Audio:** Free, copyright-safe nostalgic lo-fi / music-box soundtrack + subtle ambient texture (rain, fire crackle, water ripples, night wind), normalized to `-15 LUFS`.

## Prerequisites

- **HyperFrames CLI** (`npx hyperframes`) for deterministic 30fps HTML/Canvas/WebGL rendering.
- **FFmpeg** (`ffmpeg`, `ffprobe`) for audio muxing, loudness normalization, and verification.
- **Python 3** (stdlib only) for the bundled procedural lo-fi audio generator (`scripts/generate_cozy_bgm.py`).
- Optional for 3D mode: **Three.js** + free CC0 `.glb` models (see `references/free-assets-and-3d.md`).

## Autonomous Workflow

When the user provides only a short topic (and optional duration, handle, or 2D/3D preference), execute all 5 steps without asking unnecessary questions.

### Step 1: Expand Topic into a Scene Blueprint

Translate the short topic into a concrete cozy nostalgic visual plan:

1. **Setting & Framing:** Choose an intimate, atmospheric vignette (e.g., window looking out at night sky, riverside pier, cozy room, glowing alley, temple courtyard).
2. **Depth Layers (4 layers):**
   - **Sky / Backdrop:** Night/twilight gradient, moon/stars, distant silhouette.
   - **Midground Architecture / Props:** Iconic elements of the topic (e.g., krathongs + wooden pier + temple silhouette for `ลอยกระทง`; glowing pine tree + fireplace + window + sleeping pet for `คริสต์มาส`; street stall + neon sign + rain puddles for `ฝนตกตอนกลางคืน`).
   - **Hero Animated Subjects (3–5 micro-loops):** Gentle breathing, bobbing on water, flickering flames, twinkling string lights, passing silhouettes, blinking digital clock or glowing lantern drift.
   - **Particle System:** Falling snow, rising sky lanterns (`โคมลอย`), fireflies, rain streaks, or water sparkles.
3. **Dynamic Light Sources (2–4 lights):** Pair a cool ambient fill (moonlight / twilight blue) with warm focal lights (candles, fireplace, lanterns, streetlamp) so every pixel receives inverse-square falloff lighting + flicker.
4. **3 Reactive Telemetry Metrics:** Pick 3 short English labels matching the topic (e.g., `lanterns`, `ripples`, `glow` or `lights`, `flame`, `flakes`) that update smoothly from actual simulation values.
5. **Audio Mood & Ambience:** Choose chord preset (`nostalgic`, `cozy`, `dreamy`, `thai_pentatonic`) and ambient bed (`water`, `fire`, `rain`, `night`, `none`).

### Step 2: Choose Visual Engine (2D Procedural Default vs. 3D Shader)

- **Default (Recommended for crisp cozy pixel-terminal look):** Use `references/template.html` — a self-contained deterministic HyperFrames `1080×1920` composition with a `108×120` logical pixel framebuffer, multi-light illumination, soft bloom pass, and nearest-neighbor upscale. Requires zero external assets and renders fast.
- **3D + Free Assets Mode (when user asks for 3D or topic benefits from 3D camera orbit):** Use Three.js inside HyperFrames (following the `three` skill) with procedural 3D geometry or free CC0 `.glb` models from Poly Pizza / Quaternius / Kenney / Sketchfab CC0, rendered to a low-res offscreen target (`108×120` or `135×150`) and displayed with nearest-neighbor pixelation or an ASCII character-ramp shader. See `references/free-assets-and-3d.md`.

### Step 3: Build the Deterministic HyperFrames Project

1. Create a working folder for the reel (e.g., `reels/<topic-slug>-reel/`).
2. Copy `references/template.html` to `reels/<topic-slug>-reel/index.html`.
3. Customize the `<script id="scene-code">` block inside `index.html`:
   - Set `CONFIG` (`duration: 18` or `20`, `fps: 30`, `filename: '<topic_slug>.js'`, `handle: '@...'`, `metrics` labels).
   - Write clean, readable, well-commented scene code (120–220 lines) implementing the topic's backdrop, props, lights, micro-animations, and particles. Because the bottom code pane renders and scrolls the exact text of `#scene-code`, keep variable names expressive and comments evocative.
   - Ensure **100% deterministic seeking**: every animation, flicker, wave, and particle position MUST be a pure function of `t` (seconds) driven by HyperFrames' `hf-seek` event (never `Math.random()` inside `render(t)` or `Date.now()`). Use deterministic hash functions (`hash2(x, y)`).
   - Avoid unresolvable font declarations: use system monospace stack (`'SF Mono', 'JetBrains Mono', 'Menlo', 'Consolas', monospace`) so HyperFrames lint passes cleanly with zero font errors.

### Step 4: Generate Free Nostalgic Audio

Run the bundled stdlib-only Python synthesizer:

```bash
python3 <skill_dir>/scripts/generate_cozy_bgm.py \
  --output reels/<topic-slug>-reel/bgm.wav \
  --duration 20 \
  --mood nostalgic \
  --ambience water \
  --seed 42
```

- Supported `--mood`: `nostalgic`, `cozy`, `dreamy`, `thai_pentatonic`
- Supported `--ambience`: `water`, `fire`, `rain`, `night`, `none`
- If the user wants a real recorded track instead, fetch a verified CC0/royalty-free track (see `references/free-assets-and-3d.md`).

### Step 5: Lint, Render, Mux & Visual QC

1. **Validate composition:**
   ```bash
   npx hyperframes lint reels/<topic-slug>-reel
   ```
2. **Render silent video via HyperFrames:**
   ```bash
   npx hyperframes render reels/<topic-slug>-reel \
     --output reels/<topic-slug>-reel/video_silent.mp4
   ```
3. **Mux audio & normalize to `-15 LUFS` for Reels/TikTok:**
   ```bash
   ffmpeg -y -i reels/<topic-slug>-reel/video_silent.mp4 \
     -i reels/<topic-slug>-reel/bgm.wav \
     -map 0:v:0 -map 1:a:0 \
     -c:v copy \
     -af "loudnorm=I=-15:TP=-1.5:LRA=11,afade=t=in:st=0:d=1.0,afade=t=out:st=18.2:d=1.8" \
     -c:a aac -b:a 192k -ar 44100 -shortest -movflags +faststart \
     reels/<topic-slug>-reel/<topic-slug>_reel.mp4
   ```
   *(Adjust `afade=t=out:st=<duration - 1.8>` to match the actual duration.)*
4. **Verify specs & visual quality:**
   - Run `ffprobe` to confirm `1080x1920`, `30 fps`, H.264 + AAC, and expected duration.
   - Extract a 4×2 contact sheet (`storyboard.jpg`) via FFmpeg and inspect it visually: check lighting warmth, pixel crispness, HUD legibility, non-overlapping code pane, and smooth progression across time.
   - Fix any visual defect and re-render before handing the final MP4 to the user.

## Quality Checklist

- [ ] Exact `1080×1920` (9:16), `30 fps`, `15–20s` duration.
- [ ] All 4 UI zones aligned cleanly: top timer, pixel/3D viewport + telemetry HUD, status bar, scrolling code pane.
- [ ] Pure deterministic `render(t)` (zero jitter/flicker bugs when HyperFrames seeks frames out of order).
- [ ] At least 2 contrasting light sources (warm focal + cool ambient) and 3 living micro-animations.
- [ ] Scrolling code pane displays the real, cleanly syntax-highlighted code driving the scene.
- [ ] Audio is copyright-safe, smooth fade-in/out, normalized near `-15 LUFS`.

## Example prompt

ใช้สกิล live-code-cozy-reel ทำคลิปแนวตั้ง 9:16 หัวข้อ ลอยกระทง

## Creator Watermark

Use the watermark the user specifies in the request, or their own `VIDEO_HANDLE` setting when available. Set `CONFIG.handle` to that value in the copied template. Leave the watermark blank if the user supplies no value or requests a video without a watermark. `@yourhandle` is an example placeholder.

## Quality, Typography & Anti-Flicker Standards
- **Typography & Optional Watermark:** Use crisp **Noto Sans Thai** for any Thai titles or labels (`font-display: block` in HTML/browser renders), apply an optional watermark only when requested by the user (blank by default), and never display raw video timestamps (`00:00`).
- **Zero-Flicker Verification:** Avoid `mixBlendMode: 'screen'` or heavy full-frame blurs that cause compositor flashes, and run `python3 scripts/verify_flicker.py <output.mp4>` on the final MP4 to confirm **0 non-transition flicker frames** before delivery.

## Bilingual Support (รองรับ 2 ภาษา: ไทย TH / อังกฤษ EN)
- **Choose Output Language (`TH` or `EN`):** Users may request videos in **Thai (`TH`)** or **English (`EN`)**. Follow the requested language for all on-screen headlines, labels, captions, and voiceover scripts.
- **Voiceover & Typography:** Synthesize narration in the chosen language in one continuous pass with **Gemini 2.5 Flash TTS** (`gemini-2.5-flash-preview-tts`, natural `1.0x` speed, default temperature). For Thai (`TH`), render text with **Noto Sans Thai** and avoid gendered endings (`ครับ`, `คะ`, `ค่ะ`) unless requested; for English (`EN`), use crisp geometric sans-serif typography and concise 3–6 word caption bursts.
