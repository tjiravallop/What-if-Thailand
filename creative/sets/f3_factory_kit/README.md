# TRUE F3 3D Samut Prakan Factory & Turnstile Gate Kit (`f3_factory_kit`)

คลังชิ้นส่วนกลาง 3D สไตล์ **TRUE F3** สำหรับฉากโรงงานอุตสาหกรรมไทยและประตูกั้นแตะบัตรกะดึก อ้างอิงพาเลตและแสงจากคลังต้นฉบับ `T47` / `T48` (`Samut Prakan Factory F01`) ใช้ซ้ำได้ทั้ง **EP002 (`S48–S53`)** และ **EP003 (`S01+` ฉากประตูโรงงานล็อกโซ่)**

## ชิ้นส่วนใน [`f3_factory_kit.js`](f3_factory_kit.js)
- `createWorld(canvas, opts)` — Three.js renderer + Procedural PMREM IBL โทนโรงงานอุ่น-เย็น (ออฟไลน์ 100%, ACES Filmic, Soft Shadows) + `setMood('night_shift_2230' | 'alarm_2245')`
- `createMaterials()` — พาเลตและ Procedural Canvas Texture ตรง `T47/T48`: พื้นอีพ็อกซี่ทางเดินเขียวตัดเส้นเหลือง, ผนังเมทัลชีทลอน, ประตูม้วนเหล็ก, แถบเตือนเหลือง-ดำ, รั้วตาข่ายเหล็ก, สแตนเลสปัดเงา และแผงเครื่องจักร CNC
- `buildFactoryHall(parent, mats, opts)` — โถงโรงงานเต็มรูป โครงหลังคาเหล็กถัก (Roof Trusses), โคมไฟไฮเบย์พร้อมกรวยแสงสีส้มทอง, รางสายไฟ และประตูม้วนโรงงานขนาดใหญ่ (`ประตูโรงงาน 2`)
- `buildProductionLine(parent, mats, opts)` — แถวเครื่องจักร CNC, สายพาน, รั้วตาข่ายนิรภัย, ขอบพื้นเหลือง-ดำ และไฟสัญญาณ Tower Light 3 ชั้น
- `buildTurnstileGate(parent, mats, opts)` — ช่องกั้นสามขาสแตนเลส + หัวอ่านบัตร RFID (สลับสถานะไฟและจอได้ผ่าน `setScanState(lane, 'idle' | 'fail' | 'ok')`), ป้าย `ทางเข้าฝ่ายผลิต • แตะบัตรเข้ากะ`, นาฬิกาดิจิทัล `22:30`, ป้อม รปภ. และพร็อพบัตรพนักงานสายเทปเหลือง 3D
- `buildFactoryBreakTable(parent, mats, opts)` — โต๊ะสแตนเลสโรงงานพร้อมมือถือสีอ่อนหน้าจอแชต `กลุ่มกะดึก: ใครล็อกประตูโรงงาน?`, ถุงข้าวกล่องไทย และแก้วกาแฟเย็น/กระป๋องกาแฟ
- `createRigFStandee(scene, pairKey, realHeightM, opts)` — Auto-Calibrated Rig F (วัดพิกเซลจริง รองเท้าแตะ `y=0`, รองรับสายบัตรเทปเหลือง G03, สายบัตรพนักงาน และโหมดเงาวิ่ง `silhouette: true`)
