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

code = 'BANK54_P05_06'
name = code+'_R2'
title = 'ตัวเลขที่รอวันเข้าใจ'
source = (D/'shots.psv').read_bytes()
motion = json.loads(subprocess.check_output(['git','show','8cd2269:creative/library/motion/motions.json'],cwd=root))
states = {m['id']:m['status'] for m in motion['motions']}
roster={'ด':'ดิน 02/02A','ป':'ปั้น 13/13A','ล':'ลุงอู่ 22/22A','พ':'เพื่อน 01/01A','ข':'คนขาย 14/14A','ช':'ผู้เช่า 24/24A'}
assert {x.split()[-1] for x in roster.values()} <= set(json.loads((root/'episodes/continuity/pairs.json').read_text()))
original = json.loads((D/'original.json').read_text())
assert [r[0] for r in original['rows']]==list(range(1,19))
roles = {'D':'deadpan','B':'conversational','C':'normal','S':'suspense'}
stages={1:'สิ้นเดือนคืน',3:'เวลาของคนฟัง',6:'สมุดของดิน',9:'ยี่สิบ',14:'ยี่สิบสี่',20:'ยี่สิบเจ็ด',24:'สายวันเกิด',28:'เสื้อเปลี่ยน',30:'บ้านที่มีคนอื่นอยู่',33:'เสียงที่เคยได้ยิน',36:'ใบสุดท้าย',41:'วันที่ตรงกัน',47:'สองพี่น้อง',52:'คราวนี้',54:'ถึงคนดู'}
def clock(i):
    return next(v for k,v in [(47,'13 เม.ย. อายุ 28 กลับโรงพยาบาล'),(30,'13 เม.ย. อายุ 28 บ้านเดิม'),(27,'13 เม.ย. อายุ 28 ถึงโรงพยาบาล'),(24,'13 เม.ย. อายุ 28 เช้า'),(20,'13 เม.ย. อายุ 27'),(19,'หลังเรียนจบและเริ่มทำงาน'),(14,'13 เม.ย. อายุ 24'),(9,'13 เม.ย. อายุ 20'),(7,'ก่อนออกไปเรียน'),(6,'เกริ่นจากสมุด'),(1,'ตัวอย่างกฎ') ] if i>=k)
def view(i):
    if i<=5:return 'T28','โรงอาหาร'
    if i in (6,41,42,43,44,45,46) or 33<=i<=40:return 'T26','เพิงหลังบ้าน'
    if i in (7,8,9,10,11,12,30,31,32):return 'T34','ลานบ้านปูน'
    if i==13:return 'T32','รถออกจากบ้าน'
    if i==25 or 27<=i<=29:return 'T43','ทางเดินโรงพยาบาล'
    if i>=47:return 'T41','ห้องพักฟื้นรวม'
    return 'T27','ห้องเช่ากรุงเทพฯ'
def cast(i):
    return 'พ ด ดพ ข ด ด ดป ดป ดป ปด ป ด ด ด ด ด ด ด ด ด ด ด ด ด ล ด ดล ลด ลด ดช ลด ลด ด - ด ด ด ด ด ด ด ด ด ด - ด ดป ดป ดป ปด ป ป ด ดป ดป'.split()[i-1].replace('-','')
def mark(i):
    return {1:'ตลอดชีวิต',2:'ตลอดชีวิต',4:'0 วิ',5:'0 วิ',11:'8 ปี',17:'4 ปี',22:'1 ปี',52:'0 วิ'}.get(i)
def state(i):
    return next(v for k,v in [(53,'มุมภายนอก ปิดเลข พี่วางขวาลงบนผ้า'),(50,'ปั้นยกขวาลูบหัว ซ้ายติดน้ำเกลือ'),(47,'ถุงเสื้อ แฟ้ม เป้ข้างเตียง สายน้ำเกลือซ้ายปั้น กุมขวา'),(41,'สมุดจากเป้บนลัง แฟ้มอยู่ข้างกัน แยกเลขบนกระดาษจากเลขลอย'),(33,'ฟูกซ้าย พัดลมขวา แฟ้มบนลัง โน้ตที่หน้าแรก'),(30,'บ้านหน้ามีผู้เช่า ลุงพาอ้อมไปเพิง'),(27,'เป้ดินมีสมุด รับถุงและกุญแจ S28'),(24,'อายุ 28 โทรศัพท์ซ้าย สมุดลงเป้ S26'),(20,'อายุ 27 พัดลมเก่าลอดสาย ไม่เห็นพี่'),(14,'อายุ 24 มือถือซ้าย จดด้วยขวา ไม่เห็นที่อยู่พี่'),(9,'อายุ 20 ซองมุมขาด ปั้นยืนขวา'),(6,'ยังไม่เห็นวันที่และจำนวนในสมุด'),(1,'ตัวอย่างกฎ เห็นเลขเฉพาะคนฟัง') ] if i>=k)
def tc(f):
    return f'{f//1440:02}:{f//24%60:02}+{f%24:02}'

