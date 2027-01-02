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

code = 'BANK54_P05_03'
name = code+'_R2'
title = 'มากันกี่คนครับ'
source = (D/'shots.psv').read_bytes()
motion = json.loads(subprocess.check_output(['git','show','8cd2269:creative/library/motion/motions.json'],cwd=root))
states = {m['id']:m['status'] for m in motion['motions']}
roster={'ต':'ต้น 02/02A','ม':'มายด์ 03/03A','ป':'ตำรวจ 22/22A','ง':'ผู้โดยสาร 21/21A','พ':'พนักงาน 01/01A','ล':'ลูกค้า 13/13A','ก':'เพื่อนหนึ่ง 14/14A','ข':'เพื่อนสอง 04/04A','ค':'เพื่อนสาม 05/05A','ด':'เงาหนึ่ง 06/06A','ท':'เงาสอง 07/07A','ส':'เงาสาม 08/08A','ร':'พนักงานปั๊ม 24/24A'}
assert {x.split()[-1] for x in roster.values()} <= set(json.loads((root/'episodes/continuity/pairs.json').read_text()))
original = json.loads((D/'original.json').read_text())
assert [r[0] for r in original['rows']]==list(range(1,29))
roles = {'D':'deadpan','B':'conversational','C':'normal','S':'suspense'}
stages={1:'สายที่ไม่ควรเข้า',3:'นับเฉพาะคนเป็น',7:'โต๊ะสี่ที่',13:'สองคนครับ',17:'หลังซ้าย',20:'หกนาทีที่ปั๊ม',26:'ด่านตรวจ',30:'เสียงคลิก',36:'เบอร์แปลก',39:'ผ้าห่ม',43:'นับใหม่',47:'กระจก',51:'ครบแล้ว',54:'ถึงคุณ'}
def clock(i):
    if i<=2:return 'เกริ่นล่วงหน้า'
    if i<=12:return 'ตัวอย่างกฎ'
    if i<=16:return '21:00'
    if i<=19:return '23:30'
    if i in (39,40):return 'ย้อนระหว่าง 23:52–23:58'
    if i<=22:return '23:52'
    if i<=25:return '23:58'
    if i<=35 or i in (44,45):return '00:08'
    return 'หลังด่าน' if i<=53 else 'คำถามผู้ชม'
def view(i):
    if 3<=i<=16:return 'T28','หมูกระทะ' if i<=12 else 'ร้านข้าวข้างทาง'
    if i in (22,38,41):return 'T34','ร้านในปั๊ม'
    if i in (1,17,18,21,24,28,30,39,40,45,47,48):return 'T31','เบาะหลัง'
    return 'T32','ห้องโดยสารหน้า'
def cast(i):
    if i==50:return 'ตง'
    return ('ม ต ลพ ลพ พ กขค พล ล ลดทส กขค กขคลดทส ลดทส ตม พตม ตม ตม มต ม - ต ม ต ต ต ต ต ปต ต ตป ง ต ปตง ปต ต ต ต ต ม ม ม มร ต ต ตป ง ต - งต งต ต งต งต ต - -'.split()[i-1]).replace('-','')
def state(i):
    if i<=2:return 'ภาพเกริ่นคนละเวลา เสียงคลิกขวาเฉพาะ S02'
    if i<=12:return 'เพื่อนสามคนอยู่นอกกลุ่มตอนตอบ เติมสามร่างเมื่อจบคำว่าสี่ หายเมื่อผู้ตอบออกจากร้าน'
    if i<=16:return 'ต้นกับมายด์อยู่ด้วยกันขณะตอบ จึงไม่มีใครเพิ่ม'
    if i in (39,40):return 'มุมย้อนหลังต้นลงไปแล้ว มายด์ปลดสายออกซ้าย ทิ้งหมอนไว้ใต้ผ้า'
    if i<=22:return 'มายด์อยู่หลังซ้าย พิงหมอนสีครีม ถุงผ้าหน้าซ้าย'
    if i<=28:return 'ในรถมีต้นคนเดียว ผ้าคลุมหมอนซ้าย ขวาว่าง'
    if i in (29,44):return 'ก่อนตอบหนึ่งคน หลังตอบเติมหนึ่งหลังขวา'
    if i in (38,41):return 'มายด์ยืมมือถือสีดำที่ปั๊ม เครื่องลายดอกยังอยู่ในรถ'
    return 'คนเป็นหนึ่ง ผู้โดยสารหลังขวาหนึ่ง หมอนหลังซ้าย ต้นไม่ลงรถ' if i<=53 else 'นอกเรื่อง ไม่เติมร่าง'
def tc(f):
    return f'{f//1440:02}:{f//24%60:02}+{f%24:02}'

def sound(i):
    return 'ไม่มีเพลง เว้นย่านคำพูด คลิกต้องชัดเมื่อฟังโมโน' if i>=26 or i<=2 else 'เน้นเสียงสถานที่'
