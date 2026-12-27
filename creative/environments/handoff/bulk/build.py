"""Package 96 standalone production briefs and the offline checker from repository assets."""
import csv
import shutil
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED

HERE = Path(__file__).resolve().parent
ENV = HERE.parents[1]
STYLE = ['studies/platform-v3.png','bangkok/art/central.png','transit/art/skywalk.png',
         'bangkok/art/benjakitti.png','transit/art/aerial.png','transit/art/bus.png']
CAMERAS = ['STREET','STREET','BRIDGE','STREET','AERIAL','STREET']


def build():
    root = HERE/'output'
    root.mkdir(exist_ok=True)
    for name in ['START.txt','DELIVERY.md','review.py','viewer.html','sample.json']:
        shutil.copy2(HERE/name,root/name)
    for i,src in enumerate(STYLE,1):
        shutil.copy2(ENV/src,root/f'STYLE_{i:02}.png')
    shutil.copy2(ENV/'bangkok/cast.png',root/'QA_ONLY_Hero.png')
    for i,k in enumerate(['bangkok','transit'],1):
        shutil.copy2(ENV/k/'CREDITS.md',root/f'CREDITS_0{i}.md')
    parent=HERE.parent
    shutil.copy2(parent/'01_RESEARCH.txt',root/'RESEARCH.txt')
    prompt=(parent/'02_DRAW.txt').read_text().split('Deliver [ID]')[0]
    (root/'DRAW.txt').write_text(prompt+'This is the far pass. Complete the mid and near passes separately following DELIVERY.md. Keep their specified objects out of this base.\n')
    scale=(parent/'03_RETURN.md').read_text().split('## กะสัดส่วน')[1]
    (root/'SCALE.md').write_text('# กะสัดส่วน'+scale)
    (root/'batches').mkdir(exist_ok=True)
    batches={}
    rows=[]
    for line in (HERE/'shots.txt').read_text().splitlines():
        if line.startswith('#'):
            batch,title=line[1:].strip().split(' | ')
            key='B'+batch
            batches[key]=[f'# {key} · {title}\n']
            continue
        ep,style,name,view,anchor,mid,near=line.split('|')
        code=f'T{len(rows)+9:02}'
        ep=ep if ep=='LIB' else f'EP0{ep}'
        camera=CAMERAS[int(style)-1]
        ref=f'STYLE_0{style}.png'
        rows.append([key,code,ep,name,camera,ref,view,anchor,mid,near,'TODO'])
        batches[key].append(f"""## {code} · {ep} · {name}

ค้นภาพปี 2026 ด้วยคำว่า “{name} กรุงเทพ” และคำเรียกจริงของมุมนี้ ตรวจสถานที่ก่อนกำหนดรายละเอียด
แนบรูปที่ยืนยันได้ก่อน ตามด้วย {ref} ใบเดียว ใช้ DRAW.txt ร่วมกับโจทย์นี้

SHOT = {name} · {view}
KEEP = ใส่จุดสังเกตจริงสามจุดที่ตรวจจากรูป ห้ามเดารายละเอียดหรือส่งคำสั่งส่วนนี้ค้างไว้ในพรอมต์
GROUND = อ้างสัดส่วนจาก{anchor} ตรวจตำแหน่งทางเดินและจุดที่บังตัวคน
CAMERA = {camera}
SEPARATE PASSES = mid ใช้{mid} · near ใช้{near} · ห้ามฝังสองชิ้นนี้ซ้ำใน far
ส่ง work/{code}/ ตาม DELIVERY.md
""")
    assert len(rows)==96 and len(batches)==12 and all(len(b)==9 for b in batches.values())
    assert len(set(r[3] for r in rows))==len(rows)
    for key,text in batches.items():
        (root/'batches'/f'{key}.md').write_text('\n'.join(text))
    columns=['batch','id','episode','title','camera','style','shot','anchor','mid','near','status']
    with (root/'queue.csv').open('w',encoding='utf-8-sig',newline='') as csvfile:
        writer=csv.writer(csvfile)
        writer.writerow(columns)
        writer.writerows(rows)
    with ZipFile(root/'F3_Production_96.zip','w',ZIP_DEFLATED) as z:
        for file in [*root.glob('*.*'),*root.glob('batches/*.md')]:
            if file.suffix in ['.png','.py','.txt','.json','.csv','.md','.html']:
                z.write(file,file.relative_to(root))
    print('Built',len(rows),'jobs in',len(batches),'batches')


if __name__=='__main__':
    build()
