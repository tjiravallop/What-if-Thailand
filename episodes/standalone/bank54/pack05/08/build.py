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

code = 'BANK54_P05_08'
name = code+'_R2'
title = 'อย่ากดอ่านแชตตีสาม EP1'
source = (D/'shots.psv').read_bytes()
motion = json.loads(subprocess.check_output(['git','show','8cd2269:creative/library/motion/motions.json'],cwd=root))
states = {m['id']:m['status'] for m in motion['motions']}
roster={'ก':'กาย 02/02A','บ':'บีม 13/13A','ห':'หัวหน้า 24/24A'}
assert {x.split()[-1] for x in roster.values()} <= set(json.loads((root/'episodes/continuity/pairs.json').read_text()))
original = json.loads((D/'original.json').read_text())
assert [r[0] for r in original['rows']]==list(range(1,17))
roles = {'D':'deadpan','B':'conversational','C':'normal','S':'suspense'}
stages={1:'ได้ยินไหม',3:'แค่กดอ่าน',9:'กลุ่มงาน',12:'เพื่อนห้องสี่ศูนย์แปด',16:'คืนวันพฤหัส',21:'เสียงเคาะ',23:'พี่ชายบีม',28:'ปิดเน็ต',31:'ข้อความที่สาม',34:'ใต้ประตู',36:'กลุ่มหอ',41:'วันอังคาร',43:'ประกาศวันพุธ',47:'รู้แล้ว',50:'คนสุดท้าย',52:'คนในห้อง'}
def clock(i):
    return next(v for k,v in [(47,'ศุกร์ 00:35'),(40,'ศุกร์ 00:34'),(39,'ศุกร์ 00:33'),(36,'ศุกร์ 00:32'),(31,'ศุกร์ 00:31'),(27,'ศุกร์ 00:30'),(23,'ศุกร์ 00:28–00:30 ละเวลารอสาย'),(16,'ศุกร์ 00:27'),(15,'โน้ตก่อนคืนพฤหัส'),(12,'ก่อนคืนวันอังคาร'),(9,'มุกสำนักงาน'),(3,'สาธิตกฎ'),(1,'เกริ่นจาก S21–22')] if i>=k)
def view(i):
    if 9<=i<=11:return 'T27','ออฟฟิศ'
    if i==12:return 'T43','โถงหอชั้นสี่'
    return 'T26','ห้อง 408' if i<3 or i>=13 else 'ฉากสาธิต'
def cast(i):
    if i==49:return 'ก'
    return 'ก - - - - - - - ก ก ห บก ก - - ก ก ก ก - ก ก ก ก ก ก ก ก ก ก ก ก ก ก - ก ก ก ก ก ก ก ก ก ก ก ก ก - ก ก ก ก -'.split()[i-1].replace('-','')
def state(i):
    return next(v for k,v in [(54,'การ์ดจบ'),(47,'ยืนหลังโซฟา มือถือขวา จอล็อก เงาคู่เดิมนิ่ง'),(39,'นั่งหลังโซฟา มือถือขวา กลุ่มหอเก็บในเครื่อง'),(35,'หลังโซฟา เงาคู่ใต้ประตู ไม่มีเคาะ'),(31,'แจ้งเตือนทะลุเน็ตปิด จอเป็นแสงหลัก'),(29,'ปิดทั้งสองเครือข่าย คว่ำบนโต๊ะเตี้ย'),(23,'โทรผ่านรายชื่อ ไม่เปิดห้องบีม ไม่เห็นปลายสาย'),(16,'กายเสื้อฟ้าลายขาว ห้ามเผยโต๊ะคอม ลูกบิดล็อก สายยูปลด'),(12,'ภาพก่อนเกิดเรื่อง โน้ตสองสี'),(9,'มุกกลุ่มงาน'),(3,'สาธิตกฎเท่านั้น'),(1,'เกริ่นไม่เพิ่มข้อความ') ] if i>=k)
banners={17:'กาย ล็อกสายยูไว้เหรอ เราเปิดไม่ได้',21:'หนาวว่ะ กาย ได้ยินเราเคาะไหม',31:'ปิดเน็ตทำไมวะ รู้นะว่าอยู่ข้างใน',48:'กาย… เรารู้แล้วนะว่าเราตาย',50:'เราเห็นแล้วว่าใครกดอ่านคนสุดท้าย แต่ไม่ใช่กาย'}
def screen(i):
    if i==1:return 'ตัวอย่างแถบ B2'
    if i<16 or i==54:return 'นอกเหตุการณ์'
    return next(v for k,v in [(48,'ล็อก • แถบบีม'),(47,'กำลังล็อก'),(43,'บอร์ดประกาศในเครื่อง'),(41,'ประวัติกลุ่มหอ'),(36,'กลุ่มหอ'),(31,'ล็อก • แถบบีม'),(30,'ล็อกคว่ำ'),(29,'แผงด่วน'),(23,'โทรศัพท์'),(17,'ล็อก • แถบบีม'),(16,'จอดับ')] if i>=k)
def tc(f):
    return f'{f//1440:02}:{f//24%60:02}+{f%24:02}'

def sound(i):
    return 'งดเคาะและฝีเท้านอกห้อง พัดลมเป็นเสียงพื้น ติ๊งเดียวต่อแถบ ไม่มีเสียงบีมจากนอกประตู'
