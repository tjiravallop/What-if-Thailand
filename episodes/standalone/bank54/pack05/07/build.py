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

code = 'BANK54_P05_07'
name = code+'_R2'
title = 'กล้องวงจรปิดล้ำหน้า EP1'
source = (D/'shots.psv').read_bytes()
motion = json.loads(subprocess.check_output(['git','show','8cd2269:creative/library/motion/motions.json'],cwd=root))
states = {m['id']:m['status'] for m in motion['motions']}
roster={'ภ':'ภีม 02/02A','น':'น้ำ 03/03A','ว':'วิน 21/21A'}
assert {x.split()[-1] for x in roster.values()} <= set(json.loads((root/'episodes/continuity/pairs.json').read_text()))
original = json.loads((D/'original.json').read_text())
assert [r[0] for r in original['rows']]==list(range(1,17))
roles = {'D':'deadpan','B':'conversational','C':'normal','S':'suspense'}
stages={1:'ใครเดินออกมา',3:'หนึ่งนาที',8:'คำเตือนนิติ',11:'คืนวันศุกร์',13:'สามครั้ง',16:'ชั้นเจ็ด',22:'เสื้อเทา',27:'สายน้ำ',34:'กล้องชั้นหนึ่ง',38:'ถุงดำ',42:'ภาพค้าง',46:'แล้วใคร'}
def view(i):
    if i in (1,3,4,5,6,8,9,16,17,19,20,22,23,24,25,26) or 43<=i<=47:return 'T43','โถงชั้นเจ็ด'
    if 29<=i<=31:return 'T34','ป้อมหน้าคอนโด'
    if 34<=i<=37 or i==48:return 'T37','ล็อบบี้ชั้นหนึ่ง'
    return 'T26','ห้อง 712'
def cast(i):
    if i in (3,4,5,6,16,17,19,33,34,41):return ''
    if i in (29,30,35):return 'น'
    if i==31:return 'นว'
    if i in (36,37,48):return 'ภน'
    return 'ภ'
def state(i):
    return next(v for k,v in [(48,'ค้างล็อบบี้ ไม่เฉลยตัวตน'),(46,'หยุดเวลาเรื่อง ค้างภาพต้นฉบับ'),(42,'ภาพบันทึกจาก S22 ไม่ใช่สด ขยายเฟรมเดียว'),(38,'เวลาจริงช้าลง 4 เท่า บานหลักปิด ถุงอยู่ในครัว มือถือขวา'),(35,'กล้องล็อบบี้ น้ำถือร่มเหลือง ถุงขาวซ้าย เสื้อเทาเข้าจากลิฟต์มือถือขวา'),(32,'สายจบ บานหลักยังปิด'),(29,'น้ำในเวลาจริง ป้อมชั้นหนึ่ง'),(27,'มือถือขวา บานหลักยังปิด'),(22,'เฉพาะในจอ ถุงขวา โบกซ้าย กล้องล็อก'),(16,'กล้องนำ 60 วิ บานจริงปิดเสมอ'),(11,'เสื้อเทา ขาสั้นดำ เคสใส ถุงดำสองปม'),(8,'กระจกนูนมุมเดิมข้าง 712'),(3,'อธิบายกฎ ภาพสาธิต'),(1,'เกริ่นล่วงหน้า') ] if i>=k)
def stamp(t):
    return f'{t//86400%24:02}:{t//1440%60:02}:{t//24%60:02}+{t%24:02}'
base=(3600+14*60)*24
live={16,17,19,20,22,23,24,25,26,34,35,36,37}
def clock(i):
    if i<13:return state(i)
    return stamp(real)+' • '+mode+(' '+stamp(feed) if feed is not None else '')
real=base
def tc(f):
    return f'{f//1440:02}:{f//24%60:02}+{f%24:02}'

def sound(i):
    return 'กล้องไม่มีเสียง ใช้เสียงฝั่งคนดูและสายจริง งดเพลงกลบเสียงเคาะ'
