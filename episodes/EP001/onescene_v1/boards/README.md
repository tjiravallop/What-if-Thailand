# EP001 V5.1 • ภาพตรวจรายช็อต

[Explainer Video 4.0.0](../../../../.agents/skills/wit-production/references/explainer.md) • lab.py explainer, readcheck, trial --insert และ --studio-light สำหรับทดลองแยก

สำหรับตรวจภายในเท่านั้น อนุมัติให้ทำรอบตรวจการเคลื่อนไหว ใช้ช็อตลิสต์ 47b18b5 เป็นฐาน ภาพสีเขียว 6 ช็อตมาจาก Rough Cut ต้นทาง ภาพสีส้ม 43 ช็อตจัดใหม่ด้วย Three.js และ P9 ใช้ภาพนิ่งตรวจการจัดเฟรม แยกจากการตรวจการเคลื่อนไหวและเสียงด้านล่าง

## Reproduce

Set WORK to a parent containing the following project inputs.

- scratch/f checkout at 3445461 with creative/pose_rig/output built using node build.mjs in creative/pose_rig.
- input/episodes/EP001/art_production from 9f4f617.
- input/episodes/EP001/onescene_v1/production/motion from 51a818e. The sampler validates the selected frame range. Camera, hand targets, expressions and body poses for this review are hand staged in stage.js and grip.js.
- input/orig.mp4 is the OneScene rough cut with SHA-256 24a709a19e9381a387ac1c929535c142107bb4890a1ffcb6f5956b3109c73c9a.

Use Python 3.12, Pillow, Playwright, Chromium with WebGL2, FFmpeg, Noto Sans Thai, DejaVu Sans and ReportLab. Run from this directory.

    python stills.py all
    python sheets.py

To review a subset, pass space-separated shot numbers. Generate S03 before S22 and S23, and S29 before S27. Frames are 540×960 stills under WORK/previews. Contact sheets use shot number and zero-based global frame. MM:SS.FF is timecode at 24 fps. Deliverables are under WORK/shared/downloads/EP001_Hands.

## จุดตรวจ

- S01–S03 ดูแกนราว มือคว้าแขน และจังหวะเฉลยว่าเป็นคลิปมือถือ
- S06–S08 กับ S15–S18 รถและร้านเป็นโมเดลสำหรับจัดฉาก ยังต้องเก็บทรงรถ ประตู และจุดจับ
- S22–S25 กับ S27–S40 ตรวจความชัดของป้าย ทิศอ่านผัง มือถือ นิ้ว และลำโพง
- S41–S44 ตรวจแกนสายตาก่อนเข้าช็อตเดิม S45
- คงข้อจำกัดสิทธิ์เดิม internalOnly และรออนุมัติภาพก่อนทำภาพเคลื่อนไหว

## Hand review

The review poses use projected elbow and wrist targets. The palm follows the forearm. Devices and fingers use separate drawing layers. S20 now uses the stair kit with a rail at the supporting hand. For optional comparisons, place the previous review PNGs (S01.png through S49.png) in WORK/beforeHands before running sheets.py. The PDF includes the comparison pages when those inputs exist. These are single-frame checks only.

## Motion Pass 04 • ตรวจภายใน

Use the board inputs above, NumPy and the motion and expression libraries in WORK/input/creative/library from 8cd2269 and 3ee4ab8. Terrain is read from Git object ba19f6cd8a1ffb466824b275fde8d96dbcafd986 in this checkout. Keep the original 2.5D cut available for S19, S21, S45–46 and S48–49. The sampler uses the approved shot lengths. Generated frames and media stay outside Git.

    python stills.py motion
    python guide.py
    python assemble.py

For the opening revision, start with verified copies of the Pass 03 clips, sidecars and effects.wav under WORK/motion_pass04. Run `python stills.py motion 1 6 7 8` followed by `python assemble.py`. The first 24 frames use the actual Asok handrail anchor. Keep S06–08 together to preserve hand ownership and the bus position through boarding and the tilt up to the train. Review these actions in the motion export because the static boards lack the animated layers.

A full run replaces all segments in WORK/motion_pass04. For partial runs, include any derived shots when changing the parent. For example, run `python stills.py motion 13 1 2 14 47` when revising the grab and the group. For the feed, use `python stills.py motion 3 22 23 29 27`. The renderer schedules parents first. Never assemble while another process is changing clips.

The assembler checks each MP4 against its JSON sidecar, inherited shots and source hashes. It runs [wit-motion-continuity](../../../../.agents/skills/wit-motion-continuity/SKILL.md) before and after encoding and only replaces WORK/shared/downloads/EP001_V51_MotionPass04_Guide.mp4 after validation. Stills are for composition only. Use the decoded movie for continuity, replay and timing.