shots,takes,beats,windows=[],[],[],[]
f=0
for i,row in enumerate(source.decode().splitlines(),1):
    sec,visual,camera,acting,sfx,m,role,text,direction,events=row.split('|')
    sid=f'S{i:02}'
    if i in stages: scene=stages[i]
    n=int(float(sec)*24)
    end=f+n
    lead=(8 if i==2 else 2) if text else 0
    tail=(12 if i==49 else 10 if i in (29,44) else 4) if text else 0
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
    props={'T28':'เตา เก้าอี้ ตะเกียบ ผนังกระจก' if i<=12 else 'โต๊ะริมทาง ป้ายเขาใหญ่','T31':'สายล็อกแยกสองข้าง หมอนครีม ผ้าเบจ','T32':'พวงมาลัยขวา ถุงผ้า โทรศัพท์ลายดอก จอกลาง กระจกเงา ถนนกลางคืน','T34':'ปั๊มกลางคืน เสาร้าน เครื่องยืม'}[env]
    if 26<=i<=35 or i in (44,45):props+=' ด่าน ไฟฉาย กรวย'
    if i in (21,24,28,47,48,52):props+=' ภาพสะท้อนแยกชั้น'
    asset=f'ADAPT {env} เป็น{place} • MISSING '+props
    motion_id=None if m=='—' else m
    if motion_id: assert states[motion_id]!='MISSING'
    actors=cast(i)
    people=[roster[k]+' ADAPT' for k in actors]
    leadActor=people[0].split()[0] if people else None
    voice=next((who for who,ids in [('ต้น',(16,29,31,44)),('พนักงาน',(7,14)),('ลูกค้า',(8,)),('ตำรวจ',(27,32,33)),('มายด์',(37,38,39,41,42,46,49)),('ผู้โดยสาร',(51,52))] if i in ids),'ผู้เล่า') if text else '—'
    notes=state(i)
    if i<=2 or 17<=i<=53:notes+=' • ซ้ายขวายึดทิศรถ ตรวจมุมย้อนและกระจกแยกกัน'
    s=dict(t,id=sid,takeId=t['id'],scene=scene,tc=tc(f)+'–'+tc(end),visual=visual,camera=camera,
           acting=acting,motion=motion_id,motionStatus=states.get(m,'MANUAL'),motionByActor={leadActor:m} if motion_id else {},
           cast=people,storyTime=clock(i),view=place,voiceSource=voice,continuityNote=state(i),playback=i in (1,2,39,40,44,45),environmentLayers=layers,environment=env,candidateFiles=files,
           assetNeeds=asset,sfx=sfx,bgm=sound(i),pause=f'หัว {lead}f ท้าย {tail}f' if text else f'งดพากย์ {n}f',
           lead=lead,tail=tail,voiceWindow=window,continuity=notes,transition='ค้างต่อ' if i in (4,9,15,32,47,51) else 'ตัดดำท้าย' if i==55 else 'คัต',
           renderReady=False,status='HOLD • รอ 00 ตรวจบท ภาพ สิทธิ์และเสียง')
    s['pictureRefs']={1:['S18'],2:['S46'],9:['S03'],24:['S21'],28:['S24'],39:['S22'],40:['S24'],44:['S29'],45:['S30'],47:['S40'],48:['S32']}.get(i,[])
    s['soundRefs']={2:['S30'],44:['S29'],45:['S30']}.get(i,[])
    s['manualAction']={8:'เติมสามร่างพ้นกรอบ',12:'ซ่อนสามร่าง',29:'เติมผู้โดยสารหนึ่งคนนอกกรอบ',40:'ผ้าตกคลุมหมอน',48:'สบตาผ่านกระจก',49:'มือซ้ายผ่านช่องกลาง แตะจอโดยสายยังพาดอก'}.get(i)
    if i==50:s['manualAction']='ต่อแขนซ้ายผู้โดยสาร 21 จาก S49 สายยังพาดอก'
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
assert len(shots)==55 and f==160*24
assert all(a['f1']+1==b['f0'] for a,b in zip(shots,shots[1:]))
events={label:k for x in shots for k,label in x['syncEvents'] if x['id'] not in ('S44','S45')}
assert events['alone'] < events['answer'] < events['fill'] < events['rightClick'] < events['connect'] < events['eyes'] < events['hangup']
assert events['unclip'] < events['pillow'] < events['passengerOut']
assert takes[28]['cacheKey']==takes[43]['cacheKey']
for a,b in [(28,43),(29,44)]:
    assert shots[a]['frames']==shots[b]['frames']
    assert [(k-s['f0'],label) for s in [shots[a]] for k,label in s['syncEvents']]==[(k-s['f0'],label) for s in [shots[b]] for k,label in s['syncEvents']]
assert shots[48]['voiceWindow'][1]<events['hangup']
assert not any('ง' in cast(i) for i in range(17,30))
assert all(set(x['motionByActor'])<={a.split()[0] for a in x['cast']} for x in shots)
assert all(len(x['cast'])==len(set(x['cast'])) for x in shots)
p=dict(id=code,title=title,version='R2',series='Bank54',gate='HOLD',scriptStatus='PROPOSAL',fps=24,
       frameConvention='zero-based inclusive, tc end exclusive',sourceSHA256=hashlib.sha256(source).hexdigest(),
       originalSHA256=hashlib.sha256((D/'original.json').read_bytes()).hexdigest(),refs=dict(system='dcf9752',bankSHA256=original['workbookSHA256'],motion='8cd2269'),
       tts=dict(enabled=False,input='takes',model=model,profileOverrides={},reuseOnly=[],unresolved=[]),
       perceptionEvents=events,shots=shots,takes=takes,beats=beats,mixWindows=windows,totalFrames=f)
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