shots,takes,beats,windows=[],[],[],[]
f=0
for i,row in enumerate(source.decode().splitlines(),1):
    sec,visual,camera,acting,sfx,m,role,text,direction,events=row.split('|')
    sid=f'S{i:02}'
    if i in stages: scene=stages[i]
    n=int(float(sec)*24)
    end=f+n
    lead=(10 if i in (48,50) else 4 if i in (1,21) else 2) if text else 0
    tail=4 if text else 0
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
    props='มือถือ UI จำลอง' if i<=11 and i>=3 else 'บาน 408 ลูกบิด สายยู ตู้เย็น โน้ต เสื้อฟ้า โซฟา จอย พัดลม มือถือ UI แชต โต๊ะคอมบัง แก้วคราบแห้ง เงาเท้า'
    asset=f'ADAPT {env} เป็น{place} • MISSING '+props
    motion_id=None if m=='—' else m
    if motion_id: assert states[motion_id]!='MISSING'
    actors=cast(i)
    people=[roster[k]+' ADAPT' for k in actors]
    leadActor=people[0].split()[0] if people else None
    voice=next((who for who,ids in [('แถบบีม',(1,18,21,32,33,48,50,51)),('เสียงในสาย',(25,26,27)),('กาย',(37,)),('ประกาศหอ',(44,45))] if i in ids),'ผู้เล่า') if text else '—'
    notes=state(i)+' • '+screen(i)
    if 16<=i<=53:notes+=' • ไม่เปิดแชตบีม ไม่เห็นสถานะอ่านของบีม'
    s=dict(t,id=sid,takeId=t['id'],scene=scene,tc=tc(f)+'–'+tc(end),visual=visual,camera=camera,
           acting=acting,motion=motion_id,motionStatus=states.get(m,'MANUAL'),motionByActor={leadActor:m} if motion_id else {},
           cast=people,storyTime=clock(i),view=place,voiceSource=voice,continuityNote=state(i),playback=i in (1,2,12,13,14,15),environmentLayers=layers,environment=env,candidateFiles=files,
           assetNeeds=asset,sfx=sfx,bgm=sound(i),pause=f'หัว {lead}f ท้าย {tail}f' if text else f'งดพากย์ {n}f',
           lead=lead,tail=tail,voiceWindow=window,continuity=notes,transition='ค้างต่อ' if i in (5,13,17,21,24,25,31,32,37,38,39,41,43,44,50,52) else 'ตัดดำท้าย' if i==54 else 'คัต',
           renderReady=False,status='HOLD • รอ 00 ตรวจบท ภาพ สิทธิ์และเสียง')
    s['pictureRefs']={1:['S21'],2:['S22'],20:['S12'],35:['S22'],49:['S35','S48','S50'],52:['S35','S48'],53:['S51']}.get(i,[])
    s['soundRefs']={1:['S21'],46:['S24']}.get(i,['S17'] if i in (21,31,48,50) else [])
    s['chatState']=dict(screen=screen(i),network=('offline' if i>=30 else 'switching' if i==29 else 'online') if 16<=i<=53 else None,beamOpened=False,notification=banners.get(i),groupQueue='pending' if 38<=i<=53 else None)
    s['manualAction']={30:'คว่ำจอ',32:'พลิกกลับ',35:'เงาคู่เลื่อน',36:'เข้ากลุ่มตรง',47:'ล็อกแล้วลุก',51:'เปิดกรอบลงบนแถบเดิม'}.get(i)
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
assert len(shots)==54 and f==172*24
assert all(a['f1']+1==b['f0'] for a,b in zip(shots,shots[1:]))
events={label:k for x in shots if not x['playback'] for k,label in x['syncEvents']}
order='b1 b2 dial endCall wifiOff dataOff lock down b3 feet still unlock group queue relock b4 b5'.split()
assert all(events[a]<events[b] for a,b in zip(order,order[1:]))
assert takes[0]['cacheKey']==takes[20]['cacheKey']
assert all(not x['chatState']['beamOpened'] for x in shots)
assert all(x['chatState']['network']=='offline' for x in shots[29:53])
assert all(x['chatState']['screen']=='ล็อก • แถบบีม' for x in shots if x['chatState']['notification'])
assert len(banners)==5 and all(shots[i-1]['syncEvents'][0][1]==f'b{k}' for k,i in enumerate(banners,1))
assert all(shots[i-1]['spokenText']==banners[j] for i,j in [(18,17),(21,21),(48,48)])
assert all(' '.join(shots[i-1]['spokenText'] for i in ids)==banners[j] for ids,j in [((32,33),31),((50,51),50)])
links=dict(nextEpisode='BANK54_P05_09',lastStoryShot='S53',lastBanner=banners[50],clock='00:35',room='408',phone='locked, right hand, offline',pose='standing behind sofa',door='knob locked, hasp open, two stationary shadows')
assert all(set(x['motionByActor'])<={a.split()[0] for a in x['cast']} for x in shots)
assert all(len(x['cast'])==len(set(x['cast'])) for x in shots)
p=dict(id=code,title=title,version='R2',series='Bank54',gate='HOLD',scriptStatus='PROPOSAL',fps=24,
       frameConvention='zero-based inclusive, tc end exclusive',sourceSHA256=hashlib.sha256(source).hexdigest(),
       originalSHA256=hashlib.sha256((D/'original.json').read_bytes()).hexdigest(),refs=dict(system='dcf9752',bankSHA256=original['workbookSHA256'],motion='8cd2269'),
       tts=dict(enabled=False,input='takes',model=model,profileOverrides={},reuseOnly=[],unresolved=[]),
       handoff=links,perceptionEvents=events,shots=shots,takes=takes,beats=beats,mixWindows=windows,totalFrames=f)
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
