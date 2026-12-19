# Codex / P8 Environment Handoff — T14–T48 (TRUE F3)

Drop-in environment package structured to match `creative/environments/handoff/` in `tjiravallop/What-if-Thailand`.

## Structure
- `T14/` .. `T48/` (35 scenes, continuing cleanly after Codex's `T01`–`T13`)
  - `far.png` — `1600x1920` full-bleed TRUE F3 empty architectural plate (520px horizontal overscan for `1080x1920` P8 canvas)
  - `near.png` — `1600x1920` transparent foreground occlusion/parallax layer (included on 20 scenes: T14–T25, T31, T32, T34, T38, T42, T43, T46, T47)
  - `scene.json` — machine-readable layer stack, episode/brief code, alpha cutout flag, and recommended props
  - `props/manifest.json` — scene prop references pointing into `../../props_library/`
- `sky_parallax/` — 4 wide `2400x1920` backdrops for alpha-cutout skies/windows (`T25`–`T34`, `T44`)
- `props_library/` — 166 transparent TRUE F3 props + `manifest.json`
- `HANDOFF_INDEX.json` — master catalog of all 35 scenes
