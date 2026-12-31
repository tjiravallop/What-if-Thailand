"""Offline shot plan. Optional argument exports the review pack."""
from pathlib import Path
import sys,json,hashlib,zipfile
from html import escape
D=Path(__file__).resolve().parent
root=D.parents[4]
sys.path.insert(0,str(root/'.agents/skills/wit-production/scripts'))
import tts
src=D/'shots.psv'
name='S05_01_V2'
series=dict(voiceSeries='what_if_thailand',fps=24,width=1080,height=1920)
profiles=tts.load_profiles(series_cfg=series,episode_dir=D)
_,profile=tts._find_series_profile(profiles,series)
_,char=tts._resolve_character_profile(profiles,profile,'NARRATOR','Charon')
p=dict(id='S05_01',title='ยืมดวงพรุ่งนี้',version='V2',series=series,gate='HOLD',scriptStatus='รอ 00 ตรวจ',
       fps=24,frameConvention='inclusive f0/f1, exclusive TC out',sourceSHA256=hashlib.sha256(src.read_bytes()).hexdigest(),
       tts=dict(enabled=False,input='takes',model='gemini-3.8-flash-tts',profileOverrides={},reuseOnly=[],unresolved=[]),
       shots=[],takes=[],beats=[],mixWindows=[])
cast={'X':'เอ็กซ์ 13/13A ชุดทำงาน','J':'จูน 14/14A ชุดทำงาน','H':'กรรมการ 26/26A','C':'ผู้สมัคร 25/25A + ADAPT','V':'แม่ค้า 08/08A'}
needs={'บ้าน':'โต๊ะ เก้าอี้ แอร์ กะละมัง แล็ปท็อป','จอ':'มือถือ แอปธนาคารดวง ปฏิทินชีวิต แชตจูน','ตึก':'ทางเข้าออฟฟิศ แฟ้มเนกไท','โถง':'ม้านั่ง บัตรคิว กระดาน สมุด','ร้าน':'เคาน์เตอร์ซ่อมคอม ใบเสร็จ','งาน':'โต๊ะพนักงาน กระจก บัตรหมูกระทะ รูปคู่','แผง':'กันสาด แผงสลาก เสื้อกันฝน'}
motions={1:('เอ็กซ์','jumpHop'),5:('เอ็กซ์','walkBrisk'),18:('จูน','walkSlow'),20:('จูน','walkBrisk'),37:('เอ็กซ์','jumpHop')}
rig=(root/'creative/pose_rig/extra-motions.js').read_text()
def tc(f):return f'{f//1440:02}:{f//24%60:02}+{f%24:02}'
f=0
rows=[]
for line in src.read_text().splitlines():
    if line.startswith('#'):
        scene=line[1:]
        continue
    sec,v,cam,a,sfx,bg,actors,w,note=line.split('|')
    i=len(rows)+1
    k=int(scene[0])
    sid=f'S{i:02}'
    tid=name+'_'+sid
    length=int(float(sec)*24)
    assert length==float(sec)*24 and length>0
    end=f+length
    env={'บ้าน':'T26','แผง':'T34','ร้าน':'T34'}.get(bg)
    propsNeeded='ร้านหมูกระทะ เตา แก้ว ตะเกียบ' if i==22 else needs[bg]
    if i in (12,13,14):propsNeeded+=' • แก้วกาแฟ มือถือ แล็ปท็อป'
    if i in (1,2,27,28,33,35,36,37,38,39,40,43,45):propsNeeded+=' • สลาก 704217'
    if i==31:propsNeeded+=' • ใบซ่อม เครื่องคิดเลข'
    files=[f'creative/environments/handoff/{env}/scene.json'] if env else []
    assert all((root/x).is_file() for x in files)
    props=('ADAPT '+env+' • ' if env else '')+'MISSING • '+propsNeeded
    people=', '.join(cast[c] for c in actors) or '—'
    actor,motion=motions.get(i,(None,None))
    if motion:assert motion+':' in rig and actor in people
    role=('D' if i in (2,11,15,23,32) else 'C' if i in (4,29,30,42) else 'B') if w else '—'
    cues_at={1:'disclaimer',2:'hookAlert',3:'titleIn',5:'flashback',8:'borrowOne',9:'daySwap',13:'repayOne',16:'balanceClear',19:'borrowSunday',21:'invite',24:'drip',26:'zeroDue',27:'drawEve',29:'selectAll',33:'confirmAll',34:'drawDay',36:'win',37:'hookJump',40:'lifeAlert',41:'readTerm',42:'calendar',43:'noDate',44:'inviteRecall',45:'reply'}
    events=[[f,cues_at[i]]] if i in cues_at else []
    if i==45:events.append([end-8,'cutBlack'])
    lead,tail=(2,4) if w else (0,0)
    if i==2:lead=5
    budget=length-lead-tail if w else 0
    window=[f+lead,end-tail-1] if w else None
    pause=f'นำ {lead}f ท้าย {tail}f'+(' พักที่ …' if '…' in w else '') if w else 'งดพากย์'
    t=dict(id=tid,shotIds=[sid],f0=f,f1=end-1,frames=length,role=role,speaker='ผู้เล่า' if w else '—',
           spokenText=w,delay=lead,voiceBudgetFrames=budget,direction=note,syncEvents=events)
    if w:
        assert budget>0
        t.update(character='NARRATOR',voice='Charon',speech=w,emotion={'B':'conversational','C':'suspense','D':'deadpan'}[role],
                 style=char['style'].strip()+'\nผู้เล่าคนเดิมตลอดเรื่อง อ่านเฉพาะบทภาษาไทย '+note)
        p['mixWindows'].append(window)
    s=dict(t,id=sid,scene=scene,tc=tc(f)+'–'+tc(end),visual=v,acting=a,camera=cam,motion=motion,motionByActor={actor:motion} if motion else {},
           cast=[cast[c] for c in actors],environment=env,candidateFiles=files,assetNeeds=props,sfx=sfx,
           pause=pause,voiceWindow=window,lead=lead,tail=tail,takeId=tid,renderReady=False,status='HOLD • รอภาพและเสียง')
    p['shots'].append(s)
    p['beats'].append(dict(id=sid,f0=f,f1=end-1))
    p['takes'].append(t)
    rows.append([scene,sid,s['tc'],f'{f}–{end-1}',sec,v,w or '—','ผู้เล่า / Charon' if w else '—',note,pause,budget/24,
                 (actor+' '+motion+' • ' if motion else '')+a,cam,sfx,people,props,s['status']])
    f=end
