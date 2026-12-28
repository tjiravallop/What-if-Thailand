# Master Prompt V2 • Modular F3

[ต้นฉบับ V1 เก็บเดิม](../../handoff/sources/T14-T48/BG_Master_Prompt_Rules.md) ใช้ข้อกำหนด far ของ V1 กับ A และภาพกว้าง J ส่วน B–I ส่งเฉพาะชิ้น อ้างอิงรูปทรงกับสี ห้ามคัดลอกองค์ประกอบเรฟภายนอก

เปิด prompts/{ID}.json ทีละไฟล์ แทนค่าตัวแปรใน master ใช้ negative คู่กัน ช่อง example พร้อมวางในเครื่องมือ หา ID เรฟใน ASSET_AUDIT เก็บ seed รุ่นโมเดล hash เรฟ สิทธิ์และค่า adapter กับงานจริง ใช้เรฟที่ผ่านสิทธิ์เท่านั้น T09 ใช้ตรวจภายใน ห้ามส่งออกเป็น input จนปิดสิทธิ์

- ระบบเดิมใช้ positive และ negative แยกช่อง ส่งออกตามขนาดที่ระบุด้วย crop หรือ pad ห้ามยืด
- SDXL เมื่อโหลด Style LoRA ที่ทีมตรวจแล้ว ให้เติม “f3signal, ” หน้า positive ล็อก checkpoint, seed และน้ำหนักเดียวกันในชุด I/J ทดลองเดียวก่อน น้ำหนักและขนาด inference ต้องทดสอบ
- เครื่องมือไม่มี negative ให้ต่อท้ายด้วย “Exclude …” หากไม่มี alpha ให้ทำ matte สีตัดขอบแล้วแยก mask ห้ามรับตารางหมากรุกฝัง RGB ขนาดเมตรและรอยต่อ UV ให้ยึด geometry และ QC จริง
- mood แทนด้วย preset เวลา อากาศ สถานที่ และเหตุผลของแสง ใช้ neutral กับวัสดุ ห้ามฝัง grade ของช็อต

## [A · Environment / Architecture](prompts/A.json)

**Master** Signal Studio TRUE F3 Thai graphic novel. Angular cel shapes, selective #0B1C29 ink, matte unlit surfaces, three value planes and a small accent, restrained painted wear. Bangkok details, contrast below P9. {mood}. Empty {place} looking {axis}. Level vanishing point, clear lower third, focus x280–1320, painted overscan and 2.05 m end door.

**Negative** photorealism, PBR, glossy plastic, low-poly blocks, cyan rim, neon wash, crushed blacks, letters, logos, watermark, people, baked grain, fisheye, posters, poles crossing aisle, props, clipped corners

**Variables** place, axis, mood

**Reference** T17.far / T37.far<br>
**Output** 1600×1920 RGB PNG locked plate<br>
**QC** Check centre and ±260 crops, floor continuity and door scale.

**Example**

    Signal Studio TRUE F3 Thai graphic novel. Angular cel shapes, selective #0B1C29 ink, matte unlit surfaces, three value planes and a small accent, restrained painted wear. Bangkok details, contrast below P9. Warm late sun from platform side, dry Bangkok dusk. Empty Bangkok elevated train saloon looking down the aisle. Level vanishing point, clear lower third, focus x280–1320, painted overscan and 2.05 m end door.

## [B · Seamless Surface Texture](prompts/B.json)

**Master** Signal Studio TRUE F3 Thai graphic novel. Angular cel shapes, selective #0B1C29 ink, matte unlit surfaces, three value planes and a small accent, restrained painted wear. Bangkok details, contrast below P9. {mood}. Orthographic albedo of {finish}, {span} square. Sparse brush facets. Match borders in both axes.

**Negative** photorealism, PBR, glossy plastic, low-poly blocks, cyan rim, neon wash, crushed blacks, letters, logos, watermark, people, baked grain, vanishing lines, lighting gradients, repeated stains, seams, shadows

**Variables** finish, span, mood

**Reference** T17.far floor colour<br>
**Output** 1024² RGB PNG repeat XY<br>
**QC** Half-offset, inspect 3×3 repeats and 25% mip for drift.

**Example**

    Signal Studio TRUE F3 Thai graphic novel. Angular cel shapes, selective #0B1C29 ink, matte unlit surfaces, three value planes and a small accent, restrained painted wear. Bangkok details, contrast below P9. Neutral diffuse colour study. Orthographic albedo of slate rubber fleck, one metre square. Sparse brush facets. Match borders in both axes.

## [C · Modular Architecture](prompts/C.json)

