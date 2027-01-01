"""Offline only. Run from this directory. Reads the project's existing TTS resolver."""
import hashlib
import json
import subprocess
import sys
from pathlib import Path

D = Path(__file__).resolve().parent
root = D.parents[4]
sys.path.insert(0, str(root/'.agents/skills/wit-production/scripts'))
import tts

code = 'BANK54_P02_06'
name = code+'_R2'
title = 'เงินทอนความลับ'
source = (D/'shots.psv').read_bytes()
motion = json.loads(subprocess.check_output(['git','show','8cd2269:creative/library/motion/motions.json'],cwd=root))
states = {m['id']:m['status'] for m in motion['motions']}
roster={'ต':'เต้ 01/01A','อ':'เอก 02/02A','จ':'ผู้จัดการ 24/24A','ป':'ป้า 27/27A','พ':'พนักงาน 14/14A'}
assert {x.split()[-1] for x in roster.values()} <= set(json.loads((root/'episodes/continuity/pairs.json').read_text()))
original = json.loads((D/'original.json').read_text())
assert [r[0] for r in original['rows']]==list(range(1,29))
roles = {'D':'deadpan','B':'conversational','C':'normal','S':'suspense'}
stages={1:'เจ็ดบาท',2:'เงินทอน',6:'ซุปหม้อที่สอง',11:'คู่แข่ง',15:'ขอแซง',20:'หัวหน้าคนใหม่',25:'คนไม่คุ้นหน้า',28:'สิบสามบาท',32:'นาฬิกา',35:'ใครลบ',39:'ท้ายแถว'}
castlist='ตจพ ตปพ ปพ ตพ ตป ตป ต ตป ป ต ต ตอ ต ต ตอ ตอ ตอ ตพอ ต ต ต อ จ ตจ ต ตจ ตจ พ จต ต ตจพ จ จ จต จ จ ต จ ตจ ต'.split()
def world(i):
    if i==1 or i>=25:return 'ศุกร์เย็น' if i!=33 else 'ย้อนศุกร์บ่าย'
    if i<=14:return 'จันทร์เช้า'
    if i<=19:return 'อังคารเช้า'
    if i<=21:return 'อังคารค่ำ'
    return 'พฤหัส' if i==22 else 'ศุกร์บ่าย'
sales=[dict(start=a,end=b,price=c,cash=d,change=d-c,buyer=e,behind=g,tear=h) for a,b,c,d,e,g,h in
       [(2,10,15,20,'เต้','ป้า',4),(15,19,7,10,'เต้','เอก',18),(25,39,13,20,'ผู้จัดการ','เต้',31)]]
def tc(f):
    return f'{f//1440:02}:{f//24%60:02}+{f%24:02}'

def sound(i):
    if i==1 or i>=28:return 'งดดนตรี รักษาแอร์ร้านและเสียงกระดาษ'
    if i<=10:return 'เสียงจริง ตู้เย็นและฝาหม้อคุมจังหวะ'
    return 'เสนอจังหวะต้นฉบับเบา ตัดก่อนสแกนยาอม'
shots,takes,beats,windows=[],[],[],[]
f=0
for i,row in enumerate(source.decode().splitlines(),1):
    sec,visual,camera,acting,sfx,m,role,text,direction,events=row.split('|')
    sid=f'S{i:02}'
    if i in stages: scene=stages[i]
    n=int(float(sec)*24)
    end=f+n
    lead,tail=(2,14 if i==40 else 4) if text else (0,0)
    window=[f+lead,end-tail-1] if text else None
    ev=[[f+int(k),label] for k,label in (e.split(':') for e in events.split(',') if e)]
    assert all(f<=k<end for k,_ in ev)
    assert bool(text)==(role in roles)
    t=dict(id=name+'_'+sid,shotIds=[sid],f0=f,f1=end-1,frames=n,role=role,speaker='ผู้เล่า' if text else '—',
           spokenText=text,delay=lead,voiceBudgetFrames=n-lead-tail if text else 0,direction=direction,syncEvents=ev)
    if text:
        assert len(text)*24 <= 11*t['voiceBudgetFrames'], (sid,text)
        windows.append(window)
        t.update(character='NARRATOR',voice='Charon',speech=text,emotion=roles[role])
    takes.append(t)
    office=11<=i<=14 or 20<=i<=24 or i==33
    env='T46' if office else 'T38'
    files=[f'creative/environments/handoff/{env}/scene.json']
    assert all((root/x).exists() for x in files)
    props=('โต๊ะ จอ แชต แฟ้ม ใบแต่งตั้ง นาฬิกาส้ม' if office else
           'ชั้นสินค้า POS สลิป '+('น้ำ 15 หม้อ ธนบัตร 20' if 2<=i<=10 else 'น้ำ 7 เหรียญ 10' if 15<=i<=19 else 'ฮู้ดเปียก นาฬิกาส้ม ขนม ยาอม ธนบัตร 20'))
    asset='ADAPT ลบป้ายโรงพยาบาล ปรับเป็น'+('สำนักงาน' if office else 'ร้านใต้ตึก')+' • MISSING '+props
    motion_id=None if m=='—' else m
    if motion_id: assert states[motion_id]!='MISSING'
    cast=[roster[k]+' ADAPT' for k in castlist[i-1]]
    leadActor='เอก' if i==16 else cast[0].split()[0]
    sale=next((x for x in sales if x['start']<=i<=x['end']),None) if not office else None
    if i==1:sale=sales[-1]
    queue=(sale['buyer']+' → '+sale['behind']) if sale else '—'
    notes='เคาน์เตอร์ซ้าย คิวขวา • ลำดับตอนคิดเงิน '+queue if sale else 'สำนักงาน • แชต ม.ค. แยกจากหลักฐานขายข้อมูลเดือนก่อน'
    if i==1 or 25<=i<=31:notes+=' • ปิดนาฬิกาซ้ายด้วยแขนฮู้ด'
    if i in (23,24,32,33):notes+=' • ให้เห็นสายส้มข้อมือซ้าย'
    if i==16:notes+=' • เอกผายมือ เต้ชูขวดแล้วก้าวผ่านแบบ MANUAL'
    if i==40:notes='ร้านเดิม มุมจากท้ายแถว เต้หันขวาหากล้อง'
    if i==33:notes='ย้อนท้าย S23 สายส้มมือซ้าย ปากกาขวา'
    s=dict(t,id=sid,takeId=t['id'],scene=scene,tc=tc(f)+'–'+tc(end),visual=visual,camera=camera,
           acting=acting,motion=motion_id,motionStatus=states.get(m,'MANUAL'),motionByActor={leadActor:m} if motion_id else {},
           cast=cast,storyTime=world(i),queue=queue,transaction=sale,playback=i in (1,33),environment=env,candidateFiles=files,
           assetNeeds=asset,sfx=sfx,bgm=sound(i),pause=f'หัว {lead}f ท้าย {tail}f' if text else f'งดพากย์ {n}f',
           lead=lead,tail=tail,voiceWindow=window,continuity=notes,transition='ค้างต่อ' if i in (35,36) else 'ตัดดำท้าย' if i==40 else 'คัต',
           renderReady=False,status='HOLD • รอ 00 ตรวจบท ภาพ สิทธิ์และเสียง')
    s['pictureRefs']={1:['S31'],33:['S23'],27:['S17']}.get(i,[])
    s['soundRefs']={1:['S31'],33:['S23'],38:['S24']}.get(i,[])
    shots.append(s)
    beats.append(dict(id=sid,f0=f,f1=end-1))
    f=end

