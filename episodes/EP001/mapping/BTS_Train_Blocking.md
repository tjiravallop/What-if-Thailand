# EP001 — BTS Train Interior Top-View Blocking & Continuity Map (S010–S023)

> **Reference**: `WIT_S01_EP001_STORYBOARD_v1.3.md` §7 & §8 · **Render Canvas**: `1080 × 1920` (9:16 portrait), `24 fps`.
> **Status**: Draft Animatic Blocking (using procedural `bts_interior` placeholder until cleared multi-layer BG-REQ-007 is approved at Checkpoint 2).

---

## 1. Top-View Carriage Schematic (Camera Axis = +Z facing Far Wall)

```
  [WINDOW LEFT]          [SLIDING DOORS (CENTER BAY)]         [WINDOW RIGHT]
  x=20..310                    x=330..750                       x=770..1060
+-----------------------------------------------------------------------------+
|  [Bench Seat L]          (Door opens at S023)             [Bench Seat R]    |  y = 1240 (Far lane)
|                                                                             |
|   Zone F: Fahsai (09/09A)      Zone B: Z01 (02/Z02)      Zone D: Gray (W08) |  y = 1430–1540 (Mid lane)
|   x=310 (records S015)         x=450..690 (slow ONLY)    x=700..790         |
|                                                                             |
|   Zone A: Ton (02/02A)         Zone C: Orange (26/26A)   Zone E: Blue (W16) |  y = 1500–1590 (Near lane)
|   x=260..480                   x=280..570                x=470..850         |
|   + Daniel (W09/T09)           (INF-001 left forearm)    (INF-003 R upper)  |
|   x=300..850                                                                |
+------[FG POLE x=185]---------------------------------[FG POLE x=895]--------+  y = 1680 (Near occlusion)
                                   ▲
                           CAMERA AXIS (1080×1920)
```

---

## 2. Locked Anatomical Continuity & Entry/Exit Transforms

| Continuity ID | P5 Binding | Locked Injury Site | S011–S016 Position | Incident Shot & Action | S024 Exit (Phrom Phong) | S026–S029 End State |
|---|---|---|---|---|---|---|
| `EP001-Z01` (`INF-000`) | `02 / Z02` | Pre-infected before boarding | `x=450..740`, `y=1490..1540` (`zIdleTwitch` / `zWalkLurch` / `zAlertTurn`) | S017, S019, S022 (`zBiteLunge`, `zWalkDrag`, ZERO running) | **Stays inside train doorway** (`x=540, y=1255, scale=0.78`) | Remains inside carriage (outcome TBD) |
| `EP001-G01` (`INF-001`) | `26 / 26A` (Orange) | **Anatomical left forearm** | `x=260..570`, approaches Z01 in S014 | **S017**: bitten on `left_forearm`, recoils left (`x=420→340`); separates left in S019 | Exits right onto platform (`x=620→830`), dressed `left_forearm` | **S026**: `phone_right` + `left_forearm` dressing; **S029**: walking in Bangkok crowd (**HUMAN**) |
| `EP001-G02` (`INF-002`) | `W08 / T08` (Gray) | **Anatomical right hand dorsum** | `x=700..790`, bumped in S013 (`hurtStagger`) | **S019**: steps in to pull Orange free (`pushForce`), bitten on `right_hand_dorsum` | Exits left (`x=490→330`), dressed `right_hand_dorsum` | **S027**: seated at Phrom Phong with ST01 (**HUMAN**) |
| `EP001-G03` (`INF-003`) | `W16 / T16` (Blue) | **Anatomical right upper arm** | `x=850`, points/signals help in S014 (`waveCall`) | **S022**: bitten on `right_upper_arm`, recoils left (`x=470→370`) as Gray pulls her free | Exits right (`x=580→720`), dressed `right_upper_arm` | **S027**: seated at Phrom Phong with ST01 (**HUMAN**) |
| `EP001-TON` | `02 / 02A` (Teal) | Uninjured | `x=390` (S011 next to Daniel) | **S018**: shocks & backsteps (`x=350→260`); **S021**: retreats left (`x=270→195`) | Runs left onto platform (`x=440→130`) | Exited train at Phrom Phong (arrival home TBD) |
| `EP001-DAN` | `W09 / T09` (Green) | Uninjured | `x=690` (S011 dialogue) | **S018**: visible right (`x=760→850`); **S021**: backs left with Ton | Exits with crowd (S023–S024) | Exited train (TBD) |
| `EP001-FAH` | `09 / 09A` (Varsity) | Uninjured | `x=310` (S015 recording `phone_right`) | Records Z01 on phone; clip shared to Aunt Jim (`S028`) | Exits with crowd | Clip goes viral via Aunt Jim (`S028`) |

---

## 3. Screen Direction & Occlusion Rules

1. **Foreground Handrail Occlusion**: Stainless vertical grab poles at `x=185` and `x=895` render strictly in the `near` layer **after** all `footY`-sorted actors and crowd members (`f3_rig.py`).
2. **Depth Sorting**: Every explicit hero actor, `EP001-Z01`, and every Minimal P7 crowd member (`8–14` actors per train shot) is sorted strictly by `footY` every frame so nearer figures naturally occlude farther figures without clipping or teleporting.
3. **Train Motion Continuity**: Exterior Bangkok skyline scrolls at `train_speed=240..280 px/s` during `S011–S021`, slows to `180 px/s` in `S022`, and decelerates to `45 px/s` as center sliding doors open (`door_open: [0.0, 1.0]`) in `S023`.
