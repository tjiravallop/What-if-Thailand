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

code = 'BANK54_P04_05'
name = code+'_R2'
title = 'หนึ่งชั่วโมงก่อนถึงฆาต'
source = (D/'shots.psv').read_bytes()
motion = json.loads(subprocess.check_output(['git','show','8cd2269:creative/library/motion/motions.json'],cwd=root))
states = {m['id']:m['status'] for m in motion['motions']}
roster={'น':'นนท์ 13/13A','พ':'พ่อ 24/24A','ข':'คนขับ 21/21A'}
assert {x.split()[-1] for x in roster.values()} <= set(json.loads((root/'episodes/continuity/pairs.json').read_text()))
original = json.loads((D/'original.json').read_text())
assert [r[0] for r in original['rows']]==list(range(1,38))
roles = {'D':'deadpan','B':'conversational','C':'normal','S':'suspense'}
stages={1:'ปล่อยผม',2:'ผีมารับ',7:'รถเที่ยวเช้า',12:'คำสุดท้าย',15:'ออกจากหอ',22:'ทุกชั้น',28:'ทันรถ',35:'สายตาคนขับ',39:'มือเดิม',43:'ข่าวในร้าน',48:'สิบสองนาที',52:'ครั้งสุดท้าย'}
def clock(i):
    if i==1:return 'ล่วงหน้า S34'
    if i in (12,13,14,52):return 'ปีก่อน'
    if i>=44:return 'สายวันเดียวกัน • เหตุ 07:42'
    if i==48:return 'ย้อน 07:30'
    if i==49:return 'ย้อนหอและลิฟต์'
    if i==50:return 'ย้อนก่อนรถออก'
    return next(v for k,v in [(43,'07:45 เป็นต้นไป'),(37,'07:30 รถออก'),(36,'ก่อน 07:30'),(29,'07:29 ใกล้ออกรถ'),(28,'07:29'),(22,'07:08 เป็นต้นไป'),(19,'07:04 เป็นต้นไป'),(16,'06:55'),(9,'06:45 เป็นต้นไป'),(7,'เช้าวันเสาร์ก่อน 06:45'),(2,'ภาพสาธิต') ] if i>=k)
def view(i):
    if i in (12,13,14,52):return 'T28','บ้านพ่อ'
    if i in (22,23,24,25,26,27):return 'T26','ลิฟต์และโถงบันได'
    if i in (2,3,4,5,6,8,9,10,11):return 'T26','ห้องน้ำหอ'
    if i in (7,49) or 15<=i<=21:return 'T26','หอพักและภาพย้อนในหอ'
    if i in (1,48,50) or 28<=i<=42:return 'T30','ชานคิวรถตู้'
    return 'T28','ร้านข้าวแกงข้างคิว'
def cast(i):
    return ('น นพ พ พน พ - น น น นพ น พน นพ พ น น นพ น น พน น น น - พ นพ นพ น ข น พน นพ นพ น ขน น น น พน พน พน น น น - - น - พน พน น พ น น น'.split()[i-1]).replace('-','')
def state(i):
    if i in (12,13,14,52):return 'พ่อในอดีต เสื้อเชิ้ตตาราง หมวกยังอยู่กับพ่อ'
    if i==35:return 'มุมคนขับ ห้ามเห็นพ่อ'
    if i in (1,50) or 28<=i<=36:return 'เป้อยู่สูง เปิดชายเสื้อด้านหลัง รถแถบฟ้า 2746'
    if i in (37,46,48):return 'รถแถบฟ้า เลขท้าย 2746 ตรงกัน'
    if i in (39,40,41):return 'พ่อย่อลง ลูบหัวแล้วจางในแสงเช้า'
    if i>=42 and i!=49:return 'พ่อหายแล้ว ไม่ให้สะท้อนบนจอหรือกระจก'
    if 16<=i<=21:return 'ขวาบัตรกับเงิน ซ้ายไฟฉายมือถือ'
    if 22<=i<=27:return 'ลิฟต์ลง 6 → 5 ว่าง → 4 เจอพ่อ'
    if i==49:return 'ย้อนไฟ ข้อมือ ปุ่มลิฟต์ ตามลำดับ'
    if i in (7,8,9):return 'เก็บตั๋วในเป้ รูปพ่อในแชตยังเป็นภาพนิ่ง'
    if i==15:return 'เก็บโทรศัพท์ลงกระเป๋ากางเกง'
    return 'พ่อในกระจก นนท์เห็นคนเดียว'
def tc(f):
    return f'{f//1440:02}:{f//24%60:02}+{f%24:02}'

def sound(i):
    return 'ใช้เสียงร้านจริง งดดนตรีใต้ข่าว' if 43<=i<=47 else 'เน้นเสียงสัมผัสและเสียงแวดล้อม ไม่มีเสียงพูดของผี'
