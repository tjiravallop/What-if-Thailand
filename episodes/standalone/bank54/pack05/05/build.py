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

code = 'BANK54_P05_05'
name = code+'_R2'
title = 'เลขหนึ่งที่หลังมือ'
source = (D/'shots.psv').read_bytes()
motion = json.loads(subprocess.check_output(['git','show','8cd2269:creative/library/motion/motions.json'],cwd=root))
states = {m['id']:m['status'] for m in motion['motions']}
roster={'น':'นนท์ 13/13A','ม':'แม่ 27/27A','พ':'พ่อ 22/22A','ห':'หัวหน้า 24/24A','ล':'ลูกน้อง 02/02A'}
assert {x.split()[-1] for x in roster.values()} <= set(json.loads((root/'episodes/continuity/pairs.json').read_text()))
original = json.loads((D/'original.json').read_text())
assert [r[0] for r in original['rows']]==list(range(1,19))
roles = {'D':'deadpan','B':'conversational','C':'normal','S':'suspense'}
stages={1:'สิบปี',3:'ตัวเลขไม่บอกชื่อ',8:'คืนนั้น',13:'สองเรื่อง',15:'ข้าวผัด',19:'คำขอโทษ',23:'กระเป๋าบนรถ',27:'จานใบเดิม',32:'อีกแต้ม',37:'เสียงในครัว',39:'อีกด้านของรั้ว',43:'มือที่เตรียมโบก',46:'ห้องเดิม',50:'หลังมือ',52:'มื้อเย็น'}
def clock(i):
    if i in (37,38):return 'คืน ม.6 จากครัว ขนาน S11–12'
    if i in (40,41):return 'ปีเก่า ต่อจาก S25–26'
    return next(v for k,v in [(52,'ค่ำวันเสาร์'),(27,'บ่ายวันเสาร์ครบรอบสิบปี'),(23,'หลายปีก่อนวันครบรอบ'),(21,'เช้าวันเสาร์ครบรอบสิบปี'),(20,'หลายปีที่กลับบ้าน'),(19,'ไม่กี่เดือนต่อมา'),(15,'หนึ่งสัปดาห์หลังทะเลาะ'),(13,'เช้าหลังทะเลาะ'),(9,'คืน ม.6'),(8,'อายุ 28'),(3,'ตัวอย่างกฎ แยกจากนนท์'),(1,'ล่วงหน้า S21–22') ] if i>=k)
def view(i):
    if i<=2 or 19<=i<=22:return 'T34','มุมรูปพ่อที่วัด'
    if i<=8:return 'T27','สำนักงาน'
    if i==13:return 'T26','ห้องนอน'
    if i in (24,45):return 'T31','เบาะหลังรถ'
    if i in (25,26):return 'T32','มุมจากรถออกจากรั้ว'
    if i in (37,38):return 'T28','ครัวข้างโต๊ะ'
    if i in (23,40,41,43,44,52):return 'T34','ลานบ้านกับรั้ว'
    if 27<=i<=42:return 'T29','แคร่หน้าบ้าน'
    return 'T28','โต๊ะข้างครัว'
def cast(i):
    return 'น น หล ห ล ห ห น นพ พน นพ พ น น พน พ น น - น น น นม น ม ม นม มน มน นม น มน มน มน น ม มนพ ม มน ม ม มน นม ม น นม นม นม มน นม มน นม มน'.split()[i-1].replace('-','')
def mark(i):
    if 3<=i<=7:return 'สาธิตหัวหน้า 3→4 แยกจากนนท์'
    if 9<=i<=12 or i in (37,38):return 'ไม่เห็นหลังมือซ้ายนนท์'
    if i<=16 and i>=13:return '2'
    if i==17:return '2→1'
    if i==50:return '1→ว่าง'
    return '1' if i<50 else 'ว่าง'
def state(i):
    return next(v for k,v in [(52,'รถจอด กระเป๋าในบ้าน สองที่นั่ง'),(48,'มือซ้ายลูกเหนือไหล่แม่ แม่ลูบหัวด้วยขวา'),(46,'กระเป๋าในบ้านหลังวาง'),(45,'มือขวายกกระเป๋าจากเบาะหลัง'),(43,'แม่ยกขวาเตรียมโบก กระเป๋ายังอยู่ในรถ'),(40,'เหตุการณ์เก่า รั้วจากในบ้าน แม่ลดมือขวา'),(39,'แม่ขวาจอ นนท์ซ้ายจอ'),(37,'ย้อนหลังจากครัว ไม่เพิ่มแต้มซ้ำ'),(27,'จานขอบฟ้าใบเดิม แม่ขวา ลูกซ้าย กระเป๋าอยู่บนรถ'),(23,'กลับวันเดียว ไม่เคยเอากระเป๋าลง โบกขวา'),(19,'พ่ออยู่ในภาพถ่ายเท่านั้น'),(15,'พ่อขวา ลูกซ้าย จานขอบฟ้าบิ่น'),(9,'นนท์อายุ 18 มือขวาปัดกรอบ แม่อยู่นอกกรอบ'),(8,'นนท์อายุ 28'),(3,'มุกออฟฟิศ'),(1,'เกริ่นจากวัด') ] if i>=k)
