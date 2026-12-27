"""Assemble one review page from the approved sources and nine pending plates."""
from common import *
from PIL import Image
import io

short=['ในขบวน','คิววิน','ท่าเรืออโศก','สุขุมวิท','เยาวราช','สะพานตากสิน','ชานชาลาอโศก','ชั้นจำหน่ายบัตร','ทางเดินในตู้','ประตูอโศก','ชานพักอโศก','บางจาก','อ่อนนุช','พระโขนง','เอกมัย','ทองหล่อ']
extra={
    11:('boat_optional','เรือจอด'),
    12:('traffic_mixed','รถบนถนน'),
    13:('facade','หน้าร้าน')}
notes={
    9:('ทางเดินระหว่างเบาะ · เสาเปลี่ยนชั้นตามระยะ','ตรวจรุ่นตู้และปีถ่าย'),
    10:('ทางเท้าหน้าคิววิน · เว้นระยะรถ','ตรวจฝั่งทางลงและปีถ่าย'),
    11:('เฉพาะพื้นท่า · เรืออยู่ในตำแหน่งจอด','ตรวจปีถ่ายและตำแหน่งจอด'),
    12:('ใช้เทียบขนาดตามจุดบนทางเท้า','ตรวจปีถ่ายและแนวทางเชื่อม'),
    13:('ทางเดินริมร้านเยาวราช','ตรวจเงื่อนไข CC BY-SA และมุมอ้างอิง'),
    15:('แนวชานชาลา · มุมวิ่งขนานแยกในชุดทดลอง','ตำแหน่งเสา บันไดและประตูกั้น'),
    17:('วิ่งตามแนวกลางตู้ · เลี่ยงแนวเบาะ','ตำแหน่งเสา ระยะเบาะและช่องประตู')}
def source(i):
    if i<=13:return Path('../b01/revision3/output/F3_B01_R3/work')/tag(i)
    if i in (15,17):return Path('../pilots/output/F3_Pilots/work')/tag(i)
    return out/'work'/tag(i)
def uri(file):
    with Image.open(file) as im:
        b=io.BytesIO()
        im.save(b,format='WEBP',quality=89,method=3)
    return 'data:image/webp;base64,'+b64(b.getvalue())
def catalog():
    meta=[]
    for i in range(9,25):
        folder=source(i)
        scene=read(folder/'scene.json')
        s={k:scene[k] for k in ['id','marks','travel','camera','version']}
        s.update(title=names[i-9],short=short[i-9],isNew=i in new)
        if i in new:s['route']=scene['route']
        else:
            lane,pending=notes[i]
            s['route']=dict(lane=lane,pending=pending,extend='ดูระยะวิ่งในชุดทดลอง T15 / T17' if i in (15,17) else 'ใช้ตำแหน่งเทียบสเกลของ B01 รอบ 3')
        pics={k:k for k in layers}
        if i in extra:pics['extra'],s['extra']=extra[i]
        if i==9:
            pics.update(pole='pole_layer',rail='rail_layer')
            s['poleBase']=scene['depthQA']['poleBaseY']
        s['layers']=pics
        meta.append(s)
    return meta
def assemble():
    scenes=catalog()
    write(out/'index.json',scenes)
    for i,s in enumerate(scenes,9):
        s['layers']={k:uri(source(i)/(v+'.png')) for k,v in s['layers'].items()}
    payload=dict(scenes=scenes,cast=uri('../../bangkok/cast.png'))
    html=Path('viewer.html').read_text().replace('/*DATA*/',json.dumps(payload,ensure_ascii=False).replace('<','\\u003c'))
    font=Path('../../../phase_05/f3_v3/art')
    html=html.replace('FONTDATA',b64((font/'Thai.ttf').read_bytes()))
    (out/'F3_BG_Library.html').write_text(html+'\n<!--\n'+(font/'Noto_font_license.txt').read_text()+'\n-->')
if __name__=='__main__':assemble()
