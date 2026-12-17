# Free Assets & Optional 3D-to-Pixel/ASCII Shader Mode

Use this reference when a topic benefits from **3D depth, camera motion, or recognizable 3D models** (e.g., Thai krathong, lantern, temple, vintage TV, café, spacecraft) instead of pure 2D procedural pixel drawing.

## Free CC0 / Royalty-Free 3D Asset Sources

1. **Poly Pizza** (`https://poly.pizza`) — Low-poly CC0 / CC-BY `.glb` models, lightweight and ideal for pixel/ASCII downsampling.
2. **Quaternius** (`https://quaternius.com`) — Free CC0 low-poly packs (nature, buildings, cozy props, animals, vehicles) in `.glb`.
3. **Kenney Assets** (`https://kenney.nl/assets?q=3d`) — 100% CC0 clean stylized 3D packs (holiday, city, furniture, nature).
4. **Sketchfab CC0 Filter** — Search with license filter `CC0` and download `.glb` / `.gltf`.
5. **Procedural Three.js Geometry (100% offline/free)** — Build stylized silhouettes directly with `THREE.ConeGeometry`, `THREE.CylinderGeometry`, `THREE.LatheGeometry`, `THREE.Points`, and `THREE.PointLight`.

## Free CC0 Audio Sources (Optional Alternative to Bundled Synth)

- **Bundled Synth (default, offline, zero license risk):** `scripts/generate_cozy_bgm.py`
- **Pixabay Music / SFX** (`https://pixabay.com/music/`) — Free for commercial & social Reels.
- **Freesound CC0** (`https://freesound.org` filtered by `Creative Commons 0`) — Authentic ambient rain, fireplace, river water, temple bells.
- **OpenGameArt** (`https://opengameart.org`) — CC0 retro chiptune / ambient loops.

## Deterministic 3D-to-Pixel / ASCII Rendering in HyperFrames

To render a Three.js scene inside the same 4-zone terminal layout (`references/template.html`):

1. Create a `THREE.WebGLRenderer({ canvas, antialias: false, preserveDrawingBuffer: true })` sized to the low-res target (`108×120` or `135×150`) and upscale the `<canvas>` via CSS `image-rendering: pixelated;`.
2. Load any free `.glb` via `GLTFLoader` during initialization, then drive all camera orbits, rotations, light flickers, and particle positions **purely as a function of `t`** inside the `hf-seek` listener.
3. For an **ASCII character-grid variant**, read the low-res WebGL canvas into a `2D` canvas (`~90×100` cells), sample each cell's RGB + luminance, and draw characters from the ramp `" .:-=+*#%@"` using the cell's RGB color on a `#090807` background.
4. Keep the exact same 4-zone layout (top timer, viewport + HUD, status bar, scrolling code pane) so every episode maintains a cohesive signature brand style.