- S01 uses the terrain solver before cutting to the approach in S13. S02 reuses the grip at F684–695. S12 changes from the witness to the pickup at F624. S14 places G03, G02 and G01 from left to right. S47 repeats F736–742 and holds the last frame for 41 more frames.
- S03, S09–11 and S13 use 05/Z05. S29, S30 and S32 use 05/05A. S22–23 and S27 use frames from the corresponding clips. S15 and S18 use simulated crowd lanes. S25 moves the pass with the hand.
- This internal cut uses a synthesized ambience and effects guide from the motion events. It contains no final narration, dialogue or PA. No paid call is involved. Check the Google TTS cache, voice timing and rights before mastering.
- Review the S06 handoff, S17 door occlusion, S20 turn and S41–43 queue at speed. The inherited S45–46 badge close-ups still differ in sharpness. S48–49 retain the original restrained turn. Requires visual and listening sign-off before release.

## Production lab (optional, internal, EP001 V5.1 only)

Use the same WORK, prepared inputs and Python/Chromium/FFmpeg environment as Pass04.
Output goes to $WORK/production_lab. Use a separate WORK per machine. Run from boards.

    python test_lab.py
    python lab.py plan
    python lab.py audit
    python lab.py probe --lod --minute 1140
    python lab.py trial --shots 41 42 --lod --minute 1140 --workers 2
    python lab.py preview
    python lab.py review

plan joins script, art and motion by shot and verifies half-open frame ranges.
film.json references the approved opening shots, not approval of new renders.
Provide --voice DIR with TAKE_ID.wav and optional --groups JSON mapping take IDs to
arrays of phrases preserving the script. timing.json estimates boundaries from
text length and 10 ms energy windows. Check the longest pause before บางจาก at
2064 and คุณ at 3132 by ear. S48 also tests silence at 3120–3131. Missing,
silent and overflowing takes need attention. No transcription, paid calls or
narration mix. The draft audio contains effects only.

audit samples projected limbs, face overlap and the skewer handoff. Review flagged
ranges in motion. It cannot prove 3D contact or catch all occlusions. Check coverage
for excluded inserts and locked footage. review runs continuity checks on the
actual Pass04 export (override --video). preview extracts hook/contact/reveal
from that export. For fresh cuts use trial with consecutive --shots e.g. 1 2 3 4 5,
10 through 14, or 45 through 49. Inspect transitions before full render.

render defaults to all shots. Repeat identical flags for plan, render and assemble.
Local workers draw batches from a queue, sources before inserts. To split across
two hosts append --nodes 2 --node 0 or --nodes 2 --node 1 to render on identical
inputs. Copy each node's new MP4/JSON pairs into a clean coordinator production_lab/clips
then run plan and assemble there. No remote launch or credential transfer.
Use identical browser builds and WIT_GPU settings per cache. Changes to shared
art/code invalidate broadly. Voice changes only update timing. assemble refuses
stale clips and checks lab-review.mp4. One invocation per WORK at a time.

WIT_GPU=1 requests acceleration. Confirm probe.json device first. VP8 timing
measures encoding pre-rendered S41 frames, not complete H.264 export.
--minute is minutes since midnight, an experimental evening tint on newly
drawn frames only. --lod changes distant grey extras at 4/6 world units.
Inspect cuts against locked footage before adopting either option.

## Live Preview • ตรวจภาพ EP001 แบบไม่มีเสียง

ใช้ WORK และ dependencies ชุดเดียวกับ Motion Pass 04 รวมถึง Chromium, FFmpeg, Git object ของ Terrain และไฟล์ต้นฉบับตาม SHA ข้างต้น จากโฟลเดอร์นี้รัน

    python lab.py live

รอข้อความ EP001 live แล้วเปิด URL ที่พิมพ์ออกมา ใช้พารามิเตอร์ `?f=244` สำหรับเปิดที่เฟรมส่งไม้ หยุดด้วย Ctrl+C รันใหม่เมื่อแก้ฉากหรือ Rig แล้วรีเฟรชหน้าเว็บ ใช้โปรเซสเดียวต่อ WORK และอย่าเปลี่ยนไฟล์กลางคัน

