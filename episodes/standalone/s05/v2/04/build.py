"""Offline shot plan. Optional argument exports the review pack."""
from pathlib import Path
import sys,json,hashlib,zipfile
from html import escape
D=Path(__file__).resolve().parent
root=D.parents[4]
sys.path.insert(0,str(root/'.agents/skills/wit-production/scripts'))
import tts
src=D/'shots.psv'
name='S05_04_V2'
series=dict(voiceSeries='what_if_thailand',fps=24,width=1080,height=1920)
profiles=tts.load_profiles(series_cfg=series,episode_dir=D)
_,profile=tts._find_series_profile(profiles,series)
_,char=tts._resolve_character_profile(profiles,profile,'NARRATOR','Charon')
p=dict(id='S05_04',title='เงินเดือนจากความฝัน',version='V2',series=series,gate='HOLD',scriptStatus='รอ 00 ตรวจ',
       fps=24,frameConvention='inclusive f0/f1, exclusive TC out',sourceSHA256=hashlib.sha256(src.read_bytes()).hexdigest(),
       tts=dict(enabled=False,input='takes',model='gemini-3.8-flash-tts',profileOverrides={},reuseOnly=[],unresolved=[]),
       shots=[],takes=[],beats=[],mixWindows=[])
cast={'K':'ก้อง 26/26A ADAPT','N':'พี่หน่อย 14/14A ADAPT','A':'แม่ 27/27A ADAPT','U':'มือคนสมัคร POV MISSING'}
needs={'เตียง':'เตียง นาฬิกา แก้วน้ำ มือถือ','ร้าน':'ร้านข้าวแกง จาน ผ้ากันเปื้อน','คู่':'เมฆ โต๊ะคู่ โคมเขียวส้ม ถาด ตรา ใบปลุก นาฬิกา จอ','โต๊ะ':'โต๊ะเมฆ จอ โทรศัพท์ ตรา ใบปลุก ถาด','ข้าม':'โต๊ะเมฆ โทรศัพท์ เตียง นาฬิกา แก้วน้ำ','ใหม่':'หมอนสีกรม มือถือ ประกาศ นิ้ว POV'}
motions={5:('ก้อง','idleBreath'),27:('ก้อง','walkSlow'),33:('ก้อง','walkSlow')}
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
    env='T26' if bg in ('เตียง','ใหม่','ข้าม') else None
    propsNeeded=needs[bg]
    if i in (7,23,24):propsNeeded+=' • เครื่องล้างจานและป้ายราคา'
    if i in (20,21):propsNeeded+=' • แก้วกาแฟ ไข่พะโล้ ทัพพี ช้อน'
    if i in (27,28,29,30,31):propsNeeded+=' • กล่องลาออก ต้นไม้ แก้ว เอกสาร'
    if i==25:propsNeeded+=' • ถุงแกง ป้ายหยุด'
    if i==7:propsNeeded+=' • มือถือ'
    files=[f'creative/environments/handoff/{env}/scene.json'] if env else []
    assert all((root/x).is_file() for x in files)
    props=('ADAPT '+env+' • ' if env else '')+'MISSING • '+propsNeeded
    people=', '.join(cast[c] for c in actors) or '—'
    actor,motion=motions.get(i,(None,None))
    if motion:assert motion+':' in rig and actor in people
    role=('D' if i in (10,15,20,23,40,41,42) else 'C' if i in (2,4,34,35,38,44) else 'B') if w else '—'
    cues_at={1:'disclaimer',3:'titleIn',5:'flashback',8:'jobAd',9:'apply',11:'arrive',14:'stamp',16:'exchange',17:'rule',18:'dualStamp',22:'payday',23:'purchase',27:'packing',31:'dualStamp',32:'nextNight',35:'soloRequest',36:'rejectSelf',38:'hookReplay',41:'publish',43:'newApplicant',44:'newHirePOV'}
    events=[[f,cues_at[i]]] if i in cues_at else []
    if i==15:events.extend([[f+n,'snoozeStamp'] for n in (12,36,60)])
    if i==37:events.extend([[f+n,'rejectSelf'] for n in (6,26)])
    if i==44:events.append([end-6,'cutBlack'])
    lead,tail=(2,4) if w else (0,0)
    if i==14:events.append([f+26,'alarm'])
    if i==38:events.append([f+24,'callHold'])
    if i==39:lead=10
    if i==44:tail=10
    budget=length-lead-tail if w else 0
    window=[f+lead,end-tail-1] if w else None
    pause=f'นำ {lead}f ท้าย {tail}f'+(' พักที่ …' if '…' in w else '') if w else 'งดพากย์'
    t=dict(id=tid,shotIds=[sid],f0=f,f1=end-1,frames=length,role=role,speaker='ผู้เล่า' if w else '—',
           spokenText=w,delay=lead,voiceBudgetFrames=budget,direction=note,syncEvents=events)
    if w:
        assert budget>0
        t.update(character='NARRATOR',voice='Charon',speech=w,emotion={'B':'conversational','C':'suspense','D':'deadpan'}[role],
                 style='Native Thai male narrator. Everyday Bangkok Thai. Tell a friend gently. Dry humor early, warm at payday, quietly anxious as the other desk stays empty. End with a rushed plea. No character voices or sobbing.'+'\nผู้เล่าคนเดิมตลอดเรื่อง อ่านเฉพาะบทภาษาไทย '+note)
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
assert len(rows)==44 and f==124*24 and len(cues)==sum(bool(s['spokenText']) for s in p['shots'])
assert all(a['f1']+1==b['f0'] for a,b in zip(p['shots'],p['shots'][1:]))
assert all(a['f0']<=frame<=a['f1'] for a in p['shots'] for frame,key in a['syncEvents'])
assert all(a['voice']=='Charon' for a in p['takes'] if a['spokenText'])
assert len(cues)==35
def shot(i):return p['shots'][i-1]
assert shot(3)['f0']==72 and shot(4)['f1']==239
assert all(not shot(i)['spokenText'] for i in (1,18,21,24,31,33,36,37,43))
assert shot(44)['voiceWindow'][1]<shot(44)['syncEvents'][-1][0]
assert shot(4)['sfx']==shot(22)['sfx'] and shot(18)['sfx']==shot(31)['sfx']
assert all(shot(i)['cast']==[cast['K'],cast['N']] for i in (16,17,18,31))
assert all(cast['N'] not in s['cast'] for s in p['shots'][31:])
assert shot(2)['spokenText'] in shot(38)['spokenText']
assert all('30,000' in shot(i)['visual'] for i in (8,22,41))
assert all('29,900' in shot(i)['visual'] for i in (7,23))
assert sum(k=='rejectSelf' for s in p['shots'] for at,k in s['syncEvents'])==3
p['continuity']=dict(payTHB=30000,priceTHB=29900,balanceTHB=100,alarmTimes=['05:30','05:35','05:40','05:45'],dualStamp=['S18','S31'],vacancy='S32',rejectSelf=['S36','S37'],newHirePOV='S44',approvalPending=True)
assert p['continuity']['payTHB']-p['continuity']['priceTHB']==p['continuity']['balanceTHB']
assert [t['speech'] for t in p['takes'] if t.get('speech')]==[s['spokenText'] for s in p['shots'] if s['spokenText']]
assert all(t['normalizedPreview']==t['speech'] for t in p['takes'] if t.get('speech'))
assert all(t['voiceBudgetFrames']==t['frames']-t['delay']-s['tail'] for t,s in zip(p['takes'],p['shots']) if t.get('speech'))
print(name,len(rows),f,len(cues))
(D/(name+'.json')).write_text(json.dumps(p,ensure_ascii=False,indent=2)+'\n')
(D/'voice.txt').write_text(''.join(t['speech']+'\n' for t in p['takes'] if t.get('speech')))
cols='ฉาก|Shot|TC|เฟรม|วินาที|ภาพ|บทพากย์|เสียง|วิธีอ่าน|พัก|งบเสียง (วิ)|Motion / Acting|กล้อง|SFX|ตัวละครเสนอ|ฉากและพร็อพ|สถานะ'.split('|')
title=f'เงินเดือนจากความฝัน • {name} • 2:04 • 24 fps • 44 ช็อต • {len(cues)} คิว'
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
