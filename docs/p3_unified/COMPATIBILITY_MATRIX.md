# P3-D.1 · Compatibility Matrix

สถานะประเมินจากการใช้ Stage เป็นแกนตามทางเลือก A โดย KEEP คงของเดิม, REUSE ใช้ส่วนที่เข้ากันได้โดยตรง, ADAPT ต้องแปลงสัญญา, REPLACE เปลี่ยนวิธีซ้ำในเส้นทางผลิตที่เสนอ, CONFLICT ต้องตัดสินนโยบายก่อนรวม และ MISSING ยังไม่มีความสามารถในฝั่งที่ระบุ

| # | ระบบ | สถานะ | Stage / P3-D | OneScene และข้อสรุป |
|---:|---|---|---|---|
| 1 | Three.js Runtime | REUSE | vendor r160 ตรวจ SHA และ backend | อ้างไฟล์เดียวกัน WebGL2, sRGB, NoToneMapping ใช้ตัวตรวจของ Stage ร่วมกัน |
| 2 | Scene Schema | ADAPT | series, shots, frames, stage, actors | totalFrames, enclosure, beats, fx, glbProps แปลงช่วง inclusive เป็น [f0,f1+1) ตรวจช่องว่างและซ้อนก่อนส่ง |
| 3 | Camera Rig | ADAPT | tracking, dolly, OTS, closeup, orbit, FPS, 3PS และ keys | push, peek, handheld_pov, dolly_zoom, crane_drop คืน eye/tgt/fov/rollDeg ผ่านตัวแปลง target/fovY และ clearance เดิม objectLockTrack มีใน library แต่ไม่มีทางเลือกตรงใน dispatcher |
| 4 | P9 Character Binding | REUSE | F3Rig, F3Wardrobe, P9.pose/drawPart/draw | P9.draw เรียกของจริง ใช้ bundle เดิมและตรวจ catalog ก่อน init |
| 5 | 8-angle Selection | KEEP | bearing จาก atan2(dx,dz) ปัดทุก 45° ตรวจระยะศูนย์และการข้ามมุม BTS | สูตรปัดเหมือนกัน แต่ปรับระนาบตามมุมกล้องแบบต่อเนื่องด้วย ห้ามสับสนมุมรูปกับมุม plane |
| 6 | Alpha / Depth / Occlusion | CONFLICT | P9 cutoff .001 ไม่เขียน depth, กระจก straight .14 | cutoff .42 เขียน depth และ custom depth สำหรับเงา ต้องพิสูจน์ผม กระจก ฝน และเสาทั้งสองทิศ |
| 7 | Shadow | CONFLICT | วงรีตามเท้ารับน้ำหนัก | PCFSoft และวงกลม AO รัศมี .34 ติด root ทำให้เกิดปื้นใน BTS คงเงาเท้าสำหรับ F3 |
| 8 | Character Scale | ADAPT | atlas ตัวละคร 1024 และคาลิเบรตจากท่าอ้างอิง ผูกเท้ากับระนาบ | canvas 512 วัด idle ครั้งเดียว แล้วยึดขอบล่างของภาพแต่ละเฟรม อาจกดท่าลอยตัวลงพื้น |
| 9 | World Coordinates | REUSE | เมตร Y-up y=0, +Z เมื่อ yaw=0 | ความสูงเป็นเมตร ใช้ XZ และ bearing เดียวกัน แต่ค่าตำแหน่งห้องชาและเกณฑ์ฝน z ติดลบเป็นของฉากนั้น |
| 10 | Walkable Area | KEEP | corridor bounds และขอบ BTS รวมธรณี | OneScene interpolate waypoint ได้แต่ไม่มีการจำกัดเขตเดินแบบ BTS |
| 11 | Collision | KEEP | sweep รัศมีตัวละคร สัมภาระ กล้องและประตู | dumpLayout ตรวจระยะกล้องกับกล่องที่มีชื่อบางกลุ่ม ณ เฟรมที่เลือก เกณฑ์ .25 ม. ไม่ครอบคลุมเส้นทาง |
| 12 | Interactive Doors | REUSE | panels และ drive คุม trainL/R, barrierL/R แยกกัน | pack ถนนมีเพียงทางยกระดับ BTS ใช้ controller เดิมได้เมื่อติดตั้ง world builder ต้องเรียก check แยก |
| 13 | Material / Texture / Atlas | ADAPT | 19 assets, 13 pages, 39 bindings และ SHA ต่อไฟล์ | texFrom สร้าง CanvasTexture ใหม่ เปิด mip และ wrap สองแกนพร้อมกัน ไม่มี atlas slot ใช้ btsMaps เดิม |
| 14 | GLB Loader | ADAPT | ไม่มีตัวโหลดทั่วไปใน Stage | parseGLB รองรับ mesh, hierarchy, UV, normal, index, scale และ anchor แต่สร้าง MeshToonMaterial จากสี ต้องแยก factory และจำกัดชนิด GLB |
| 15 | Physics FX | ADAPT | World Motion ผูก gait ตามระยะ | แยก seeded rain, pendulum, fracture, sparks, steam, pour จากค่าห้องชา cloth มีใน library แต่ยังไม่ได้เชื่อม scene.fx |
| 16 | Post Processing | CONFLICT | F3Scenes.applyColorPreset ครั้งเดียว | whip blur, screen-space DoF และ grade/vignette ทำงานท้ายภาพ เลือก grade เดียวและวางซับหลัง post |
| 17 | Deterministic Seek | ADAPT | frameAt ให้ PNG, QA, contacts และสถานะคำนวณล่วงหน้า | frameAt คืน PNG อย่างเดียว ต้องทดสอบข้าม worker ที่เฟรมก่อนและหลังเหตุการณ์ รวมถึงช็อตสั้น |
| 18 | SHA-256 Cache | KEEP | runtime, asset, stage, actors, ช่วงและ sidecars | hash ตรวจ seek ไม่ใช่ cache งาน คง Studio และเพิ่ม dependency เฉพาะ GLB, pack, FX ที่ใช้งาน |
| 19 | Parallel Workers | REPLACE | ProcessPoolExecutor แบ่ง shot/range และ pipe เข้า FFmpeg | เปลี่ยนวิธีแบ่ง chunk ลง PNG ในเส้นทางผลิตมาใช้ scheduler ของ Studio งด pool ซ้อน |
| 20 | Studio / Render Node | MISSING | CLI รับ episode.json เลือก stage_25d หรือ 2D | ยังไม่มี importer หรือ worker สำหรับ onescene_hd2d ต้องป้องกันการตกไป 2D |
| 21 | QA / CI | ADAPT | ป้องกัน regression ด้วย fixture, schema, QA และ contacts | เก็บ audit ฉากเพิ่มแยกตามชนิดฉาก Gate 1–2 ไม่ผ่านใน BTS และไม่มี OneScene ในชุดตรวจ Stage ปัจจุบัน |
| 22 | Audio Bridge | MISSING | Studio จัดคิวเสียงและ mix ตอน | exporter ให้ MP4 มี AAC และ WAV master ไม่มีตัวรับที่เลือก track เดียว ห้ามมาสเตอร์ซ้ำ |
| 23 | Subtitle System | CONFLICT | captions [start,stop) และ SRT หลังภาพ จำกัด 2 บรรทัดและ Safe Box | วาด Canvas ฝังลง PNG ตาม f0..f1 ใช้กรอบสัดส่วนต่างกัน ต้องเลือกผู้วาดเพียงระบบเดียว |