shots,takes,beats,windows=[],[],[],[]
f=0
for i,row in enumerate(source.decode().splitlines(),1):
    sec,visual,camera,acting,sfx,m,role,text,direction,events=row.split('|')
    sid=f'S{i:02}'
    if i in stages: scene=stages[i]
    n=int(float(sec)*24)
    end=f+n
    lead=2 if text else 0
    tail=({36:12,55:6}.get(i,4)) if text else 0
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
    props='เป้ โทรศัพท์ ตั๋ว แปรง กระจกแยกเงา ตู้ไฟ เตียง บัตร แบงก์'
    if place=='บ้านพ่อ':props='หมวกกันน็อก เสื้อเชิ้ตตาราง เป้ รูปงานศพ'
    if 22<=i<=27:props='ลิฟต์ ปุ่มชั้น โถง บันได เป้'
    if i==49:props+=' แผงลิฟต์'
    if env=='T30':props='รถตู้แถบฟ้า 2746 คิว เบาะ เงาผู้โดยสาร เป้ ชายเสื้อแยกชั้น'
    if place.startswith('ร้าน'):props='ทีวี ข่าวสมมติ รถตู้ 2746 ช้อน จาน เป้ รถเที่ยวใหม่'
    asset=f'ADAPT {env} เป็น{place} • MISSING '+props
    motion_id=None if m=='—' else m
    if motion_id: assert states[motion_id]!='MISSING'
    actors=cast(i)
    people=[roster[k]+' ADAPT' for k in actors]
    leadActor=people[0].split()[0] if people else None
    voice=next((who for who,ids in [('นนท์',(1,13,15,16,33,34,53)),('คนขับ',(29,)),('ข่าวสมมติ',(44,45,46))] if i in ids),'ผู้เล่า') if text else '—'
    notes='พ่อไม่ขยับปาก ภาพพ่อในปัจจุบันเห็นเฉพาะมุมนนท์'
    if 28<=i<=42 or i in (1,48,50):notes+=' • รถออกขวา นนท์อยู่บนชาน พ่ออยู่ซ้ายเมื่อเข้ากรอบ'
    if i in (43,44,45,46,47,51,53):notes+=' • เป้ข้างเก้าอี้ ช้อนขวาตก S47'
    notes+=' • '+state(i)
    s=dict(t,id=sid,takeId=t['id'],scene=scene,tc=tc(f)+'–'+tc(end),visual=visual,camera=camera,
           acting=acting,motion=motion_id,motionStatus=states.get(m,'MANUAL'),motionByActor={leadActor:m} if motion_id else {},
           cast=people,storyTime=clock(i),view=place,voiceSource=voice,continuityNote=state(i),playback=i in (1,12,13,14,48,49,50,52),environmentLayers=layers,environment=env,candidateFiles=files,
           assetNeeds=asset,sfx=sfx,bgm=sound(i),pause=f'หัว {lead}f ท้าย {tail}f' if text else f'งดพากย์ {n}f',
           lead=lead,tail=tail,voiceWindow=window,continuity=notes,transition='ค้างต่อ' if i in (9,19,33,39,40,45) else 'ตัดดำท้าย' if i==55 else 'คัต',
           renderReady=False,status='HOLD • รอ 00 ตรวจบท ภาพ สิทธิ์และเสียง')
    s['pictureRefs']={1:['S34'],10:['S08'],25:['S24'],35:['S32'],40:['S20'],46:['S37'],48:['S37'],49:['S17','S20','S23'],50:['S31'],52:['S12','S13'],55:['S31']}.get(i,[])
    s['soundRefs']={1:['S34'],25:['S24'],48:['S37'],49:['S17','S20','S23'],50:['S31']}.get(i,[])
    extraMotion={31: 'นนท์พลาดขั้นแล้วล้มลงชาน', 50: 'คีย์ล้มเดิมเปลี่ยนมุม'}.get(i)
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
assert len(shots)==55 and f==180*24
assert all(a['f1']+1==b['f0'] for a,b in zip(shots,shots[1:]))
assert takes[0]['cacheKey']==takes[33]['cacheKey']
assert all(shots[0][k]==shots[33][k] for k in ('frames','acting','sfx','camera','spokenText'))
def local(i):return [(k-shots[i-1]['f0'],label) for k,label in shots[i-1]['syncEvents']]
assert local(31)==local(50) and local(24)==local(25)
assert all(shots[i-1]['voiceWindow'][1]<shots[i-1]['syncEvents'][0][0] for i in (36,55))
assert all('2746' in shots[i-1]['visual'] for i in (28,37,46))
assert 'พ' not in cast(35) and all('พ' not in cast(i) for i in range(42,56) if not shots[i-1]['playback'])
def minutes(i):
    h,m=map(int,shots[i-1]['storyTime'][:5].split(':'))
    return 60*h+m
incident=7*60+42
assert minutes(43)-minutes(9)==60 and minutes(37)-minutes(28)==1
assert incident-minutes(37)==12 and minutes(43)-incident==3
assert all(len(x['cast'])==len(set(x['cast'])) for x in shots)
p=dict(id=code,title=title,version='R2',series='Bank54',gate='HOLD',scriptStatus='PROPOSAL',fps=24,
       frameConvention='zero-based inclusive, tc end exclusive',sourceSHA256=hashlib.sha256(source).hexdigest(),
       originalSHA256=hashlib.sha256((D/'original.json').read_bytes()).hexdigest(),refs=dict(system='dcf9752',bank='91394f7',motion='8cd2269'),
       tts=dict(enabled=False,input='takes',model=model,profileOverrides={},reuseOnly=[],unresolved=[]),
       incidentTime='07:42',vanSuffix='2746',shots=shots,takes=takes,beats=beats,mixWindows=windows,totalFrames=f)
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