shots,takes,beats,windows=[],[],[],[]
f=0
for i,row in enumerate(source.decode().splitlines(),1):
    sec,visual,camera,acting,sfx,m,role,text,direction,events=row.split('|')
    sid=f'S{i:02}'
    if i in stages: scene=stages[i]
    n=int(float(sec)*24)
    end=f+n
    lead=2 if text else 0
    tail=4 if text else 0
    rate=0 if i<13 or i>=46 else 0.25 if i>=38 else 1
    mode='สด +60 วิ' if i in live else 'ภาพนิ่ง' if i>=42 else 'ปัจจุบัน'
    feed=real+1440 if i in live else still if 42<=i<=47 else lobby if i==48 else None
    if i==22:still=feed+36
    if i==37:lobby=feed+12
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
    env,place=view(i)
    layers=[env]
    files=[f'creative/environments/handoff/{env}/scene.json']
    assert all((root/x).exists() for x in files)
    props={'T43':'บาน 712 กระจกนูน ป้ายบันไดและลิฟต์ กล้องติดเพดาน','T34':'ป้อม ร่มเหลือง ถุงขาว ฝน','T37':'ประตูกระจก ลิฟต์คู่ ร่มเหลือง ถุงขาว','T26':'ห้อง 712 บานห้องน้ำ ถุงดำสองปม โซฟา หน้าต่างฝน'}[env]
    if i in live or i>=42:props+=' กรอบกล้องและเวลาบันทึก'
    if i>=11:props+=' เคสใสมุมร้าว'
    asset=f'ADAPT {env} เป็น{place} • MISSING '+props
    motion_id=None if m=='—' else m
    if motion_id: assert states[motion_id]!='MISSING'
    actors=cast(i)
    people=[roster[k]+' ADAPT' for k in actors]
    leadActor=people[0].split()[0] if people else None
    voice=('น้ำ' if 29<=i<=31 else 'ภีม' if i in (28,38) else 'ผู้เล่า') if text else '—'
    notes=state(i)
    s=dict(t,id=sid,takeId=t['id'],scene=scene,tc=tc(f)+'–'+tc(end),visual=visual,camera=camera,
           acting=acting,motion=motion_id,motionStatus=states.get(m,'MANUAL'),motionByActor={leadActor:m} if motion_id else {},
           cast=people,storyTime=clock(i),view=place,voiceSource=voice,continuityNote=state(i),playback=i in (1,2) or i>=42,environmentLayers=layers,environment=env,candidateFiles=files,
           assetNeeds=asset,sfx=sfx,bgm=sound(i),pause=f'หัว {lead}f ท้าย {tail}f' if text else f'งดพากย์ {n}f',
           lead=lead,tail=tail,voiceWindow=window,continuity=notes,transition='ค้างต่อ' if i in (16,19,22,23,24,25,35,36,43,44,45,46) else 'ตัดดำท้าย' if i==48 else 'คัต',
           renderReady=False,status='HOLD • รอ 00 ตรวจบท ภาพ สิทธิ์และเสียง')
    s['pictureRefs']={1:['S22'],2:['S27'],22:['S09','S12'],35:['S29','S31'],37:['S14'],39:['S12'],48:['S37']}.get(i,['S22'] if 42<=i<=47 else [])
    s['soundRefs']=[]
    s['clockMap']=dict(now24=real if i>=13 else None,feed24=feed,speed=rate,mode=mode if i>=13 else 'intro')
    s['manualAction']={22:'แยกชั้นคนหิ้วถุงและเงาคนข้างในจากแบบภีมเดียวกัน',26:'โบกซ้าย',41:'บานห้องน้ำแง้มเอง',43:'ขยายภาพนิ่งด้วยมือซ้าย'}.get(i)
    s['screenRoles']=['คนถือถุงขวา','เงาในกระจกถือมือถือขวา มือซ้ายเกาะวงกบ'] if i==22 or 42<=i<=47 else []
    if i>=13:
        assert (n*rate)%1==0
        real+=int(n*rate)
    if 42<=i<=47:
        s['freezeSource']=dict(shot='S22',frame=shots[21]['f0']+36,displayFrom=f+(20 if i==42 else 0))
        s['mirrorQC']='ใช้เฟรมเดิม ตรวจมือถือขวา มือซ้ายเกาะวงกบบนจอมือถือก่อนล็อกภาพ'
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
assert len(shots)==48 and f==147.5*24
assert all(a['f1']+1==b['f0'] for a,b in zip(shots,shots[1:]))
events={label:k for x in shots for k,label in x['syncEvents']}
order='k1 k2 k3 crack exit still shut halt look wave incoming endCall alert bagSeen hinge bath glitch snapshot zoom reflection hold'.split()
assert all(events[a]<events[b] for a,b in zip(order,order[1:]))
def instant(key):
    x=next(s for s in shots if s['f0']<=events[key]<=s['f1'])
    c=x['clockMap']
    return c['now24']+(events[key]-x['f0'])*c['speed']
assert all(shots[i-1]['clockMap']['feed24']-shots[i-1]['clockMap']['now24']==1440 for i in live)
assert all(shots[i-1]['clockMap']['feed24']==still for i in range(42,48))
assert instant('hold')==real<instant('crack')+1440<instant('exit')+1440<still
assert still==instant('still')+1440
assert all(0<instant('exit')+1440-instant(k)<15*24 for k in ['bagSeen','hinge','hold'])
links=dict(hallFreeze=dict(shot='S22',offset=36,time=stamp(still)),lobbyFreeze=dict(shot='S37',offset=12,time=stamp(lobby)),futureDoor=stamp(instant('crack')+1440),futureExit=stamp(instant('exit')+1440),hold=stamp(real))
print(links)
assert all(set(x['motionByActor'])<={a.split()[0] for a in x['cast']} for x in shots)
assert all(len(x['cast'])==len(set(x['cast'])) for x in shots)
p=dict(id=code,title=title,version='R2',series='Bank54',gate='HOLD',scriptStatus='PROPOSAL',fps=24,
       frameConvention='zero-based inclusive, tc end exclusive',sourceSHA256=hashlib.sha256(source).hexdigest(),
       originalSHA256=hashlib.sha256((D/'original.json').read_bytes()).hexdigest(),refs=dict(system='dcf9752',bankSHA256=original['workbookSHA256'],motion='8cd2269'),
       tts=dict(enabled=False,input='takes',model=model,profileOverrides={},reuseOnly=[],unresolved=[]),
       timeLinks=links,perceptionEvents=events,shots=shots,takes=takes,beats=beats,mixWindows=windows,totalFrames=f)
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
