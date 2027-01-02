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

code = 'BANK54_P04_06'
name = code+'_R2'
title = 'ร่มคันที่สาม'
source = (D/'shots.psv').read_bytes()
motion = json.loads(subprocess.check_output(['git','show','8cd2269:creative/library/motion/motions.json'],cwd=root))
states = {m['id']:m['status'] for m in motion['motions']}
roster={'ป':'ปอ 13/13A','ด':'เด็ก 04/04A','ม':'แม่ 14/14A','ร':'คนเรือ 24/24A'}
assert {x.split()[-1] for x in roster.values()} <= set(json.loads((root/'episodes/continuity/pairs.json').read_text()))
original = json.loads((D/'original.json').read_text())
assert [r[0] for r in original['rows']]==list(range(1,30))
roles = {'D':'deadpan','B':'conversational','C':'normal','S':'suspense'}
stages={1:'คำถามของแม่',2:'กฎของร่ม',8:'สว่าน',12:'คนใต้ร่ม',16:'ผิดทาง',19:'ตะขอว่าง',23:'มาจากไหน',30:'ท่าน้ำ',32:'คำที่แม่กลั้นไว้',35:'ฝากบอก',40:'คนส่งข่าว',43:'หยดสุดท้าย',48:'คืนฝนตก'}
def clock(i):
    if i==1:return 'ล่วงหน้า S27'
    if i<=7:return 'ภาพประกอบกฎ'
    if i in (30,31):return 'ก่อนฝนตก ย้อนจาก S29'
    if i>=48:return 'อีกคืน'
    return next(v for k,v in [(43,'หลังฝนหยุด'),(32,'ฝนซา'),(19,'ถึงรั้ว ฝนหนัก'),(16,'ระหว่างทาง'),(8,'ฝนหนักที่ป้าย')] if i>=k)
def view(i):
    if i in (4,5,6,7):return 'T34','แผนที่และภาพสาธิต'
    if i in (30,31):return 'T34','ท่าน้ำหลังป้าย'
    if 2<=i<=15 or i>=48:return 'T34','ป้ายรถเมล์ริมคลอง'
    if 16<=i<=18:return 'T34','ซอยผ่านตลาดปิด'
    return 'T34','รั้วบ้านไม้ริมคลอง'
def cast(i):
    return ('ม - ด - - - - ป ป ป ป ด ปด ป ด ปด ปด ปด ปด - ด มดป ม ป ป มป ม มด ป - ร ม ม ปด ดป มด ดป ดม ด ป ปม ม ป ด ปม มป ม - -'.split()[i-1]).replace('-','')
def state(i):
    if i==1:return state(27)
    if i<=7:return 'ภาพสมมติ ยังไม่เปิดหน้าเด็ก'
    if i in (30,31):return 'ก่อนฝน ร่มดำพับ คนเรือไม่กาง'
    if i<=9:return 'ร่มดำพับพิงเสา'
    if i==20:return 'ร่มแดงและฟ้าแขวนอยู่ ขอที่สามว่าง ปอถือร่มดำนอกกรอบ'
    if i<=42:return 'ปอมือขวาถือร่มกาง • '+('เด็กอยู่ซี่ซ้าย' if i<21 else 'เด็กนอกบ้าน แม่ในรั้ว')
    if i==43:return 'ฝนหยุดก่อนหุบ ด้ามอยู่มือขวา'
    if i==44:return 'ปอยังถือร่มพับ เด็กจาง'
    if i==45:return 'วางร่มพับก่อนปล่อยมือ'
    if i==46:return 'แม่กอดร่มดำ'
    if i==47:return 'แม่แขวนดำที่ขอต่ำ'
    return 'ร่มลายทางคนละคัน'
def rain(i):
    if i in (30,31):return 'ก่อนฝน'
    if 32<=i<=42:return 'ปรอย'
    if 43<=i<=47:return 'หยุด'
    return 'หนัก'
def tc(f):
    return f'{f//1440:02}:{f//24%60:02}+{f%24:02}'

def sound(i):
    if i in (30,31):return 'เสียงน้ำคลอง ไม่มีฝน'
    if 43<=i<=47:return 'ตัดฝน คงน้ำจากชายคา ไม่มีดนตรี'
    return 'ใช้ฝนตามระยะกล้อง ลดใต้คำพากย์ งดเสียงหลอก'
