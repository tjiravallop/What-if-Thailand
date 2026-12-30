"""Build review exports from the compiled plans. No external calls."""
import html
import json
import itertools
import sys
from pathlib import Path
import zipfile
import fitz
import xlsxwriter
from playwright.sync_api import sync_playwright

D=Path(__file__).resolve().parent
out=Path(sys.argv[1])
out.mkdir(exist_ok=True,parents=True)
plans=[json.loads(f.read_text()) for f in sorted(D.glob('??/ST*_V2.json'))]
assert len(plans)==10
def mm(p):
    seconds=p['totalFrames']//24
    return f'{seconds//60}:{seconds%60:02}'
def esc(value):
    return html.escape(str(value))
def cell(s):
    return ' • '.join(str(t) for t in s if t)
book=xlsxwriter.Workbook(out/'ST10_V2.xlsx')
def form(color,bg,bold=False):
    return book.add_format(dict(font_name='Tahoma',font_size=10,font_color=color,bg_color=bg,
                                text_wrap=True,valign='vcenter',bold=bold))
head=form('#FFFFFF','#143351',True)
rows=[form('#102E41',c) for c in ['#EAF5F1','#FFFFFF']]
review=form('#5E4208','#FFF1C5')
def sheet(name,cols,widths,freeze=2):
    w=book.add_worksheet(name)
    w.freeze_panes(1,freeze)
    w.hide_gridlines(2)
    w.set_row(0,35)
    for i,z in enumerate(widths):w.set_column(i,i,z)
    w.write_row(0,0,cols.split('|'),head)
    return w
a=sheet('00 ภาพรวม','ตอน|เรื่อง|V1 วิ|V2 วิ|ลด วิ|เฟรม|ช็อต|คิวพูด|ช็อตที่ตัด|กำกับภาพ',[9,28,10,10,10,12,10,10,18,70])
b=sheet('01 ตรวจช็อต','ตอน|ID|ผล 00|หมายเหตุ|TC|ภาพ|พากย์|คำกำกับ|กล้อง|ท่าฐาน|การแสดง|SFX|F0|F1|ช็อต วิ|สถานะ',[8,9,15,32,23,52,42,29,32,17,32,30,10,10,10,25])
c=sheet('02 คิวเสียง','ตอน|ช็อต|Take|เสียง|บท|คำอ่าน|อารมณ์|วิธีอ่าน|เริ่ม F|จบ F|เพดาน วิ|คีย์ตรงกับ|โน้ตมิกซ์|Cache key|style ก่อนรวม emotion',[8,9,23,12,43,43,17,36,12,12,11,24,34,42,92])
d=sheet('03 ฉากและซิงก์','ตอน|ช็อต|ฉาก|ฐาน|ตัวละคร|ต้องเตรียม|ไฟล์อ้างอิง|ซิงก์เฟรมรวม|ข้อมูลต่อเนื่อง',[8,9,26,19,38,48,66,35,62])
e=sheet('04 เทียบ V1','ตอน|ID|สถานะ|เดิม วิ|ใหม่ วิ|คำเดิม|คำใหม่|ภาพเดิม|ภาพใหม่',[8,9,24,11,11,44,44,48,48])
k=j=m=0
known={}
sections=[]
toc=[]
index=[]
for i,p in enumerate(plans,1):
    no=f'{i:02}'
    ts=p['shots']
    old=json.loads(next(D.parent.glob(no+'-*/ST*_V1.json')).read_text())
    title=esc(p['title'])
    index.append(f'<a href="#ep{no}">{no}　{title}　{mm(p)}</a>')
    a.set_row(i,55)
    sec=p['totalFrames']/24
    a.write_row(i,0,[no,p['title'],135,sec,135-sec,p['totalFrames'],len(ts),len(p['mixWindows']),', '.join(p['removedShots']),p['artDirection']],rows[i%2])
    by={s['id']:s for s in ts}
    for t in old['shots']:
        m+=1
        s=by.get(t['id'],{})
        status='ตัด' if not s else cell([label if any(s[key]!=t[key] for key in keys) else ''
            for keys,label in [(('frames',),'เวลา'),(('spokenText',),'บท'),(('visual','acting','motion','camera','assetNeeds','cast'),'ภาพ'),(('direction','sfx','mixNotes'),'กำกับ')]]) or 'คงเดิม'
        e.set_row(m,65)
        e.write_row(m,0,[no,t['id'],status,t['frames']/24,s.get('frames',0)/24,t['spokenText'],s.get('spokenText'),t['visual'],s.get('visual')],rows[m%2])
    for s,t in zip(ts,p['takes']):
        k+=1
        b.set_row(k,64)
        d.set_row(k,75)
        b.write_row(k,0,[no,s['id'],'รอรีวิว','',s['tc'],s['visual'],s['spokenText'] or '—',s['direction'],s['camera'],s['motion'],s['acting'],s['sfx'],s['f0'],s['f1'],s['frames']/24,s['status']],rows[k%2])
        b.write(k,2,'รอรีวิว',review)
        extra={key:s[key] for key in ('balanceTHB','gaze','identity','alert','memory','score','phone') if key in s}
        d.write_row(k,0,[no,s['id'],s['scene'],s['environment'],str(s['cast']),cell(s['requestedAssets']),cell(s['candidateFiles']),str(s['syncEvents']),json.dumps(extra,ensure_ascii=False)],rows[k%2])
        if t.get('speech'):
            j+=1
            c.set_row(j,118)
            key=t['cacheKey']
            c.write_row(j,0,[no,s['id'],t['id'],t['voice'],t['speech'],t['normalizedPreview'],t['emotion'],t['direction'],*s['voiceWindow'],round(t['voiceBudgetFrames']/24,3),known.get(key,''),cell(s['mixNotes']),key,t['style']],rows[j%2])
            known.setdefault(key,t['id'])
    toc.append([1,no+' '+p['title'],len(sections)+1])
    for z,(scene,group) in enumerate(itertools.groupby(ts,key=lambda s:s['scene'])):
        toc.append([2,scene,len(sections)+1])
        parts=[f'<section id="ep{no}-{z}"><header>WHAT IF THAILAND　　 ST10 / {no}　　 V2　 •　 {mm(p)}　 /　 24 fps</header><h1 id="ep{no if not z else no+"x"+str(z)}">{title}　/　{esc(scene)}</h1>']
        for s in group:
            parts.append(f"""<article><b>{s['id']}　{s['tc']}</b>　{esc(s['visual'])}
            <p>{esc(s['spokenText'] or '〔เว้นเสียงพูด〕')}</p>
            <small>{esc(cell([s['camera'],s['acting'],'เสียง '+s['sfx'],s['direction'] if s['voice'] else '']))}</small>
            <details><summary>ดูเฟรมและงานภาพ</summary>F{s['f0']}–{s['f1']} • {esc(s['motion'] or '—')} • {esc(cell(s['requestedAssets']))} • {esc(s['pause'])}</details></article>""")
        parts.append(f'<footer>รอรีวิวบทและจังหวะ　 •　 Charon　 /　 ยังไม่วัดเสียงจริง　 •　 {len(sections)+1} / 80</footer></section>')
        sections.append(''.join(parts))