p['totalFrames']=f
cues=tts.extract_cues(D,p,series,p['takes'],profiles)
lookup={c['id']:c for c in cues}
for t in p['takes']:
    if t.get('speech'):
        c=lookup[t['id']]
        assert t['direction'] in c['style']
        t.update(cacheKey=c['cache_key'],normalizedPreview=c['speech_text'])
assert len(rows)==45 and f==115*24 and len(cues)==sum(bool(s['spokenText']) for s in p['shots'])
assert all(a['f1']+1==b['f0'] for a,b in zip(p['shots'],p['shots'][1:]))
assert all(a['f0']<=frame<=a['f1'] for a in p['shots'] for frame,key in a['syncEvents'])
assert all(a['voice']=='Charon' for a in p['takes'] if a['spokenText'])
assert len(cues)==30
assert all(not p['shots'][i-1]['spokenText'] for i in (9,13,14,22,24,33,35,36,38,39,40,41,43,45))
assert p['shots'][2]['f0']==72 and p['shots'][3]['f1']==239
def shot(i):return p['shots'][i-1]
assert shot(40)['f0']-shot(36)['f0']==7*p['fps']
assert shot(2)['sfx']==shot(40)['sfx'] and shot(1)['sfx']==shot(37)['sfx']
assert p['takes'][20]['cacheKey']==p['takes'][43]['cacheKey']
p['takes'][43]['reuseFrom']=p['takes'][20]['id']
p['luckLedger']=[dict(use='6',repay='7',days=1),dict(use='Friday',repay='Sunday',days=1),
                 dict(confirmed='15',use='16',repay='17',lastDay='17',days=1,mode='allRemaining')]
for i,token in [(7,'48'),(9,'7'),(13,'1/1'),(19,'อาทิตย์'),(26,'ค้าง 0'),(27,'704217'),(30,'เริ่มคืน 17'),(33,'16'),(36,'704217'),(41,'1 วัน'),(42,'18'),(43,'อายุขัย'),(45,'วันนี้เลยได้ไหม')]:
    assert token in shot(i)['visual']
