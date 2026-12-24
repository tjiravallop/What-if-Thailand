"""Compile one board per approved beat, print 13 review sheets and an offline viewer."""
import base64,csv,html,json,shutil,sys
from pathlib import Path
from playwright.sync_api import sync_playwright
from identity import locks,pair
root=Path(__file__).resolve().parent
target=Path(sys.argv[1])
target.mkdir(parents=True,exist_ok=True)
groups={}
for row in csv.DictReader((root.parent/'beats.csv').open(encoding='utf-8-sig')):
    groups.setdefault(row['beat'],[]).append(row)
direction=(root/'direction.tsv').read_text().splitlines()
paths={
'G01':{5,6,7,19,23,31,32},
'G02':{1,5,6,7,10,11,12,18,25,26,27,32,33},
'G03':{5,6,7,20,21,22,24,32,33,34,35,36,37}}
names=['ใครนั่งข้างหลัง','ส่งรถครับ','ป้าจิ๋มส่งต่อ','คนที่ลุกออกไป','ไฟเขียว','คนที่สาม']
rows=[]
end=0
for n,((beat,lines),desc) in enumerate(zip(groups.items(),direction,strict=True),1):
    first=lines[0]
    scene=int(first['scene'])
    a,b=int(first['beat_start']),int(first['beat_end_exclusive'])
    assert end==a<b
    end=b
    title,location,cam,blocking,layers,sound,check=desc.split('\t')
    ids=' · '.join(f'{k} {pair(k)}' for k,v in paths.items() if n in v)
    words=' / '.join(x['speaker']+'  '+x['script'] for x in lines)
    subs='เว้นซับ' if not first['script'] else ('ล่าง 2 คิว' if len(lines)>1 else 'ล่าง')
    rows.append(dict(shot=f'R03_SC{scene:02}_SH{n:02}',scene=names[scene-1],title=title,beat=beat,start=a,end_exclusive=b,frames=b-a,asset=location,patients=ids,camera=cam,blocking=blocking,occlusion=layers,dialogue=words,caption=subs,sfx=sound,check=check,image=f'frames/{n:02}.jpg'))
assert len(rows)==39 and end==3360
assert sum(x['dialogue'].count('[ติ๊ด!]') for x in rows)==1
assert (root/'frames/06.jpg').read_bytes()!=(root/'frames/33.jpg').read_bytes()
with (root/'shots.csv').open('w',encoding='utf-8-sig') as f:
    w=csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
    w.writeheader();w.writerows(rows)
def data(path):
    return 'data:image/jpeg;base64,'+base64.b64encode((root/path).read_bytes()).decode()
