"""Render the nine new plates, keeping older revisions out of the write path."""
from common import *
import sys
from PIL import Image
meta={
# eye line, travel, feet y / center / left / right in the phone crop
 16:(733,[39,52,116],[(1182,551,270,839),(1430,496,243,805),(1672,504,200,716)]),
 14:(0,[19,34,91],[]),
 18:(811,[12,17,41],[(1122,558,398,706),(1306,549,336,731),(1450,516,305,739)]),
 19:(1096,[16,24,66],[(1476,532,246,802),(1598,582,209,861),(1764,547,188,839)]),
 20:(769,[38,54,96],[(1130,778,725,882),(1430,735,697,789),(1674,697,677,713)]),
 21:(704,[34,51,82],[(1260,413,352,431),(1450,401,284,432),(1660,381,264,421)]),
 22:(819,[24,48,89],[(1120,726,664,780),(1435,682,642,765),(1711,673,618,710)]),
 23:(765,[36,53,108],[(1160,548,362,739),(1410,497,179,718),(1698,480,159,701)]),
 24:(727,[31,52,102],[(1224,496,199,800),(1470,544,154,772),(1700,457,199,750)])
}
def render(page,i):
    folder=out/'work'/tag(i)
    folder.mkdir(parents=True,exist_ok=True)
    for k in layers:
        (folder/(k+'.png')).write_bytes(base64.b64decode(page.evaluate('paint',[i,k])))
    h,travel,points=meta[i]
    plan=read('routes.json')[tag(i)]
    camera={14:'AERIAL',19:'BRIDGE'}.get(i,'STREET')
    refs=read('references.json')
    evidence=[refs[str(n)] for n in plan['audit']]
    marks=[[y,x,round((y-h)*1.7/(2.35 if i==19 else 1.58)),a,b] for y,x,a,b in points]
    anchor='รถไฟ 4 ตู้ ยาวประมาณ 620 px ที่แนวสะพาน ไม่มีทางวางตัวละคร' if i==14 else (
        f'ประมาณคน 1.70 ม. ที่เส้นอ้างอิง Y{h} ระดับตา '+('2.35 ม. สำหรับเทียบสเกลบนชานพักเท่านั้น' if i==19 else '1.58 ม. บนพื้นราบ')+' ค่าจำลอง')
    scene=dict(id=tag(i),version=1,camera=camera,style={'STREET':'STYLE_01.png','BRIDGE':'STYLE_03.png','AERIAL':'STYLE_05.png'}[camera],
        status='DRAFT_ONLY_REFERENCE_PENDING',direction=names[i-9],changes=plan['pending'],anchor=anchor,travel=travel,marks=marks,route=plan,references=evidence)
    write(folder/'scene.json',scene)
    write(folder/'REFERENCES.json',evidence)
    print(tag(i),flush=True)
def draw(ids):
    shared=Path('../pilots')
    with sync_playwright() as pw:
        pg=page_for(pw)
        font=b64(Path('../../../phase_05/f3_v3/art/Thai.ttf').read_bytes())
        pg.set_content('<style>@font-face{font-family:F3;src:url(data:font/ttf;base64,'+font+');font-weight:100 900}</style>')
        pg.evaluate("document.fonts.load('700 50px F3')")
        pg.add_script_tag(path='../../../pose_rig/output/f3-rig.js')
        pg.add_script_tag(content='const CONFIG='+(shared/'motion.json').read_text())
        for path in [shared/'draw.js','paint.js','river.js','station.js','render.js']:
            pg.add_script_tag(path=str(path))
        for i in ids:render(pg,i)
if __name__=='__main__':draw(list(map(int,sys.argv[1:])) or new)
