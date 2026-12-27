---
name: torn-paper-doc-reel
description: หมวดสารคดีกระดาษฉีกเล่าเรื่องลึก (ธุรกิจ แบรนด์ ประวัติศาสตร์ วิทยาศาสตร์ เศรษฐกิจ) — สร้างคลิปแนวตั้ง 9:16 สไตล์กระดาษฉีกขอบขาวบนพื้นหนังสือพิมพ์เข้ม พร้อมโน้ตเหลืองคั่นบท กราฟวงแหวน/แท่ง การ์ดเช็กลิสต์ ภาพถ่ายจริงขาวดำมีเครดิต ซับไฮไลต์สีทองตามคำพูด แถบชื่อตอนด้านล่าง และเสียงพากย์ Gemini 2.5 Flash TTS (รองรับ TH / EN)
example-prompt: ทำคลิปสารคดีกระดาษฉีกเล่าเรื่องธุรกิจ ทำไมเลโก้จากเกือบล้มละลาย ถึงกลับมาเป็นแบรนด์ของเล่นอันดับ 1 ของโลก พากย์ไทยแบบสารคดีชัดเจนพร้อมกราฟและบทเรียน 3 ข้อ
---

# Torn-Paper Editorial Documentary Reel (สารคดีกระดาษฉีกเล่าเรื่องลึก)

Create authoritative 9:16 vertical investigative documentary Reels (`720×1280` or `1080×1920`, `30fps`, `90s–600s`) in a signature **dark tilted-newsprint & torn-paper dossier** aesthetic. Designed for deep, fact-checked storytelling with animated donut/bar charts, yellow sticky-note chapter dividers, die-cut checklists, grayscale credited real photography, word-highlighted gold subtitles, a persistent lower-third episode banner, and natural `1.0x` **Gemini 2.5 Flash TTS** narration.

## Broad Category Scope (หัวข้อที่รองรับได้ทั้งหมด)
ใช้เล่าเรื่องแบบ **เจาะลึกมีโครงสร้างเป็นบท (Hook → Context → Chapters → Turning Point → Data Proof → 3 Lessons)** ได้หลากหลายหมวดหมู่:
- **ธุรกิจ แบรนด์ และกลยุทธ์:** ทำไมเลโก้ถึงพลิกฟื้นจากหนี้ท่วม, ทำไมร้านสะดวกซื้อถึงชนะค้าปลีกดั้งเดิม, เบื้องหลังสงครามแบรนด์ดังไทยและโลก
- **ประวัติศาสตร์และจุดกำเนิด:** ที่มาของระบบการเงิน ระบบขนส่ง นวัตกรรม หรือบุคคลสำคัญที่เปลี่ยนอุตสาหกรรม
- **เศรษฐกิจ การเงิน และสังคม:** ทำไมราคาสินค้าบางอย่างขึ้นไม่หยุด, เบื้องหลังนโยบายสาธารณะ, เศรษฐศาสตร์พฤติกรรมใกล้ตัว
- **วิทยาศาสตร์และเทคโนโลยี:** เบื้องหลังความสำเร็จหรือความผิดพลาดครั้งประวัติศาสตร์ของชิป อวกาศ พลังงาน และซอฟต์แวร์

## Visual & Motion Grammar
1. **Persistent Dark Newsprint Backdrop (`#0C0E10`):** Full-bleed dark charcoal canvas overlaid with subtly tilted low-contrast vintage editorial newspaper columns (`-6°`), soft vignette, and a slow ambient light sweep.
2. **Signature White-Edged Torn-Paper Stage (`y ≈ 18%–62%`):** Every scene lives inside an organic 4-sided torn-paper frame with a crisp white ripped edge (`#F4F3EE`) and deep drop shadow. Inner board tone adapts to narrative function:
   - **Slate Charcoal (`#23282C`)** for chapters, checklists, charts, and investigative dossiers.
   - **Warm Espresso Amber (`#443624`)** for hero money figures and the final 3-point lesson stack.
   - **High-Contrast Grayscale Photo** for credited archival/editorial B-roll with gentle Ken Burns drift (`1.00 → 1.07`) and optional cream caption pill below the torn edge.