intro='''<!doctype html><html lang="th"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>EP002 • แชร์ก่อน วิ่งทีหลัง / G2 R03</title>
<style>
*{box-sizing:border-box}body{margin:0;color:#132b38;background:#0c2432;font:17px/1.42 "Noto Sans Thai",sans-serif}
@page{size:1200px 1220px;margin:0}section{break-after:page;background:#faf5e9;height:1220px;padding:32px 42px;position:relative}
section:last-child{break-after:auto}header,footer,.row{display:flex;align-items:center;justify-content:space-between}
header{background:#10323b;color:#fff4dc;border-left:8px solid #fab842;padding:18px 22px}
h1{font-size:29px;margin:4px 0 0}small{font-size:15px;color:#ffcf67;letter-spacing:1px}
.grid{display:grid;grid-template-columns:repeat(3,1fr);gap:26px;margin-top:18px}
article{min-width:0}h2{font-size:24px;margin:0}time{font:bold 16px monospace}
figure{height:610px;margin:10px 0;position:relative;background:#142835;text-align:center;overflow:hidden;border-radius:5px}
img{height:100%;width:auto;display:block;margin:auto}
.id{color:#17635f;font-size:15px;font-weight:bold;margin:4px 0}
blockquote{margin:6px 0 8px;padding:9px 10px;background:#f5e5bf;border-left:4px solid #e79634;font-size:18px;font-weight:bold}
p{margin:5px 0}b{color:#16665e}footer{position:absolute;bottom:23px;left:42px;right:42px;border-top:1px solid #ccbfa5;padding-top:11px;font-size:15px}
nav{display:none}
@media screen{
body{color:#fff6e8}section{display:contents}.grid{display:contents}header,footer,article{display:none}
article.on{display:grid;grid-template-columns: min(48vw,46vh) 1fr;column-gap:25px;align-content:center;max-width:1000px;margin:auto;padding:14px}
figure{grid-area:1/1/12/2;height:auto;aspect-ratio:9/16;margin:0}nav{display:flex;flex-wrap:wrap;align-items:center;justify-content:center;gap:9px;background:#123945;padding:14px;position:sticky;top:0;z-index:2}
button,select{border:0;border-radius:6px;background:#ffcb64;color:#152f39;font:bold 16px sans-serif;padding:8px;max-width:58vw}
b,.id{color:#81e1cf}blockquote{color:#102839}
@media(max-width:680px){article.on{display:block;font-size:16px}figure{height:50vh;margin:8px auto}.row{margin-top:5px}nav{padding:8px;gap:5px}button,select{font-size:14px}nav span{display:none}}
}
</style><nav><span>EP.02 · G2 รอรีวิว</span><button id="prev">◀</button><select id="sel"></select><button id="next">▶</button><button id="play">เล่น</button></nav>'''
doc=intro
for start in range(0,39,3):
    group=rows[start:start+3]
    doc+=f"""<section><header><div><small>WHAT IF THAILAND　 /　 EP.02　 +　 G2　 /　 R03</small><h1>แชร์ก่อน วิ่งทีหลัง　 ·　 {group[0]['scene']}</h1></div><div>รอรีวิวเจ้าของ　 /　 {start//3+1:02}　—　13</div></header><div class="grid">"""
    for j,x in enumerate(group,start+1):
        doc+=f"""<article data-sec="{x['frames']/24}"><div class="row"><h2>{j:02}　{x['title']}</h2><time>{x['beat']}</time></div>
<figure><img alt="{x['title']}" src="{data(x['image'])}"></figure>
<div class="id">{x['asset']}　/　{x['camera']}　·　{x['frames']}f</div>
<blockquote>{html.escape(x['dialogue'])}</blockquote>
<p><b>การแสดง</b>　{x['blocking']}</p><p><b>ชั้นภาพ</b>　{x['occlusion']}</p>
<p><b>เสียง</b>　{x['sfx']}　·　{x['caption']}</p><p><b>ตรวจ</b>　{x['check']}</p>
<p class="id">{x['patients']}</p></article>"""
    doc+='</div><footer><span>ภาพกำกับเบื้องต้น　 /　 เวลาเป้าหมาย 02:20　 •　 24 fps　 /　 รอล็อกเสียง G3</span><span>ส้ม 26/26A　 เทา W08/T08　 ฟ้า W16/T16</span></footer></section>'
doc+='''<script>
const cards=[...document.querySelectorAll('article')],sel=document.querySelector('#sel'),btn=document.querySelector('#play')
let i=0,timer,playing=false
cards.forEach((c,j)=>sel.add(new Option(c.querySelector('h2').innerText,j)))
function show(j,auto=false){
 clearTimeout(timer);playing=auto;btn.textContent=auto?'พัก':'เล่น'
 cards[i].classList.remove('on');i=(j+cards.length)%cards.length;sel.value=i
 cards[i].classList.add('on')
 if(auto)timer=setTimeout(()=>i===38?show(i):show(i+1,true),Number(cards[i].dataset.sec)*1000)
}
document.querySelector('#prev').onclick=()=>show(i-1)
document.querySelector('#next').onclick=()=>show(i+1)
sel.onchange=()=>show(+sel.value);btn.onclick=()=>show(i,!playing)
onkeydown=e=>{if(e.target===sel)return;if(e.key==='ArrowRight')show(i+1);if(e.key==='ArrowLeft')show(i-1)}
show(0)
</script></html>'''
(target/'EP002-G2-R03.html').write_text(doc)
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path=shutil.which('chromium'),args=['--disable-gpu'])
    p=b.new_page(viewport={'width':1200,'height':1220})
    p.set_content(doc);p.evaluate('document.fonts.ready')
    p.locator('#next').click()
    assert p.locator('article.on h2').inner_text().startswith('02')
    p.locator('#sel').select_option('38')
    assert p.locator('article.on h2').inner_text().startswith('39')
    p.emulate_media(media='print')
    gap=p.evaluate("Math.min(...Array.from(document.querySelectorAll('article')).map(c=>c.closest('section').querySelector('footer').getBoundingClientRect().top-c.getBoundingClientRect().bottom))")
    print('Minimum bottom clearance',gap)
    assert gap>0
    p.pdf(path=str(target/'EP002-G2-R03.pdf'),print_background=True,prefer_css_page_size=True)
    b.close()
shutil.copyfile(root/'shots.csv',target/'EP002-G2-R03.csv')
