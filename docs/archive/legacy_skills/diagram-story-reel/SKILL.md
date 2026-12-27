---
name: diagram-story-reel
description: Make Thai vertical explainer videos with dotted-paper diagrams, plain-language analogies, a real decision or everyday mystery, progressive visual cues, and a clear takeaway.
---

# Diagram Story Reel

1. Start with a small event the audience recognizes. Identify the one mechanism that answers the opening question. Check primary sources and distinguish reported facts from a simplified analogy or example. End with a decision that follows from the mechanism.
2. Plan each diagram with one action per visual beat. Use a short heading, up to three labels, and a single caption. Keep mechanics and evidence separate, and use units wherever numbers appear. Use arrows for a process and aligned cards for a comparison.
3. Write a continuous Central Thai narration with one paragraph per scene. Speak numbers and technical terms naturally. Use one Gemini 2.5 Flash TTS voice and constant mood prompt at 1.0x. Check the paragraph starts against the actual sound, then sync the animation and keep a short hold for the ending.
4. Adapt the worked visual template in example/story.json. Each scene includes title, caption, type, items and voice. Use file and contrast with two items, and flow with three. Use a source note like example/sources.md for every research-backed episode.
5. Use Python with Pillow, pango-view and FFmpeg/ffprobe. Extract the voice values from story JSON into a separate JSON array and run scripts/narrate.py with that array and a WAV output path. Then run scripts/render.py with the story path, WAV path and final MP4 path. The WAV must have an adjacent .marks.json. Set GEMINI_API_KEY in the environment for synthesis. Inspect the final MP4, including Thai script, timing and the watermark.

## Quality, Voice & Anti-Flicker Standards
- **Voice & Neutral Thai Phrasing:** Synthesize narration in one continuous pass (`gemini-2.5-flash-preview-tts`, default temperature, natural `1.0x` speed — never speed up). Spell out Thai numbers and technical terms in words. **Avoid `ครับ`, `คะ`, `ค่ะ` in narration scripts** to reduce TTS pronunciation/tone errors unless explicitly requested. Proof the actual WAV audio and duck BGM to `-16 dB` (`volume=0.13–0.14`) under `-15 LUFS` speech.
- **Typography & Optional Watermark:** Use crisp **Noto Sans Thai** (`font-display: block` for HTML/browser renders), apply an optional watermark only when requested by the user (blank by default), and never display raw video timestamps (`00:00`).
- **Zero-Flicker Rendering:** Prefer lightweight JPEG backgrounds (50–400 KB) over multi-MB PNGs, avoid `mixBlendMode: 'screen'` and full-frame `filter: blur(...)`, use `--gl=angle --concurrency=1` for browser renderers, and verify the exported MP4 with `python3 scripts/verify_flicker.py <output.mp4>` (**0 non-transition flicker frames**).

## Bilingual Support (รองรับ 2 ภาษา: ไทย TH / อังกฤษ EN)
- **Choose Output Language (`TH` or `EN`):** Users may request videos in **Thai (`TH`)** or **English (`EN`)**. Follow the requested language for all on-screen headlines, labels, captions, and voiceover scripts.
- **Voiceover & Typography:** Synthesize narration in the chosen language in one continuous pass with **Gemini 2.5 Flash TTS** (`gemini-2.5-flash-preview-tts`, natural `1.0x` speed, default temperature). For Thai (`TH`), render text with **Noto Sans Thai** and avoid gendered endings (`ครับ`, `คะ`, `ค่ะ`) unless requested; for English (`EN`), use crisp geometric sans-serif typography and concise 3–6 word caption bursts.
