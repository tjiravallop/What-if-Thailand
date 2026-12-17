# EP001 — Missing Asset, Motion & Rights Register (Storyboard v1.3)

> **Audit Baseline**: `origin/work` @ `2763fd1` · **Cast Baseline**: P5 V3 Approved (50 outfits × 90 heads × 9 human expressions + 30 zombie heads) · **Core Engine**: Zero modifications (`core_engine_touched: false`).
> Every entry below reflects real repository inspection. No unverified or guessed asset IDs are marked `READY`.

---

## 1. Cast Binding Verification (ALL APPROVED IN P5 V3)

All 9 named/featured EP001 roles bind cleanly to verified `F3Wardrobe.pairs` / `F3Wardrobe.undead` entries in `creative/pose_rig/p5_pairs.csv`:

| Story Role | Continuity ID | Verified P5 Binding | Profile | Locked Continuity / Notes | Status |
|---|---|---|---|---|---|
| ต้น (Ton) | `EP001-TON` | `02 / 02A` (`ชายวัยทำงาน`, teal shirt) | `R01` | Hero protagonist; distinct from Orange shirt (`26/26A`) | `READY` |
| ชายเสื้อส้ม | `EP001-G01` (`INF-001`) | `26 / 26A` (`คุณพ่อ`, amber-orange polo) | `R01` | **LOCKED**: anatomical **left forearm** bitten S017; **right hand holds phone** S026; human at S029 | `READY` |
| ชายเสื้อเทา | `EP001-G02` (`INF-002`) | `W08 / T08` (`สูทเทา`, charcoal suit) | `R01` | **LOCKED**: anatomical **right hand dorsum** bitten S019; seated & human at S027 | `READY` |
| หญิงเสื้อฟ้า | `EP001-G03` (`INF-003`) | `W16 / T16` (`เสื้อฟ้า`, teal-blue top) | `R02` | **LOCKED**: anatomical **right upper arm** bitten S022; seated & human at S027 | `READY` |
| แดเนียล (Daniel) | `EP001-DAN` | `W09 / T09` (`ฮาวายเขียว`, tourist) | `R01` | Speaks English line S011 (`"Is it always this crowded?"`); visible S018 | `READY` |
| ยูมิ (Yumi) | `EP001-YUM` | `W05 / T05` (`กระโปรงขาว`, traveler) | `R02` | Platform S008–S009 + train crowd continuity | `READY` |
| ฟ้าใส (Fahsai) | `EP001-FAH` | `09 / 09A` (`นักศึกษาถ่ายภาพ`) | `R03` | Records Z01 in S015; clip forwarded to Aunt Jim in S028 | `READY` |
| ป้าจิ๋ม (Aunt Jim) | `EP001-JIM` | `10 / 10A` (`คุณยายถือร่ม`) | `R05` | Receives & shares clip in S028 (custom HTML phone UI) | `READY` |
| เจ้าหน้าที่ รปภ. 1 & 2 | `EP001-ST01/02` | `05 / 05A`, `05 / 05B` (`เจ้าหน้าที่ รปภ.`) | `R06` | Directs crowd & radios help in S025, tends injured in S027 | `READY` |
| ซอมบี้ต้นเหตุ | `EP001-Z01` (`INF-000`) | `02 / Z02` (infected commuter) | `R08/R01` | **ONLY** zombie aboard train; slow actions ONLY (`ZR-01`); stays inside car S024 | `READY` |

---

## 2. Missing / Draft-Only Backgrounds (`BG-REQ-001` – `BG-REQ-010`)

| Req ID | Description | Shots | Repo Audit Finding | Provenance Status | Draft Animatic Fallback | Full-Production Action Needed |
|---|---|---|---|---|---|---|
| `BG-REQ-001` | Sukhumvit Day 1 rush-hour traffic | S003 | Not in `creative/environments/` | `MISSING` | Procedural `street_rush_hour` (own original) | Illustrate cleared multi-layer BG plate |
| `BG-REQ-002` | Sukhumvit Day 7 abandoned/chaos (same geometry as 001) | S001–S002 | Not in `creative/environments/` | `MISSING` | Procedural `street_d7_chaos` (own original) | Create D7 damage/smoke variant of `BG-REQ-001` |
| `BG-REQ-003` | Ton's bedroom (morning) | S004 | Not in repo | `MISSING` | `episodes/EP001/custom/s004_bed_snooze.html` | Polish/approve custom illustrated `s004` scene |
| `BG-REQ-004` | Ton's Bangkok office (17:00) | S005–S006 | Not in repo | `MISSING` | Procedural `office_d1` (own original) | Illustrate cleared office interior + monitor layer |
| `BG-REQ-005` | Office entrance / rainy street | S007 | Not in repo | `MISSING` | Procedural `street_rush_hour` + rain overlay | Illustrate rainy dusk Sukhumvit entrance |
| `BG-REQ-006` | BTS Asok E4 platform (17:45) | S008–S009 | Pilot `T15` exists in `creative/environments/handoff/pilots/` | `DRAFT_ONLY` (`DRAFT_ONLY_REFERENCE_PENDING`) | Procedural `bts_platform_asok` (own original) | Verify 2026 layout & commercial rights or paint own cleared BG |
| `BG-REQ-007` | BTS train interior (multiple angles, fg handrails) | S010–S023 | Pilot `T17` & `T18` exist in `handoff/` | `DRAFT_ONLY` (`DRAFT_ONLY_REFERENCE_PENDING`) | Procedural `bts_interior` w/ fg poles + moving skyline | Verify layout/rights & author cleared 3-layer train master |
| `BG-REQ-008` | BTS Phrom Phong E5 platform (17:50) | S024–S025, S027 | Not in repo (`T20–T24` are other stations, also `DRAFT_ONLY`) | `MISSING` | Procedural `bts_platform_phrom_phong` (own original) | Paint distinct Phrom Phong E5 platform plate |
| `BG-REQ-009` | Station exit stairs / Sukhumvit walkway | S026, S029 | `T19` exit stairs is `DRAFT_ONLY` (unverified exit) | `DRAFT_ONLY` / `MISSING` | Procedural `platform_stairs` & `street_rush_hour` | Paint cleared exit concourse & city walkway |
| `BG-REQ-010` | Aunt Jim's home (living room / phone insert) | S028 | Not in repo | `MISSING` | `episodes/EP001/custom/s028_aunt_phone.html` | Polish custom HTML / illustrated hand+phone scene |

