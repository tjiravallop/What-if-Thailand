"""Offline shot plan. Optional argument exports the review pack."""
from pathlib import Path
import sys,json,hashlib,zipfile
from html import escape
D=Path(__file__).resolve().parent
root=D.parents[4]
sys.path.insert(0,str(root/'.agents/skills/wit-production/scripts'))
import tts
src=D/'shots.psv'
name='S05_05_V2'
series=dict(voiceSeries='what_if_thailand',fps=24,width=1080,height=1920)
profiles=tts.load_profiles(series_cfg=series,episode_dir=D)
_,profile=tts._find_series_profile(profiles,series)
_,char=tts._resolve_character_profile(profiles,profile,'NARRATOR','Charon')
p=dict(id='S05_05',title='โปรดเลือกความทรงจำที่จะลบ',version='V2',series=series,gate='HOLD',scriptStatus='รอ 00 ตรวจ',
       fps=24,frameConvention='inclusive f0/f1, exclusive TC out',sourceSHA256=hashlib.sha256(src.read_bytes()).hexdigest(),
       tts=dict(enabled=False,input='takes',model='gemini-3.8-flash-tts',profileOverrides={},reuseOnly=[],unresolved=[]),
       shots=[],takes=[],beats=[],mixWindows=[])
cast={'C':'ชัยปัจจุบัน 02/02B ADAPT','Y':'ชัยวัยหนุ่ม 02/02A ADAPT','M':'แม่ 27/27A ADAPT ตามวัย','A':'แป้ง 6 ปี MISSING','T':'มือแป้งวัยเรียน MISSING','P':'แป้งผู้ใหญ่ 14/14A ADAPT'}
needs={'ถนน':'เส้นถนน เงารถ','จอ':'ห้องชัย มือถือ UI เลือกช่วงและคลื่นเสียง แว่น','รูป':'อัลบั้ม ภาพแต่งงานแม่กับชัย','บ้าน':'รั้วบ้าน รถจอด หมวกเหลือง','ห้อง':'ห้องชัย รูปครอบครัว กระจกไม้ แว่น','โถง':'โถง ประตูแง้ม นาฬิกา เตารีด เสื้อขาว ไม้แขวน','กระจก':'ห้องแป้ง กระจกขาว รูปวันรับปริญญา กำไล','งาน':'ประตูงาน ดอกไม้ติดอก แว่น ชุดแต่งงาน'}
motions={17:('ชัย','walkSlow'),43:('ชัย','walkSlow')}
rig=''.join((root/'creative/pose_rig'/file).read_text() for file in ['poses.js','extra-motions.js'])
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
    env='T26' if bg in ('ห้อง','โถง','กระจก','จอ') else None
    propsNeeded=needs[bg]
    if 9<=i<=14 or 34<=i<=44:propsNeeded+=' • ลูกอมมะขามห่อแดง'
    if i in (15,16):propsNeeded+=' • การ์ดแต่งงาน'
    if i in (12,13,14):propsNeeded+=' • ครุย ป้ายราคาน้ำมัน'
    if i in (24,25,26,31):propsNeeded+=' • เสื้อขาว หวี'
    if i==19:propsNeeded+=' • เสื้อขาวและไม้แขวน'
    files=[f'creative/environments/handoff/{env}/scene.json'] if env else []
    assert all((root/x).is_file() for x in files)
    props=('ADAPT '+env+' • ' if env else '')+'MISSING • '+propsNeeded
    people=', '.join(cast[c] for c in actors) or '—'
    actor,motion=motions.get(i,(None,None))
    if motion:assert motion+':' in rig and actor in people
    role=('D' if i in (10,14,25) else 'C' if i in (2,19,28,29) else 'B') if w else '—'
    cues_at={1:'disclaimer',3:'titleIn',5:'familyAlbum',7:'tugChild',9:'firstFare',12:'graduation',15:'invitation',17:'eraseFrom',19:'rehearsal',24:'mirrorPractice',28:'selectRange',31:'weddingDay',33:'tugBride',34:'sameFare',37:'dad',38:'reaction',39:'request',43:'dadReply',44:'returnFare'}
    events=[[f,cues_at[i]]] if i in cues_at else []
    if i==30:events.append([end-12,'confirmEraseThroughNow'])
    if i==8:events.extend([[f+38,'strap1'],[f+46,'strap2']])
    if i==44:events.extend([[f+38,'tap1'],[f+46,'tap2'],[end-6,'cutBlack']])
    lead,tail=(2,4) if w else (0,0)
    if i==37:tail=18
    if i==42:
        tail=16
        events.append([f+60,'openLatch'])
    budget=length-lead-tail if w else 0
    window=[f+lead,end-tail-1] if w else None
    pause=f'นำ {lead}f ท้าย {tail}f'+(' พักที่ …' if '…' in w else '') if w else 'งดพากย์'
    t=dict(id=tid,shotIds=[sid],f0=f,f1=end-1,frames=length,role=role,speaker='ผู้เล่า' if w else '—',
           spokenText=w,delay=lead,voiceBudgetFrames=budget,direction=note,syncEvents=events)
    if w:
        assert budget>0
        t.update(character='NARRATOR',voice='Charon',speech=w,emotion={'B':'conversational','C':'suspense','D':'deadpan'}[role],
                 style='Native Thai male narrator. Everyday Bangkok Thai. Tell a friend gently. Dry humor about the fare. Tender and restrained at the wedding. Let silence carry the reaction. No character voices or sobbing.'+'\nผู้เล่าคนเดิมตลอดเรื่อง อ่านเฉพาะบทภาษาไทย '+note)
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
assert len(rows)==44 and f==118*24 and len(cues)==sum(bool(s['spokenText']) for s in p['shots'])
assert all(a['f1']+1==b['f0'] for a,b in zip(p['shots'],p['shots'][1:]))
assert all(a['f0']<=frame<=a['f1'] for a in p['shots'] for frame,key in a['syncEvents'])
assert all(a['voice']=='Charon' for a in p['takes'] if a['spokenText'])
assert len(cues)==29
def shot(i):return p['shots'][i-1]
assert shot(3)['f0']==72 and shot(4)['f1']==239
assert shot(7)['spokenText'].split('… ')[1]==shot(39)['spokenText']
assert shot(19)['spokenText']==shot(37)['spokenText']+' '+shot(39)['spokenText']
assert all(not shot(i)['spokenText'] for i in (1,9,18,20,23,26,31,34,35,36,38,40,41,44))
assert all(shot(i)['sfx']==shot(9)['sfx'] for i in (14,34,40))
assert all('ห่อแดง' in shot(i)['assetNeeds'] for i in (9,14,34,40,41,44))
assert all(cast['C'] not in shot(i)['cast'] for i in range(5,12))
assert all(cast['Y'] not in a['cast'] for a in p['shots'][11:])
start=shot(17)['f0']
stop=shot(30)['syncEvents'][0][0]
assert start<shot(19)['f0']<shot(25)['f0']<shot(29)['f1']<stop<shot(31)['f0']
gap=shot(39)['voiceWindow'][0]-shot(37)['voiceWindow'][1]-1
assert gap==80
assert all([at-shot(i)['f0'] for at,k in shot(i)['syncEvents'] if k.startswith(('strap','tap'))]==[38,46] for i in (8,44))
assert not shot(30)['spokenText']
assert shot(42)['voiceWindow'][1]<shot(42)['syncEvents'][-1][0]
assert shot(44)['syncEvents'][-1][0]-shot(44)['syncEvents'][-2][0]>=40
p['continuity']=dict(ages=[6,24],years=18,erase=dict(owner='C',uses=1,fromShot='S17',throughShot='S30',confirmFrame=stop,includesConfirmation=True),rehearsal='S19',address='S37',request='S39',reactionGapFrames=gap,finalFare='red candy in shirt pocket')
assert [t['speech'] for t in p['takes'] if t.get('speech')]==[s['spokenText'] for s in p['shots'] if s['spokenText']]
assert all(t['normalizedPreview']==t['speech'] for t in p['takes'] if t.get('speech'))
assert all(t['voiceBudgetFrames']==t['frames']-t['delay']-s['tail'] for t,s in zip(p['takes'],p['shots']) if t.get('speech'))
print(name,len(rows),f,len(cues))
(D/(name+'.json')).write_text(json.dumps(p,ensure_ascii=False,indent=2)+'\n')
(D/'voice.txt').write_text(''.join(t['speech']+'\n' for t in p['takes'] if t.get('speech')))
cols='ฉาก|Shot|TC|เฟรม|วินาที|ภาพ|บทพากย์|เสียง|วิธีอ่าน|พัก|งบเสียง (วิ)|Motion / Acting|กล้อง|SFX|ตัวละครเสนอ|ฉากและพร็อพ|สถานะ'.split('|')
title=f'โปรดเลือกความทรงจำที่จะลบ • {name} • 1:58 • 24 fps • 44 ช็อต • {len(cues)} คิว'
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
    page=b.new_page(viewport={'width':390,'height':844})
    page.set_content(html)
    page.evaluate('document.fonts.ready')
    assert page.evaluate('document.documentElement.scrollWidth')<=390
    page.pdf(path=out/(name+'.pdf'),prefer_css_page_size=True)
    b.close()
with zipfile.ZipFile(out/(name+'.zip'),'w',zipfile.ZIP_DEFLATED) as z:
    for path in [*D.glob('*.*'),*(out/(name+'.'+ext) for ext in ['pdf','xlsx','html'])]:
        z.write(path,path.name)