shots,takes,beats,windows=[],[],[],[]
f=0
for i,row in enumerate(source.decode().splitlines(),1):
    sec,visual,camera,acting,sfx,m,role,text,direction,events=row.split('|')
    sid=f'S{i:02}'
    if i in stages: scene=stages[i]
    n=int(float(sec)*24)
    end=f+n
    lead=2 if text else 0
    tail={44:10,49:8}.get(i,4) if text else 0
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
    props='ป้ายรถเมล์ ท่าน้ำ ร่มดำพับได้ สายดาวเหลือง ย่ามช่าง สว่าน'
    if i in (4,5,6,7):props='แผนที่สมมติ ไอคอนมือและร่ม'
    if 16<=i<=18:props+=' แผงตลาดปิด เสาซอย'
    if i==1 or (19<=i<=47 and i not in (30,31)):props+=' บ้านไม้ รั้วสนิม ตะขอดาวต่ำ ร่มแดงและฟ้า'
    if i>=48:props='ป้ายเดิม ร่มลายทาง'
    asset=f'ADAPT {env} เป็น{place} • MISSING '+props
    motion_id=None if m=='—' else m
    if motion_id: assert states[motion_id]!='MISSING'
    actors=cast(i)
    people=[roster[k]+' ADAPT' for k in actors]
    leadActor=people[0].split()[0] if people else None
    voice=next((who for who,ids in [('ปอ',(13,14,24,25,29,41,42)),('แม่',(1,23,27,28,32,33)),('เด็ก',(35,37,38,39,44))] if i in ids),'ผู้เล่า') if text else '—'
    notes='สายดาวเหลืองติดด้ามดำ ย่ามอยู่สะโพกซ้าย'
    if i==1 or (21<=i<=44 and i not in (30,31)):notes+=' • บ้านขวา ปอซ้าย เด็กชิดเสานอกบ้าน รั้วเปิดเข้าบ้าน S45'
    if 45<=i<=47:notes+=' • ไม่มีเด็กแล้ว เปิดรั้วเข้าด้านใน'
    if 35<=i<=44:notes+=' • แม่เห็นเด็กแต่ได้ยินเฉพาะปอ'
    if i>=48:notes='ป้ายเดิม ร่มใหม่ ไม่มีดาว'
    notes+=' • '+state(i)
    s=dict(t,id=sid,takeId=t['id'],scene=scene,tc=tc(f)+'–'+tc(end),visual=visual,camera=camera,
           acting=acting,motion=motion_id,motionStatus=states.get(m,'MANUAL'),motionByActor={leadActor:m} if motion_id else {},
           cast=people,storyTime=clock(i),view=place,voiceSource=voice,continuityNote=state(i),rain=rain(i),playback=i in (1,30,31),environmentLayers=layers,environment=env,candidateFiles=files,
           assetNeeds=asset,sfx=sfx,bgm=sound(i),pause=f'หัว {lead}f ท้าย {tail}f' if text else f'งดพากย์ {n}f',
           lead=lead,tail=tail,voiceWindow=window,continuity=notes,transition='ค้างต่อ' if i in (2,10,24,37,41,48) else 'ตัดดำท้าย' if i==49 else 'คัต',
           renderReady=False,status='HOLD • รอ 00 ตรวจบท ภาพ สิทธิ์และเสียง')
    s['pictureRefs']={1:['S27'],15:['S14'],20:['S02'],27:['S23'],30:['S02'],31:['S08'],36:['S35'],42:['S33'],47:['S20'],48:['S02']}.get(i,[])
    s['soundRefs']={1:['S27'],18:['S15'],48:['S02']}.get(i,[])
    extraMotion={43: 'ด้ามนิ่ง ผ้าหุบ', 45: 'แม่เปิดรั้วเข้าด้านในแล้วทรุด'}.get(i)
    if extraMotion:
        s['manualAction']=extraMotion
        s['continuity']+=' • คีย์เพิ่ม '+extraMotion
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
assert len(shots)==49 and f==157*24
assert all(a['f1']+1==b['f0'] for a,b in zip(shots,shots[1:]))
assert takes[0]['cacheKey']==takes[26]['cacheKey']
assert all(shots[0][k]==shots[26][k] for k in ('frames','acting','sfx','camera','spokenText','rain'))
events={label:k for x in shots for k,label in x['syncEvents']}
assert events['open']<events['land']<events['rainStop']<events['fold']<events['fade']<events['place']<events['release']<events['hang']
assert shots[43]['voiceWindow'][1]<events['fade']
assert shots[-1]['voiceWindow'][1]<events['black']
assert all('ด' not in cast(i) for i in range(45,50))
assert all(state(i).startswith('ปอมือขวา') and rain(i)!='หยุด' for i in range(10,43) if i not in (20,30,31))
assert all(len(x['cast'])==len(set(x['cast'])) for x in shots)
p=dict(id=code,title=title,version='R2',series='Bank54',gate='HOLD',scriptStatus='PROPOSAL',fps=24,
       frameConvention='zero-based inclusive, tc end exclusive',sourceSHA256=hashlib.sha256(source).hexdigest(),
       originalSHA256=hashlib.sha256((D/'original.json').read_bytes()).hexdigest(),refs=dict(system='dcf9752',bank='91394f7',motion='8cd2269'),
       tts=dict(enabled=False,input='takes',model=model,profileOverrides={},reuseOnly=[],unresolved=[]),
       umbrellaEvents=events,shots=shots,takes=takes,beats=beats,mixWindows=windows,totalFrames=f)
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
