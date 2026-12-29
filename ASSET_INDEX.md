# What If Thailand · Asset & Reusable Bank Index (Git ↔ Google Drive)

**03 มูฟ · Phase 2 รอ 00 ตรวจ** [Motion Library และ Preview](creative/library/motion/PHASE2.md) · [Skill](.agents/skills/wit-motion-reuse/SKILL.md) · READY 34 (native 26 + Adapter 8) / ADAPT 187 / MISSING 12 · wit/library/motion
**00 · P3-F** · [ทะเบียน OneScene](.agents/skills/wit-stage-onescene/assets/catalog.json) จาก 0aee49e รวม GLB ใหม่ 9 ชิ้นสำหรับทดสอบภายใน [ข้อจำกัดการนำเข้า Studio](docs/p3_unified/F.md) · BTS ยังอนุญาตเฉพาะกาชาเดิม

**02 · P3-E.2.1** · [Master Prompt V2.1, ทะเบียน A/C และสัญญาวัสดุ](creative/environments/stage_25d_art/p3e/README.md) · ภายในเท่านั้น รอตรวจสิทธิ์

สารบัญ Ref กลางจุดเดียวสำหรับ **Antigravity ↔ Codex** ใช้หยิบ **เสียง/Rig/ฉากที่ใช้ซ้ำได้** (รวมถึงสำหรับรีบูต **EP001 2.5D**) และหา File ID บน Google Drive โดยไม่ต้องอ่านประวัติเก่าใน `docs/archive/`

