"""Export the offline reader and printable review sheets. No audio is synthesized."""
import base64,csv,html,re,shutil,sys,zipfile
from pathlib import Path
from playwright.sync_api import sync_playwright
D=Path(__file__).resolve().parent
out=Path(sys.argv[1]);out.mkdir(exist_ok=True,parents=True)
def read(n):
    with (D/(n+'.csv')).open(encoding='utf-8-sig') as f:return list(csv.DictReader(f))
def group(rows,k):return [r for r in rows if r['episode']==k]
def escape(s):return html.escape(s,quote=True)
def mark(s):
    s=re.sub(r'\*\*(.+?)\*\*',r'<b>\1</b>',escape(s))
    return re.sub('〔([^〕]+)〕',r'<i>〔\1〕</i>',s)
items=read('season')
cues=read('dialogue')
scenes=read('direction')
actors=read('cast')
h="""<!doctype html><html lang="th"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>What If Thailand • ซีซัน 1 • บท R02</title><style>
*{box-sizing:border-box}body{margin:0;background:#142c36;color:#17353a;font:20px/1.4 'Noto Sans Thai',sans-serif}section{padding:42px 52px;margin:24px auto;max-width:1080px;background:#fffaf1;position:relative}header,footer{display:flex;justify-content:space-between;color:#24605f;font-size:17px;font-weight:700;gap:12px}header{border-bottom:2px solid;padding-bottom:12px}footer{margin-top:20px;border-top:1px solid;padding-top:10px}h1{font-size:38px;line-height:1.2;margin:19px 0 15px}h2{font-size:23px;margin:0 0 8px}a{color:inherit;text-decoration:none}nav{display:grid;grid-template-columns:1fr 1fr;gap:8px 20px;margin:25px 0}nav a{padding:9px 14px;background:#f0ebdf;border-left:4px solid #347570}nav a:hover{background:#ffcb6a}b{color:#a33e20}article{padding:16px 20px;border-left:7px solid #f1b44e;background:#123440;color:#fff;margin-bottom:12px}article strong{font-size:1.24em;color:#ffd272}article small{color:#c2e0dc}small{display:block;font-size:.83em;color:#46676a;margin-top:3px}aside{font-size:15px;line-height:1.5;color:#346262;margin:10px 0}main>div{display:grid;grid-template-columns:78px 1fr;gap:8px;border-bottom:1px solid #dbd9ce;padding:7px 0}time{font:bold 16px/1.8 monospace;color:#26706e}p{margin:0}i{font-size:.88em;font-style:normal;color:#7f5220}img{width:100%;height:auto;max-height:1240px;object-fit:contain}.badge{color:#1b5e57;background:#ddede1;padding:10px 15px;font-size:16px;font-weight:600}button{border:1px solid #1d6762;background:#f7f1e3;color:#164344;font:inherit;padding:6px 14px;cursor:pointer}#bar{background:#123440;padding:8px;position:sticky;top:0;text-align:center;z-index:3;color:white;font-size:16px}.reading .note,.reading aside,.reading i{display:none}.reading main>div{padding:13px 0}section{scroll-margin-top:60px}
@media screen and (max-width:680px){section{padding:18px 14px;font-size:18px;margin:12px auto}header,footer{font-size:12px}main>div{grid-template-columns:46px 1fr;gap:6px}time{font-size:12px}h1{font-size:28px}nav{grid-template-columns:1fr}article{padding:12px}button{font-size:14px}aside{overflow-wrap:anywhere}}@page{size:1080px 1528px;margin:0}@media print{section{margin:0;height:1527px;break-after:page}section:last-child{break-after:auto}footer{position:absolute;bottom:34px;left:52px;right:52px}#bar{display:none}.reading .note,.reading aside{display:block}.reading i{display:inline}.reading main>div{padding:7px 0}}
</style><body><div id="bar"><a href="#index">สารบัญ</a>　<a href="#cast">ภาพนักแสดง</a>　<button onclick="this.textContent=document.body.classList.toggle('reading')?'แสดงมุมกล้องและเสียง':'อ่านเฉพาะบทพูด'">อ่านเฉพาะบทพูด</button></div>"""
h+='''<section id="index"><header>WHAT IF THAILAND　/　S01 <span>G1　·　R02　/　 รอรีวิว</span></header><h1>ถ้าเกิดซอมบี้ระบาดในประเทศไทย</h1>EP003 – 030　 /　 จากคืนแรกที่โรงงานถึงรถเที่ยวแรกกลับบ้าน　<a href="#cast">ดูภาพตัวละคร →</a><nav>'''
for r in items:
    k=r['episode']
    h+=f'<a href="#{k}"><b>{k}</b>　{r["title"]}<small>วันที่ {r["day"]}　{r["time"]}　·　{r["place"]}</small></a>'
