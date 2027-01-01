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

code = 'BANK54_P02_07'
name = code+'_R2'
title = 'ค่าเสียเวลา'
source = (D/'shots.psv').read_bytes()
motion = json.loads(subprocess.check_output(['git','show','8cd2269:creative/library/motion/motions.json'],cwd=root))
states = {m['id']:m['status'] for m in motion['motions']}
roster={'ต':'ต้น 01/01A','ล':'ลูกค้า 14/14A','พ':'พ่อ 24/24A','ม':'เพื่อน 02/02A'}
assert {x.split()[-1] for x in roster.values()} <= set(json.loads((root/'episodes/continuity/pairs.json').read_text()))
original = json.loads((D/'original.json').read_text())
assert [r[0] for r in original['rows']]==list(range(1,28))
roles = {'D':'deadpan','B':'conversational','C':'normal','S':'suspense'}
stages={1:'สายพ่อ',2:'ค่าเสียเวลา',8:'ก่อนเริ่มงาน',11:'เพื่อนรัก',15:'รับแต่นัด',19:'ร้านเดิม',23:'พ่อสาย',27:'ปุ่มแดง',31:'อีกสิบห้านาที',35:'คนที่โทร',39:'จานของพ่อ'}
rate=100
# Story minutes are independent of edit frames. A jump can sample two payments.
ticks={1:45,2:0,3:1,4:2,8:29,9:30,10:30,13:60,14:60,22:0,23:1,24:1,25:15,26:15,
       27:45,28:45,29:45,30:45,31:59,39:45,**{k:60 for k in [32,33,34,35,36,37,38,40,41]}}
def clock(i):
    if i in (5,6,7):return 'กติกา'
    if i in (11,12):return 'สัปดาห์ถัดมา 11:59'
    if i in (15,16,17,18):return 'ก่อนวันศุกร์'
    if i in (19,20):return 'ศุกร์บ่าย'
    if i==21:return 'ความทรงจำ • มื้อก่อน'
    h=14 if 2<=i<=10 else 12 if i in (13,14) else 18
    m=ticks[i]
    prefix='ย้อน ' if i==39 else 'ล่วงหน้า ' if i==1 else ''
    return prefix+('ศุกร์ ' if h==18 else '')+f'{h+m//60:02}:{m%60:02}'
def device(i):
    if i==30:return 'หงาย → คว่ำ'
    if i in (31,32):return 'คว่ำ ห้ามโชว์ยอด'
    if i==33:return 'คว่ำ → หงาย'
    if i==39:return 'ย้อนจอหงาย ตัดสาย +8 ค้าง +12'
    if i in (19,40):return 'แนบหูขวา'
    if i in (21,41):return 'นอกภาพ'
    return 'หงาย'
def tc(f):
    return f'{f//1440:02}:{f//24%60:02}+{f%24:02}'

def sound(i):
    if i>=27 or i==1:return 'งดดนตรี แยกเสียงเงิน สายเข้า และแชต'
    if i>=19:return 'บรรยากาศร้าน เว้นทัพพีแตะจาน'
    return 'ใช้เสียงช้อนกับติ๊งคุมจังหวะข้ามเวลา'