- **GitHub Repo (Source of Truth งานโค้ด/สกิล/สเปก/สถานะ):** ยึดฐานล่าสุดสาย **`wit/p2/integration` / `wit/p2/slim-25d` / `work`** *(อย่าทำงานจาก `main` เก่า)*
- **Google Drive งานหลัก (`What if : Thailand`):** [เปิดโฟลเดอร์ Drive](https://drive.google.com/drive/folders/1ckAk9cMxZK34VRb7K1XgUt-4QF5vZIFD) · Folder ID: `1ckAk9cMxZK34VRb7K1XgUt-4QF5vZIFD` *(ห้าม commit `.mp4`/`.zip`/PNG ขนาดใหญ่จาก Drive เข้า Git — โหลดลง `/tmp/` หรือ `output/` เท่านั้น)*

---

## 1. คลังใช้ซ้ำได้สำหรับยุค 2.5D (Reusable Bank — ใช้ต่อกับ EP001 2.5D ได้ทันที)

- **03 · P3-E.1** [BTS visual แบบเลือกใช้และชุดตรวจ](creative/bts_unified_demo/README.md) · [กาชา Tea จาก main 864b246](creative/stage_onescene_demo/tea_room_demo/assets/thai_kettle.glb) ใช้ทดสอบภายในเท่านั้น รอตรวจสิทธิ์

### เสียงและนักพากย์ (Audio & Voice Bank)
| รายการ | ตำแหน่งใน Repo / GitHub | สถานะและวิธีใช้ต่อ |
| :--- | :--- | :--- |
| **Studio Unified Foley · E.3** | [คู่มือและผลตรวจ](docs/p3_unified/audio/E3.md) | 14 ประเภท dry 48 kHz เปิดเฉพาะงานผ่าน unified_audio.render รอ 00 ฟัง |
| **คลัง Signature “ถ้าเกิดว่า…” (เลือก B)** | [production/audio/signature/](production/audio/signature/README.md) (`signature.py`, `r03.json`) | **เจ้าของเลือก B สำหรับ Pilot H02** · ใช้ `manual_audio` ของ Studio เลือกใช้รายคิวได้โดยไม่เรียก TTS ใหม่ (รอฟังมือถือ + สิทธิ์เชิงพาณิชย์) |
| **ไฟล์เสียงอ้างอิงจริง (P1-D B & R03)** | [`wit/p1/pilot @ 64bc181` · `Signature-R03.wav`](https://github.com/tjiravallop/What-if-Thailand/blob/64bc181/production/pilots/hospital_queue/reference/Signature-R03.wav) (ในโฟลเดอร์ `reference/` บนสาขา `wit/p1/pilot`) | ตรวจ SHA ตรง 5/5 ใน `wit/p2/integration @ 6a075ab` แล้ว (ไม่รวม binary WAV เข้าสาขา CI หลัก) |
| **ระบบ Gemini TTS (Charon B+C)** | [wit-production/scripts/tts.py](.agents/skills/wit-production/references/tts.md) · [voice_profile_v2.json](production/audio/narrative_v2/voice_profile_v2.json) | เอนจินเสียงหลักยุคปัจจุบัน รองรับ `lines` หลายคิว + SHA256 cache + แก้เสียงไม่เรนเดอร์ภาพใหม่ |
| **ทะเบียน Casting 01–02** | [MASTER_PROJECT_BIBLE.md](MASTER_PROJECT_BIBLE.md) (หัวข้อ Casting 01–02) | ผ่านแล้ว: ชายสูงวัย 3, หญิงสูงวัย 3, เด็กชาย 2 · คิว 09–12 รอเลือก · เด็กหญิงยังว่าง |
| **เสียงออฟไลน์เดิม (สำรอง/เทียบ)** | [creative/phase_05/voice_bc/](creative/phase_05/voice_bc/README.md) | B+C V2 (`MakHamTTS Paradee` + Praat) เก็บไว้อ้างอิง/สำรองออฟไลน์ |

### ตัวละคร ฉาก และเอนจิน 2.5D (Visual & Engine Bank)
| รายการ | ตำแหน่งใน Repo | การใช้งาน |
| :--- | :--- | :--- |
| **P3-D · BTS Visual Integration** | [เดโมและภาพเทียบ](creative/bts_visual_demo/README.md) · [Material Bindings](creative/bts_visual_demo/BINDINGS.md) | P3-C.1 บน Stage จริง ใช้ภายใน รอ 00 ตรวจภาพและสิทธิ์ |
| **BTS 2.5D P3-B · ผ่าน Architecture Review** | [Demo + Material Contract](creative/bts_25d_demo/README.md) · [P3-A Material Library](creative/environments/stage_25d_art/p3/MATERIAL_LIBRARY.json) | ภายในรถ ประตู และชานชาลา 1 หน่วย = 1 ม. เก็บสีทดลองเป็นภาพก่อนติดตั้ง P3-C |
| **Stage 2.5D (HD-2D)** | [docs/STAGE_25D_SPEC.md](docs/STAGE_25D_SPEC.md) · [creative/stage_motion_demo/](creative/stage_motion_demo/README.md) | Three.js + SwiftShader + world-space gait + 7 camera presets (`"mode": "stage_25d"`) |
| **Rig P9 & คลังตัวละคร F3** | [creative/pose_rig/](creative/pose_rig/README.md) · [creative/phase_05/cast_f3/](creative/phase_05/cast_f3/README.md) | P9 เชื่อมครบ 50 ชุด × 90 หัว × 9 สีหน้า + ซอมบี้ `Z01–Z30` |
| **คลังฉาก T14–T48 & Props 166 ชิ้น** | [HANDOFF_INDEX.json](creative/environments/handoff/HANDOFF_INDEX.json) · [props manifest](creative/environments/handoff/props_library/manifest.json) | 35 ฉาก TRUE F3 + 166 พร็อพพื้นใส (เช็กของเดิมก่อนเจนใหม่เสมอ) |
| **ฉาก 2.5D Corridor (H01 Audit)** | [creative/environments/stage_25d_art/](creative/environments/stage_25d_art/README.md) | สเปกและการจัดฉากทางเดิน 2.5D + ข้อจำกัดช็อตใกล้ |
| **P3-A · BTS 2.5D (ผ่าน Architecture Review)** | [แบบและภาพเทียบ](creative/environments/stage_25d_art/p3/README.md) · [ทะเบียน ID](creative/environments/stage_25d_art/p3/ASSET_AUDIT.json) | ตู้ ประตู และชาน E4/E5 · Prompt V2 A–J · ยังไม่ใช่ preset ที่เปิดใช้ได้ |
| **P3-C · BTS materials** | [Manifest](creative/environments/stage_25d_art/p3c/MATERIAL_MANIFEST.json) · [คู่มือ](creative/environments/stage_25d_art/p3c/HANDOFF_03.md) | 12 ID / 13 PNG รอตรวจภาพและสิทธิ์ |
| **P2-I ซ้อมตัดต่อ 12 วิ** | [ชุดทดสอบและแหล่งไฟล์](.agents/skills/wit-production/references/run.md#p2-i) | EP002 R03 SH19–21 เปลี่ยนเสียงพยาบาลด้วยไฟล์เดิม เก็บสื่อแยกจาก Git |
| **แผนที่สาขาและ P2 CI** | [docs/P2_NEXT.md](docs/P2_NEXT.md) · [tools/ci/README.md](tools/ci/README.md) | คิว P2-I และคำสั่งรัน CI (`tools/ci/run_ci.py`) |
| **เกณฑ์คู่แข่ง 2D/2.5D ล้านวิว (FB & YT)** | [REF_002 Benchmark](docs/references/REF_002_THAI_2D_MILLION_BENCHMARK.md) · [คลังเรฟ](docs/references/README.md) | 11 FB Reels + 10 YT รวมคลิปยาวและรายการที่ตรวจเฉพาะปก/ยอด (โครงบีต 2 นาที, HUD, Prop Insert, Safe Area ซับ, สูตรปก) สำหรับ EP001 2.5D |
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
