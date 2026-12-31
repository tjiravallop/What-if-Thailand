"""Offline V1 audit and review exports. Never writes episode sources."""
import hashlib,json,sys
from collections import Counter
from html import escape
from pathlib import Path
import xlsxwriter
from playwright.sync_api import sync_playwright

d=Path(__file__).resolve().parent
out=Path(sys.argv[1])
out.mkdir(exist_ok=True,parents=True)
notes=[l.split('|') for l in (d/'findings.psv').read_text().splitlines()]
summary=[]
review=[]
detail=[]
keys=Counter()
def tc(f):
    return f'{f//1440:02}:{f//24%60:02}+{f%24:02}'
for num in range(1,6):
    ep=f'{num:02}'
    folder=next(d.parent.glob(ep+'-*'))
    p=json.loads((folder/f'Z05_{ep}_V1.json').read_text())
    src=folder/'shots.psv'
    assert hashlib.sha256(src.read_bytes()).hexdigest()==p['sourceSHA256']
    lines=[l.split('|') for l in src.read_text().splitlines() if l and not l.startswith('#')]
    words=[l for l in (folder/'voice.txt').read_text().splitlines() if l]
    assert words==[l[7] for l in lines if l[7]]
    assert len(lines)==len(p['shots'])==len(p['takes'])==len(p['beats'])
    f=motion=three=0
    for j,(line,s,t,b) in enumerate(zip(lines,p['shots'],p['takes'],p['beats']),1):
        length=int(float(line[0])*24)
        assert s['id']==b['id']==f'S{j:02}' and t['shotIds']==[s['id']]
        assert all(x['f0']==f and x['f1']==f+length-1 for x in (s,t,b))
        assert not s['renderReady'] and s['tc']==tc(f)+'–'+tc(f+length)
        assert [s[k] for k in ('visual','camera','acting','sfx')]==line[1:5]
        assert s['spokenText']==t['spokenText']==line[7] and t['direction']==line[8]
        if line[7]:
            assert t['voice']=='Charon' and t['normalizedPreview']==line[7]==t['speech']
            assert s['voiceWindow']==[f+s['lead'],f+length-s['tail']-1]
            assert t['voiceBudgetFrames']==length-s['lead']-s['tail']>0
            keys[t['cacheKey']]+=1
        else:
            assert not t.get('speech') and not t['voiceBudgetFrames']
        if s['motion']:
            assert s['motion'].startswith('z')
            motion+=1
        three+=length==72
        refs=[r[4] for r in notes if r[0]==ep and f'{j:02}' in r[3].split()]
        detail.append([ep,s['id'],s['tc'],line[1],line[7] or '—',t['voiceBudgetFrames']/24,line[8],line[4],s['motion'] or '—',' • '.join(refs) or '—'])
        f+=length
    assert p['fps']==24 and f==p['totalFrames']
    summary.append([ep,p['title'],tc(f)[:5],len(lines),f,len(words),motion,three])
    for episode,status,area,ids,title,issue,edit in notes:
        if episode!=ep:continue
        shots=[p['shots'][int(i)-1] for i in ids.split()]
        review.append([ep,status,area,' '.join('S'+i for i in ids.split()),shots[0]['tc'],title,issue,edit])
assert [sum(r[i] for r in summary) for i in range(3,8)]==[205,13104,135,40,88]
assert len(keys)==132 and len(review)==len(notes)
print(summary,Counter(r[1] for r in review))
base=out/'Z05_AUDIT_R1'
with xlsxwriter.Workbook(base.with_suffix('.xlsx')) as wb:
    header=wb.add_format(dict(bg_color='#14354A',font_color='white',bold=True))
    fmt=wb.add_format(dict(font_name='Tahoma',text_wrap=True,valign='vcenter'))
    for name,cols,widths,rows in [
        ('Overview','ตอน เรื่อง เวลา ช็อต เฟรม พูด Motion ยาว3วิ',[9,36,12,10,12,9,11,12],summary),
        ('Findings','ตอน ระดับ ด้าน ช็อต TCช็อตแรก ประเด็น เหตุผล ข้อเสนอ',[8,12,11,24,22,31,48,62],review),
        ('Shots','ตอน ช็อต TC ภาพ คำพากย์เดิม งบเสียงวิ กำกับเดิม SFX Motion ประเด็นเกี่ยวข้อง',[8,8,22,48,42,13,34,29,17,44],detail)]:
        sheet=wb.add_worksheet(name)
        sheet.freeze_panes(1,2)
        sheet.write_row(0,0,cols.split(),header)
        for i,width in enumerate(widths):sheet.set_column(i,i,width)
        for i,row in enumerate(rows,1):
            sheet.set_row(i,85 if name!='Overview' else 27)
            sheet.write_row(i,0,row,fmt)
        sheet.autofilter(0,0,len(rows),len(widths)-1)
html="""<!doctype html><html lang=th><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1"><title>Z05 • Audit R1</title>
<style>@page{size:A4;margin:14mm}body{font:16px/1.5 'Noto Sans Thai',sans-serif;color:#17384b;max-width:780px;margin:auto;padding:12px}section{break-before:page}section:first-of-type{break-before:auto}h1,h2{margin:7px 0}article{padding:8px 0;border-top:1px solid #c2d2db;break-inside:avoid}small{color:#536f81}b{color:#953811}p{margin:7px 0}@media print{body{font-size:13px;padding:0}}</style>"""
for i,part in enumerate((d/'README.md').read_text().split('## ')):
    if i!=1:html+='<section>'
    for line in part.splitlines():
        if not line or line.startswith('เรียก python'):continue
        tag='h1' if line.startswith('#') else 'h2' if line==part.splitlines()[0] else 'p'
        html+=f'<{tag}>'+escape(line.lstrip('#- ').replace('[ตารางข้อเสนอ](findings.psv)','ตารางข้อเสนอในหน้าถัดไป'))+f'</{tag}>'
    if i!=0:html+='</section>'
for ep,title,time,n,f,count,motion,three in summary:
    html+=f'<section><small>Z05 • V1 / ec75840　{time}　{n} ช็อต　{count} คิว</small><h1>{ep}　{title}</h1>'
    for r in sorted((r for r in review if r[0]==ep),key=lambda r:['แก้','เกลา','ทดสอบ'].index(r[1])):
        _,status,area,shots,tc0,topic,issue,edit=map(escape,r)
        html+=f'<article><small>{status} • {area}　{shots}　เริ่มที่ {tc0}</small><br><strong>{topic}</strong>　{issue}<br><b>เสนอ</b>　{edit}</article>'
    html+='</section>'
(base.with_suffix('.html')).write_text(html+'</html>')
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
    page=b.new_page(viewport={'width':390,'height':844})
    page.set_content(html)
    page.evaluate('document.fonts.ready')
    assert page.evaluate('document.documentElement.scrollWidth')==390
    page.pdf(path=base.with_suffix('.pdf'),prefer_css_page_size=True)
    b.close()
