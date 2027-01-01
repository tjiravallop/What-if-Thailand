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

code = 'BANK54_P03_09'
name = code+'_R2'
title = 'คืนไฟดับที่เขาใหญ่ (EP.2)'
source = (D/'shots.psv').read_bytes()
motion = json.loads(subprocess.check_output(['git','show','8cd2269:creative/library/motion/motions.json'],cwd=root))
states = {m['id']:m['status'] for m in motion['motions']}
roster={'ก':'ก้อง 13/13A','ท':'ก้องถือเทียน 13/13A','ห':'ก้องจากโถง 13/13A','ม':'มิ้นท์ 14/14A','บ':'เบียร์ 01/01A','ฟ':'ฟ้า 02/02A'}
assert {x.split()[-1] for x in roster.values()} <= set(json.loads((root/'episodes/continuity/pairs.json').read_text()))
original = json.loads((D/'original.json').read_text())
assert [r[0] for r in original['rows']]==list(range(1,20))
roles = {'D':'deadpan','B':'conversational','C':'normal','S':'suspense'}
previous=json.loads((D.parent/'08/BANK54_P03_08_R2.json').read_text())
assert previous['handoff']['slots']==roster
stages={1:'ยังมีสี่คน',5:'ใครอยู่กับใคร',12:'ทำไมต้องขวา',20:'เพื่อนกี่ปี',27:'หยุดพูด',30:'สามนิ้ว',33:'ไฟกลับมา',37:'ของที่ยังอยู่'}
replays={3:31,11:20,13:34}
def clock(i):
    if i in replays:return f'ย้อน EP1 S{replays[i]:02}'
    if i>=33:return 'เสาร์ หลังไฟกลับ'
    if i==32:return 'ไฟกลับที่ +12f'
    return 'เสาร์หลัง 22:30 ไฟดับ'
def view(i):
    if i in (13,38):return 'T28','ครัววิลล่า'
    return 'T29','ห้องนั่งเล่นและโถงด้านขวา'
def cast(i):
    if i==21:return 'ทฟ'
    return ('ทหบฟ หท มทบฟ ฟบ ท ท หท ห บห ห ท ฟบ กม ฟท ท ท ทห ทห บฟ ทบ ท ฟท ฟบ ท ท บฟ ท ท ฟบหท ฟบหท ท บฟห หบฟ ห ห บฟ - - หบฟ หบฟ หบฟ'.split()[i-1]).replace('-','')
def candle(i):
    if i==13:return 'ก่อนจุด'
    if i>=31:return 'ตกดับบนพื้น'
    if 20<=i<=27:return 'ซ้ายเอียง น้ำตาเทียนไหล' if i>=21 else 'ซ้ายเริ่มเอียง'
    if i>=28:return 'ซ้ายยกใกล้ปาก'
    return 'ก้องถือซ้าย'
def light(i):
    if i==13:return 'หัวค่ำไฟติด'
    if i==31:return 'มืดสนิท'
    return 'ไฟบ้าน' if i>=32 else 'แสงเทียน'
def tc(f):
    return f'{f//1440:02}:{f//24%60:02}+{f%24:02}'

def sound(i):
    if i>=32:return 'แอร์กลับหลังรีเลย์ ฝนไกล ไม่เติมเพลงปิดอารมณ์'
    if 21<=i<=27:return 'ห้ามเน้นหยดแรกด้วยเสียง ลดฝนตามสายตาฟ้า'
    if i in replays:return 'ยึดเสียงเหตุการณ์เดิม ตัดพากย์เก่าออก'
    return 'ฝนฝั่งกระจกซ้าย ก้องจากโถงหอบขวา ตรวจโมโน'
