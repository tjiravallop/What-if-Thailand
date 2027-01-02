# What If Thailand · Asset & Reusable Bank Index (Git ↔ Google Drive)

- EP001 V5.1 • Motion Pass 04 ภาพ S01 และ S06–08 ผ่านแล้ว ใช้เทียบภายใน 540×960 24 fps เอฟเฟกต์ไกด์ [วิธีสร้าง](episodes/EP001/onescene_v1/boards/README.md) และ [สกิลตรวจความต่อเนื่อง](.agents/skills/wit-motion-continuity/SKILL.md) ไฟล์ MP4 อยู่ในพื้นที่งาน ยังไม่ได้อัปโหลด Drive
- EP001 V5.1 • ภาพเทียบมือและท่าจับอุปกรณ์ รวม S13 F0691 รอบ 4 (P9 05/Z05 • zWalkReach) สร้างด้วย episodes/EP001/onescene_v1/boards/grip.js และ sheets.py สำหรับตรวจภายใน
- EP001 V5.1 • ชุดภาพตรวจ 49 ช็อต สำหรับใช้ภายใน ดู episodes/EP001/onescene_v1/boards/README.md

สารบัญ Ref กลางจุดเดียวสำหรับ **Antigravity ↔ Codex** ใช้หยิบ **เสียง/Rig/ฉากที่ใช้ซ้ำได้** (รวมถึงสำหรับรีบูต **EP001 2.5D**) และหา File ID บน Google Drive โดยไม่ต้องอ่านประวัติเก่าใน `docs/archive/`

