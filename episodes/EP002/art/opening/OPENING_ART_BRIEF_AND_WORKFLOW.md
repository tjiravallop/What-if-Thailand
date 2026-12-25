# EP002 SH01 Opening Hero Background — ตัวเลือก 3 แบบ + Prompt & Workflow

- **Branch**: `wit/ep002/opening-art` | **Base**: `work @ be2ee04`
- **ขอบเขต**: `episodes/EP002/art/opening/` (ไม่แก้ Engine, ไม่แก้ Timeline, ไม่เปิด VM, ไม่ใช้งบเพิ่ม)
- **สถานะ**: **รอเจ้าของเลือก 1 จาก 3 ตัวเลือก** ก่อนส่ง 03 มูฟนำไปประกอบใน `SC01_SH01` (ทดแทน `T19` ที่ประกอบรถด้วยโค้ด)

---

## 1. ผลตรวจคลังเดิม (`creative/environments/handoff/`)
- ตรวจครบทุกฉากใน `HANDOFF_INDEX.json` (`T14`–`T24`, `T34`) แล้ว: ทุกฉากเป็น **Clean Plate ถนน/ชานชาลาว่างเปล่า** ไม่มีฉากรถติดกรุงเทพฯ แบบสำเร็จทั้งภาพ (Baked Traffic Hero BG) ในสไตล์ F3 เลย
- `T19` เดิมมีราวสะพานลอยและบันไดบังหน้ากล้องส่วนล่าง และเมื่อนำรถแยกชิ้นมาวางด้วยโค้ดเกิดปัญหาสัดส่วน/การซ้อนทับ จึงต้องใช้ฉากสำเร็จทั้งภาพขนาด **`1600×1920`** แทน

---

## 2. เปรียบเทียบ 3 ตัวเลือกสำหรับเจ้าของเลือก

ดูภาพเทียบทั้ง Master Plate `1600×1920` (กรอบเขียว = `1080×1920` Center Crop, กรอบฟ้า = โซน Opening Typography) และภาพครอปจริง `1080×1920` ได้ใน **[opening_options_review.jpg](opening_options_review.jpg)**

| ตัวเลือก | ไฟล์ Master Plate (`1600×1920`) | จุดเด่น / อารมณ์ภาพ | เหมาะกับ |
|---|---|---|---|
| **Option A** | `opening_opt_a_1600x1920.png` | Skyline ตึกสูงแน่นตามภาพอ้างอิง 1 + ราง BTS ข้ามกลาง + ท้องฟ้าด้านบนเปิดกว้างและสะอาดที่สุด | ถ้าต้องการให้ **Opening Typography เด่นและมีพื้นที่หายใจสูงสุด** พร้อมบรรยากาศสุขุมวิท/สาทร 17:55 น. |
| **Option B** | `opening_opt_b_1600x1920.png` | โทนพลบค่ำเข้มดราม่าตามภาพอ้างอิง 5 + ทะเลไฟเบรกแดงฝั่งซ้ายตัดไฟหน้าขาวฝั่งขวาแรงที่สุด + ราง BTS โค้งเข้าชุด `T19` + มีตุ๊กตุ๊ก | ถ้าต้องการ **อารมณ์ดราม่า/คอนทราสต์จัด** ให้ฟอนต์เปิดเรื่องสีขาว-ทองเด้งตัดท้องฟ้าเข้ม + ไฟเบรกแดงชัดสุดบนมือถือ |
| **Option C** | `opening_opt_c_1600x1920.png` | เมฆส้มทองตัดฟ้าอมเขียวเข้าชุด `T19` / `Sky_BKK_RainyDusk_1751` ที่สุด + ราง BTS โค้ง + รถเมล์ไทยครีมแดง/ส้มชัด | ถ้าต้องการ **ความต่อเนื่องโทนสีเย็น 17:55 น. ตรงกับช็อต `T25` / `T30` ถัดไปมากที่สุด** |