assert [t['speech'] for t in p['takes'] if t.get('speech')]==[s['spokenText'] for s in p['shots'] if s['spokenText']]
assert all(t['normalizedPreview']==t['speech'] for t in p['takes'] if t.get('speech'))
assert all(t['voiceBudgetFrames']==t['frames']-t['delay']-s['tail'] for t,s in zip(p['takes'],p['shots']) if t.get('speech'))
print(name,len(rows),f,len(cues))
(D/(name+'.json')).write_text(json.dumps(p,ensure_ascii=False,indent=2)+'\n')
(D/'voice.txt').write_text(''.join(t['speech']+'\n' for t in p['takes'] if t.get('speech')))
cols='ฉาก|Shot|TC|เฟรม|วินาที|ภาพ|บทพากย์|เสียง|วิธีอ่าน|พัก|งบเสียง (วิ)|Motion / Acting|กล้อง|SFX|ตัวละครเสนอ|ฉากและพร็อพ|สถานะ'.split('|')
title=f'ยืมดวงพรุ่งนี้ • {name} • 1:55 • 24 fps • 45 ช็อต • {len(cues)} คิว'
md=['# '+title,'ผู้เล่า Charon คนเดียว • รอรีวิว • TC ออกไม่รวมปลาย เฟรมรวมปลาย • งบเสียงก่อนวัดเทคจริง']
for j in range(8):
    group=[r for r in rows if r[0].startswith(str(j+1))]
    md.extend(['','## '+group[0][0],'',' | '.join(cols[1:]),' | '.join(['---']*(len(cols)-1))])
    md.extend(' | '.join(map(str,r[1:])) for r in group)
(D/'SCRIPT.md').write_text('\n'.join(md)+'\n')
if len(sys.argv)<2:sys.exit()
import xlsxwriter
from playwright.sync_api import sync_playwright
out=Path(sys.argv[1])
out.mkdir(parents=True,exist_ok=True)
with xlsxwriter.Workbook(out/(name+'.xlsx')) as book:
    cell=book.add_format(dict(text_wrap=True,valign='vcenter',font_name='Tahoma'))
    head=book.add_format(dict(bg_color='#123440',font_color='white',bold=True))
    for label,ids in [('Shots',range(len(cols))),('Charon',[1,2,6,8,9,10])]:
        sheet=book.add_worksheet(label)
        sheet.freeze_panes(1,2)
        for x,i in enumerate(ids):
            sheet.set_column(x,x,[24,9,23,15,9,47,43,22,29,23,16,29,26,28,32,44,26][i])
            sheet.write(0,x,cols[i],head)
        y=0
        for r in rows:
            if label=='Charon' and r[6]=='—':continue
            y+=1
            sheet.set_row(y,96)
            sheet.write_row(y,0,[r[i] for i in ids],cell)
        sheet.autofilter(0,0,y,len(ids)-1)
html="""<!doctype html><html lang=th><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1">
<style>@page{size:A4;margin:13mm}body{font:16px/1.5 'Noto Sans Thai',sans-serif;margin:auto;max-width:780px;padding:12px;color:#163447}
section{break-before:page}section:first-of-type{break-before:auto}article{padding:8px 0;border-top:1px solid #c3d6df}b{color:#ac3c19}small{color:#416478}h2{margin:6px 0}
@media print{body{font-size:12px;padding:0}article{padding:5px 0;break-inside:avoid}}</style>"""
for j in range(8):
    group=[list(map(lambda x:escape(str(x)),r)) for r in rows if r[0].startswith(str(j+1))]
    html+=f'<section><small>{title} • HOLD</small><h2>{group[0][0]}</h2>'
    for r in group:
        html+=f'<article><small>{r[1]}　{r[2]}　F{r[3]}　{r[4]} วิ</small><br><b>{r[6]}</b>　<small>{r[8]} • {r[9]} • งบพากย์ {float(r[10]):.2f} วิ</small><br>{r[5]}<br><small>{r[12]} / {r[11]}　เสียง {r[13]}<br>{r[14]} • {r[15]}</small></article>'
    html+='</section>'
(out/(name+'.html')).write_text(html+'</html>')
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
    page=b.new_page()
    page.set_content(html)
    page.evaluate('document.fonts.ready')
    page.pdf(path=out/(name+'.pdf'),prefer_css_page_size=True)
    b.close()
with zipfile.ZipFile(out/(name+'.zip'),'w',zipfile.ZIP_DEFLATED) as z:
    for path in [*D.glob('*.*'),*(out/(name+'.'+ext) for ext in ['pdf','xlsx','html'])]:
        z.write(path,path.name)
