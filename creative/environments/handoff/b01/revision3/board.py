"""Export a compact QA comparison from the local test frames."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import base64,shutil
out=Path(__file__).resolve().parent/'output/F3_B01_R3'
qa=out/'QA'
# Matched crops in 1080 x 1920 camera coordinates.
shots=[
 ('T09','BTS','คนเดินพ้นฐานเสา',490,765,588,945,7),
 ('T10','คิววิน','เห็นรถทั้งสองคัน',418,988,662,505,6),
 ('T11','ท่าเรือ','เว้นแนวน้ำข้างโป๊ะ',0,890,590,645,7),
 ('T12','อโศก','ขยับป้ายพ้นทางเดิน',480,717,600,561,6),
 ('T13','เยาวราช','แสงรถเข็นและเงาล้อ',632,1000,448,472,4)]
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path=shutil.which('chromium'),args=['--no-sandbox','--disable-gpu'])
    page=b.new_page(viewport={'width':1120,'height':900})
    page.set_content('''<!doctype html><meta charset=utf-8><style>
    *{box-sizing:border-box}body{font:24px "Noto Sans Thai",sans-serif;background:#0d1821;color:#f6eadb;margin:0;padding:34px}
    header,section{display:flex;align-items:center;justify-content:space-between}header{border-bottom:1px solid #446075;padding-bottom:19px}
    section{margin:24px 0 10px}h1{font-size:40px;margin:0}strong{color:#ffc17c}span{color:#77d6c4}div{display:flex;gap:12px}
    figure{position:relative;margin:0;width:520px}img{display:block;width:100%;height:100%;object-fit:none;position:absolute}
    figcaption{position:absolute;left:12px;top:12px;font-size:20px;padding:4px 12px;background:#0a121ae8;border-radius:6px}
    canvas{width:520px;display:block;border-radius:8px}footer{font-size:20px;margin-top:18px;color:#b2c2cb}
    </style><header><h1><strong>F3</strong>　B01　/　ร่างแก้รอบ 3</h1>ก่อนแก้　→　<span>หลังแก้</span></header>''')
    for t,name,desc,x,y,w,h,v in shots:
        src=[base64.b64encode((qa/f'{t}_{z}.jpg').read_bytes()).decode() for z in ['before','after']]
        page.evaluate('''async ([t,name,desc,x,y,w,h,v,src])=>{
         const title=document.createElement('section')
         title.innerHTML='<b>'+t+'　'+name+'</b><span>'+desc+'</span>'
         const row=document.createElement('div');document.body.append(title,row)
         for (const [i,s] of src.entries()){
          const img=new Image();img.src='data:image/jpeg;base64,'+s;await img.decode()
          const canvas=document.createElement('canvas');canvas.width=w;canvas.height=h
          canvas.getContext('2d').drawImage(img,x,y,w,h,0,0,w,h)
          const fig=document.createElement('figure'),label=document.createElement('figcaption')
          label.textContent='v0'+(v+i);fig.append(canvas,label);row.append(fig)
         }
        }''',[t,name,desc,x,y,w,h,v,src])
    page.evaluate("""()=>{let note=document.createElement('footer');note.textContent='ตรวจร่าง • ภาพขยายจากมุมกลาง • T09 ที่ระยะ 63% • ฉากและสิทธิ์ยังรอตรวจรับ';document.body.append(note)}""")
    page.screenshot(path=str(out/'F3_B01_R3.jpg'),quality=94,full_page=True)
    b.close()