- **GitHub Repo (Source of Truth งานโค้ด/สกิล/สเปก/สถานะ):** ยึดฐานล่าสุดสาย **`wit/p2/integration` / `wit/p2/slim-25d` / `work`** *(อย่าทำงานจาก `main` เก่า)*
- **Google Drive งานหลัก (`What if : Thailand`):** [เปิดโฟลเดอร์ Drive](https://drive.google.com/drive/folders/1ckAk9cMxZK34VRb7K1XgUt-4QF5vZIFD) · Folder ID: `1ckAk9cMxZK34VRb7K1XgUt-4QF5vZIFD` *(ห้าม commit `.mp4`/`.zip`/PNG ขนาดใหญ่จาก Drive เข้า Git — โหลดลง `/tmp/` หรือ `output/` เท่านั้น)*

---

## 1. คลังใช้ซ้ำได้สำหรับยุค 2.5D (Reusable Bank — ใช้ต่อกับ EP001 2.5D ได้ทันที)

### เสียงและนักพากย์ (Audio & Voice Bank)
| รายการ | ตำแหน่งใน Repo / GitHub | สถานะและวิธีใช้ต่อ |
| :--- | :--- | :--- |
| **คลัง Signature “ถ้าเกิดว่า…” (เลือก B)** | [production/audio/signature/](production/audio/signature/README.md) (`signature.py`, `r03.json`) | **เจ้าของเลือก B สำหรับ Pilot H02** · ใช้ `manual_audio` ของ Studio เลือกใช้รายคิวได้โดยไม่เรียก TTS ใหม่ (รอฟังมือถือ + สิทธิ์เชิงพาณิชย์) |
| **ไฟล์เสียงอ้างอิงจริง (P1-D B & R03)** | [`wit/p1/pilot @ 64bc181` · `Signature-R03.wav`](https://github.com/tjiravallop/What-if-Thailand/blob/64bc181/production/pilots/hospital_queue/reference/Signature-R03.wav) (ในโฟลเดอร์ `reference/` บนสาขา `wit/p1/pilot`) | ตรวจ SHA ตรง 5/5 ใน `wit/p2/integration @ 6a075ab` แล้ว (ไม่รวม binary WAV เข้าสาขา CI หลัก) |
| **ระบบ Gemini TTS (Charon B+C)** | [wit-production/scripts/tts.py](.agents/skills/wit-production/references/tts.md) · [voice_profile_v2.json](production/audio/narrative_v2/voice_profile_v2.json) | เอนจินเสียงหลักยุคปัจจุบัน รองรับ `lines` หลายคิว + SHA256 cache + แก้เสียงไม่เรนเดอร์ภาพใหม่ |
| **ทะเบียน Casting 01–02** | [MASTER_PROJECT_BIBLE.md](MASTER_PROJECT_BIBLE.md) (หัวข้อ Casting 01–02) | ผ่านแล้ว: ชายสูงวัย 3, หญิงสูงวัย 3, เด็กชาย 2 · คิว 09–12 รอเลือก · เด็กหญิงยังว่าง |
| **เสียงออฟไลน์เดิม (สำรอง/เทียบ)** | [creative/phase_05/voice_bc/](creative/phase_05/voice_bc/README.md) | B+C V2 (`MakHamTTS Paradee` + Praat) เก็บไว้อ้างอิง/สำรองออฟไลน์ |

### ตัวละคร ฉาก และเอนจิน 2.5D (Visual & Engine Bank)
| รายการ | ตำแหน่งใน Repo | การใช้งาน |
| :--- | :--- | :--- |
| **Stage 2.5D (HD-2D)** | [docs/STAGE_25D_SPEC.md](docs/STAGE_25D_SPEC.md) · [creative/stage_motion_demo/](creative/stage_motion_demo/README.md) | Three.js + SwiftShader + world-space gait + 7 camera presets (`"mode": "stage_25d"`) |
| **Rig P9 & คลังตัวละคร F3** | [creative/pose_rig/](creative/pose_rig/README.md) · [creative/phase_05/cast_f3/](creative/phase_05/cast_f3/README.md) | P9 เชื่อมครบ 50 ชุด × 90 หัว × 9 สีหน้า + ซอมบี้ `Z01–Z30` |
| **คลังฉาก T14–T48 & Props 166 ชิ้น** | [HANDOFF_INDEX.json](creative/environments/handoff/HANDOFF_INDEX.json) · [props manifest](creative/environments/handoff/props_library/manifest.json) | 35 ฉาก TRUE F3 + 166 พร็อพพื้นใส (เช็กของเดิมก่อนเจนใหม่เสมอ) |
| **ฉาก 2.5D Corridor (H01 Audit)** | [creative/environments/stage_25d_art/](creative/environments/stage_25d_art/README.md) | สเปกและการจัดฉากทางเดิน 2.5D + ข้อจำกัดช็อตใกล้ |
| **P2-I ซ้อมตัดต่อ 12 วิ** | [ชุดทดสอบและแหล่งไฟล์](.agents/skills/wit-production/references/run.md#p2-i) | EP002 R03 SH19–21 เปลี่ยนเสียงพยาบาลด้วยไฟล์เดิม เก็บสื่อแยกจาก Git |
| **แผนที่สาขาและ P2 CI** | [docs/P2_NEXT.md](docs/P2_NEXT.md) · [tools/ci/README.md](tools/ci/README.md) | คิว P2-I และคำสั่งรัน CI (`tools/ci/run_ci.py`) |
| **เกณฑ์คู่แข่ง 2D/2.5D ล้านวิว (FB & YT)** | [REF_002 Benchmark](docs/references/REF_002_THAI_2D_MILLION_BENCHMARK.md) · [คลังเรฟ](docs/references/README.md) | 11 FB Reels + 10 YT รวมคลิปยาวและรายการที่ตรวจเฉพาะปก/ยอด (โครงบีต 2 นาที, HUD, Prop Insert, Safe Area ซับ, สูตรปก) สำหรับ EP001 2.5D |
| **EP001 · OneScene** | [EP001 V4 · หกโมงเย็นที่อโศก](episodes/EP001/onescene_v1/EP001_DIRECTION_V4.md) | 49 ช็อต 135 วิ · [อ่านสรุปการตรวจสามทีม](episodes/S01-story/ONESCENE_AUDIT_EP001-003.md) |
| **EP002 · OneScene** | [EP002 V3 · วันนี้ห้ามขาดงาน](episodes/EP002/onescene_v1/EP002_STORY_V3.md) | 53 ช็อต 140 วิ · [อ่านสรุปการตรวจสามทีม](episodes/S01-story/ONESCENE_AUDIT_EP001-003.md) |
| **EP003 · OneScene** | [EP003 V2 · แม่ อย่าเพิ่งโทร](episodes/EP003/onescene_v1/EP003_STORY_V2.md) | 47 ช็อต 149 วิ · [อ่านสรุปการตรวจสามทีม](episodes/S01-story/ONESCENE_AUDIT_EP001-003.md) |
| **เทคนิคกำกับจากคลิปต้นทาง** | [REF_003](docs/references/REF_003_REUSABLE_DIRECTION_TECHNIQUES.md) · [คลังเรฟ](docs/references/README.md) | ฮุก ระยะภาพ การแสดง พร็อพเฉลย จังหวะคัต ซับ และวิธีทดสอบ พร้อมเวลาอ้างอิงและข้อจำกัดด้านเสียง |

---

## 2. สารบัญไฟล์บน Google Drive (`1ckAk9cMxZK34VRb7K1XgUt-4QF5vZIFD`)

### คลังฉากและ Prop TRUE F3 (`T14–T48`)
| ไฟล์บน Drive | File ID | ขนาด | สถานะ |
| :--- | :--- | :---: | :--- |
| `WhatIf_Thailand_All_Assets_T14_T48.zip` | `1MXTLyJ9WouSOZ9WgwtOKw2kNk2giUDGu` | 309.3 MB | คลังหลัก 35 ฉาก + 166 พร็อพ (267 ไฟล์) |
| `WhatIf_Thailand_Codex_Handoff_T14_T48.zip` | `1_pBaO4D1UuRbclh83HjKNEJ_L6dHzUzf` | 257.3 MB | ชุดส่งต่อฉาก/พร็อพสำหรับ Codex |
| `README_WhatIf_Assets_T14_T48.md` | `1Kb1Y9w8yHokuYLq1Km_s5TIZPGqnuHb3` | 11.5 KB | คู่มือ Layer Stack 4 ชั้น และตารางฉาก T14–T48 |
| `far_selected_15.zip` | `1Uo17FEtFrjB_isnxUaXYDZJQcBlzKo6G` | 41.0 MB | ชุดคัด FAR 15 ใบ |

### วิดีโอตอนและชุดส่งมอบ (อ้างอิง / รอตรวจ)
| ไฟล์บน Drive | File ID | ขนาด | หมายเหตุ |
| :--- | :--- | :---: | :--- |
| `EP002_R03_master_1080p (3).mp4` | `1G35WmlX3n6JKvVG_tOHAtaIN7dafXZis` | 80.1 MB | EP002 R03 มาสเตอร์ 1080p · รอตรวจ QA/ยังไม่เผยแพร่ |
| `EP002_R03_preview_540p.mp4` | `15bm3ZIaPT-YUHPgOG-fyCJEFj0MRuYc8` | 30.6 MB | EP002 R03 พรีวิว 540p |
| `EP001-G6-R2-Review.mp4` | `1Vmdv2GTl31stYJB2cpsOa3tX5GwuG7Uh` | 22.7 MB | EP001 2D เก่า (Archive reference · กำลังรีบูตเป็น 2.5D) |
| `EP001-G6-R2-VM.zip` | `1zh_LOHXh6zZy0b1zUZ-nJ3TWTEduuvV_` | 24.2 MB | ชุดมิกซ์เสียง/ซับ EP001 G6 R2 เดิม (`EP001-G6-R2-Mix.wav` ใช้เทียบเสียงได้) |

### สื่ออ้างอิง (References)
| ไฟล์บน Drive | File ID | ขนาด | หมายเหตุ |
| :--- | :--- | :---: | :--- |
| `Reference2.5D_hd.mp4` | `10HZIJM0HaG68WbG_PHDRiY54gRXLHu6G` | 85.2 MB | วิดีโออ้างอิงสไตล์ 2.5D / การเคลื่อนไหว |
| `IMG_2593.PNG` | `1L-65xYQd8DBEbPp1n41NXNl4gLBpwDd1` | 3.1 MB | ภาพอ้างอิง |
| `SnapVid.Net_AQMl6xfN..._720p_(HD).mp4` | `1ZvsPBNkYJcFXKcYn53k3nP1S-kKgrY79` | 38.0 MB | คลิปอ้างอิง 1/6 |
| `SnapVid.Net_AQNOz4QT..._720p_(HD).mp4` | `1JB3TGlfbKdJaXWYaeeUSZPiW2g6sMTyp` | 27.9 MB | คลิปอ้างอิง 2/6 |
| `SnapVid.Net_AQO2OUkT..._720p_(HD).mp4` | `1bY7GSm_YBcysHw9buGCvjgSxY4MjKPko` | 14.7 MB | คลิปอ้างอิง 3/6 |
| `SnapVid.Net_AQOeP9VA..._720p_(HD).mp4` | `1k1OPqWD1RYmUMp5BF6wmFedqDr0kkriy` | 23.3 MB | คลิปอ้างอิง 4/6 |
| `SnapVid.Net_AQOnYa64..._720p_(HD).mp4` | `1q_-fNoVwsv6e6pfFuVupsSMDtOzC5wDG` | 36.7 MB | คลิปอ้างอิง 5/6 |
| `SnapVid.Net_AQPEEvPJ..._720p_(HD).mp4` | `17oVrWAIJu3KmXdsO2hRNtbHhJjPx7whA` | 26.4 MB | คลิปอ้างอิง 6/6 |

---

## 3. คำสั่ง `gdrive` CLI

```sh
gdrive readonly ls 1ckAk9cMxZK34VRb7K1XgUt-4QF5vZIFD --max 50
gdrive readonly download <FILE_ID> --out /tmp/<filename>
```

- [OneScene REF_004](docs/onescene/ref004/README.md) • EP001–006 editorial overlays 24fps • HOLD • ใช้กับบทเสนอ V5/V4/V3/V3/V3/V3 เท่านั้น

- EP001 V5 • [Shot list](episodes/EP001/onescene_v1/production/EP001_V5.xlsx) และ JSON คู่กัน • HOLD รอตรวจรายช็อต

- EP001 V5.1 • [เทียบคำเล่า](episodes/EP001/onescene_v1/production/EP001_V5_1.xlsx) กับ JSON ชื่อเดียวกัน • รอรีวิว ใช้ takes เป็นหน่วยอ่าน แก้ TSV แล้วรัน revise_voice.py

## EP001 internal production lab
episodes/EP001/onescene_v1/boards/{lab.py,lab.js,test_lab.py,README.md} — optional preflight, timing, queue, trial and review. Generated reports and clips under WORK/production_lab outside Git.

## P9 Rig F
- .agents/skills/wit-production/scripts/angle.js — P9.fit, outfit build and per-head skin palette for 90 human and 30 infected heads.
- creative/pose_rig/p9/motion/{motion.js,test_fit.js} — projection, layer order and browser regression. Evaluate the async function in test_fit.js after loading the board scripts. Use angle.js and motion.js from the same revision.

## Handoff • Rig F / EP001
[NEXT_CHAT.md](NEXT_CHAT.md) — task routing, source revisions, Drive comparison links and remaining review. Run python .agents/skills/wit-handoff/preflight.py --ep001 from the repo root with WORK prepared.

## Modular 3D Sets (TRUE F3 + Auto-Calibrated Rig F)
- [`creative/sets/f3_hospital_kit/`](creative/sets/f3_hospital_kit/README.md) (`wit/sets/f3-hospital-kit`, v1.1 on `wit/ep002/h01-blocking-3d`) — คลังชิ้นส่วนกลางโรงพยาบาล TRUE F3 (`f3_hospital_kit.js`: โครงห้อง/แสง 4 ช่วงเวลา, ผนังกระจก+ประตูเลื่อน, นาฬิกาผนัง, รถรับส่งนอกกระจก, ประตูคู่ OPD, จอคิว Dynamic, เคาน์เตอร์, เก้าอี้, ตู้คิว, เสา/ถังขยะ, เตียงตรวจ, เสา IV, `calibrate()` + `placeSeated()` กันนั่งทะลุเก้าอี้) · Drive Showcase: [`Demo_F3_Hospital_Modular_Kit`](https://drive.google.com/drive/folders/1XMLqk_u4FUEin5ySsyJmM2pSFwTEOCuK) (`1XMLqk_u4FUEin5ySsyJmM2pSFwTEOCuK`, `f3_hospital_kit_3up.png`: `1wK9PAwr0DajI3bJDgQjBuLphR0mCQe9B`)
- [`episodes/EP002/sets/h01_waiting_room/`](episodes/EP002/sets/h01_waiting_room/README.md) (`wit/ep002/h01-blocking-3d`) — ผังฉากจริง L-Shape โถงรอตรวจ H01 ตามบท EP002 V4 พร้อม 8 ช็อต Anchor (`S23, S25, S27, S29, S39, S42, S45, S47`) และสคริปต์เรนเดอร์ Contact Sheet `render_blocking.py` · Drive: [`EP002_H01_Blocking_3D`](https://drive.google.com/drive/folders/1nxpg4v2QINpDfsu01OKBudmUXWjjvsys) (`1nxpg4v2QINpDfsu01OKBudmUXWjjvsys`, `ep002_h01_8shots_blocking.png`: `1AciRYTgnw0TC2UwXwaFpmdkIs67TQUDB`)
- [`creative/sets/f3_taxi_street_kit/`](creative/sets/f3_taxi_street_kit/README.md) (`wit/ep002/taxi-street-3d`) — คลังชิ้นส่วนกลางถนนสุขุมวิท-อโศก & แท็กซี่ไทย TRUE F3 (`f3_taxi_street_kit.js`: ถนน 6 เลนคั่นเกาะกลางขอบขาว-ดำ, ตอม่อ BTS เซาะร่องบนแท่น Jersey, พุ่มไม้+เสาไฟกิ่งคู่, ตึกแถวไทย+ตึกสูง กทม., แท็กซี่ทรงโค้ง Altis เจาะห้องโดยสารโปร่งเปิดประตู 2 หน้าไม่ซ้อน + ห้องโดยสาร T32 พร้อมพวงมาลัยดาวเรือง/ป้าย `ส่งรถ 18:00`)
- [`episodes/EP002/sets/taxi_asok_s01_s38/`](episodes/EP002/sets/taxi_asok_s01_s38/README.md) (`wit/ep002/taxi-street-3d`) — ผังฉากจริงถนนสุขุมวิท-อโศก & แท็กซี่ A/B ตามบท EP002 V4 พร้อม 8 ช็อต Anchor (`S01, S03, S05, S10, S22, S31, S34, S38`) และสคริปต์ `render_blocking.py` · Drive: [`EP002_Taxi_Asok_Blocking_3D`](https://drive.google.com/drive/folders/1PxBp315bnrU_CLEp61w-1blcFLMuhMQh) (`1PxBp315bnrU_CLEp61w-1blcFLMuhMQh`, `ep002_taxi_8shots_blocking.png`: `1AJnDIcCNv8ahCrKe603KttaDUJTKeMPt`)
- [`creative/sets/f3_factory_kit/`](creative/sets/f3_factory_kit/README.md) (`wit/ep002/factory-gate-3d`) — คลังชิ้นส่วนกลางโรงงานสมุทรปราการ TRUE F3 `T47/T48` (`f3_factory_kit.js`: โถงโรงงานเมทัลชีท+โครงเหล็กถัก+กรวยแสงไฮเบย์, ไลน์ CNC+รั้วตาข่าย, จุดตรวจบัตรปิดชนผนัง 14m ป้อม รปภ.+ประตูสวิง+ประตูเลื่อนคู่ `0..1`+ช่องกั้นสามขา RFID พับแขนจริง, ประตูม้วนหลังเปิดโปร่ง `0..1`+ล็อกโซ่, โต๊ะสแตนเลส S53)
- [`episodes/EP002/sets/factory_gate_s48_s53/`](episodes/EP002/sets/factory_gate_s48_s53/README.md) (`wit/ep002/factory-gate-3d`) — ผังฉากจริงโรงงานสมุทรปราการ EP002 V4 พร้อม 6 ช็อต Anchor (`S48–S53`) + ภาพทดสอบเปิดประตู `TEST_DOORS_OPEN` · Drive: [`EP002_Factory_Gate_Blocking_3D`](https://drive.google.com/drive/folders/1dqY74RohALuM0hn-LsC9V9f-bEA0vou7) (`1dqY74RohALuM0hn-LsC9V9f-bEA0vou7`, `ep002_factory_gate_6shots_blocking.png`: `1Gr70zdcdZuEXi5Ov0aNDsSQNs2JeaFOP`, `ep002_factory_test_doors_open.png`: `1S1TbqD3A5mjvDnhk6dLOg1Zbp3u0B3Pf`)
- [`creative/sets/f3_win_moto_kit/`](creative/sets/f3_win_moto_kit/README.md) (`wit/ep002/win-moto-3d`) — คลังชิ้นส่วนกลางคิววินมอเตอร์ไซค์พร้อมพงษ์ TRUE F3 `T30` (`f3_win_moto_kit.js`: รถ Wave 110i เพรียวล้อซี่ลวด 17"+ตะกร้าหน้า+ท่อกันร้อน+เหล็กจับท้ายทรง U+ขาตั้งข้าง+ป้ายเหลือง, ซุ้มกันสาดลาย+ป้ายราคา กทม.+เก้าอี้พลาสติกแดง/น้ำเงิน+กระติกน้ำแข็ง+กระดานคิววิน, หมวก 3D, ตัวละครวินแท้ Rig F `07/07A-B`)
- [`episodes/EP002/sets/win_moto_s15_s19/`](episodes/EP002/sets/win_moto_s15_s19/README.md) (`wit/ep002/win-moto-3d`) — ผังฉากจริงคิววินพร้อมพงษ์ EP002 V4 พร้อม 5 ช็อต Anchor (`S15–S19`) + โหมดมุมสูง Drone Fly-Down (`A1–A5`, `--mode aerial`) · Drive: [`EP002_Win_Moto_Blocking_3D`](https://drive.google.com/drive/folders/1FpaL92MY6E6Rl6QYKJlS_0thdE4yISLD) (`1FpaL92MY6E6Rl6QYKJlS_0thdE4yISLD`, `ep002_win_moto_5shots_blocking.png`: `1btz0rKhRViwqDyqOjFEsJYk2Hfu8yVjk`, `ep002_win_moto_5shots_aerial_flydown.png`: `1X8Z7Y9bdRRcEcw7XbEfBbMIO-jd3M-jX`)
- [`creative/sets/README.md`](creative/sets/README.md) + [`creative/sets/f3_thai_house_kit/`](creative/sets/f3_thai_house_kit/README.md) (`wit/ep002/auntie-house-3d`) — สารบัญคลังฉาก 3D กลาง & คลังบ้านพักอาศัยไทย TRUE F3 `T28/T29` (`f3_thai_house_kit.js`: ผนัง 2 โทน+กระเบื้องดินเผา+โคมไฟส้ม, หน้าต่างบานเกล็ด+ประตูไม้/มุ้งลวดเปิดได้ `0..1`, โซฟาไม้สัก `placeSeated()`, ทีวีข่าวปิดเสียง, พัดลม, มือถือ 3D พร้อมมือลายเส้นหมึก F3, ฉากหลังรถตู้ฝนตก)
- [`episodes/EP002/sets/auntie_house_s11_s13/`](episodes/EP002/sets/auntie_house_s11_s13/README.md) (`wit/ep002/auntie-house-3d`) — ผังฉากจริงบ้านป้าจิ๋ม & Match-Cut แชต EP002 V4 (`WIDE, S11, S12↔S13 1:1, TEST_DOORS`) · Drive: [`EP002_Auntie_House_Blocking_3D`](https://drive.google.com/drive/folders/14qz1y-iuQ47CmnEreqfneR1EAmPzTFsS) (`14qz1y-iuQ47CmnEreqfneR1EAmPzTFsS`, `ep002_auntie_house_5shots_blocking.png`: `1-RaaVI9vJkU6AMdekKxcnKuZNdQ1lFEE`)
- [`creative/sets/f3_expressway_kit/`](creative/sets/f3_expressway_kit/README.md) (`wit/ep002/expressway-van-3d`) — คลังชิ้นส่วนกลางทางด่วนยกระดับ+ทางขึ้นคอขวด+รถตู้โดยสารไทย TRUE F3 (`f3_expressway_kit.js` v2: แอสฟัลต์เปียก `roughnessMap`+เงาสะท้อนไฟรถ, สะพานปูนคราบฝน+ตอม่อตัว T+กรวยแสงไฟถนน, ป้ายโครงเหล็ก EXAT+สปอตไลต์, รถตู้ HiAce เงาเปียก+สติกเกอร์สามเหลี่ยมขาว+ประตูเลื่อน `0..1`)
- [`episodes/EP002/sets/expressway_van_s14_s20/`](episodes/EP002/sets/expressway_van_s14_s20/README.md) (`wit/ep002/expressway-van-3d`) — ผังฉากจริงทางขึ้นทางด่วน & รถตู้คอขวด EP002 V4 (`S14, S14_VAN, S20, S20_GROUND` — ปิดครบ 100% ทุกฉาก EP002 V4!) · Drive: [`EP002_Expressway_Van_Blocking_3D`](https://drive.google.com/drive/folders/1kYQDbHbht41M6zqULtPoSl3wO0w7kN7P) (`1kYQDbHbht41M6zqULtPoSl3wO0w7kN7P`, `ep002_expressway_van_4shots_blocking.png`: `1hF70REjVSqcpdN4W0KPkqtFfzQMhQ_Rp`)