- เวลาบนจอเป็น MM:SS.FF ที่ 24 fps เฟรมเริ่มที่ 0 ปุ่ม −1/+1 หรือปุ่มลูกศรขยับทีละเฟรม กด วนช็อต เพื่อกลับต้นช็อตเมื่อเล่นจบ ความเร็วเป็นเป้าหมาย หากโหลดไม่ทันจะเล่นช้าลงโดยไม่ข้ามเฟรม ใช้ไฟล์เรนเดอร์สำหรับตัดสินความเร็วและเสียงจริง
- ค่าเริ่มต้นเปิดเฉพาะ 127.0.0.1 ใช้ SSH tunnel เมื่ออยู่บน VM ไม่มีระบบล็อกอินในตัว สงวน WIT_CLOUD_PREVIEW=1 สำหรับพอร์ต 3000 หลังระบบ Cloud Preview ส่วนตัวที่ต้องยืนยันตัวตนเท่านั้น ห้ามเปิดพอร์ตสาธารณะ
- WORK/production_lab/variant-live แยกจาก clips ปกติและ motion_pass04 สร้างเฉพาะ S01/02/03/13/14/29/47 ตาม visualKey และ SHA เมื่อจำเป็น อาจใช้เวลาหลายนาทีในการเริ่มครั้งแรก เตรียมแคชก่อนเปิดผ่านบริการที่มีเวลารอจำกัด
- วาดด้วย movieFrame และ Rig F เดิม อ่าน S01 F24–35, S02 และ S47 จากคลิปตัดต่อ ตรวจโทรศัพท์ S22/23/27 จาก S03 และ S29 อ่าน S19/21/45/46/48/49 จาก orig.mp4 ตามขอบเขตที่ล็อก ภาพพรีวิวเป็น JPEG อาจต่างจากภาพบีบอัดในวิดีโอสุดท้าย
- ทดสอบด้วย `python test_live.py http://127.0.0.1:PORT/` แทน PORT ด้วยพอร์ตที่เปิดจริง ตรวจจุดตัด S12, ภาพค้าง S47, หัวท้ายครบ 49 ช็อต, การลากเร็ว กดเล่น หยุด เลื่อนเฟรม และวนช็อตบน Chromium สามขนาดจอ เก็บภาพทดสอบที่ /tmp/ep001-*.png

คำสั่ง `python lab.py preview` ยังใช้แยกช่วง MP4 ตามเดิม

## EP001 Rig F • ตรวจรุ่นก่อนใช้งาน

จาก root รัน `python .agents/skills/wit-handoff/preflight.py --ep001` โดยตั้ง WORK ก่อน เรียก rig_guard.py เพื่อตรวจ SHA-256 ของ F3Rig และ F3Wardrobe จาก build 3445461, hands.js, motion.js และ angle.js ที่มี layeredArms ตามฐาน 22b777e เมื่อพบความต่างให้ตรวจ checkout และ build ห้ามสร้างค่าอ้างอิงใหม่จากไฟล์ที่ไม่ผ่าน

การวาด motion จริงตรวจว่า actor ใน cast ผ่าน P9.drawPart แต่ละรอบ ส่วน audit แบบ dry ตรวจท่าตามเดิม บันทึก rigF ใน JSON ข้างคลิปที่ผลิตใหม่ ค่า rigF ระบุชุดเครื่องมือที่ใช้ ไม่รับรองว่าทุกรายละเอียดเป็น Rig เช่น มือวาดแยก ภาพแทรก และฉากไม่มีคน S19/21/45/46/48/49 ใช้ lockedOriginal ตาม SHA ของ orig.mp4 แทน

แคชเก่าที่ไม่มีหลักฐานยังเปิดตรวจย้อนหลังได้ เก็บต้นฉบับไว้เสมอ การประกอบใหม่ต้องใช้คลิปที่มีหลักฐานใน WORK แยก ห้ามเติมตราย้อนหลัง ข้อนี้ใช้แทนคำแนะนำเดิมที่ให้คัดลอกคลิปรุ่นก่อนมาประกอบโดยตรง

### ตรวจ Rig ใน Live Preview

เซิร์ฟเวอร์ส่ง X-Rig-Check พร้อม JPEG ของเฟรมเดียวกัน ตรวจ pose ก่อนวาด P9 บน canvas หลักหลังปรับ IK และ grip โดยใช้ inspectPose และ inspectFrame เดิม นับแขนและขาของตัวละครคู่เสื้อผ้าเดียวกันครั้งเดียวต่อเฟรม ป้องกันการนับซ้ำเมื่อวาดสีหน้าซ้อน ตรวจระยะเอื้อม มุมศอก ใบหน้าซ้อนและจังหวะส่งไม้ตามเงื่อนไขเดิม

จำนวนข้อต่อเป็นขอบเขตที่ระบบวัดได้ ไม่ครอบคลุมภาพนิ่งในฉาก มือวาดแยกหรือภาพจากคลิป การไม่พบคำเตือนไม่รับรองสัดส่วนตามสายตาหรือความต่อเนื่องข้ามเฟรม ให้ยึดผลรีวิวจากเจมส์เสมอ
