"""Offline shot plan. Optional argument exports the review pack."""
from pathlib import Path
import sys,json,hashlib,zipfile
from html import escape
D=Path(__file__).resolve().parent
root=D.parents[4]
sys.path.insert(0,str(root/'.agents/skills/wit-production/scripts'))
import tts
src=D/'shots.psv'
name='S05_02_V2'
series=dict(voiceSeries='what_if_thailand',fps=24,width=1080,height=1920)
profiles=tts.load_profiles(series_cfg=series,episode_dir=D)
_,profile=tts._find_series_profile(profiles,series)
_,char=tts._resolve_character_profile(profiles,profile,'NARRATOR','Charon')
p=dict(id='S05_02',title='ห้องเก็บของที่หายไป',version='V2',series=series,gate='HOLD',scriptStatus='รอ 00 ตรวจ',
       fps=24,frameConvention='inclusive f0/f1, exclusive TC out',sourceSHA256=hashlib.sha256(src.read_bytes()).hexdigest(),
       tts=dict(enabled=False,input='takes',model='gemini-3.8-flash-tts',profileOverrides={},reuseOnly=[],unresolved=[]),
       shots=[],takes=[],beats=[],mixWindows=[])
cast={'A':'อาร์ม 30 ปี 26/26A','K':'อาร์ม 10 ปี 11/11A','M':'แม่ 10/10A ปัจจุบัน','F':'แม่ 27/27A อดีต','D':'หมูปิ้งแก่ MISSING','Y':'หมูปิ้งวัยหนุ่ม MISSING'}
needs={'บ้าน':'ผนังบ้าน รูปไดรฟ์ จอคอม','ประตู':'ธรณีไฟ ช่องสิทธิ์ แสงสองฝั่ง ชั้นวาง','กล่อง':'กล่องย้ายหอ เทปใส ไดรฟ์สีส้มตัว อ.','ชั้น':'ชั้นเหล็กติดป้าย ราวถุงเท้า ทางเดิน','อดีต':'บันไดไม้ รั้วบ้านเมื่อยี่สิบปีก่อน'}
motions={11:('อาร์ม','walkSlow'),14:('อาร์ม','walkBrisk'),17:('อาร์ม','walkSlow'),20:('อาร์ม','squat'),29:('อาร์ม','squat'),35:('อาร์ม','walkSlow')}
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
    env={'บ้าน':'T26','ประตู':'T26'}.get(bg) if i<41 else None
    propsNeeded=needs[bg] if i<41 else 'บันไดบ้านปัจจุบัน กระเป๋าทำงาน แตะผู้ใหญ่สีเขียว'
    if 'D' in actors or 'Y' in actors:
        propsNeeded+=' • ริกหมา ปลอกคอแดง ด้ายเหลือง ป้ายบิ่น'
    if i in {1,2,20,21,23,24,25,26,28,29,30,31,32,33,34,35}:
        propsNeeded+=' • แตะเด็กฟ้าดาวขาว'
    if i in (2,17,20,29,31,33,34,35,36,37,38,40):propsNeeded+=' • ไดรฟ์ส้มตัว อ.'
    if i in (18,19,30):propsNeeded+=' • ลูกเทนนิสเก่า'
    if i==27:propsNeeded+=' • ใบตามหา'
    files=[f'creative/environments/handoff/{env}/scene.json'] if env else []
    assert all((root/x).is_file() for x in files)
    props=('ADAPT '+env+' • ' if env else '')+'MISSING • '+propsNeeded
    people=', '.join(cast[c] for c in actors) or '—'
    actor,motion=motions.get(i,(None,None))
    if motion:assert motion+':' in rig and actor in people
    role=('D' if i in (13,16,25) else 'C' if i in (2,4,17,20,35,36) else 'B') if w else '—'
    cues_at={1:'disclaimer',3:'titleIn',5:'birthday',7:'oneOnly',10:'value',11:'enter',15:'drive',18:'ball',19:'bark',20:'star',22:'childhood',24:'leftChild',26:'missing',27:'poster',28:'present',32:'tail',33:'leftReunion',35:'twoChoices',38:'releaseDrive',39:'carry',40:'oneClaim',41:'monday',44:'leftHome',45:'leftFoot'}
    events=[[f,cues_at[i]]] if i in cues_at else []
    if i in (27,31):
        tap=f+(48 if i==27 else 6)
        events.extend([[tap,"kneeTap1"],[tap+12,"kneeTap2"]])
    if i==45:events.append([end-8,'cutBlack'])
    lead,tail=(2,4) if w else (0,0)
    if i==27:tail=40
    budget=length-lead-tail if w else 0
    window=[f+lead,end-tail-1] if w else None
    pause=f'นำ {lead}f ท้าย {tail}f'+(' พักที่ …' if '…' in w else '') if w else 'งดพากย์'
    t=dict(id=tid,shotIds=[sid],f0=f,f1=end-1,frames=length,role=role,speaker='ผู้เล่า' if w else '—',
           spokenText=w,delay=lead,voiceBudgetFrames=budget,direction=note,syncEvents=events)
    if w:
        assert budget>0
        t.update(character='NARRATOR',voice='Charon',speech=w,emotion={'B':'conversational','C':'suspense','D':'deadpan'}[role],
                 style='Native Thai male narrator. Everyday Bangkok Thai. Tell a friend gently. Dry humor early, warm and understated after the flashback. No character voices or sobbing.'+'\nผู้เล่าคนเดิมตลอดเรื่อง อ่านเฉพาะบทภาษาไทย '+note)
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
assert len(rows)==45 and f==118*24 and len(cues)==sum(bool(s['spokenText']) for s in p['shots'])
assert all(a['f1']+1==b['f0'] for a,b in zip(p['shots'],p['shots'][1:]))
assert all(a['f0']<=frame<=a['f1'] for a in p['shots'] for frame,key in a['syncEvents'])
assert all(a['voice']=='Charon' for a in p['takes'] if a['spokenText'])
assert len(cues)==29
def shot(i):return p['shots'][i-1]
assert all(not shot(i)['spokenText'] for i in (1,11,15,18,19,21,30,31,32,34,37,38,40,42,44,45))
assert shot(3)['f0']==72 and shot(4)['f1']==239
assert shot(27)['sfx']==shot(31)['sfx']
for i in (27,31):
    assert [at-shot(i)['f0'] for at,k in shot(i)['syncEvents'] if k.startswith('kneeTap')]==([48,60] if i==27 else [6,18])