def tc(f):
    return f'{f//1440:02}:{f//24%60:02}+{f%24:02}'

def sound(i):
    return 'ใช้เสียงสถานที่ เลขเปลี่ยนแบบเงียบ ห้ามมีดนตรีทับเสียงเขียงและจาน'
shots,takes,beats,windows=[],[],[],[]
f=0
for i,row in enumerate(source.decode().splitlines(),1):
    sec,visual,camera,acting,sfx,m,role,text,direction,events=row.split('|')
    sid=f'S{i:02}'
    if i in stages: scene=stages[i]
    n=int(float(sec)*24)
    end=f+n
    lead=2 if text else 0
    tail=(12 if i==10 else 4) if text else 0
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
    props={'T26':'เตียง ผ้าห่ม','T28':'โต๊ะ ครัว เขียง ใบเลือกคณะ กรอบรูป จานขอบฟ้า' if i<39 else 'กระเป๋า โต๊ะอาหาร จานขอบฟ้า','T27':'โต๊ะสำนักงาน แฟ้ม','T31':'กระเป๋าเดินทาง','T32':'รั้วในกระจก','T29':'แคร่ ส้มโอ จานขอบฟ้า รถ กระเป๋า','T34':'รูปพ่อและลานวัด' if i<=22 else 'รั้ว รถ ถุงฝาก กระเป๋า'}[env]
    props+=' ตัวเลขแนบหลังมือซ้าย เสื้อผ้าและวัยตามเวลา'
    asset=f'ADAPT {env} เป็น{place} • MISSING '+props
    motion_id=None if m=='—' else m
    if motion_id: assert states[motion_id]!='MISSING'
    actors=cast(i)
    people=[roster[k]+' ADAPT' for k in actors]
    leadActor=people[0].split()[0] if people else None
    voice=next((who for who,ids in [('ลูกน้อง',(5,)),('พ่อ',(16,)),('นนท์',(11,21,30,31,35,37,46,47,48)),('แม่',(25,29,33,34,36,39,40,41,42,49))] if i in ids),'ผู้เล่า') if text else '—'
    notes=state(i)+' • '+mark(i)+' • เลขติดหลังมือเท่านั้น ห้ามกลับภาพ'
    s=dict(t,id=sid,takeId=t['id'],scene=scene,tc=tc(f)+'–'+tc(end),visual=visual,camera=camera,
           acting=acting,motion=motion_id,motionStatus=states.get(m,'MANUAL'),motionByActor={leadActor:m} if motion_id else {},
           cast=people,storyTime=clock(i),view=place,voiceSource=voice,continuityNote=state(i),playback=i in (1,2,37,38,40,41),environmentLayers=layers,environment=env,candidateFiles=files,
           assetNeeds=asset,sfx=sfx,bgm=sound(i),pause=f'หัว {lead}f ท้าย {tail}f' if text else f'งดพากย์ {n}f',
           lead=lead,tail=tail,voiceWindow=window,continuity=notes,transition='ค้างต่อ' if i in (11,15,21,29,37,48,49,50) else 'ตัดดำท้าย' if i==53 else 'คัต',
           renderReady=False,status='HOLD • รอ 00 ตรวจบท ภาพ สิทธิ์และเสียง')
    s['pictureRefs']={1:['S21'],2:['S22'],17:['S13'],28:['S15'],37:['S11'],38:['S12'],40:['S25','S26'],44:['S25'],45:['S24'],50:['S17'],52:['S40']}.get(i,[])
    s['soundRefs']={2:['S22'],28:['S15'],37:['S11'],38:['S12'],40:['S26']}.get(i,[])
    s['handMark']=mark(i)
    s['manualAction']={10:'ปัดด้วยขวา',17:'เลขเปลี่ยนตามผิว',32:'แตะข้อมือ',37:'หยุดหั่น',44:'ยกมือขวาครึ่งทาง',48:'กอด',49:'ลูบหัว',50:'เลขจางจนหมด'}.get(i)
    if i==10:
        s['manualAction']='แขนขวานนท์ปัดกรอบ กรอบหมุนตกถึงพื้นก่อนพ่อสะดุ้ง'
        s['secondaryMotion']={'พ่อ':m}
        s.update(motion=None,motionStatus='MANUAL',motionByActor={'พ่อ':m})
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
assert len(shots)==53 and f==177*24
assert all(a['f1']+1==b['f0'] for a,b in zip(shots,shots[1:]))
events={label:k for x in shots if not x['playback'] for k,label in x['syncEvents']}
order='frame chop chop2 stop plate twoToOne plateAgain waveStart bagOut bagDown hug fade clear'.split()
assert all(events[a]<events[b] for a,b in zip(order,order[1:]))
assert takes[10]['cacheKey']==takes[36]['cacheKey']
def offsets(i):
    s=shots[i-1]
    return [k-s['f0'] for k,_ in s['syncEvents']]
assert offsets(11)==offsets(37)==[5,19,45]
assert offsets(15)==offsets(28)==[21]
assert all(x['handMark']=='1' for x in shots[17:49] if x['id'] not in ('S37','S38'))
assert not shots[49]['spokenText'] and events['clear']<shots[50]['f0']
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
