# SIGNAL STUDIO · F3 Asset Factory V1.1

Phase A สำหรับ Linux / Python 3.12 ใช้ CPU ในการทดสอบออฟไลน์และ NVIDIA CUDA บนเครื่องเจ้าของ แยกจาก Production Engine, Rig และ P9 ทั้งหมด ดูขั้นตอนในส่วน Phase B และ [สิทธิ์](LICENSES.md)

**เจมส์รัน Phase B ให้ใช้หัวข้อท้ายหน้านี้ก่อน** อย่าใช้ค่าเริ่มต้นของสคริปต์ซึ่งเป็นข้อมูลจำลอง ตรวจสิทธิ์ก่อนติดตั้ง GPU
## เริ่มจากราก repo

ใช้ checkout เต็มที่มีคลัง handoff ครบ ติดตั้ง git, Python 3.12 venv และ libcairo2 บน Ubuntu 24.04 หากยังไม่มี ใช้บัญชีปกติ เลือก SSD ถาวรนอก repo ผ่าน F3_HOME ทุก terminal ควรเตรียมพื้นที่ว่าง 60 GiB ขึ้นไปสำหรับ CUDA wheels, น้ำหนัก 21,339,320,594 ไบต์ และผลทดสอบ ตรวจราคาและการหยุดคิดเงินกับผู้ให้บริการก่อนเริ่ม

```bash
git fetch origin work
git switch work
git merge --ff-only origin/work
git rev-parse HEAD
cd production/asset_factory
export F3_HOME="${F3_HOME:-$HOME/.local/share/f3-factory}"
bash setup.sh --offline
bash smoke.sh --mock
```

การติดตั้งครั้งแรกใช้ PyPI หลังติดตั้งแล้วทดสอบซ้ำโดยไม่ใช้อินเทอร์เน็ตได้ด้วย `"$F3_HOME/venv/bin/python" -m unittest -v test_factory` โปรแกรมไม่ติดต่อ API ในโหมดจำลอง

## เจ้าของรันบน GPU เท่านั้น

อ่าน LICENSES.md และตกลงเงื่อนไขก่อนรัน ใช้ไดรเวอร์ที่รองรับ PyTorch cu128 หรือเลือก wheel index ที่รองรับผ่าน F3_TORCH_INDEX เครื่องมี nvidia-smi และ CUDA ใช้งานได้

```bash
F3_ACCEPT_LICENSES=yes bash setup.sh --gpu
read -rp 'Actual hourly rate: ' F3_HOURLY
read -rp 'Generation budget in the same currency: ' F3_BUDGET
export F3_HOURLY F3_BUDGET
bash run-gpu.sh "${CSV:?Set CSV as shown in Phase B}"
```

ขั้นสุดท้ายเริ่มเฉพาะโปรเซส ComfyUI บน loopback, ตรวจเครื่อง, รุ่น, น้ำหนัก, node schema และคิว จากนั้นส่ง 6 โจทย์ × 2 วิธีทีละงาน จบแล้วหยุดเฉพาะโปรเซสที่สคริปต์เริ่ม **VM ยังคิดค่าบริการได้** เจ้าของตรวจผลและหยุดคิดเงินผ่าน provider ด้วยตัวเอง หากไม่มีเวลาหรืองบพอจะหยุดส่งงานและคืน exit 2 เมื่อชุดยังไม่ครบ รันคำสั่งเดิมต่อด้วย batch เดิม ใช้แคชเดิมและหักเงินที่ใช้แล้วจากเพดานรวม ตรวจ log ที่ F3_HOME/comfy-*.log

ค่าเริ่มต้นใช้ mock/smoke.csv ซึ่งใช้ภาพเรขาคณิตเป็น reference เพื่อทดสอบ pipeline เท่านั้น ใช้คำสั่งเดียวกันกับ CSV จริงเมื่อพร้อม โดยส่งพาธเป็น argument แรกและตั้ง F3_BATCH ใหม่ อย่ารันทั้งสองชุดโดยไม่มีงบ ใช้ `F3_MINUTES` กำหนดเพดานต่อการเรียก (30 นาที สูงสุด 240) ค่าใช้จ่ายใน cost.json เป็นประมาณการจากเวลาแต่ละครั้ง × ราคาต่อชั่วโมง รวมรอบล้มเหลวและ retry แยกจากใบแจ้งหนี้จริง ไม่รวมติดตั้ง เปิดเครื่อง ตรวจ hash ว่างงาน และค่าดิสก์ การยกเลิก Comfy เป็น best effort งานที่กำลังจบอาจเกินเพดานได้ ตั้งเพดานที่ provider ด้วย