3. **Seven Built-In Modular Scene Templates (`scripts/render.cjs`):**
   - `big_number`: Bold torn yellow-paper cutout strip (`#F3C23C`) highlighting a dramatic figure or cost.
   - `donut_hero`: Animated single or dual percentage rings with count-up numerals and bottom golden highlight pill.
   - `chapter_sticky`: Tilted yellow sticky note (`บทที่ 1` / `Chapter 1`) paired with stacked white torn-tape title strips.
   - `bw_photo`: Grayscale real photograph (licensed Wikimedia/CC0) framed inside the torn edge + cream caption pill + small right-aligned photo credit.
   - `checklist_cards`: Stacked crisp white rounded cards with green `✓` or red `✕` badges revealing beat by beat.
   - `quote_dossier`: Framed monochrome inset photo + bold investigative quote + sequential proof/action rows.
   - `bar_compare`: Animated vertical comparison bars with growth/drop badge (`โตกว่า 11 เท่า` / `11x Growth`) and data source badge.
   - `lesson_stack`: 3-card vertical takeaway stack where the active lesson illuminates in warm amber-gold (`ข้อ 1` → `ข้อ 2` → `ข้อ 3`) while the other two stay softly dimmed.
4. **Strict Lower-Third Hierarchy (Zero Overlap):**
   - **Word-Highlighted Subtitles (`y ≈ 67%`):** Large bold sans-serif (`Noto Sans Thai` / geometric sans) with thick black stroke, displaying 1 concise line (4–7 words) at a time with **active gold highlight (`#F4C542`)** tracking the spoken phrase.
   - **Source / Photo Credit (`y ≈ 74.5%`, right-aligned):** Crisp micro-pill citing official annual reports or Wikimedia Commons authors only on applicable scenes.
   - **Persistent Episode Title Bar (`y ≈ 79%`):** Torn-edge charcoal banner holding the episode title, paired on the left with a clean brand badge when `WATERMARK` is provided (left blank by default for clean reusable exports).

## Workflow & Quality Standards
1. **Verify Every Fact, Date & Source First:** Confirm every financial figure, percentage, year, and company event against annual reports or primary sources before writing the script. Never invent statistics. Use only licensed CC/Public Domain photography (e.g., Wikimedia Commons) and record exact attributions.
2. **Voice-First Narration (Gemini 2.5 Flash TTS):**
   - Lock **one calm, authoritative documentary voice** (`Charon`, `Orus`, or `Sulafat`) and one identical style prompt across the entire clip.
   - Synthesize all acts in **one single continuous pass** (`gemini-2.5-flash-preview-tts`, default temperature, natural `1.0x` speed — never apply `atempo > 1.0`).
   - Proof actual generated audio (`proof.json` → `errors: "OK"`, `pacing: "comfortable"`), extract exact act cut timestamps, and measure final duration with `ffprobe`.
   - Mix speech to `-15 LUFS` over a subtle investigative documentary BGM bed (`-19 dB` relative to speech) plus light tactile paper-swish SFX on chapter/scene turns.
3. **Zero-Flicker 30fps Rendering:**
   - Render deterministically via `@napi-rs/canvas` (`scripts/render.cjs`) piped into FFmpeg with smooth cross-dissolves (`10` frames).
   - Keep `WATERMARK` blank by default, never display raw timestamps (`00:00`), and confirm **0 non-transition flicker frames** using `scripts/verify_flicker.py`.

## Bilingual Support (รองรับ 2 ภาษา: ไทย TH / อังกฤษ EN)
- **Choose Output Language (`TH` or `EN`):** Set `"lang": "th"` or `"lang": "en"` in `episodes.json`. All headlines, sticky-note labels (`บทที่ 1` vs `Chapter 1`), lesson tags (`ข้อ 1` vs `Lesson 1`), subtitles, source badges, and voiceover scripts follow the chosen language.
- **Thai (`TH`) Hygiene:** Render with bundled `assets/noto-thai.ttf` (`Noto Sans Thai`), avoid gendered polite endings (`ครับ`, `คะ`, `ค่ะ`) unless explicitly requested, and write numbers/foreign brand names clearly so TTS pronounces them accurately.
- **English (`EN`) Hygiene:** Use concise 4–7 word caption lines, crisp editorial phrasing, and natural documentary cadence at `1.0x` speed.