**Master** Signal Studio TRUE F3 Thai graphic novel. Angular cel shapes, selective #0B1C29 ink, matte unlit surfaces, three value planes and a small accent, restrained painted wear. Bangkok details, contrast below P9. {mood}. Front orthographic elevation of one {module}. Align joints at {pitch}. Trim in a second pass.

**Negative** photorealism, PBR, glossy plastic, low-poly blocks, cyan rim, neon wash, crushed blacks, letters, logos, watermark, people, baked grain, perspective, seams, corner shading, adjoining furniture, cast light

**Variables** module, pitch, mood

**Reference** T09.far / T17.far<br>
**Output** 2048×1024 RGB PNG mesh guide<br>
**QC** Butt three segments, compare sill and flange at both seams.

**Example**

    Signal Studio TRUE F3 Thai graphic novel. Angular cel shapes, selective #0B1C29 ink, matte unlit surfaces, three value planes and a small accent, restrained painted wear. Bangkok details, contrast below P9. Neutral diffuse colour study. Front orthographic elevation of one ivory vent fascia. Align joints at 1.2 metres. Trim in a second pass.

## [D · Independent Props](prompts/D.json)

**Master** Signal Studio TRUE F3 Thai graphic novel. Angular cel shapes, selective #0B1C29 ink, matte unlit surfaces, three value planes and a small accent, restrained painted wear. Bangkok details, contrast below P9. {mood}. Single {item}, front orthographic, clear mechanical contact at {anchor}, plain matte. Preserve holes.

**Negative** photorealism, PBR, glossy plastic, low-poly blocks, cyan rim, neon wash, crushed blacks, letters, logos, watermark, people, baked grain, hand, secondary prop, grounded shadow, floor, distortion

**Variables** item, anchor, mood

**Reference** T09.strap_01<br>
**Output** 1024² PNG + anchor metadata<br>
**QC** Trace opening at 100%, compare palm width and hanging axis.

**Example**

    Signal Studio TRUE F3 Thai graphic novel. Angular cel shapes, selective #0B1C29 ink, matte unlit surfaces, three value planes and a small accent, restrained painted wear. Bangkok details, contrast below P9. Neutral diffuse colour study. Single ochre triangular strap, front orthographic, clear mechanical contact at upper steel pin, plain matte. Preserve holes.

## [E · Foreground Occluders](prompts/E.json)

**Master** Signal Studio TRUE F3 Thai graphic novel. Angular cel shapes, selective #0B1C29 ink, matte unlit surfaces, three value planes and a small accent, restrained painted wear. Bangkok details, contrast below P9. {mood}. One {edge} entering from {side}, sharp ink silhouette with quiet inward contour. Clear middle 60 percent.

**Negative** photorealism, PBR, glossy plastic, low-poly blocks, cyan rim, neon wash, crushed blacks, letters, logos, watermark, people, baked grain, haze, blur, actor shadow, clipped joint, secondary post

**Variables** edge, side, mood

**Reference** T25.near / T42.near<br>
**Output** 1024×2048 RGBA PNG fixed shot<br>
**QC** Test both pan endpoints, 1px fringe and face reveal.

**Example**

    Signal Studio TRUE F3 Thai graphic novel. Angular cel shapes, selective #0B1C29 ink, matte unlit surfaces, three value planes and a small accent, restrained painted wear. Bangkok details, contrast below P9. Neutral diffuse colour study. One painted pillar with amber trim entering from left, sharp ink silhouette with quiet inward contour. Clear middle 60 percent.

## [F · Distant Background / Skyline](prompts/F.json)

**Master** Signal Studio TRUE F3 Thai graphic novel. Angular cel shapes, selective #0B1C29 ink, matte unlit surfaces, three value planes and a small accent, restrained painted wear. Bangkok details, contrast below P9. {mood}. Continuous thin silhouettes of {district} from {height}, softened contrast, low detail behind faces, painted margins.

**Negative** photorealism, PBR, glossy plastic, low-poly blocks, cyan rim, neon wash, crushed blacks, letters, logos, watermark, people, baked grain, glass, reflections, close cables, railing, branded towers, tiled landmarks

**Variables** district, height, mood

**Reference** Backdrop_BKK_CitySkyline_RainyDusk / T18.far<br>
**Output** 2048×1024 RGB PNG non-loop<br>
**QC** Pan to limits, check horizon through apertures and accidental repeats.

**Example**

    Signal Studio TRUE F3 Thai graphic novel. Angular cel shapes, selective #0B1C29 ink, matte unlit surfaces, three value planes and a small accent, restrained painted wear. Bangkok details, contrast below P9. Warm late sun from platform side, dry Bangkok dusk. Continuous thin silhouettes of Sukhumvit mixed roofline from elevated track level, softened contrast, low detail behind faces, painted margins.

## [G · Lighting & Atmosphere](prompts/G.json)