หากต้องการตรวจโดยไม่ส่งงาน ให้รัน `bash comfy.sh` ค้างบน VM ในอีก terminal แล้วใช้คำสั่งต่อไปนี้แทน run-gpu.sh ห้ามเปิดพอร์ต Comfy ออกนอกเครื่อง ใช้ instance เฉพาะ ห้ามสลับแหล่งข้อมูลระหว่างรัน

```bash
py="$F3_HOME/venv/bin/python"
"$py" factory.py check --gpu
bash smoke.sh --gpu
```

## ข้อมูลจาก 02

CSV UTF-8 ตาม [ตัวอย่าง](mock/smoke.csv) หนึ่งรหัสต่อแถว พาธอ้างอิงจากราก repo ใช้ layouts/<asset_id>.svg รูปทรงเรขาคณิตเท่านั้น รองรับ preset.json, scenes.json, references.csv, inventory.csv และ lora.csv ของ 02 หลัง 00 รวมสาขาแล้ว

```bash
py="$F3_HOME/venv/bin/python"
art=../../creative/environments/f3_reference
"$py" factory.py plan --input "$art/smoke.csv"
"$py" factory.py plan --input "$art/assets.csv" --method sdxl
```

plan ตรวจโดยไม่สร้างคิว ใช้ 35 scene IDs, 166 props, SHA ของ PNG และ inventory ตรวจซ้ำด้วย ID, เนื้อหา brief และแฮชไฟล์ ผลใกล้เคียงเชิงความหมายยังให้ 02 ตัดสิน รหัสเดียวกันใน smoke และ assets แยก batch ห้ามรวม CSV สองไฟล์

ทะเบียนสิทธิ์ใช้ rights.json ข้าง CSV หรือใน F3_HOME สำหรับหลักฐานส่วนตัว เก็บ key เป็นพาธสัมพัทธ์จากราก repo สำหรับทั้งภาพและ SVG แต่ละค่ามี sha256, source, holder, license และ allowed เป็น boolean ตั้ง true เฉพาะเมื่อได้สิทธิ์ป้อนโมเดลจริง โดยเก็บหลักฐานอ้างอิงแบบไม่มีความลับใน source เพราะจะติดไปกับผลส่งต่อ ข้อมูลไม่ครบจะบล็อก GPU แม้ dry run ผ่าน ตรวจทะเบียนใหม่ก่อนเริ่ม batch ใหม่ หากถอนสิทธิ์ให้หยุดใช้ batch ที่ค้าง