### ผลตรวจ Compliance & Spec ของทั้ง 3 ตัวเลือก
- **ขนาด & สัดส่วน**: ทุกไฟล์เป็น **`1600×1920` PNG** ปรับขนาดตามสัดส่วนจริง 1:1 (ไม่ยืดภาพ) จัดเกาะกลางถนนและจุดรวมสายตาไว้กึ่งกลาง (`x = 800, y ≈ 940`) เพื่อให้สวยครบทั้งสองฝั่งถนนใน **Center Crop `1080×1920` (`x: 260..1340`)**
- **ทิศทางรถไทยถูกต้อง 100%**: ซ้าย = ท้ายรถ + ไฟเบรกแดง / ขวา = หน้ารถ + ไฟหน้าขาว / เกาะกลางแคบมีพุ่มไม้เขียว / ไม่มีราวสะพานบัง / รถไม่ทับกันไม่ผิดรูป
- **ประเภทรถไทยครบ**: รถเมล์ไทย (ส้ม/ครีมแดง), แท็กซี่เขียวเหลือง, แท็กซี่ชมพู, รถเก๋ง, กระบะ/กระบะคอก, รถตู้, มอเตอร์ไซค์
- **ปลอดข้อความ/แบรนด์/ลายน้ำ**: รีทัชเก็บวงกลมบนยอดตึก (`Option A`) และป้ายไฟหลังคาแท็กซี่ที่มีอักษร AI (`Option B`) + ตราหน้ารถให้เกลี้ยงเรียบร้อย, ป้ายทะเบียนเปล่าทุกคัน, ไม่มีลายน้ำจากภาพอ้างอิง

---

## 3. แนวทางให้ 03 มูฟนำไปประกอบ (`SC01_SH01`)
- **Slow Push-in**: ใช้ Master Plate `1600×1920` หรือชุด **Parallax Layers แยกชั้น** ของตัวเลือกที่เจ้าของเลือก ซูมช้าจาก scale `1.00 → 1.12` (0–4 วิ) มุ่งเข้าจุดรวมสายตา `[800, 940]` (overscan ซ้าย–ขวา `260 px` ต่อข้าง รองรับ pan/push-in ไม่หลุดขอบ)
- **ชุดไฟล์แยก Layer สำหรับทำ 2.5D Parallax** (`episodes/EP002/art/opening/layers/`):
  - เก็บครบทั้ง **Option A** (4 ชั้น + `background_2k`), **Option B** (5 ชั้น แยกราง BTS+ขบวนรถ), และ **Option C** (5 ชั้น แยกราง BTS+ขบวนรถ)
  - ไฟล์ PNG แยกชั้นเป็นแบบครอปพอดีขอบ (tight-crop บนฐาน `1000×1200`) จึงคำนวณพิกัด `(x, y, w, h)` ทั้งในสเกล `1000×1200` และ `1600×1920` พร้อม `zIndex` และค่าความเร็ว Parallax ไว้ใน **[layers/layers_manifest.json](layers/layers_manifest.json)** และตรวจภาพซ้อนเทียบต้นฉบับแล้วใน **[layers/layers_verification_review.jpg](layers/layers_verification_review.jpg)** (MAE `6.7–8.1`)
  - **ข้อควรระวังสำหรับ 03 มูฟ**: ล็อกอัตราขยายของชั้นถนน (`empty_road`) กับชั้นรถติด (`foreground_traffic`) ให้ใกล้กัน (`1.13` vs `1.14`) เพื่อไม่ให้ล้อรถลื่นไถลออกจากเลน ส่วนชั้นท้องฟ้า (`1.03`), ตึกกลาง (`1.07`) และราง BTS (`1.10`) แยกมิติได้ชัด (สำหรับมาสเตอร์ 1080p แนะนำอัปสเกล 2× เฉพาะตัวเลือกที่เจ้าของเคาะ)
- **Brake-Light Overlay**: ซ้อน [brake_light_glow_overlay.svg](brake_light_glow_overlay.svg) (`1600×1920`) ด้วยโหมด `screen` ความทึบ `0.30–0.50` หายใจช้าๆ `~0.4 Hz` (ห้าม flicker เกิน `3 Hz`)
- **Opening Typography Safe Zone**: วางในกรอบฟ้า `x: 120..888, y: 288..660` (เทียบเท่า `x: 380..1220` บน plate `1600×1920`)

---

