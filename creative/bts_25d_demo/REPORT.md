# P3-B · Dev review

Base work 9fd0698. P3-A dff77ea. Material library blob
`311c439c9087613800a0c1b4a0b562d23dc545f1` imported unchanged.
All measurements are local CPU SwiftShader observations. No VM or master render.

## Visual and runtime checks

- Inspected 20 selected stills at 540×960 before video. In SH02 the near pole
  occludes A on local frames 12–14. SH03 shows the closed seam, partial
  opening and exit. SH04 looks back from +X. The revised camera keeps the
  near walker's shoes visible. P9 depth testing remains enabled.
- The BTS worker checked all 312 frames for swept body and camera envelopes,
  synchronized leaf clearance, planted pivots and view changes greater than
  45 degrees. These checks do not model fingers, garment outlines or baggage
  meshes. The luggage parameter expands the body envelope.
- Real SwiftShader seeks at 270×480 matched at first → last → first for
  tracking, dolly, orbit, OTS, closeup, FPS, 3PS and both keyed door views.
  Camera presets still need a clear path. The test orbit is 12 degrees, not a
  promise that an arbitrary 360-degree orbit fits inside the train.
- Rest calibration from the Stage inspection hook stayed at 0.00683203125 m
  per P9 unit for A and 0.00679284650 for B. No scale change across the sampled
  views. This checks the renderer scale, not identical screen height at
  different camera depths.
- Eight Node BTS layout tests cover door timing, half openings, independent
  train/barrier sweeps, carried clearance, two-way lanes, load-bearing gap,
  rail sweeps, actor envelopes and near clip. Three Python BTS tests cover
  schema, cache hashes and the real browser. P2 camera/world tests 19/19 and
  existing Stage tests 4/4. No change to the 2D worker, sound, P9 or episodes.

For corridor_v1, the PNG, QA and contact data matched work 9fd0698 on
14 distinct sampled frames (frame 11 and last across seven camera examples,
then seek back to 11). Both runs used the same local Chromium at 270×480.
This was a side-by-side regression check. The CI baseline was untouched.

## Local resource observations

20 still samples, including first frames, measured in check_frames.py.
Wall time includes the Playwright round trip, frame composition and PNG
transfer. No disk write included. P95 uses nearest rank.

| Shot | Samples | Draw calls per sampled frame |
|---|---:|---:|
| SH01 | 2 | 119–142 |
| SH02 | 10 | 73–99 |
| SH03 | 6 | 84–85 |
| SH04 | 2 | 99 |

Median 0.360 s, P95 0.680 s. The Dev host had two CPU cores available.
The video run used two Studio workers alongside offline checks. RSS is a
sampled sum of the Studio process tree every 250 ms including Chrome and
FFmpeg. Shared pages may count more than once. This is not a VM benchmark.

Studio video step took 356.36 s cold (357.93 s wall including startup),
with a peak summed RSS of 4196.4 MiB. Repeating the same command reused
4/4 shots in 2.67 s. ffprobe confirmed 312 frames at 24 fps, 540×960,
13.000 seconds. Review verified all 312 QA frame indices and 12 unique
foot contacts with consistent global and shot-local times. The contact
sheet samples 12 frames from the encoded movie.

## Remaining work

- The current Stage P9 motion allowlist rejects sit and grip. No substitute
  pose was rendered. Hand/rail contact, seated hip clearance, and layered
  finger occlusion need a later rig adapter review.
- Palette placeholders only. Art still needs to provide production maps,
  station-specific typography, references and approval. The E5 marker and
  half-height barrier follow the concept, not surveyed station dimensions.
- Only the centre pair is interactive. Adjacent bays and the gangway are
  sightlines. The playable set ends at ±7.2 m. Exit stairs and a crowd
  simulation are outside this four-shot test.