**Master** Signal Studio F3 mask pass. {mood}. Isolated {shape} light mask from {source}. Two stepped values, feathered outer edge on black. Grayscale only, omit ink.

**Negative** photorealism, PBR, glossy plastic, low-poly blocks, cyan rim, neon wash, crushed blacks, letters, logos, watermark, people, baked grain, geometry, flare, grain, particles, bloom, crushed edges

**Variables** shape, source, mood

**Reference** T09.far / T44.far<br>
**Output** 256² grayscale PNG white = spill<br>
**QC** Sweep opacity zero to .10, clip at sill and preserve ink.

**Example**

    Signal Studio F3 mask pass. Warm late sun from platform side, dry Bangkok dusk. Isolated trapezoidal light mask from platform opening at sunset. Two stepped values, feathered outer edge on black. Grayscale only, omit ink.

## [H · Transparent PNG Cutouts](prompts/H.json)

**Master** Signal Studio TRUE F3 Thai graphic novel. Angular cel shapes, selective #0B1C29 ink, matte unlit surfaces, three value planes and a small accent, restrained painted wear. Bangkok details, contrast below P9. {mood}. Isolate {object}. Preserve {hole}, straight alpha and transparent margins. Opaque internal facets.

**Negative** photorealism, PBR, glossy plastic, low-poly blocks, cyan rim, neon wash, crushed blacks, letters, logos, watermark, people, baked grain, checkerboard, matte halo, drop shadow, clipped outline, black fringe

**Variables** object, hole, mood

**Reference** T09.door_grab / T09.strap_03<br>
**Output** 1024² RGBA PNG straight alpha, 8px bleed<br>
**QC** Check holes and minified edges on white, ink and magenta.

**Example**

    Signal Studio TRUE F3 Thai graphic novel. Angular cel shapes, selective #0B1C29 ink, matte unlit surfaces, three value planes and a small accent, restrained painted wear. Bangkok details, contrast below P9. Neutral diffuse colour study. Isolate metal U grab. Preserve gap between handle and jamb, straight alpha and transparent margins. Opaque internal facets.

## [I · Multi-angle Asset Consistency](prompts/I.json)

**Master** Signal Studio TRUE F3 Thai graphic novel. Angular cel shapes, selective #0B1C29 ink, matte unlit surfaces, three value planes and a small accent, restrained painted wear. Bangkok details, contrast below P9. {mood}. Same approved {asset} reference, one {angle} orthographic elevation. Lock end caps, cushion count, palette and ground across views.

**Negative** photorealism, PBR, glossy plastic, low-poly blocks, cyan rim, neon wash, crushed blacks, letters, logos, watermark, people, baked grain, mirrored bolts, extra ribs, view-dependent gloss, changed proportions, collage

**Variables** asset, angle, mood

**Reference** T17.far / T17.near<br>
**Output** one 1024² PNG per view front, side, back<br>
**QC** Overlay at equal height, align fasteners within 2 px, compare swatches.

**Example**

    Signal Studio TRUE F3 Thai graphic novel. Angular cel shapes, selective #0B1C29 ink, matte unlit surfaces, three value planes and a small accent, restrained painted wear. Bangkok details, contrast below P9. Neutral diffuse colour study. Same approved four seat orange bench reference, one right side orthographic elevation. Lock end caps, cushion count, palette and ground across views.

## [J · Interior / Exterior Continuity](prompts/J.json)

**Master** Signal Studio TRUE F3 Thai graphic novel. Angular cel shapes, selective #0B1C29 ink, matte unlit surfaces, three value planes and a small accent, restrained painted wear. Bangkok details, contrast below P9. {mood}. Matched {side} view across {station} opening. Level floor, 1.50 by 2.05 m portal. Preserve physical sun direction and stripe side. Blank sign carrier.

**Negative** photorealism, PBR, glossy plastic, low-poly blocks, cyan rim, neon wash, crushed blacks, letters, logos, watermark, people, baked grain, reversed livery, extra steps, duplicate sill, wrong exit, fixed signage

**Variables** side, station, mood

**Reference** T18.near / T25.far / T15.far<br>
**Output** two 1600×1920 RGB PNG studies in/out<br>
**QC** Align four portal corners and track gap on reversed camera axis.

**Example**

    Signal Studio TRUE F3 Thai graphic novel. Angular cel shapes, selective #0B1C29 ink, matte unlit surfaces, three value planes and a small accent, restrained painted wear. Bangkok details, contrast below P9. Warm late sun from platform side, dry Bangkok dusk. Matched inside looking out view across Phrom Phong E5 opening. Level floor, 1.50 by 2.05 m portal. Preserve physical sun direction and stripe side. Blank sign carrier.
