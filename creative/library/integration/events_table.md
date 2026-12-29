# ตาราง Event → Frame → Sound ID (Pilot 01)

- **Surface:** `landing_tile` · **FPS:** `24` (`[0, 216)`, `9.00s`)
- **Hold Windows (`per_actor_dict`):** `{"G03": [[0, 24], [131, 142], [178, 216]]}` *(ไม่สร้างเสียงก้าวช่วงหยุดนิ่ง)*
- **Accepted:** `10` · **Rejected:** `0` · **ไม่นำ 32 events เดิมมาวางซ้ำ**

| # | Frame | Time (s) | Motion | Type | Part | Speed (m/s) | Pan | Sound ID | Status | Sync Drift (ms / f) |
| :-: | :-: | :-: | :--- | :--- | :--- | :-: | :-: | :--- | :-: | :-: |
| 1 | `F027` | `1.125` | `f3.walk` | `foot_contact` | `L.toe` | `1.093` | `-0.080` | `FT_LANDING_TILE_RUBBER` | `ADAPT` | `0.17 ms` (`0.004f`) |
| 2 | `F044` | `1.833` | `f3.walk` | `foot_contact` | `L.heel` | `1.110` | `-0.080` | `FT_LANDING_TILE_RUBBER` | `ADAPT` | `0.04 ms` (`0.001f`) |
| 3 | `F054` | `2.250` | `f3.walk` | `foot_contact` | `R.heel` | `1.088` | `-0.080` | `FT_LANDING_TILE_RUBBER` | `ADAPT` | `0.00 ms` (`0.000f`) |
| 4 | `F065` | `2.708` | `f3.walk` | `foot_contact` | `L.heel` | `1.096` | `-0.080` | `FT_LANDING_TILE_RUBBER` | `ADAPT` | `0.02 ms` (`0.000f`) |
| 5 | `F076` | `3.167` | `f3.run` | `foot_contact` | `R.heel` | `1.057` | `-0.080` | `FT_LANDING_TILE_RUBBER` | `ADAPT` | `0.00 ms` (`0.000f`) |
| 6 | `F087` | `3.625` | `f3.run` | `foot_contact` | `L.toe` | `2.914` | `+0.030` | `FT_LANDING_TILE_RUBBER` | `ADAPT` | `0.13 ms` (`0.003f`) |
| 7 | `F094` | `3.917` | `f3.run` | `foot_contact` | `R.toe` | `2.935` | `+0.030` | `FT_LANDING_TILE_RUBBER` | `ADAPT` | `0.06 ms` (`0.002f`) |
| 8 | `F101` | `4.208` | `f3.run` | `foot_contact` | `L.toe` | `2.825` | `+0.030` | `FT_LANDING_TILE_RUBBER` | `ADAPT` | `0.04 ms` (`0.001f`) |
| 9 | `F109` | `4.542` | `f3.run` | `foot_contact` | `R.toe` | `1.055` | `+0.019` | `FT_LANDING_TILE_RUBBER` | `ADAPT` | `0.04 ms` (`0.001f`) |
| 10 | `F114` | `4.750` | `f3.brake` | `brake_stop` | `R.heel` | `0.508` | `-0.002` | `FT_HEEL_PLANT_BRAKE` | `ADAPT` | `0.04 ms` (`0.001f`) |
| + | `F115` | `4.792` | `follow` | `cloth` | `garment` | `—` | `-0.002` | `FL_CLOTH_MOVEMENT_RUSTLE` | `READY` | `1f follow brake_stop` |

## เหตุการณ์ที่ไม่มี Contract เฉพาะ (ไม่เดาเสียง)
- `F162` (`f3.turn`): 180° pivot toe rotation has no dedicated turn_pivot event in d376b10:contacts.cjs; Audio Selector supports scuff (FT_SHOE_SCUFF_WET_TILE) but left un-synthesized here per zero-guessing rule.