## 4. Prompt & Workflow สำรอง (สำหรับเจ้าของเจนปรับแก้เพิ่มในเครื่องมือท้องถิ่น / ComfyUI / Asset Factory)

> ใช้เมื่อเจ้าของต้องการรีเจนเพิ่มเติมด้วยเครื่องมือที่มีเอง (ไม่เปิด VM เอง, ใช้คู่กับสไตล์ `creative/environments/f3_reference/preset.json`)

### Positive Prompt (F3 Signal Puppet Lock)
```text
TRUE F3 Signal Puppet 2D cel-shaded graphic illustration background, precise dark navy ink outlines (#141724), angular planar urban architecture, clean two-tone flat cel shadow planes, matching EP002 T19 linework. Unobstructed high-angle view from an overpass looking straight down a massive multi-lane Bangkok boulevard at Friday 17:55 rush hour sunset — NO overpass railing, NO stairs, NO foreground barrier. Symmetrical central one-point perspective with a narrow concrete planted median strip running dead-center vertically to the central vanishing point (NO canal). Dense bumper-to-bumper Thai gridlock cleanly aligned in lanes with zero overlapping or warped vehicles: ENTIRE LEFT side shows ONLY vehicle rears with vivid glowing crimson-red brake lights (#F15635 / #FF2A2A) stretching to the horizon; ENTIRE RIGHT side shows ONLY vehicle fronts with crisp white headlights stretching to the horizon. Authentic Bangkok traffic inside the central 9:16 vertical crop: Thai cream-red and orange city buses, green-and-yellow taxis, hot-pink taxis, sedans, pickup trucks with cargo cages, white commuter vans, motorcycles weaving cleanly between lanes. Flanking Bangkok skyscrapers, tropical street trees, Thai power poles/cables, elevated BTS skytrain viaduct in mid-distance. Golden-amber orange sunset sky (#FFAE4A) transitioning to deep teal-blue (#15243C / #275067) with clean open sky in upper 30% reserved for Opening Typography. Blank yellow and white license plates, blank billboards, clean graphic surfaces.
```

### Negative Prompt
```text
text, Thai glyphs, letters, digits, taxi roof text, logos, brand emblems, car badges, watermarks, The Momentum logo, pedestrian bridge railing, handrail, stairs, center lamppost blocking camera, wide canal, wrong-way cars, overlapping cars, warped wheels, melted vehicles, photorealism, 3D render, glossy CGI, soft painterly blur, grain, paper texture, lens flare overload
```

### Workflow แนะนำ (Local ComfyUI / SDXL Asset Factory — `production/asset_factory/`)
1. **Base Model**: SDXL Base 1.0 (หรือ HiDream-O1-Image Dev FP8 ตาม `F3_ASSET_FACTORY.md`)
2. **References**:
   - **IP-Adapter Plus (Style, weight `0.65`)**: `creative/environments/handoff/T19/far.png` (ล็อกลายเส้น F3 + โทนสีเย็น)
   - **ControlNet Depth / MLSD (Composition, weight `0.75`)**: `photo-3.jpg` (ล็อกถนน 2 ฝั่ง + เกาะกลางแคบตรงกลาง)
   - **Color/Mood Ref (`0.35`)**: `photo-1.jpg` (Skyline) หรือ `photo-5.jpg` (ไฟท้ายแดงดราม่า)
3. **Resolution & Framing**: เจนอัตราส่วน **`3:4` (`896×1152` หรือ `1200×1600`)** → Upscale ตามสัดส่วนจริงให้กว้าง `1600 px` (`1600×2133`) → ครอปแนวตั้งแบบไม่ยืดภาพเป็น **`1600×1920`** (ตัดขอบรถด้านล่างที่ขาดครึ่งออก เก็บท้องฟ้าด้านบนไว้สำหรับ Typography)
4. **QC ก่อนส่ง 03**: ตรวจ Center Crop `x: 260..1340` (`1080×1920`), ตรวจทิศทางรถซ้ายท้ายแดง/ขวาหน้าขาว, ลบอักษร/โลโก้บนป้ายหลังคาแท็กซี่และยอดตึกให้เป็นศูนย์
