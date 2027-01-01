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

code = 'BANK54_P03_07'
name = code+'_R2'
title = 'โหมดออโต้ไพลอต'
source = (D/'shots.psv').read_bytes()
motion = json.loads(subprocess.check_output(['git','show','8cd2269:creative/library/motion/motions.json'],cwd=root))
states = {m['id']:m['status'] for m in motion['motions']}
roster={'ท':'แทน 13/13A','ม':'เมย์ 14/14A','พ':'เพื่อน 26/26A','ห':'หัวหน้า 24/24A'}
assert {x.split()[-1] for x in roster.values()} <= set(json.loads((root/'episodes/continuity/pairs.json').read_text()))
original = json.loads((D/'original.json').read_text())
assert [r[0] for r in original['rows']]==list(range(1,15))
roles = {'D':'deadpan','B':'conversational','C':'normal','S':'suspense'}
stages={1:'ตกงาน',2:'กะพริบตา',8:'วันทำงานที่หายไป',12:'แชตวันศุกร์',16:'สอบอะไรเหรอ',22:'กลับมาทำงาน',26:'ถึงแทนตัวจริง',31:'หน้าที่ของเรา',37:'บ่ายโมง',39:'กะกลางคืน'}
def clock(i):
    if i==1 or 26<=i<=36:
        at=27 if i==1 else i
        seconds=21+sum(durations[25:at-1])
        return f'จันทร์ 12:59:{seconds:04.1f} • คลิปอัดศุกร์ 17:40'
    return next(v for k,v in [(42,'ภาพคำถามสมมติ'),(39,'อังคาร 00:01'),(38,'อังคาร 00:00 → 00:01'),(37,'จันทร์ 13:00'),(25,'จันทร์พักเที่ยง'),(23,'จันทร์สาย'),(22,'จันทร์ 07:29'),(16,'เสาร์ ไม่เปิดออโต้'),(15,'ศุกร์ค่ำ'),(14,'ย้อนศุกร์เที่ยง'),(12,'ศุกร์ค่ำ'),(11,'ผ่านไปหนึ่งปี'),(10,'ตัวอย่างวันทำงาน'),(9,'18:30'),(8,'07:30'),(6,'หลังประชุม'),(5,'ย้อน 10:15'),(4,'12:00'),(2,'ปีที่แล้ว 09:00')] if i>=k)
def view(i):
    if i==1 or 25<=i<=37:return 'T26','ห้องน้ำสำนักงาน'
    if i==10:return 'T26','รถไฟฟ้าตัดเข้าคอนโด'
    if i in (14,16,17,18,19,20,21):return 'T28','ร้านข้าว'
    if i in (8,9,12,13,15,22) or i>=38:return 'T26','คอนโด'
    return 'T46','สำนักงาน'
def cast(i):
    return ('ท ท ทห ท ทพ ทพ - ท ท ท ทห ท ทม ทม ท มท ทม ทม มท ทม มท ท ทพ หทพ ท - ท ท ท ท ท ท ท - - ท - ท - - ท -'.split()[i-1]).replace('-','')
def control(i):
    if i in (1,27,28,29,31,32,33):return 'ออโต้ในคลิป'
    if i in (5,11,13,14):return 'ออโต้ในอดีต'
    if i in (3,8,37):return 'แทน → ออโต้'
    if i==10:return 'ออโต้ → แทน'
    if i==42:return 'สาธิต'
    return 'แทน'
durations=[float(x.split('|')[0]) for x in source.decode().splitlines()]
def tc(f):
    return f'{f//1440:02}:{f//24%60:02}+{f%24:02}'

def sound(i):
    if i in (14,16,17,29,42):return 'ลดเสียงพื้น เผื่อช่องเคาะคู่หรือที่ว่างให้คนรอ'
    if i==1 or i>=25:return 'งดเพลง ใช้ฮัมห้องจริงและกรองเสียงเฉพาะคลิป'
    return 'จังหวะจากสถานที่ ลดใต้คำเล่า'
