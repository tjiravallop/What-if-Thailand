from build import D,build,cols
from check import check
import subprocess
from pathlib import Path
from html import escape
from playwright.sync_api import sync_playwright
import xlsxwriter,fitz,sys,zipfile,json
out=Path(sys.argv[1])
out.mkdir(exist_ok=True,parents=True)
base=out/'Z05_ALL_V2'
rows,notes,delta=build()
check()
subprocess.run([sys.executable,str(D/'proof.py'),str(out)],check=True)
with xlsxwriter.Workbook(base.with_suffix('.xlsx')) as book:
    cell=book.add_format(dict(text_wrap=True,valign='vcenter',font_name='Tahoma'))
    head=book.add_format(dict(bg_color='#133F43',font_color='white',bold=True))
    for name,data,labels,widths in [
        ('Audit',notes,['ข้อ','ตอน','ระดับ','ประเด็น','แก้ใน V2','สถานะ'],[7,7,12,35,90,25]),
        ('Compare',delta,['ตอน','ช็อต','ช่อง','V1','V2'],[8,9,20,64,64]),
        ('Shots',rows,cols,[7,25,9,23,15,9,52,43,15,30,25,14,36,31,29,34,44,22]),
        ('Charon',[[r[j] for j in (0,2,3,7,9,10,11)] for r in rows if r[7]!='—'],[cols[j] for j in (0,2,3,7,9,10,11)],[8,9,23,48,40,25,14])]:
        sheet=book.add_worksheet(name)
        sheet.freeze_panes(1,2)
        sheet.write_row(0,0,labels,head)
        for x,width in enumerate(widths):sheet.set_column(x,x,width)
        for y,row in enumerate(data,1):
            sheet.set_row(y,128 if name=='Audit' else 96)
            sheet.write_row(y,0,row,cell)
        sheet.autofilter(0,0,len(data),len(widths)-1)
header="""<!doctype html><html lang=th><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1">
<title>Z05 • V2</title><style>@page{size:A4;margin:12mm}body{font:16px/1.5 'Noto Sans Thai',sans-serif;margin:auto;max-width:780px;padding:12px;color:#153b45}
section{break-before:page}section:first-of-type{break-before:auto}article{padding:8px 0;border-top:1px solid #c3d6df}b{color:#a53916}small{color:#416478}h2{margin:6px 0}
nav{display:grid;gap:8px;padding:16px;background:#e7f4f2}a{color:#155763}
@media print{nav{display:none}body{font-size:12px;padding:0}article{padding:4px 0;break-inside:avoid}}</style>"""
parts={}
nav=''
for ep in sorted(set(r[0] for r in rows)):
    p=json.loads(next((D/ep).glob('*json')).read_text())
    nav+=f'<a href="#ep{ep}">{ep}　{p["title"]}</a>'
    title=f'{ep}　{p["title"]}　•　V2　•　{p["totalFrames"]/24:g} วิ　•　24 fps　•　HOLD'
    body=''
    for j in range(8):
        group=[list(map(lambda x:escape(str(x)),r)) for r in rows if r[0]==ep and r[1].startswith(str(j+1))]
        anchor=f' id="ep{ep}"' if j==0 else ''
        body+=f'<section{anchor}><small>{title}</small><h2>{group[0][1]}</h2>'
        for r in group:
            body+=f'<article><small>{r[2]}　{r[3]}　F{r[4]}　{r[5]} วิ</small><br><b>{r[7]}</b>　<small>{r[9]} • {r[10]} • {r[8]} {r[11]} วิ</small><br>{r[6]}<br><small>{r[13]} / {r[12]}　เสียง {r[14]}<br>{r[15]} • {r[16]}</small></article>'
        body+='</section>'
    parts[ep]=body
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
    page=b.new_page(viewport={'width':390,'height':844})
    html=header+'<nav>'+nav+'</nav>'+''.join(parts.values())+'</html>'
    (base.with_suffix('.html')).write_text(html)
    page.set_content(html)
    page.evaluate('document.fonts.ready')
    assert page.evaluate('document.documentElement.scrollWidth')==390
    page.pdf(path=base.with_suffix('.pdf'),prefer_css_page_size=True)
    b.close()
with fitz.open(base.with_suffix('.pdf')) as doc:
    assert len(doc)==40,len(doc)
    for ep in parts:
        first=(int(ep)-1)*8
        for r in rows:
            if r[0]==ep:assert r[2] in doc[first+int(r[1][0])-1].get_text()
        with fitz.open() as piece:
            piece.insert_pdf(doc,from_page=first,to_page=first+7)
            piece.save(out/f'Z05_{ep}_V2.pdf')
with zipfile.ZipFile(base.with_suffix('.zip'),'w',zipfile.ZIP_DEFLATED) as z:
    for ep in parts:
        for path in (D/ep).glob('*.*'):z.write(path,ep+'/'+path.name)
        path=out/f'Z05_{ep}_V2.pdf'
        z.write(path,ep+'/'+path.name)
    for path in [D/'REVIEW.md',D/'README.md',out/'Z05_PROOF_V2.html',*(base.with_suffix(ext) for ext in ('.pdf','.xlsx','.html'))]:
        z.write(path,path.name)