shots,takes,beats,windows=[],[],[],[]
f=0
for i,row in enumerate(source.decode().splitlines(),1):
    sec,visual,camera,acting,sfx,m,role,text,direction,events=row.split('|')
    sid=f'S{i:02}'
    if i in stages: scene=stages[i]
    n=int(float(sec)*24)
    end=f+n
    lead=2 if text else 0
    tail=(20 if i==41 else 4) if text else 0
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
    props='เคาน์เตอร์และหลอดฟ้า' if env=='T28' else 'เคสเหลือง เก้าอี้ล้ม บานเก็บของ เทียนและขี้ผึ้ง'
    if i in (3,31):props+=' เงาดึง' if i==3 else ' ควันสลาย'
    asset='ADAPT '+env+' เป็น'+place+' • MISSING '+props
    motion_id=None if m=='—' else m
    if motion_id: assert states[motion_id]!='MISSING'
    actors=cast(i)
    people=[roster[k]+' ADAPT' for k in actors]
    leadActor=people[0].split()[0] if people else None
    voice='ผู้เล่า' if text else '—'
    if i in (6,16,17,18,20,21):voice='ก้องถือเทียน'
    if i in (8,10,11,35):voice='ก้องจากโถง'
    if i==9:voice='เบียร์'
    if i in (13,14):voice='ฟ้า'
    if i==30:voice='ฟ้า เบียร์ ก้องจากโถง ผ่านผู้เล่าคนเดียว'
    notes='ซ้ายถือเทียนมือซ้าย ขวาจากโถงมือเปล่า ห้ามสลับแกนหรือกลับภาพ'
    if i in replays:notes=f'ย้อนภาพ EP1 S{replays[i]:02} เท่านั้น ไม่ใช้เสียงพูดเดิม'
    if 21<=i<=30:notes+=' • ขี้ผึ้งค้างบนมือซ้าย ไม่มีแผล ไม่กระพริบตอบหยด'
    if i>=31:notes='ดับบนพื้นแข็งก่อนพรม เคสเหลืองไม่ย้าย ก้องจากโถงคนเดียวหลังควันหาย มิ้นท์ไม่กลับมา'
    notes+=' • เทียนท้ายช็อต '+candle(i)
    s=dict(t,id=sid,takeId=t['id'],scene=scene,tc=tc(f)+'–'+tc(end),visual=visual,camera=camera,
           acting=acting,motion=motion_id,motionStatus=states.get(m,'MANUAL'),motionByActor={leadActor:m} if motion_id else {},
           cast=people,storyTime=clock(i),view=place,voiceSource=voice,candleEnd=candle(i),playback=i in replays,lightEnd=light(i),castSlots=list(actors),environmentLayers=layers,environment=env,candidateFiles=files,
           assetNeeds=asset,sfx=sfx,bgm=sound(i),pause=f'หัว {lead}f ท้าย {tail}f' if text else f'งดพากย์ {n}f',
           lead=lead,tail=tail,voiceWindow=window,continuity=notes,transition='ค้างต่อ' if i in (15,18,22,25,40) else 'ตัดดำท้าย' if i==41 else 'คัต',
           renderReady=False,status='HOLD • รอ 00 ตรวจบท ภาพ สิทธิ์และเสียง')
    s['pictureRefs']={22:['S21'],24:['S21'],36:['S26'],39:['S01'],40:['S39']}.get(i,[])
    s['soundRefs']=[]
    s['ep1PictureRef']=f'S{replays[i]:02}' if i in replays else 'S41' if i==1 else None
    s['ep1SoundRef']=f'S{replays[i]:02}' if i in replays else 'S36' if i==8 else None
    if i==30:s['motionByActor']={roster[k].split()[0]:'point' for k in 'ฟบห'}
    if i in replays:
        s['motionByActor']=previous['shots'][replays[i]-1]['motionByActor'].copy()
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
assert all(shots[0][k]==previous['shots'][-1][k] for k in ('castSlots','candleEnd'))
for now,old in replays.items():
    x,y=shots[now-1],previous['shots'][old-1]
    assert x['castSlots']==y['castSlots'] and x['frames']<=y['frames']
    assert all([t-x['f0']+y['f0'],event] in y['syncEvents'] for t,event in x['syncEvents'])
assert all(len(set(x['castSlots']))==len(x['castSlots']) for x in shots)
assert all('ม' not in cast(i) for i in range(1,42) if i not in replays)
assert all('ท' not in cast(i) for i in range(32,42))
assert [i for i in range(1,42) if 'ท' in cast(i) and 'ห' in cast(i)]==[1,2,7,17,18,29,30]
events={e:k for x in shots for k,e in x['syncEvents']}
assert events['wax1']<events['tug']<events['wax2']<events['vote']<events['smoke']<events['fall']<events['dark']<events['power']
assert events['power']-events['dark']==28
assert len(shots[29]['motionByActor'])==3
p=dict(id=code,title=title,version='R2',series='Bank54',gate='HOLD',scriptStatus='PROPOSAL',fps=24,
       frameConvention='zero-based inclusive, tc end exclusive',sourceSHA256=hashlib.sha256(source).hexdigest(),
       originalSHA256=hashlib.sha256((D/'original.json').read_bytes()).hexdigest(),refs=dict(system='dcf9752',bank='91394f7',motion='8cd2269'),
       tts=dict(enabled=False,input='takes',model=model,profileOverrides={},reuseOnly=[],unresolved=[]),
       handoff=dict(part=2,previousId=previous['id'],slots=roster,power='กลับมา',survivors=['ห','บ','ฟ'],final=True),shots=shots,takes=takes,beats=beats,mixWindows=windows,totalFrames=f)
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
