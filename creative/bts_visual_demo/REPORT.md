# P3-D · Internal review

Base work 9fd0698. Integration parents P3-B 62a9b64 and P3-C 4f0c74b.
All renders here are local Stage 2.5D SwiftShader output.

## Visual inspection and regression

- The pilot lock test removes the new materials field from each stage and
  compares the entire JSON to P3-B. Characters, actions, lenses, cuts,
  doors and colour presets match.
- Inspected 20 stills at 540×960. SH02 local 12–14 shows A crossing behind
  the pole. SH03 local 0, 16, 27, 47, 49, 89 covers the moving aperture and
  threshold. The SH04 reverse keeps the P3-B blocking.
- A's shirt in SH03 local 0, pre-encode pixels [186,248) × [350,470),
  matched the P3-B still exactly. Hair sample [186,248) × [242,295) differed
  by at most one level per channel. No secondary tint was applied to P9.
- The separate glass probes show P9 behind both sets of closed doors in
  either direction. The opaque barrier rail covers part of the face by
  design. No visible alpha fringe, inverted atlas or adjacent swatch in
  inspected views. Transparency uses Three.js object sorting. Intersecting
  transparent geometry outside these views may require additional tests.
- P3-C offline QC passed SHA, dimensions, repeat seams, 8 px atlas extrusion,
  transparent edge RGB and masks. Three integration tests passed, including
  the bottom-left atlas transform, invalid version and temporary PNG change.
  A stale SHA failed before decode. Updating the temporary spill hash changed
  only SH03 and SH04 visual keys. Removing it still allowed SH01 to resolve.
- Eight collision tests, 19 camera/world tests and four Stage tests passed.
  Each real shot ran the existing per-frame clearance and view checks.
  Side-by-side corridor_v1 runs against work 9fd0698 matched PNG, QA and
  contacts at local 11, last and back to 11 across seven camera presets
  (14 distinct frames, 270×480). The CI baseline was untouched.

The two-worker cold run took 142.39 s including startup. A second run reused
4/4 shots. ffprobe confirmed 312 frames at 24 fps, 540×960 and 13 s. Studio
qa.json and contacts.json matched the original P3-B run byte for byte across
all 312 frames and 12 contacts. The eight pairs and the 12-frame contact
sheet were inspected after encoding.

## Performance

Both video runs used two Studio workers on Dev. P3-B figures come from
[its saved report](../bts_25d_demo/REPORT.md). Host load and concurrent
checks differed. Wall times are observations, not a controlled speedup.
Peak RSS sums Studio and its children every 250 ms and may double-count
shared memory. Draw calls include P9 and come from the same 20 sample indices.

| Metric | P3-B | P3-D |
|---|---:|---:|
| Cold video step (s) | 356.36 | 141.41 |
| Warm video step (s) | 2.67 | 1.35 |
| Peak summed RSS (MiB) | 4196.4 | 4464.5 |
| Draws SH01 | 119–142 | 155–175 |
| Draws SH02 | 73–99 | 96–130 |
| Draws SH03 | 84–85 | 108–109 |
| Draws SH04 | 99 | 127 |
| Sample median / P95 (s) | 0.360 / 0.680 | 0.156 / 0.709 |

The maximum sample rose by 33 draws. The full art set adds 18.875 MiB
decoded RGBA8 per scene before mipmaps (estimated 24.75 MiB with mipmaps).
This excludes buffers, P9 and CPU copies. See [bindings](BINDINGS.md).
Rights remain pending. No episode, additional action or master was produced.
