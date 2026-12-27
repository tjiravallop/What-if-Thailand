# P3-D · BTS on Stage

**Internal visual review only.** P3-C.1 is ORIGINAL_PENDING_REVIEW.
[License notes](../environments/stage_25d_art/p3c/LICENSE_STATUS.md)

[Silent pilot](preview_540.mp4) · [Eight pairs](before_after.jpg) ·
[Contact sheet](contact_sheet.jpg) · [Closed glass probes](glass.jpg) ·
[Bindings](BINDINGS.md) · [Measurements](REPORT.md)

Each pair shows P3-B on the left and P3-D on the right. The comparison uses the
two encoded Studio movies at identical zero-based global frames. Each panel is
540×960. Read the four rows left to right.

| View | Global frame | View | Global frame |
|---|---:|---|---:|
| Wide interior | 0 | Dolly | 70 |
| Tracking | 81 | Pole occlusion | 85 |
| Door closed | 144 | Door opening | 160 |
| Platform exit | 193 | Reverse platform | 240 |

[Shot JSON](episode.json) changes only stage.materials from the
[P3-B pilot](../bts_25d_demo/episode.json). Both use clean_neutral.
The four shots share a train, platform and distant city. A uses P9 01/01A,
B uses 02/02A. Motions are idle and walk. The glass probes are separate
diagnostic views looking out and back through closed doors. They are excluded
from the timeline and the eight pairs.

## Implementation

Studio verifies local PNG bytes against the selected manifest rows before
looking up the visual key and again when the worker reads pixels. No network,
fallback loader or external shot path. The full connected set needs 18 shared
assets. Only shots with an opening request the threshold spill. Dependencies
are set-level inside each shot, without frustum-based streaming.
One Texture per SHA per worker scene serves all matching slots. Scene teardown
disposes the maps. Changes to a shared atlas invalidate all its consuming shots.

A slot names material, asset, kit and geometry part. The binder checks kit
compatibility and material identity. It batches opaque faces by parent and
asset. Repeating surfaces use metre pitch. Clamp pieces use physical crops
and the slider uses continuous body coordinates around its real aperture.
Route boards keep the end caps separate. The two atlas pages use flipY,
bottom-left mesh UVs, linear filters and no mipmaps. Individual PNGs can mip.

Single-pass panes use straight alpha, one 0.14 opacity factor and depth tests
without depth writes. Each pane sorts separately with the P9 billboards.
Opaque parts and sign masks write depth. The opening modulates the 0.10 spill
once. Contact shadows remain under planted feet. Only the distant city sky
swatch receives an E5 gradient. Stage retains its existing colour pass, linear
fog, unlit materials and ink. No character tint or extra scene grade.

## Local reproduction

Use the existing project environment with P9 bundles, Chromium, FFmpeg,
Pillow and NumPy. Run from the repository root.

```sh
S=.agents/skills/wit-production/scripts
D=creative/bts_visual_demo
(cd creative/environments/stage_25d_art/p3c && python materials/check.py)
python "$D/test_materials.py"
node --test "$S/test_bts_layout.cjs"
python "$D/check_frames.py"
python "$D/glass.py"
# Inspect output/check and glass.jpg before video.
python "$S/studio.py" video "$D" --workers 2
python "$S/studio.py" video "$D" --workers 2
python "$D/review.py"
```

Use a fresh output directory for a cold run. The review script reads the
newest silent movie in output/540 and the checked-in P3-B preview.