assert shot(27)['voiceWindow'][1]<next(at for at,k in shot(27)['syncEvents'] if k=='kneeTap1')
assert shot(32)['f0']>shot(31)['syncEvents'][-1][0]
assert all('ซ้าย' in shot(i)['visual'] for i in (1,20,24,33,44,45))
assert all('เขียว' in shot(i)['assetNeeds'] for i in (43,44,45))
assert '1/1' in shot(40)['visual'] and 'บนชั้น' in shot(40)['visual']
assert all('ไดรฟ์' not in shot(i)['visual'] for i in range(41,46))
assert all('หมูปิ้ง' not in s['spokenText'] for s in p['shots'][:22])
p['continuity']=dict(ages=[10,21,30],claimLimit=1,claimShot='S40',returned='หมูปิ้ง',leftBehind=['แฟลชไดรฟ์','แตะเด็กซ้าย'],homePair='แตะผู้ใหญ่เขียว')
for i in (27,31):
    p['shots'][i-1]['sfxReuseGroup']='kneePair'
assert [t['speech'] for t in p['takes'] if t.get('speech')]==[s['spokenText'] for s in p['shots'] if s['spokenText']]
assert all(t['normalizedPreview']==t['speech'] for t in p['takes'] if t.get('speech'))
assert all(t['voiceBudgetFrames']==t['frames']-t['delay']-s['tail'] for t,s in zip(p['takes'],p['shots']) if t.get('speech'))
print(name,len(rows),f,len(cues))
(D/(name+'.json')).write_text(json.dumps(p,ensure_ascii=False,indent=2)+'\n')
(D/'voice.txt').write_text(''.join(t['speech']+'\n' for t in p['takes'] if t.get('speech')))
cols='ฉาก|Shot|TC|เฟรม|วินาที|ภาพ|บทพากย์|เสียง|วิธีอ่าน|พัก|งบเสียง (วิ)|Motion / Acting|กล้อง|SFX|ตัวละครเสนอ|ฉากและพร็อพ|สถานะ'.split('|')
title=f'ห้องเก็บของที่หายไป • {name} • 1:58 • 24 fps • 45 ช็อต • {len(cues)} คิว'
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
