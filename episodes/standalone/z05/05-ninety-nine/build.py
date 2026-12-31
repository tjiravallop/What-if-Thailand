"""Offline shot plan. Optional argument exports the review pack."""
from pathlib import Path
import sys,json,hashlib,zipfile
from html import escape
D=Path(__file__).resolve().parent
root=D.parents[3]
sys.path.insert(0,str(root/'.agents/skills/wit-production/scripts'))
import tts
src=D/'shots.psv'
name='Z05_05_V1'
series=dict(voiceSeries='what_if_thailand',fps=24,width=1080,height=1920)
profiles=tts.load_profiles(series_cfg=series,episode_dir=D)
_,profile=tts._find_series_profile(profiles,series)
_,char=tts._resolve_character_profile(profiles,profile,'NARRATOR','Charon')
p=dict(id='Z05_05',title='เก้าสิบเก้าเปอร์เซ็นต์',version='V1',series=series,gate='HOLD',scriptStatus='รอ 00 ตรวจ',
       fps=24,frameConvention='inclusive f0/f1, exclusive TC out',sourceSHA256=hashlib.sha256(src.read_bytes()).hexdigest(),
       tts=dict(enabled=False,input='takes',model='gemini-3.8-flash-tts',profileOverrides={},reuseOnly=[],unresolved=[]),
       shots=[],takes=[],beats=[],mixWindows=[])
cast={'N':'นนท์ 13/13A เสื้อเทา','P':'แพร 14/14A เสื้อเหลือง','Z':'เงาหน้าห้อง 02/Z02'}
needs={'ห้อง':'ห้องน้ำ อ่าง กระจก ผ้าพันแขนซ้าย','กลอน':'กลอนรางด้านใน แถบแดง เงาใต้บาน','นอก':'ห้องพัก โซฟา เก้าอี้ คีย์การ์ด มือถือ','กล้อง':'กล้องตั้งชั้น แบตสำรอง มือถือ หน้าจอเล่นย้อนหลัง','คลิป':'ภาพกล้องคงที่ เวลาในคลิป ประตู กลอน'}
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
    end=f+length
    env='T26' if bg=='นอก' else None
    files=[f'creative/environments/handoff/{env}/scene.json'] if env else []
    assert all((root/x).is_file() for x in files)
    props=('ADAPT '+env+' • ' if env else '')+'MISSING • '+needs[bg]
    people=', '.join(cast[c] for c in actors) or '—'
    motion='zWalkDrag' if 'Z' in actors else None
    if motion:assert motion+':' in (root/'creative/pose_rig/zombie-motions.js').read_text()
    role=('D' if i==14 else 'C' if i in (2,4,5,27,29,32,33,35,36,37,39,40,41) else 'B') if w else '—'
    cues_at={1:'disclaimer',3:'titleIn',5:'biteNoon',7:'lock',10:'clip01',11:'clip04',12:'clip12',16:'leave',18:'return',20:'clip20',22:'recordStop',25:'confidence',26:'halfBolt',29:'select19',30:'play19',32:'seek19',33:'resume19',34:'pause19',41:'question'}
    events=[[f,cues_at[i]]] if i in cues_at else []
    if i==41:events.append([end-8,'cutBlack'])
    lead,tail=(2,10 if i==41 else 4) if w else (0,0)
    budget=length-lead-tail if w else 0
    window=[f+lead,end-tail-1] if w else None
    pause=f'นำ {lead}f ท้าย {tail}f'+(' พักที่ …' if '…' in w else '') if w else 'งดพากย์'
    t=dict(id=tid,shotIds=[sid],f0=f,f1=end-1,frames=length,role=role,speaker='ผู้เล่า' if w else '—',
           spokenText=w,delay=lead,voiceBudgetFrames=budget,direction=note,syncEvents=events)
    if w:
        t.update(character='NARRATOR',voice='Charon',speech=w,emotion={'B':'conversational','C':'suspense','D':'deadpan'}[role],
                 style='Native Thai male narrator. Natural everyday Thai, intimate and restrained. Dry humor only on the anniversary. No character voices or horror trailer delivery.'+'\nผู้เล่าคนเดิมตลอดเรื่อง อ่านเฉพาะบทภาษาไทย '+note)
        p['mixWindows'].append(window)
    s=dict(t,id=sid,scene=scene,tc=tc(f)+'–'+tc(end),visual=v,acting=a,camera=cam,motion=motion,
           cast=[cast[c] for c in actors],environment=env,candidateFiles=files,assetNeeds=props,sfx=sfx,
           pause=pause,voiceWindow=window,lead=lead,tail=tail,takeId=tid,renderReady=False,status='HOLD • รอภาพและเสียง')
    p['shots'].append(s)
    p['beats'].append(dict(id=sid,f0=f,f1=end-1))
    p['takes'].append(t)
    rows.append([scene,sid,s['tc'],f'{f}–{end-1}',sec,v,w or '—','ผู้เล่า / Charon' if w else '—',note,pause,budget/24,
                 (motion+' • ' if motion else '')+a,cam,sfx,people,props,s['status']])
    f=end