> **Release Gate Impact**: `production/lib/manifest.py` strictly blocks `DRAFT_ONLY` and `MISSING` assets when `--mode release` is invoked (verified in `AT09`). All draft animatic shots use 100% own-original procedural placeholders or custom HTML prototypes clearly stamped `DRAFT PREVIEW — NOT FOR RELEASE`.

---

## 3. Motion, Contact & Custom Shot Gaps

| Item | Shots | Repo Audit Finding | Status | Draft Fallback | Full-Production Recommendation |
|---|---|---|---|---|---|
| Bed snooze / half-asleep acting | S004 | No bed/lying-snooze motion in `F3Rig` | `ADAPT` (`custom_html`) | `s004_bed_snooze.html` | Keep as `custom_html` (M04/M05) — zero need to bloat Core Rig |
| Seated keyboard typing | S005–S006 | `chair` pose exists; no typing arm cycle | `ADAPT` | `chair` + subtle head/eye expression change | Add lightweight upper-arm typing custom cue or custom layer |
| Umbrella-held rainy walk | S007 | `walk`/`walkBrisk` exist; no umbrella prop socket in Core Rig | `ADAPT` | `walkBrisk` + P8 prop attachment | Optional umbrella overlay in `f3_rig.py` |
| Sardine-can visual comedy gag | S010 | New hero comedy insert (Hybrid direction) | `ADAPT` (`custom_html`) | `s010_sardine_gag.html` | Polish timing & sound gag after Checkpoint 2 |
| Two-body bite & separation contact | S017, S019, S022 | `zBiteLunge`, `hurtStagger`, `pushForce` exist; no 2-body grappling solver | `ADAPT` | Handrail occlusion + lunge/recoil staging + locked anatomical bandages (`left_forearm`, `right_hand_dorsum`, `right_upper_arm`) | Review in Checkpoint 2; upgrade to custom illustrated/hybrid frames if closer impact needed |
| Station staff radio + pointing | S025, S027 | `waveCall` exists; radio prop added in P8 `f3_rig.py` | `ADAPT` | `waveCall` + `radio` wrist prop | Refine prop angle during final pass |
| Aunt Jim chat/share UI (`OPEN-54`) | S028 | `OPEN-54` Social/News UI scope still pending owner signoff | `ADAPT` (`custom_html`) | `s028_aunt_phone.html` (generic fictional chat UI + pinned draft clip preview) | Await owner confirmation of `OPEN-54` before finalizing UI design |

---

## 4. Audio, Voice & Typography Rights Register

| Category | Current Draft Asset | Rights Status | Full-Production Requirement |
|---|---|---|---|
| Narration + VO_QUOTE (1 voice) | Offline `espeak-ng -v th` scratch cues | `OWN_ORIGINAL` (Draft scratch only) | Record real Thai narrator voice actor / approved commercial TTS |
| Character dialogue (3 voices: Ton, Daniel, Orange) | Offline `espeak-ng` (`th`/`en`) scratch cues | `OWN_ORIGINAL` (Draft scratch only) | Record 3 real voice profiles (or approved commercial voices) |
| BGM / SFX / Transit Chime | Procedural `numpy` synth in `production/lib/audio.py` | `OWN_ORIGINAL` (Draft scratch only) | Replace with licensed/original music & Foley (never use unverified real BTS audio) |
| Thai Font (`creative/phase_05/f3_v3/art/Thai.ttf`) | Existing repo font (`Thai.ttf`) | `UNVERIFIED_LICENSE` for commercial release | Confirm exact font family & open/commercial license (e.g. Noto Sans Thai / Sarabun SIL OFL) before `--mode release` |
