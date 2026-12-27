"""Export one offline reading file, PDF and an editable zip outside git."""
import csv,base64,shutil,sys,html,zipfile
from pathlib import Path
from playwright.sync_api import sync_playwright
d=Path(__file__).resolve().parent
out=Path(sys.argv[1]);out.mkdir(exist_ok=True,parents=True)
def data(name):
    with (d/name).open(encoding='utf-8-sig') as f:return list(csv.DictReader(f))
index=data('season.csv')
lines=data('dialogue.csv')
cast=data('cast.csv')
h='''<!doctype html><html lang="th"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>WHAT IF THAILAND • EP003 – EP030</title><style>
*{box-sizing:border-box}body{margin:0;background:#132f35;color:#122e33;font:20px/1.48 "Noto Sans Thai",sans-serif}section{margin:22px auto;max-width:960px;padding:46px;background:#fffaf1;position:relative}h1{font-size:38px;line-height:1.3;margin:14px 0}p{margin:0}header,footer{display:flex;justify-content:space-between;font-size:16px;font-weight:bold;color:#1e716c}header{border-bottom:2px solid;padding-bottom:12px}footer{margin-top:15px;border-top:1px solid;padding-top:8px}a{color:inherit;text-decoration:none}nav{display:grid;grid-template-columns:1fr 1fr;gap:6px 20px;margin:32px 0}nav a{padding:8px;background:#efebdf}nav a:hover{background:#ffc159}b{color:#a84125}article{background:#12373d;color:white;margin:10px 0 18px;padding:15px 22px;border-left:8px solid #f5b849}article strong{color:#ffcf72;font-size:23px}main>div{display:grid;grid-template-columns:70px 1fr;gap:6px;border-bottom:1px solid #ddded3;padding:6px 0}time{color:#33706d;font:bold 15px/1.8 monospace}small{display:block;color:#486768;font-size:14px}aside{margin-top:14px;font:14px/1.5 monospace;color:#37635e}img{width:100%;max-height:1090px;object-fit:contain} @media screen and (max-width:650px){section{padding:16px}nav{grid-template-columns:1fr}header,footer{font-size:12px}h1{font-size:29px}main>div{grid-template-columns:50px 1fr}time{font-size:13px}}@page{size:960px 1358px;margin:0}@media print{section{margin:0;height:1357px;break-after:page}section:last-child{break-after:auto}footer{position:absolute;bottom:35px;left:46px;right:46px}}
</style><body><section id="index"><header>WHAT IF THAILAND　 /　 S01 <span>G1　•　R01　 /　 รอรีวิว</span></header><h1>ถ้าเกิดซอมบี้ระบาดในประเทศไทย</h1>บทต่อจาก EP002 • แตะชื่อตอนเพื่ออ่าน • เวลาเป้าหมายก่อนอัดเสียง<nav>'''
for x in index:
    k=x['episode']
    h+=f'<a href="#{k}"><b>{k}</b>　{x["title"]}<small>วันที่ {x["day"]}　{x["time"]}　·　{x["place"]}</small></a>'
h+='</nav><a href="#cast">ดูหน้าตาและรหัสตัวละคร F3 →</a><footer>เหตุการณ์สมมติ <span>EP003 – EP030</span></footer></section>'
h+='<section id="cast"><header>F3　 /　 CAST <a href="#index">กลับสารบัญ</a></header><h1>ทะเบียนภาพตัวละคร</h1><img src="data:image/jpeg;base64,'+base64.b64encode((d/'cast.jpg').read_bytes()).decode()+'"><small>FAH และ FAH2 คือฟ้าใสในภาพต่างรุ่น เก็บไว้เทียบ ห้ามตัดสลับหน้าในฉากใหม่</small><footer>ภาพอ้างอิงจาก Rig <span>ตรวจชุด หัว และพร็อพกับ cast.csv</span></footer></section>'
for x in index:
    k=x['episode'];n=int(k[2:])
    rows=[r for r in lines if r['episode']==k]
    dur=int(x['seconds'])
    h+=f'<section id="{k}"><header>WHAT IF THAILAND　 /　 {k}<span>วันที่ {x["day"]}　 {x["time"]}　 ·　 {x["place"]}</span></header><h1>{x["title"]}</h1>'
    h+='<article><strong>'+rows[0]['script']+'</strong><br>'+''.join(r['script'] for r in rows[1:3])+'</article><main>'
    for i in range(3,len(rows),2):
        group=rows[i:i+2]
        if n>3: group=[r for r in rows[3:] if r['scene']==str((i-3)//2+2)]
        if not group:break
        def speech(r):
            return ('<b>'+r['speaker']+'　</b>' if r['script'] and r['speaker']!='เล่า' else '')+html.escape(r['script'])
        caption=group[0]['picture'] if n!=3 else ' • '.join(r['picture'] for r in group)
        words=' '.join(speech(r) for r in group)
        if n!=3 and any(r['speaker']=='เว้นเสียงพูด' for r in group):caption+=' · เว้นเสียง 2 วิ'
        h+=f'<div><time>{group[0]["beat"][:5]}</time><p>{words}<small>{caption}</small></p></div>'
    h+='</main><aside>'+'　'.join(r['actor']+' '+r['pair'] for r in cast if r['episode']==k)+'</aside>'
    nextlink=f'<a href="#EP{n+1:03}">ตอนถัดไป →</a>' if n!=30 else 'จบซีซัน 1'
    h+=f'<footer><a href="#index">↑ สารบัญ</a><span>G1　/　{dur//60}:{dur%60:02}　·　รอรีวิว</span>{nextlink}</footer></section>'
h+='</body></html>'
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path=shutil.which('chromium'),args=['--disable-gpu'])
    p=b.new_page();p.emulate_media(media='print');p.set_content(h);p.evaluate('document.fonts.ready')
    sizes=p.evaluate("""()=>{const s={};for(const e of document.querySelectorAll('section')){let i=20;const gap=()=>e.lastElementChild.getBoundingClientRect().top-e.lastElementChild.previousElementSibling.getBoundingClientRect().bottom;while(gap()<14&&i>12){i-=.5;e.style.fontSize=i+'px';for(const a of e.querySelectorAll('small'))a.style.fontSize=(i*.78)+'px'}s[e.id]=[i,gap()]}return s}""")
    print({k:v for k,v in sizes.items() if v[0]<18 or v[1]<0})
    assert all(v[1]>0 for v in sizes.values())
    p.pdf(path=out/'WIT-S01.pdf',print_background=True,prefer_css_page_size=True)
    (out/'WIT-S01.html').write_text(p.content())
    b.close()
shutil.copy(d/'cast.jpg',out/'WIT-S01-cast.jpg')
with zipfile.ZipFile(out/'WIT-S01.zip','w',zipfile.ZIP_DEFLATED) as z:
    for a in [*d.glob('*.*'),*(d.parent/x['episode']/'r01'/file for x in index for file in ('README.md','beats.csv'))]:
        z.write(a,a.relative_to(d.parent.parent))