def sound(i):
    return 'เสียงสถานที่ ไม่ใช้เสียงติ๊กนับถอยหลัง เว้นช่วงพัดลมและตอนเลขขึ้น'
shots,takes,beats,windows=[],[],[],[]
f=0
for i,row in enumerate(source.decode().splitlines(),1):
    sec,visual,camera,acting,sfx,m,role,text,direction,events=row.split('|')
    sid=f'S{i:02}'
    if i in stages: scene=stages[i]
    n=int(float(sec)*24)
    end=f+n
    lead=2 if text else 0
    tail={1:18,11:18,17:14,22:8}.get(i,4) if text else 0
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
    props={'T26':'เพิง ฟูก พัดลม ลัง แฟ้ม ใบเสร็จ โน้ต สมุด ซองมุมขาด เสื้อและถุงผ้า','T28':'โรงอาหาร กระเป๋า จาน','T27':'ห้องเช่า โทรศัพท์ บิล สมุด เป้ กุญแจ','T32':'ลานบ้านผ่านกระจก','T34':'บ้านปูน รั้ว อู่ ซอง กระเป๋า ป้ายเช่า เพิง','T43':'มือถือ ถุงผ้า กุญแจ เป้','T41':'เตียงรวม สายน้ำเกลือซ้าย ถุงเสื้อ แฟ้ม ซองและสมุด'}[env]
    if mark(i): props+=' เลขลอยมุมดิน '+mark(i)
    asset=f'ADAPT {env} เป็น{place} • MISSING '+props
    motion_id=None if m=='—' else m
    if motion_id: assert states[motion_id]!='MISSING'
    actors=cast(i)
    people=[roster[k]+' ADAPT' for k in actors]
    leadActor=people[0].split()[0] if people else None
    voice=next((who for who,ids in [('เพื่อน',(1,)),('ดิน',(15,21,48,49)),('ปั้น',(11,17,22,51)),('ลุงอู่',(25,26,28,29,32)),('โน้ตปั้น',(38,39,40))] if i in ids),'ผู้เล่า') if text else '—'
    notes=state(i)+' • '+('มุมดินเท่านั้น '+mark(i) if mark(i) else 'งดเลขลอย')
    s=dict(t,id=sid,takeId=t['id'],scene=scene,tc=tc(f)+'–'+tc(end),visual=visual,camera=camera,
           acting=acting,motion=motion_id,motionStatus=states.get(m,'MANUAL'),motionByActor={leadActor:m} if motion_id else {},
           cast=people,storyTime=clock(i),view=place,voiceSource=voice,continuityNote=state(i),playback=i==6,environmentLayers=layers,environment=env,candidateFiles=files,
           assetNeeds=asset,sfx=sfx,bgm=sound(i),pause=f'หัว {lead}f ท้าย {tail}f' if text else f'งดพากย์ {n}f',
           lead=lead,tail=tail,voiceWindow=window,continuity=notes,transition='ค้างต่อ' if i in (1,4,15,21,33,38,39,44,51,52) else 'ตัดดำท้าย' if i==55 else 'คัต',
           renderReady=False,status='HOLD • รอ 00 ตรวจบท ภาพ สิทธิ์และเสียง')
    s['pictureRefs']={30:['S09'],41:['S06','S10'],42:['S11','S12'],43:['S14','S18'],44:['S22','S23'],51:['S11']}.get(i,[])
    s['soundRefs']={22:['S16'],34:['S16'],41:['S10'],42:['S12'],43:['S18']}.get(i,[])
    s['listenerOverlay']=mark(i)
    s['manualAction']={10:'ยื่นซองด้วยขวา',34:'พัดลมส่ายสะดุด',45:'รวมสามแถวเป็นวันเดียว',48:'ดินกุมมือขวาปั้น',50:'ปล่อยมือก่อนลูบหัว'}.get(i)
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
assert len(shots)==55 and f==187*24
assert all(a['f1']+1==b['f0'] for a,b in zip(shots,shots[1:]))
events={label:k for x in shots for k,label in x['syncEvents'] if not label.startswith('rattle')}
order='eight ink8 four ink4 one ink1 door paid home book row8 row4 row1 meet release touch zero'.split()
assert all(events[a]<events[b] for a,b in zip(order,order[1:]))
links=[]
for i,age,years,r in [(11,20,8,42),(17,24,4,43),(22,27,1,44)]:
    assert age+years==28 and mark(i)==f'{years} ปี'
    assert str(age) in clock(i) and '13 เม.ย.' in clock(i)
    assert shots[i-1]['voiceWindow'][1]+1==shots[i-1]['syncEvents'][-1][0]
    links.append(dict(source=f'S{i:02}',age=age,years=years,review=f'S{r:02}',date='13 เม.ย.',targetAge=28))
assert all([k-shots[i-1]['f0'] for k,n in shots[i-1]['syncEvents'] if n.startswith('rattle')]==[8,25] for i in (16,22,34))
assert events['zero']==shots[51]['f0'] and not shots[51]['spokenText']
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
