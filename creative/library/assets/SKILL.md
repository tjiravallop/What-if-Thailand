---
name: wit-universal-assets
description: ค้นหาและเลือกตัวละคร P9 ชุด ทรงผม ฉาก BTS อาคาร ร้านค้า พร็อพ GLB ภาพ วัสดุ แสง และสีเดิมสำหรับทุก EP ของ Signal Studio ก่อนเสนอสร้างใหม่
---

# เลือกของเดิมก่อนสร้าง

ทำงานจากรากโครงการ ค้นทีละคำที่แยกชนิดได้ ใช้ 5–12 ผลแรก อ่านแถวเต็มเฉพาะตัวเลือกที่เกี่ยวข้อง

```sh
python3 creative/library/assets/library.py --kind head มวยสูง
python3 creative/library/assets/library.py --kind actor W05 T05
python3 creative/library/assets/library.py --kind glb phone
python3 creative/library/assets/library.py --kind module ร้านค้า
python3 creative/library/assets/library.py --kind map panel
python3 creative/library/assets/library.py --id glb:walkie_talkie
python3 creative/library/assets/library.py --status MISSING
python3 creative/library/assets/library.py --category character --color ฟ้า --character G03
python3 creative/library/assets/library.py --event asok_bts --rights safe-internal --canonical-only
python3 creative/library/assets/library.py --top-adapt 20
python3 creative/library/assets/library.py --check-cast W05/T05 --role YUM --episode EP027
```

1. ระบุช็อต ระยะกล้อง ทิศย้อน จุดสัมผัส และสิ่งที่ต้องอ่านบนจอ ลองคำไทยและชื่ออังกฤษหรือ ID เดิม หรือกรอง Phase 2 ด้วย `--category`, `--event`, `--color`, `--character`, `--rights`, `--canonical-only` ถ้าหาไม่พบให้เอาตัวกรองออกแล้วค้นชื่อไฟล์ด้วย `file` รวมภาพเก่าและภาพ QC
2. เลือก READY ที่ตรงหน้าที่ก่อน ตรวจ `oneScene`, `use`, `size`, `anchor`, `previewKind` และหลักฐานใน `path` ทุกครั้ง เช็ก `rights` แยกจากสถานะ ทั้งชุดล็อก `internalOnly: true` ห้ามส่งไฟล์ออกภายนอกหรือสรุปว่าเผยแพร่ได้จาก OWNER_APPROVED และห้ามใช้รายการ `--rights blocked` (เช่น `T09`/`T10`) ในงานส่งออก
3. ใช้ `--id` หรือ `--canonical-of` ดู `canonicalId` และ `sameBytes` (อ้างอิง `canonical_duplicates.json` 129 กลุ่ม · ห้ามลบต้นฉบับ) และตรวจภาพผ่าน `python3 creative/library/assets/library.py --serve 8793` ที่ 127.0.0.1:8793 เลือกต้นทางตามบริบท ห้ามสร้างสำเนา binary ห้ามรวมคนละ crop หรือคนละ anchor เพียงเพราะ SHA ตรงกัน
4. คนต้องมี `actor:ชุด/หัว` ในทะเบียน และ **ต้องรัน `--check-cast <outfit/head> --role <ROLE> --episode <EP>`** ก่อนล็อกตัวละครทุกครั้งเพื่อป้องกัน ID ชนกันตาม `cast_collision_rules.json` (รวมเคส `G03 = W05/T05` ชน `YUM` ใน EP027) ดู `head` เพื่อเลือกทรงผมติดหัว ใช้ `outfit` ตรวจสีและโปรไฟล์ ห้ามเปลี่ยนหัวเพื่อแก้สีเสื้อ ห้าม tint P9 ซ้ำ G03 คือ W05/T05 และบัตรเทปเหลืองรุ่นมีรอยพับ ส่วนวิทยุเทปชมพูเป็นของ รปภ.
   - **บทเรียนและวิธีป้องกัน `INT-GAP-03` (ห้ามทำผิดซ้ำ):** ห้ามรวมลิสต์ตอน (`episodes`) ของหลายบทบาทเข้าด้วยกันแล้วนำไปเช็ก overlap ของบทบาทอื่น (เช่น เดิมรวมตอน `G03` กับ `YUM` จนรายงานผิดว่า `YUM` อยู่ `EP001` ทั้งที่ใน `cast.csv` `YUM` อยู่เฉพาะ `EP025, EP026, EP027, EP030`) · ต้องอ่าน `episodesByActor[actor_code]` แยกตามบทบาทเสมอ และแยกสถานะ `SAME_EPISODE_COLLISION` (ชนจริงในตอนเดียว เช่น `EP027`) ออกจาก `CROSS_EPISODE_RESERVATION` (จองคู่ข้ามตอน เช่น `G03@EP001` vs `YUM@EP025,26,27,30`) โดยยังคง `BLOCK` ทั้งสองกรณี · ตรวจซ้ำด้วย `python3 creative/library/assets/test_hardening.py`
5. กล้องลอดหรือเห็นด้านหลังเลือก pack, module หรือ glb ที่มีรูปทรงจริง ประกอบจากไฟล์เดิม คง pivot ล่างกลางของ GLB แปลง anchor จาก local หลังอัปเดต transform ตรวจการบังและเงา ภาพแบนใช้เป็นเรฟหรือ decal บน solid ตามสิทธิ์เท่านั้น ตรวจ `map` ตาม kitId + part + assetId ตรวจ UV และ alpha กับสัญญา P3-E
6. ถ้าใช้ได้บางส่วน ตรวจ `--top-adapt 20` (`adapt_top20.json`) และระบุ ADAPT พร้อมชิ้นตั้งต้นและงานที่ยังขาด ถ้าขาดจริงตรวจ `gap` และ `adaptFrom` ก่อนเสนอ MISSING ห้ามสร้างอัตโนมัติ หากข้ามสาขาให้ตรวจว่าพาธและ blob ในปลายทางตรงกับฐานก่อนใช้

ส่งต่อหนึ่งแถวต่อชิ้น **ช็อต | ID | พาธ | วิธีเรียก | พิกัดและหน่วย | สิทธิ์ | สถานะ | วิธีตรวจที่ยังค้าง** ถ้าข้อมูลเป็น null ให้ระบุว่าต้องวัด ห้ามเดาค่าจากภาพหรือถือว่า Mockup ผ่าน runtime
