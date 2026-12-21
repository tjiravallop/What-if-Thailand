# ทะเบียนสิทธิ์ F3 Asset Factory V1.1

ตรวจจาก model card, Git revision และข้อมูลไฟล์ LFS ของแหล่งต้นทาง ดู revision, ขนาดไบต์และ SHA-256 ครบใน [models.lock.json](models.lock.json) ข้อมูลชุดนี้บอกสิทธิ์ที่ต้นทางประกาศ ผู้ติดตั้งต้องอ่านเงื่อนไขและตรวจวัตถุประสงค์ของตนก่อนตั้ง F3_ACCEPT_LICENSES=yes โดยเฉพาะข้อจำกัดการใช้งานและการแจกจ่ายต่อของ SDXL ไม่มีการรวมไฟล์น้ำหนักในโครงการ

| แหล่ง | ไฟล์ต้นทาง | เงื่อนไขที่ตรวจพบ |
|---|---|---|
| [SDXL Base 1.0](https://huggingface.co/stabilityai/stable-diffusion-xl-base-1.0) | sd_xl_base_1.0.safetensors | CreativeML Open RAIL++-M มีข้อจำกัดการใช้ |
| [Xinsir Union](https://huggingface.co/xinsir/controlnet-union-sdxl-1.0) | diffusion_pytorch_model_promax.safetensors | Apache-2.0 ตรวจเงื่อนไข SDXL ร่วมด้วย |
| [IP-Adapter Plus](https://huggingface.co/h94/IP-Adapter) | sdxl_models/ip-adapter-plus_sdxl_vit-h.safetensors | Apache-2.0 |
| [IP-Adapter encoder](https://huggingface.co/h94/IP-Adapter) | models/image_encoder/model.safetensors | Apache-2.0 ของแพ็กเกจ, [ViT-H/14 ต้นทาง](https://huggingface.co/laion/CLIP-ViT-H-14-laion2B-s32B-b79K) MIT |
| [HiDream-O1 Dev](https://huggingface.co/HiDream-ai/HiDream-O1-Image-Dev) และ [Comfy repack](https://huggingface.co/Comfy-Org/HiDream-O1-Image) | checkpoints/hidream_o1_image_dev_fp8_scaled.safetensors | MIT ทั้งคู่ |
| [BiRefNet v1](https://huggingface.co/ZhengPeng7/BiRefNet) | model.safetensors | MIT ใช้ native background_removal |
| [ComfyUI](https://github.com/Comfy-Org/ComfyUI/tree/12bf1e33532edacf827724735dc40bfe3d306632) | 0.49.0 | GPL-3.0 |
| [IPAdapter Plus extension](https://github.com/cubiq/ComfyUI_IPAdapter_plus/tree/a0f451a5113cf9becb0847b92884cb10cbdec0ef) | 2.0.0 | GPL-3.0 |

แยกติดตั้งซอฟต์แวร์และส่วนเสริมจาก Git ต้นทางโดยตรง เก็บ LICENSE และประกาศลิขสิทธิ์ไว้ หากแจกจ่ายให้ตรวจภาระการให้ซอร์สตาม GPL ด้วย ตรวจแพ็กเกจ Python ที่ติดตั้งจาก runtime.txt ในพื้นที่ของเจ้าของ

ภาพ mock เป็นเรขาคณิตสังเคราะห์สำหรับทดสอบภายในเท่านั้น การอนุมัติใน Reviewer เลือกผลงานไปตรวจขั้นต่อไป ไม่อนุมัติการฝึก การเผยแพร่ หรือสิทธิ์บุคคลที่สาม ภาพของ 02 ที่ระบุ INTERNAL_STYLE_ONLY ยังขาดหลักฐานใช้เป็น model input ห้ามนำรายการ NO_INPUT หรือ holdout มาป้อน ไม่ฝึก LoRA