shots,takes,beats,windows=[],[],[],[]
f=0
for i,row in enumerate(source.decode().splitlines(),1):
    sec,visual,camera,acting,sfx,m,role,text,direction,events=row.split('|')
    sid=f'S{i:02}'
    if i in stages: scene=stages[i]
    n=int(float(sec)*24)
    end=f+n
    lead,tail=(2,14 if i==41 else 4) if text else (0,0)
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
    home=i in (15,16,19,20)
    dinner=i==1 or i>=21
    env='T26' if home else 'T28' if dinner else 'T29'
    files=[f'creative/environments/handoff/{env}/scene.json']
    assert all((root/x).exists() for x in files)
    props='ร้านประจำ เก๊กฮวย จานข้าว ทัพพี เก้าอี้คู่ นาฬิกา' if dinner else 'โต๊ะทำงาน ปฏิทิน' if home else 'คาเฟ่ กาแฟเย็น แล็ปท็อป บิล'
    asset='ADAPT '+env+' • MISSING มือถือ UI เงินและสายเข้า '+props
    motion_id=None if m=='—' else m
    if motion_id: assert states[motion_id]!='MISSING'
    actors={9:'ตล',10:'ตล',13:'ตม',14:'ตม',21:'พ',41:''}.get(i,'ต')
    cast=[roster[k]+' ADAPT' for k in actors]
    leadActor='ต้น'
    notes='ต้นซ้าย เก้าอี้ขวา มือถือขวา'
    if home:notes='โต๊ะทำงานบ้านต้น โทรศัพท์เครื่องเดิม'
    if dinner:notes='เก้าอี้พ่อขวา ต้นซ้าย เก๊กฮวยซ้าย มือถือขวา • '+device(i)
    if i==21:notes='พ่อมาถึงก่อน ตักให้ต้นทางซ้าย'
    if i==41:notes='ทั้งสองเก้าอี้ว่าง จานขวายังเต็ม มือถือไปกับต้น'
    elapsed=ticks.get(i)
    amount=None if elapsed is None else elapsed*rate
    s=dict(t,id=sid,takeId=t['id'],scene=scene,tc=tc(f)+'–'+tc(end),visual=visual,camera=camera,
           acting=acting,motion=motion_id,motionStatus=states.get(m,'MANUAL'),motionByActor={leadActor:m} if motion_id else {},
           cast=cast,storyTime=clock(i),minutes=elapsed,amount=amount,phone=device(i),playback=i in (1,21,39),environment=env,candidateFiles=files,
           assetNeeds=asset,sfx=sfx,bgm=sound(i),pause=f'หัว {lead}f ท้าย {tail}f' if text else f'งดพากย์ {n}f',
           lead=lead,tail=tail,voiceWindow=window,continuity=notes,transition='ค้างต่อ' if i in (5,6,36,37) else 'ตัดดำท้าย' if i==41 else 'คัต',
           renderReady=False,status='HOLD • รอ 00 ตรวจบท ภาพ สิทธิ์และเสียง')
    s['pictureRefs']={1:['S28'],13:['S09'],22:['S21'],26:['S21'],30:['S17'],39:['S30'],41:['S26']}.get(i,[])
    s['soundRefs']={1:['S28'],26:['S21'],28:['S17'],39:['S30']}.get(i,[])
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
assert len(shots)==41 and f==130*24
assert all(a['f1']+1==b['f0'] for a,b in zip(shots,shots[1:]))
assert shots[-1]['voiceWindow'][1]<shots[-1]['syncEvents'][0][0]
assert [shots[k-1]['amount'] for k in (9,13,23,25,27,32)]==[3000,6000,100,1500,4500,6000]
assert shots[31]['amount']-shots[29]['amount']==1500
assert not any(e=='ding' for sh in shots[32:] for _,e in sh['syncEvents'])
def local(i):
    sh=shots[i-1]
    return [(n-sh['f0'],e) for n,e in sh['syncEvents']]
assert local(1)==local(28) and shots[0]['frames']==shots[27]['frames']
assert local(39)==local(30)[:1] and local(26)==local(21)
assert all(shots[i-1]['phone'].startswith('คว่ำ') for i in (31,32,33))
p=dict(id=code,title=title,version='R2',series='Bank54',gate='HOLD',scriptStatus='PROPOSAL',fps=24,
       frameConvention='zero-based inclusive, tc end exclusive',sourceSHA256=hashlib.sha256(source).hexdigest(),
       originalSHA256=hashlib.sha256((D/'original.json').read_bytes()).hexdigest(),refs=dict(system='dcf9752',bank='91394f7',motion='8cd2269'),
       tts=dict(enabled=False,input='takes',model=model,profileOverrides={},reuseOnly=[],unresolved=[]),
       meter=dict(bahtPerMinute=rate,stops=["arrival","apology","empty"]),shots=shots,takes=takes,beats=beats,mixWindows=windows,totalFrames=f)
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