p['totalFrames']=f
cues=tts.extract_cues(D,p,series,p['takes'],profiles)
lookup={c['id']:c for c in cues}
for t in p['takes']:
    if t.get('speech'):
        c=lookup[t['id']]
        assert t['direction'] in c['style']
        t.update(cacheKey=c['cache_key'],normalizedPreview=c['speech_text'])
assert len(rows)==41 and f==111*24 and len(cues)==sum(bool(s['spokenText']) for s in p['shots'])
assert all(a['f1']+1==b['f0'] for a,b in zip(p['shots'],p['shots'][1:]))
assert all(a['f0']<=frame<=a['f1'] for a in p['shots'] for frame,key in a['syncEvents'])
assert all(a['voice']=='Charon' for a in p['takes'] if a['spokenText'])
assert len(cues)==31
assert all(not p['shots'][i-1]['spokenText'] for i in (7,13,15,17,22,26,30,31,34))
assert p['shots'][2]['f0']==72 and p['shots'][3]['f1']==239
assert p['takes'][1]['cacheKey']==p['takes'][26]['cacheKey']
p['takes'][26]['reuseFrom']=p['takes'][1]['id']
assert p['shots'][0]['sfx']==p['shots'][25]['sfx']
p['recordingPlan']=dict(bite='12:00',intervalMinutes=15,durationSeconds=120,recordings=[])
for num in range(1,21):
    minutes=12*60+15*num
    stamp=f'{minutes//60:02}:{minutes%60:02}'
    p['recordingPlan']['recordings'].append(dict(number=num,start=stamp))
    if num in (1,4,12,19,20):
        assert any(f'{num:02} • {stamp}' in s['visual'] for s in p['shots'])
assert '16:40' in p['shots'][15]['visual'] and '16:58' in p['shots'][17]['visual']
assert '17:02' in p['shots'][21]['visual']
for sid,offset in [(30,0),(31,2),(33,114),(34,117)]:
    shot=p['shots'][sid-1]
    assert f'16:{45+offset//60:02}:{offset%60:02}' in shot['visual']
    shot['recordingOffsetSeconds']=offset
assert p['shots'][29]['frames']+p['shots'][30]['frames']==5*24
assert p['shots'][32]['frames']==(117-114)*24
assert p['shots'][-1]['voiceWindow'][1]<f-8
assert all(c['direction'] in c['style'] for c in p['takes'] if c.get('speech'))
print(name,len(rows),f,len(cues))
(D/(name+'.json')).write_text(json.dumps(p,ensure_ascii=False,indent=2)+'\n')
(D/'voice.txt').write_text(''.join(t['speech']+'\n' for t in p['takes'] if t.get('speech')))
cols='ฉาก|Shot|TC|เฟรม|วินาที|ภาพ|บทพากย์|เสียง|วิธีอ่าน|พัก|งบเสียง (วิ)|Motion / Acting|กล้อง|SFX|ตัวละครเสนอ|ฉากและพร็อพ|สถานะ'.split('|')
title=f'เก้าสิบเก้าเปอร์เซ็นต์ • {name} • 1:51 • 24 fps • 41 ช็อต • {len(cues)} คิว'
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
            sheet.set_row(y,69)
            sheet.write_row(y,0,[r[i] for i in ids],cell)
        sheet.autofilter(0,0,y,len(ids)-1)
html="""<!doctype html><html lang=th><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1">
<style>@page{size:A4;margin:13mm}body{font:16px/1.5 'Noto Sans Thai',sans-serif;margin:auto;max-width:780px;padding:12px;color:#163447}
section{break-before:page}section:first-of-type{break-before:auto}article{padding:8px 0;border-top:1px solid #c3d6df}b{color:#ac3c19}small{color:#416478}h2{margin:6px 0}
@media print{body{font-size:12.5px;padding:0}article{padding:5px 0;break-inside:avoid}}</style>"""
for j in range(8):
    group=[list(map(lambda x:escape(str(x)),r)) for r in rows if r[0].startswith(str(j+1))]
    html+=f'<section><small>{title} • HOLD</small><h2>{group[0][0]}</h2>'
    for r in group:
        html+=f'<article><small>{r[1]}　{r[2]}　F{r[3]}　{r[4]} วิ</small><br><b>{r[6]}</b>　<small>{r[8]} • {r[9]} • Charon {r[10]} วิ</small><br>{r[5]}<br><small>{r[12]} / {r[11]}　เสียง {r[13]}<br>{r[14]} • {r[15]}</small></article>'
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