- SDXL ใช้ IP-Adapter Plus ViT-H และ ControlNet Union ProMax เมื่อมี SVG เทียบ HiDream-O1 Dev FP8 scaled โดยใช้ reference และ layout ตามลำดับ ใช้ขนาดใกล้เคียง training bucket ของ O1 ประมาณ 4 MP อาจต้องใช้ RAM สำหรับ offload ดู [ต้นแบบ O1](https://github.com/Comfy-Org/workflow_templates/blob/main/templates/image_hidream_o1_dev.json)
- รักษา aspect ratio ด้วย crop หรือ pad พร็อพ ใช้ BiRefNet สำหรับ MID/NEAR/PROPS/FX และแก้สีขอบที่ต่างจากแกนทึบเท่านั้น FAR เป็น clean plate ทึบ หากต้องเจาะช่องเฉพาะจุดให้ 02 ตรวจ mask แยก ไม่มี LUT, grain หรือตัวอักษรไทยฝัง
- เก็บ seed, graph, สิทธิ์และ hash ใน record.json, workflow.json และ SQLite ใช้ UUID เป็น prefix ของไฟล์ดิบใน ComfyUI/output/F3 เพื่อกู้หลังแครช เมื่อมี running จะตาม UUID ก่อน ห้ามส่งซ้ำหากไม่ทราบผล ตรวจไฟล์ดิบเมื่อไม่มี history
- Smoke ปิด retry และการปล่อย Regen ชุดถัดไปต้องมีการเลือกวิธีและงบโดยเจ้าของ แยก batch และเลือก --method sdxl หรือ hidream เพียงวิธีเดียว คำสั่ง generate/resume บน GPU ต้องมี --gpu --confirm --hourly --budget ใช้ --minutes และ --max-jobs จำกัดต่อรอบ สูงสุด 100 ครั้ง ค่าเริ่มต้น 12 ครั้ง เฉพาะงานนอก smoke ใช้ resume --retry ได้อีกครั้งเดียวต่อรายการ หรือ --release-regen เพื่อทำรุ่นใหม่ที่พักไว้
- รายงาน STOP เมื่อผ่านศูนย์ภาพ ไม่หารศูนย์ ต้องผ่าน 24/30 พร้อม QC ไฟล์และให้ 06 ตรวจประกอบ Rig ด้วยตาก่อนขยาย ไม่มีการสั่งชุดถัดไปอัตโนมัติ

## ตรวจและส่งต่อ

ผลอยู่ที่ F3_HOME/{mock,gpu}/<batch>/ มี Generated, Rejected, Approved/registry.json, decisions.json, contact.png, cost.json และ queue.sqlite ปิดงานเขียนก่อนคัดลอกทั้ง batch มาที่เครื่องเจ้าของ ใช้ --gpu เพื่อเลือกข้อมูล GPU แม้ตรวจบนเครื่อง CPU โดยคำสั่ง review, qc, contact-sheet และ export ไม่ส่งงานเจน

```bash
py="$F3_HOME/venv/bin/python"
"$py" factory.py qc --gpu --batch smoke
"$py" factory.py review --gpu --batch smoke
```

เปิด URL loopback ที่คำสั่งพิมพ์ กดภาพเพื่อดูขนาดจริง มีพื้นดำ ขาว และโปร่งใสในเฟรม 1080×1920 บันทึกเวลาคนแก้กับวัตถุที่ติดจาก reference ก่อนเลือก Approve, Reject หรือ Regen ใช้ Undo เพื่อย้อนทีละรายการ Regen อยู่สถานะ held เท่านั้น ดาวน์โหลด decisions.json ได้บนหน้าเดียวกัน ตรวจสี/ความคมเป็นคำเตือนทางสถิติ ตรวจป้าย องค์ประกอบ และสไตล์จริงโดยคน

โหมดมือถือเปิดบนคอมเจ้าของเท่านั้น ใช้ IP ส่วนตัวที่เข้าถึงได้ใน LAN ที่เชื่อถือได้ พร้อมใบรับรอง TLS ที่มือถือเชื่อถือและมี IP ใน SAN จำกัด firewall ให้เฉพาะอุปกรณ์ที่ต้องใช้ ผู้ใช้คือ owner ห้ามเปิด public tunnel

```bash
read -rp 'Private IPv4: ' LAN
read -rsp 'Random ASCII password (16+): ' F3_REVIEW_PASSWORD
export F3_REVIEW_PASSWORD F3_CERT="$F3_HOME/lan.crt" F3_KEY="$F3_HOME/lan.key"
"$py" factory.py review --gpu --batch smoke --lan "$LAN"
```

## Watchdog แยก

ทดสอบด้วย `"$py" watchdog.py --simulate` เท่านั้นใน Dev คำสั่งปกติไม่มีสิทธิ์ปิดเครื่อง การปิดจริงต้องมีทั้ง F3_ALLOW_POWEROFF ตั้งเป็น OWNER_GPU_VM และ flag --arm จากเจ้าของบน GPU VM พร้อมสิทธิ์ systemctl poweroff ใช้เฉพาะแบบแยก terminal ที่เปิด comfy.sh ค้างไว้ หาก Comfy หายจะไม่ปิด ตรวจ GPU ว่างต่อเนื่อง 20 นาทีด้วยการสุ่มทุก 30 วินาที คิว Comfy ว่าง SQLite ทุก batch จบ ไม่มีงานค้าง รวมถึง held ตรวจ hash งานและรายงานก่อนปิด ทุกการเขียนต้องใช้ lock เดียวกัน

ใช้ `"$py" sync.py rsync -a SOURCE DESTINATION` สำหรับสำรองแบบ foreground เมื่อ sync ล้มเหลว marker จะค้างจนทำใหม่สำเร็จ ระบบอื่นที่เขียนข้อมูลต้องใช้ wrapper นี้หรือถือ lock เดียวกัน ห้ามลบ lock ระหว่างทำงาน หากแครชให้ตรวจผลและ resume ก่อน เปิด watchdog ใหม่เมื่อทุกงานจบ ตรวจสำเนาและ SHA ก่อนลบต้นฉบับด้วยตนเอง สคริปต์ไม่ลบ VM ดิสก์ หรือผลผลิต การปิด OS อาจไม่หยุดการคิดเงินของ provider

## Phase B บนดิสก์ข้อมูลของเจมส์

เริ่มจากราก repo ทุก terminal ใช้บัญชีปกติ หาก mount หรือสิทธิ์เขียนไม่ผ่าน ให้หยุดก่อนติดตั้ง อย่าสร้าง /mnt/data บน boot disk แทน

```bash
cd production/asset_factory
export F3_HOME=/mnt/data/f3-factory F3_BATCH=phaseB_01
export CSV=../../creative/environments/f3_reference/smoke.csv
(
  set -eu
  mountpoint -q /mnt/data
  test -w /mnt/data
  df -h /mnt/data
  test "$(df -Pk /mnt/data | awk 'END{print $4}')" -ge 62914560
  mkdir -p "$F3_HOME"/{tmp,cache}
  test "$(stat -c %d "$F3_HOME")" = "$(stat -c %d /mnt/data)"
)
```

เมื่อผ่านแล้วให้ตั้ง cache ทุก terminal เพื่อเก็บ CUDA wheels และไฟล์ชั่วคราวบนดิสก์ข้อมูล

```bash
export TMPDIR="$F3_HOME/tmp" XDG_CACHE_HOME="$F3_HOME/cache" PIP_CACHE_DIR="$F3_HOME/cache/pip" HF_HOME="$F3_HOME/cache/huggingface"
bash setup.sh --offline
"$F3_HOME/venv/bin/python" factory.py plan --gpu --smoke --input "$CSV" --batch "$F3_BATCH"
```

ถ้าพบ GPU INPUT BLOCKED ให้หยุดก่อนโหลดโมเดล ดู [แม่แบบ 6 ภาพและ 4 SVG](rights.smoke.example.json) ใช้ประกอบทะเบียนใน `$F3_HOME/rights.json` นอก repo รวมกับของเดิมโดยไม่ทับข้อมูล ตรวจสิทธิ์ป้อนโมเดลรายไฟล์ ระบุ holder, license และหลักฐานใน source โดยไม่มีข้อมูลลับ ตั้ง allowed เป็น true เฉพาะรายการมีหลักฐาน แล้วตรวจ plan ซ้ำ ต้องได้ 12 งานและไม่มีรายการติดสิทธิ์

เมื่อเจมส์ยอมรับเงื่อนไขโมเดลแล้ว ให้ทำตามขั้นตอนติดตั้ง GPU และตั้งราคา/เพดานด้านบน สั่งรันเพียงครั้งเดียวโดยระบุ CSV จริงดังนี้

```bash
bash run-gpu.sh "$CSV"
```

เก็บผลที่ `$F3_HOME/gpu/$F3_BATCH` รันต่อด้วยชื่อเดิม ตรวจผลและสำรองด้วย sync.py ก่อนหยุด VM ไม่มีการตั้งปลายทาง GCS อัตโนมัติ

## Phase B R2

จากราก repo รัน `bash production/asset_factory/phase-b-r2.sh` บน VM เดิม แจ้งราคาต่อชั่วโมงและเพดานรวมเมื่อระบบถาม ใช้ /mnt/data/f3-factory และ rights.json เดิม ไม่ติดตั้งใหม่ ตรวจ seed จาก phaseB_01 แบบอ่านอย่างเดียว ส่งเฉพาะ 8 คู่ตาม r2.py คืนรหัส 2 หากไม่ครบหรือ invalid ตรวจ gpu/phaseB_02/comparison.png และ phaseB_02_audit.zip แม้มี invalid ไม่มี retry อัตโนมัติ

ใช้ --plan บนเครื่อง Dev เพื่อดูรายการโดยไม่เรียก GPU ตั้งค่าใน preset.json ด้วย negative_by_category, negative_by_asset (ข้อความหรือรายการข้อความ), ip_adapter_weight_by_category (ตัวเลข), hidream_style_reference_by_asset (boolean แยกตาม ID) ค่าเริ่มต้น RACK/SEDAN ปิดภาพอ้างอิง HiDream และคง SVG หากมี SDXL ใช้ PROPS 0.30, NEAR 0.35 และหมวดอื่น 0.55

เปรียบเทียบ raw_coverage, before_resize และ after_resize ใน coverage.json ด้วยเกณฑ์ Alpha > 16 เดิม mask_applied คือ Alpha ที่อ่านจากภาพหลัง Join ก่อน resize หาก invalid เทียบกับ mask_raw และ raw_rgb จาก Comfy และ final_rgba หลัง resize/defringe ก่อนตัดสินสาเหตุ

### SDXL Style LoRA บน L4 24 GB

จากราก repo ใช้ bash production/asset_factory/lora.sh ตามด้วยคำสั่งด้านล่าง
ใช้ F3_HOME เดิม /mnt/data/f3-factory และ Python 3.12 บนเครื่องที่ติดตั้ง F3 แล้ว
หยุดงาน Comfy อื่นก่อนเพื่อคืน VRAM ตรวจเงื่อนไข SDXL ใน LICENSES.md ก่อนใช้

- `prepare` ตรวจ SHA ทั้ง 30 ภาพและสร้าง style-lora/training-rights.json ครั้งเดียว
  ใช้คำยืนยันของเจมส์เฉพาะชุดที่ระบุใน [LORA.md](../../creative/environments/f3_reference/LORA.md) คงค่า NO ใน CSV เดิมและใช้ทะเบียนฝึกแยกจากสิทธิ์ smoke
- `check` ตรวจครบ 24 รายการก่อนติดตั้งหรือฝึก และตรวจซ้ำเมื่อ resume
- `train` ติดตั้ง kohya-ss/sd-scripts v0.9.1 ใน style-lora/venv แยก (Torch cu124)
  ครั้งแรกต้องมีอินเทอร์เน็ตสำหรับ dependency และ CLIP tokenizer สองชุด ใช้ checkpoint SDXL ที่ตรวจ SHA แล้วใน ComfyUI
  ฝึกเฉพาะ UNet rank 16 alpha 8, AdamW 8e-5, BF16, batch 1, bucket 1024, 24 epochs (576 updates)
  ใช้ caption เดิม f3signal และรองพื้นขาวให้ภาพโปร่งใสในสำเนาชั่วคราว
- `resume` ใช้ state เต็มล่าสุดที่บันทึกทุก 4 epochs รวม optimizer และ scheduler ใช้เฉพาะ state ที่สร้างเองในพื้นที่เชื่อถือได้ หากยังไม่มี checkpoint ให้เริ่ม train ใหม่
- `benchmark` หลังฝึก เปิด Comfy ชั่วคราวบน loopback ใช้เฉพาะ caption จาก 6 holdout
  ทดสอบซ้าย SDXL ขวา SDXL + LoraLoader 0.8 ใช้ prompt เดียวกันรวม trigger และ seed 314159–314164 ตรงกันในแต่ละคู่
  เก็บ PNG และ API graph 12 ชุดกับ comparison.png ใน style-lora/f3signal-<hash>/
  น้ำหนักหลักอยู่ style-lora/output/f3signal.safetensors และสำเนาสำหรับโหลดอยู่ ComfyUI/models/loras/
  ตรวจภาพด้วยตา ยังไม่มีคะแนนคุณภาพอัตโนมัติ คำสั่งฝึกและ benchmark ใช้เวลา GPU เจ้าของดูแลค่าเช่าและปิด VM เอง

### Props & Alpha Benchmark

จากราก repo บน VM เดิม รัน `bash production/asset_factory/lora.sh benchmark-props`
กรอกค่าเช่า USD/ชั่วโมงและงบ USD ต่อครั้ง หรือกำหนด F3_HOURLY และ F3_BUDGET
จำกัดช่วงเปิด Comfy และสร้างภาพด้วยงบหรือ F3_MINUTES (ค่าเริ่มต้น 30 นาที) ตามที่ถึงก่อน
คำสั่งนี้ไม่ปิด VM ค่าเช่าจริงรวมเวลานอกช่วงดังกล่าวด้วย ใช้เฉพาะโมเดลที่มีอยู่แล้ว

โฟลเดอร์ $F3_HOME/style-lora/benchmark-props-<hash>/ เก็บ PNG เต็มขนาด
รันคำสั่งเดิมเพื่อใช้แคชและทำต่อจากไฟล์ที่บันทึกครบแล้ว เมื่อหยุดตามงบจะออกด้วยรหัส 2 และส่งออกผลบางส่วน
props.zip รวม contact.jpg พื้นตารางซ้ายไปขวา Base / 0.5 / 0.8 พร้อม cost.json และ qc_summary.json
ถ้า ZIP ถึง 30 MB จะลดขนาดเฉพาะสำเนา PNG ใน ZIP ดู zip_max_side ในรายงาน
ตรวจภาพอีกครั้งว่ารถงาช้างหันขวาเต็มคัน ชั้นไม้ว่าง 3 ชั้น กันสาดต่อกับท่อไม่ขาด
คำเตือน alpha ประเมินจากขอบ ความโปร่งใสและชิ้นส่วนที่แยกจากกัน ต้องตรวจคราบพื้นหลังและรายละเอียดวัตถุด้วยตา