shots,takes,beats,windows=[],[],[],[]
f=0
for i,row in enumerate(source.decode().splitlines(),1):
    sec,visual,camera,acting,sfx,m,role,text,direction,events=row.split('|')
    sid=f'S{i:02}'
    if i in stages: scene=stages[i]
    n=int(float(sec)*24)
    end=f+n
    lead=2 if text else 0
    tail=(20 if i==42 else 18 if i==16 else 4) if text else 0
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
    if i==1 or 27<=i<=33:layers.append('T46')
    if i==10:layers.append('T25')
    if i==13:layers.append('T28')
    files=[f'creative/environments/handoff/{key}/scene.json' for key in layers]
    assert all((root/x).exists() for x in files)
    props='มือถือ แอป ตารางและโต๊ะ' if i<25 else 'ห้องน้ำ มือถือ UI วิดีโอตั้งส่ง'
    if i in (9,10):props='หมูกระทะ ราวรถไฟฟ้า'
    if 12<=i<=21 or i in (28,29):props='แชต ภาพคู่ บัตรคำ แก้วและผลสอบ'
    if 38<=i<=41:props='เตียง เพดาน โน้ตลายมือ มือถือ'
    if i==42:props='ปุ่มเปิดออโต้'
    asset='ADAPT '+'+'.join(layers)+' เป็น'+place+' • MISSING '+props
    motion_id=None if m=='—' else m
    if motion_id: assert states[motion_id]!='MISSING'
    actors=cast(i)
    people=[roster[k]+' ADAPT' for k in actors]
    leadActor=people[0].split()[0] if people else None
    voice='ออโต้ในคลิป' if 27<=i<=35 else 'เมย์ผ่านผู้เล่า' if i in (16,19,21) else 'แทน' if i==18 else 'อ่านโน้ต' if i==40 else 'ผู้เล่า' if text else '—'
    notes='แทนร่างเดียว ตื่นและทำงานปกติระหว่างเปิดโหมด ตัดข้ามเฉพาะสิ่งที่จำได้'
    if 13<=i<=21:notes='แทนซ้าย เมย์ขวา บัตรมุมยับเดิม เสาร์ไม่มีเสียงเคาะตอบ'
    if i==1 or 26<=i<=36:notes='แทนถือเครื่องวันจันทร์ คนในคลิปคือร่างเดียวกันเมื่อศุกร์ ไม่รู้เรื่องเดตเสาร์'
    if i>=37:notes='เวลาไทย ข้ามวันตอนเที่ยงคืน ลายมือโน้ตตรงกับบัตรคำ' if i!=42 else 'เสียงเคาะย้อนความจำ ไม่กดเปิดจริง'
    s=dict(t,id=sid,takeId=t['id'],scene=scene,tc=tc(f)+'–'+tc(end),visual=visual,camera=camera,
           acting=acting,motion=motion_id,motionStatus=states.get(m,'MANUAL'),motionByActor={leadActor:m} if motion_id else {},
           cast=people,storyTime=clock(i),view=place,voiceSource=voice,control=control(i),playback=i==1 or 27<=i<=35,environmentLayers=layers,environment=env,candidateFiles=files,
           assetNeeds=asset,sfx=sfx,bgm=sound(i),pause=f'หัว {lead}f ท้าย {tail}f' if text else f'งดพากย์ {n}f',
           lead=lead,tail=tail,voiceWindow=window,continuity=notes,transition='ค้างต่อ' if i in (17,32,33,35,40) else 'ตัดดำท้าย' if i==42 else 'คัต',
           renderReady=False,status='HOLD • รอ 00 ตรวจบท ภาพ สิทธิ์และเสียง')
    s['pictureRefs']={1:['S27'],4:['S03'],9:['S08'],16:['S14'],28:['S19'],40:['S28']}.get(i,[])
    s['soundRefs']={1:['S27'],8:['S03'],16:['S14'],29:['S14'],37:['S03'],42:['S14']}.get(i,[])
    if i==10:
        assert states['grab']!='MISSING'
        s['motionSegments']=[dict(actor='แทน',motion='grab',f0=f,f1=f+35),dict(actor='แทน',motion='eatDrink',f0=f+36,f1=end-1)]
    if i==13:
        s['screenOnlyCast']=[roster['ม']+' ADAPT']
        s['cast']=[roster['ท']+' ADAPT']
        s['continuity']='แทนอยู่คนเดียว เมย์และแทนในภาพคู่เป็นรูปนิ่งบนจอเท่านั้น'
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
assert len(shots)==42 and f==144*24
assert all(a['f1']+1==b['f0'] for a,b in zip(shots,shots[1:]))
assert shots[-1]['voiceWindow'][1]<shots[-1]['syncEvents'][0][0]
assert shots[0]['frames']==shots[26]['frames']==72 and shots[0]['cast']==shots[26]['cast']
assert shots[36]['f0']-shots[25]['f0']==(60-21)*24
assert all(len(set(x['cast']))==len(x['cast']) for x in shots)
assert all(control(i)=='แทน' for i in range(16,26))
assert [x['id'] for x in shots if any(e=='tap' for _,e in x['syncEvents'])]==['S14','S16','S29','S42']
for i in (14,16,29,42):
    a,b=shots[i-1]['syncEvents']
    assert b[0]-a[0]==11
p=dict(id=code,title=title,version='R2',series='Bank54',gate='HOLD',scriptStatus='PROPOSAL',fps=24,
       frameConvention='zero-based inclusive, tc end exclusive',sourceSHA256=hashlib.sha256(source).hexdigest(),
       originalSHA256=hashlib.sha256((D/'original.json').read_bytes()).hexdigest(),refs=dict(system='dcf9752',bank='91394f7',motion='8cd2269'),
       tts=dict(enabled=False,input='takes',model=model,profileOverrides={},reuseOnly=[],unresolved=[]),
       schedule=dict(usual='Mon-Fri 07:30–18:30',override='Mon 13:00–24:00',recurring='Tue onwards daily 06:00–24:00'),shots=shots,takes=takes,beats=beats,mixWindows=windows,totalFrames=f)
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