h+='</nav><div class="badge">งานเรื่องสมมติ · เวลาเป้าหมาย 24 fps ก่อนจับเวลาอ่านจริง · ตัวเล็กสีเขียวเป็นภาพกำกับ<br>ข้อความใน 〔 〕 เป็นคิวพักและเสียงประกอบ เว้นจากบทอ่านทุกครั้ง</div><footer>01　บท　 /　 Charon B+C <span>คลิกชื่อตอนเพื่อเปิดอ่าน</span></footer></section>'
h+='<section id="cast"><header>F3　/　นักแสดงในบท R02 <a href="#index">สารบัญ</a></header><h1>คู่ชุดและใบหน้า</h1><img alt="แผ่นเทียบตัวละคร F3" src="data:image/jpeg;base64,'+base64.b64encode((D/'cast.jpg').read_bytes()).decode()+'"><small>ภาพตรวจคู่ชุดกับหัว · เสื้อฟ้า G03 คงหัวเดิม · ฟ้าใส FAH ใช้เฉพาะภาพต้นฉบับ EP001 แชต หรือเสียง</small><footer>อ้างอิงทะเบียน cast.csv เฉพาะบทชุดนี้ <span>51 คู่</span></footer></section>'
for item in items:
    k=item['episode'];n=int(k[-3:])
    g=group(scenes,k);a=group(actors,k);c=group(cues,k)
    t=int(item['seconds'])
    h+=f'''<section id="{k}"><header>WHAT IF THAILAND　 /　 {k}<span>วันที่ {item['day']}　{item['time']}　·　{item['place']}</span></header><h1>{item['title']}</h1><main><article><strong>{c[0]['script']}</strong><br>{c[1]['script']} {c[2]['script']}<small class="note">0–3　{c[0]['picture']}　 •　 3–10　{c[1]['picture']}</small></article>'''
    for scene in g[1:]:
        h+=f'<div><time>{scene["time"][:5]}</time><p>{mark(scene["dialogue"]) if scene["dialogue"] else "เงียบ"}<small class="note">{escape(scene["camera"])}</small></p></div>'
    h+='<aside>'+'　·　'.join(r['actor']+' '+r['pair'] for r in a)+'</aside>'
    if n in (26,27,30):
        h+='<p class="badge">ฉากครอบครัวใช้พื้นที่ปลอดภัยกับผู้ใหญ่เท่านั้น แยกภาพและเสียงจากเหตุระทึก</p>'
    h+='</main>'
    nxt=f'<a href="#EP{n+1:03}">ตอนถัดไป →</a>' if n<30 else 'จบซีซัน 1'
    h+=f'<footer><a href="#index">↑ สารบัญ</a><span>G1　/　R02　·　{t//60}:{t%60:02}　·　{len(c)} คิว</span>{nxt}</footer></section>'
h+='</body></html>'
base=out/'WIT-S01-R02'
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path=shutil.which('chromium'),args=['--disable-gpu'])
    p=b.new_page();p.emulate_media(media='print');p.set_content(h);p.evaluate('document.fonts.ready')
    sizes=p.evaluate("""()=>{const s={};for(const e of document.querySelectorAll('section')){let i=20;const gap=()=>e.lastElementChild.getBoundingClientRect().top-e.lastElementChild.previousElementSibling.getBoundingClientRect().bottom;while(gap()<16&&i>13){i-=.25;e.style.fontSize=i+'px'}s[e.id]=[i,gap()]}return s}""")
    print('Print clearance',min(x[1] for x in sizes.values()),'font',min(x[0] for x in sizes.values()))
    assert len(sizes)==30 and all(v[1]>0 for v in sizes.values())
    p.pdf(path=base.with_suffix('.pdf'),print_background=True,prefer_css_page_size=True)
    base.with_suffix('.html').write_text(h)
    p.emulate_media(media='screen')
    p.set_viewport_size({'width':375,'height':812})
    p.locator('nav a').last.click()
    assert p.evaluate('location.hash')=='#EP030'
    p.locator('button').click()
    assert not p.locator('#EP030 small').first.is_visible()
    p.locator('button').click()
    assert p.locator('#EP030 small').first.is_visible()
    print('Mobile width',p.evaluate('document.documentElement.scrollWidth'))
    assert p.evaluate('document.documentElement.scrollWidth')<=375
    b.close()
for name in ('cast.jpg','cast.csv','dialogue.csv'):
    shutil.copy(D/name,out/('WIT-S01-R02-'+name))
with zipfile.ZipFile(base.with_suffix('.zip'),'w',zipfile.ZIP_DEFLATED) as z:
    for a in [*D.glob('*.*'),*(D.parents[1]/i['episode']/'r02'/file for i in items for file in ('README.md','beats.csv'))]:
        z.write(a,a.relative_to(D.parents[2]))
    for ext in ('.pdf','.html'):z.write(base.with_suffix(ext),base.with_suffix(ext).name)
