# ตาราง Event → Frame → Sound ID (Pilot 01 Hardening)

- **Surface:** `landing_tile` (dry) · **FPS:** `24` (`[0, 216)`, `9.00s`)
- **Hold Windows (`per_actor_dict`):** `{"G03": [[0, 24], [184, 216]]}` *(ตรวจความเงียบบน Master WAV แล้ว: `0` violation)*
- **Accepted:** `11` · **Rejected:** `0` · **Uncovered:** `0` · **ไม่นำ 32 events เดิมมาวางซ้ำ**
- **Motion / Audio Contract:** `WitMotionContacts.collect` (`316b90b`) → `motion_audio_selector.py` (`13e8666`, Direct `turn_pivot`, dry-only token guard)

| # | Frame | Time (s) | Motion | Type | Part | Speed (m/s) | Pan | Sound ID | Articulation / Wet | Status | Sync Drift (ms / f) |
| :-: | :-: | :-: | :--- | :--- | :--- | :-: | :-: | :--- | :--- | :-: | :-: |
| 1 | `F027` | `1.125` | `f3.walk` | `foot_contact` | `L.toe` | `1.093` | `-0.153` | `FT_LANDING_TILE_RUBBER` | `foot_contact / dry` | `ADAPT` | `0.00 ms` (`0.000f`) |
| 2 | `F044` | `1.833` | `f3.walk` | `foot_contact` | `L.heel` | `1.110` | `-0.002` | `FT_LANDING_TILE_RUBBER` | `foot_contact / dry` | `ADAPT` | `0.06 ms` (`0.002f`) |
| 3 | `F054` | `2.250` | `f3.walk` | `foot_contact` | `R.heel` | `1.088` | `+0.008` | `FT_LANDING_TILE_RUBBER` | `foot_contact / dry` | `ADAPT` | `0.00 ms` (`0.000f`) |
| 4 | `F065` | `2.708` | `f3.walk` | `foot_contact` | `L.heel` | `1.096` | `+0.007` | `FT_LANDING_TILE_RUBBER` | `foot_contact / dry` | `ADAPT` | `0.15 ms` (`0.003f`) |
| 5 | `F076` | `3.167` | `f3.run` | `foot_contact` | `R.heel` | `1.057` | `+0.007` | `FT_LANDING_TILE_RUBBER` | `foot_contact / dry` | `ADAPT` | `0.13 ms` (`0.003f`) |
| 6 | `F087` | `3.625` | `f3.run` | `foot_contact` | `L.toe` | `2.914` | `+0.167` | `FT_LANDING_TILE_RUBBER` | `foot_contact / dry` | `ADAPT` | `0.02 ms` (`0.000f`) |
| 7 | `F094` | `3.917` | `f3.run` | `foot_contact` | `R.toe` | `2.935` | `+0.178` | `FT_LANDING_TILE_RUBBER` | `foot_contact / dry` | `ADAPT` | `0.02 ms` (`0.001f`) |
| 8 | `F101` | `4.208` | `f3.run` | `foot_contact` | `L.toe` | `2.825` | `+0.180` | `FT_LANDING_TILE_RUBBER` | `foot_contact / dry` | `ADAPT` | `0.02 ms` (`0.000f`) |
| 9 | `F109` | `4.542` | `f3.run` | `foot_contact` | `R.toe` | `0.943` | `+0.168` | `FT_LANDING_TILE_RUBBER` | `foot_contact / dry` | `ADAPT` | `0.00 ms` (`0.000f`) |
| 10 | `F114` | `4.750` | `f3.brake` | `brake_stop` | `R.heel` | `0.508` | `+0.089` | `FT_HEEL_PLANT_BRAKE` | `brake_stop / dry` | `ADAPT` | `0.19 ms` (`0.005f`) |
| 11 | `F162` | `6.750` | `f3.turn` | `turn_pivot` | `R.toe` | `0.782` | `-0.067` | `FT_LANDING_TILE_RUBBER` | `turn_pivot / dry` | `ADAPT` | `0.44 ms` (`0.011f`) |
| + | `F115` | `4.792` | `follow` | `cloth` | `garment` | `—` | `+0.089` | `FL_CLOTH_MOVEMENT_RUSTLE` | `follow` | `READY` | `1f follow brake_stop` |

## ยืนยันผล `turn_pivot` (`INT-GAP-04`)
- **`F162` (`f3.turn`, `R.toe`):** เลือก `FT_LANDING_TILE_RUBBER` (`articulation=turn_pivot`, `wet_surface=False`, `weight=0.481`, `gain_db=-6.36`) — **ไม่ใช้ `FT_SHOE_SCUFF_WET_TILE`** และ **ไม่เกิดเสียงซ้ำ** (`rejected=0`, cross-type probe PASS, shifted `F197` probe PASS)