model='gemini-3.8-flash-tts'
def resolve():
    return tts.extract_cues(D,{}, {}, takes,tts.load_profiles(),model_override=model)
for cue in resolve():
    t=next(t for t in takes if t['id']==cue['id'])
    t['style']=cue['style']+'\nผู้เล่าชายไทยคนเดิมตลอดเรื่อง อ่านเฉพาะบท ไม่เปลี่ยนเสียงตัวละคร '+t['direction']
cues={c['id']:c for c in resolve()}
for s,t in zip(shots,takes):
    if not t['spokenText']:continue
    c=cues[t['id']]
    assert c['voice']=='Charon' and c['speech_text']==s['spokenText'], (s['id'],c['speech_text'])
    t.update(cacheKey=c['cache_key'],normalizedPreview=c['speech_text'])
    s['style']=t['style']
    assert c['shot_start']==s['f0']
assert all(cues[c['id']]['cache_key']==c['cache_key'] for c in resolve())
assert len(shots)==len(castlist)==40 and f==127*24
assert all(a['f1']+1==b['f0'] for a,b in zip(shots,shots[1:]))
assert shots[-1]['voiceWindow'][1]<shots[-1]['syncEvents'][0][0]
assert all(0<x['change']<10 and x['buyer']!=x['behind'] for x in sales)
assert [s['id'] for s in shots[1:] if any(e=='tear' for _,e in s['syncEvents'])]==[shots[x['tear']-1]['id'] for x in sales]
assert shots[0]['syncEvents']==[[f-shots[30]['f0'],e] for f,e in shots[30]['syncEvents']]
assert shots[0]['frames']==shots[30]['frames']
p=dict(id=code,title=title,version='R2',series='Bank54',gate='HOLD',scriptStatus='PROPOSAL',fps=24,
       frameConvention='zero-based inclusive, tc end exclusive',sourceSHA256=hashlib.sha256(source).hexdigest(),
       originalSHA256=hashlib.sha256((D/'original.json').read_bytes()).hexdigest(),refs=dict(system='dcf9752',bank='91394f7',motion='8cd2269'),
       tts=dict(enabled=False,input='takes',model=model,profileOverrides={},reuseOnly=[],unresolved=[]),
       transactions=sales,shots=shots,takes=takes,beats=beats,mixWindows=windows,totalFrames=f)
(D/(name+'.json')).write_text(json.dumps(p,ensure_ascii=False,indent=2)+'\n')
words=[t['spokenText'] for t in takes if t['spokenText']]
(D/'voice.txt').write_text('\n'.join(words)+'\n')
md=['# '+title+' • R2','', 'ผู้เล่าชาย Charon คนเดียว • รอรีวิว • อ่านเฉพาะย่อหน้าบทพากย์','']
for i,s in enumerate(shots,1):
    if i in stages: md+=['## '+s['tc'][:8]+' · '+s['scene'],'']
    md+=[s['spokenText'] or '> '+s['visual']+' — '+s['pause'],'']
md+=['## ตารางกำกับ • 24 fps','','คิว / เฟรมรวมท้าย | ภาพ / กล้อง | ท่าทาง / คัต | พากย์ / จังหวะ | เสียง / จุดซิงก์','---|---|---|---|---']
for s in shots:
    md.append(f"{s['id']} {s['tc']} F{s['f0']}–{s['f1']} | {s['visual']} · {s['camera']} | {s['acting']} · {s['transition']} | {s['spokenText']} · {s['direction']} · {s['pause']} | {s['sfx']} · {s['syncEvents']}")
(D/'SCRIPT.md').write_text('\n'.join(md)+'\n')
print(f,len(words),len(set(c['cache_key'] for c in cues.values())),sum(tts._cache_paths(tts.default_cache_dir(),c['cache_key'])[0].exists() for c in cues.values()))