## หลักฐานในโค้ด

- [Studio](../../.agents/skills/wit-production/scripts/studio.py#L321), [Stage worker](../../.agents/skills/wit-production/scripts/stage_25d.js), [World Motion](../../.agents/skills/wit-production/scripts/world_motion.js#L118), [BTS clearance](../../.agents/skills/wit-production/scripts/bts_layout.js), [BTS maps](../../.agents/skills/wit-production/scripts/bts_maps.js)
- [OneScene CLI](../../.agents/skills/wit-stage-onescene/scripts/onescene.py), [runtime](../../.agents/skills/wit-stage-onescene/engine/stage_runtime.js), [binder](../../.agents/skills/wit-stage-onescene/engine/toon_3d_core.js#L318), [GLB](../../.agents/skills/wit-stage-onescene/engine/glb_loader.js), [FX](../../.agents/skills/wit-stage-onescene/engine/physics_fx.js), [post](../../.agents/skills/wit-stage-onescene/engine/hd2d_post.js#L224), [Foley](../../.agents/skills/wit-stage-onescene/engine/foley_synth.py#L245)
- [CI](../../tools/ci/run_ci.py), [ผลทดลอง](TECHNICAL_SPIKE_REPORT.md) และ [รายการวัสดุรายชิ้น](../../creative/bts_visual_demo/BINDINGS.md)