a.write_row(11,0,['รวม','รอฟังเทคจริง',1350,sum(p['totalFrames'] for p in plans)/24,sum(135-p['totalFrames']/24 for p in plans),sum(p['totalFrames'] for p in plans),k,j],head)
b.data_validation(1,2,k,2,{'validate':'list','source':['รอรีวิว','ผ่าน','ปรับ','พักไว้']})
for w,end,last in [(b,k,15),(c,j,14),(d,k,8),(e,m,8)]:w.autofilter(0,0,end,last)
book.close()
css="""body{color:#153449;font:11pt/1.48 'Noto Sans Thai',Tahoma,sans-serif;margin:0 auto;max-width:820px}nav,section{padding:16px}nav a{display:block;padding:7px;color:#00685a}header,b,summary,footer{color:#006657}header{border-top:6px solid #006657;padding-top:10px;font-weight:bold}h1{margin:8px 0;font-size:18pt}article{padding:8px 0;border-top:1px solid #ccdada}p{font-weight:bold;margin:3px 0;font-size:1.12em}small{color:#415665;font-size:.93em}footer{margin-top:6px;font-size:9pt}details{margin-top:5px;font-size:10pt}@page{size:A4;margin:0}@media print{nav,details{display:none}section{box-sizing:border-box;height:296mm;padding:12mm 15mm;break-before:page}}@media screen{body{font-size:17px;background:#f1f6f5}section,nav{background:white;margin-bottom:15px}}"""
body='<!doctype html><html lang="th"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>ST10 V2</title><style>'+css+'</style><nav><h1>สิบเรื่องจบในตอน • V2</h1>'+''.join(index)+'</nav>'+''.join(sections)+'</html>'
(out/'ST10_V2.html').write_text(body)
with sync_playwright() as api:
    browser=api.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
    page=browser.new_page(viewport={'width':390,'height':844})
    page.set_content(body)
    page.evaluate('document.fonts.ready')
    assert page.locator('article').count()==k
    page.evaluate('document.querySelectorAll("details").forEach(d=>d.open=true)')
    assert page.evaluate('document.documentElement.scrollWidth')==390
    page.set_viewport_size({'width':794,'height':1123})
    page.emulate_media(media='print')
    assert page.evaluate("""()=>Array.from(document.querySelectorAll('section')).every(e=>{
        let x=11;while(e.scrollHeight>e.clientHeight && x>9){x-=.25;e.style.fontSize=x+'pt'}return e.scrollHeight<=e.clientHeight})""")
    raw=page.pdf(prefer_css_page_size=True,print_background=True)
    browser.close()
doc=fitz.open(stream=raw,filetype='pdf')
assert len(doc)==80
doc.set_toc(toc)
doc.save(out/'ST10_V2.pdf',deflate=True,garbage=4)
with zipfile.ZipFile(out/'ST10_V2.zip','w',zipfile.ZIP_DEFLATED) as pack:
    for i,p in enumerate(plans):
        sub=fitz.open()
        sub.insert_pdf(doc,from_page=i*8,to_page=i*8+7)
        text=''.join(page.get_text() for page in sub)
        assert all(t['id'] in text for t in p['shots'])
        pack.writestr(f"{i+1:02}/{p['id']}_V2.pdf",sub.tobytes(garbage=4,deflate=True))
        for f in (D/f'{i+1:02}').iterdir():
            if f.suffix in ('.json','.md','.txt'):pack.write(f,str(f.relative_to(D)))
    for f in ['ST10_V2.pdf','ST10_V2.html','ST10_V2.xlsx']:pack.write(out/f,f)
    for f in ['README.md','durations.txt','cuts.py','build.py','check.py','review.py']:pack.write(D/f,f)
print('Exported',k,'shots',j,'cues',len(known),'keys')
