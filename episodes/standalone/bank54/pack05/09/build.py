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

code = 'BANK54_P05_09'
name = code+'_R2'
title = 'อย่ากดอ่านแชตตีสาม EP2'
source = (D/'shots.psv').read_bytes()
motion = json.loads(subprocess.check_output(['git','show','8cd2269:creative/library/motion/motions.json'],cwd=root))
states = {m['id']:m['status'] for m in motion['motions']}
previous = D.parent/'08'/'BANK54_P05_08_R2.json'
ep1 = json.loads(previous.read_text())
entry = ep1['handoff']
assert entry['nextEpisode']==code and entry['lastStoryShot']=='S53'
roster={'ก':'กาย 02/02A','บ':'บีม 13/13A'}
assert {x.split()[-1] for x in roster.values()} <= set(json.loads((root/'episodes/continuity/pairs.json').read_text()))
original = json.loads((D/'original.json').read_text())
assert [r[0] for r in original['rows']]==list(range(1,14))
roles = {'D':'deadpan','B':'conversational','C':'normal','S':'suspense'}
stages={1:'แต่ไม่ใช่กาย',4:'คนอ่านคนสุดท้าย',6:'หลังประตู',11:'ลองหันไปดู',17:'คืนวันอังคาร',21:'เรื่องที่ค้างอยู่',25:'สายที่ไม่มี',29:'ครึ่งชั่วโมง',34:'เปิดครั้งแรก',37:'อีกหนึ่งชั่วโมงห้าสิบสามนาที',40:'มาบอกลา',45:'หน้าจอนี้',49:'กี่โมงแล้ว'}
def clock(i):
    return next(v for k,v in [(48,'นอกเวลาเรื่อง • ถามผู้ชม'),(30,'ศุกร์ 01:07'),(29,'ศุกร์ 00:36 → 01:07'),(27,'ศุกร์ 00:36'),(26,'จำสายคืนศุกร์ 00:28'),(25,'ศุกร์ 00:36'),(24,'จำศุกร์ 00:31'),(23,'จำศุกร์ 00:32'),(22,'จำประวัติวันอังคาร'),(21,'จำประกาศวันพุธ'),(17,'คืนวันอังคาร'),(6,'ศุกร์ 00:35'),(4,'สาธิตกฎ'),(1,'ศุกร์ 00:35') ] if i>=k)
def view(i):return 'T26','ห้อง 408' if i<45 else 'แชตเต็มเฟรม'
def cast(i):
    return '' if i in (2,3,4,5,9,13,21,22,23,24,31,36,37,38,39,41,42) or i>=45 else 'ก'
def state(i):
    return next(v for k,v in [(48,'นอกเวลาเรื่อง ป้ายเรื่องสมมติ ไม่มีการอ่านจากอุปกรณ์จริง'),(45,'ข้อความเดียว มุมผู้ชม ไม่สร้างการแจ้งซ้ำ'),(42,'เงาถอยพ้นบาน บีมลาผ่านเสียง'),(35,'กายเปิดแชตแล้ว ไม่มีการอ่านใหม่จากคนเป็น'),(29,'กายนั่งพิงขาโต๊ะ มือถือขวา ร่างนิ่งที่เดิม'),(25,'ดูประวัติสาย ไม่มีภาพยืนยันจากฝั่งพี่ชาย'),(21,'ภาพความจำจากภาคแรก ไม่เปลี่ยนสถานะเครื่องจริง'),(17,'อังคาร มีเพียงกายคนเดียว จอคอมติดก่อนพัก'),(13,'ร่างฟุบและกายใช้ชุดเดียวกัน มือซ้ายผ่านไหล่ มือขวาถือจอ'),(6,'ลูกบิดล็อก สายยูปลด เงาคู่ใต้บาน มือถือขวา'),(4,'ภาพสาธิตกฎ'),(1,'ต่อ S53 ภาคแรก หลังโซฟา จอล็อก ไม่เตือนซ้ำ') ] if i>=k)
def screen(i):
    return next(v for k,v in [(51,'ย้อนสถานะ S37'),(48,'จอผู้ชมจำลอง'),(45,'แชตเต็มภาพ'),(37,'แชต • อ่านแล้ว 03:00'),(35,'เปิดแชตบีม'),(34,'ปลดล็อก'),(28,'จอดับ'),(27,'ประวัติสาย'),(26,'ภาพจำ • แนบหู'),(25,'ปลดล็อกดูประวัติ'),(24,'ภาพจำ • แจ้งเตือน'),(23,'ภาพจำ • คิวส่ง'),(22,'ภาพจำ • ค่าน้ำ'),(21,'ภาพจำ • ประกาศ'),(17,'อดีต • จอคอม'),(6,'จอล็อก'),(4,'สาธิต'),(1,'จอล็อก • แถบเดิม') ] if i>=k)
def tc(f):
    return f'{f//1440:02}:{f//24%60:02}+{f%24:02}'

def sound(i):
    return 'บีมอยู่หลังประตู เสียงจากไกลมาใกล้ ไม่เคาะ' if i<45 else 'เสียงอยู่กลางจอ ไม่มีเพลงหรือเสียงห้อง'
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
    props='แชตจำลองและป้ายเรื่องสมมติ' if i>=45 else '408 โซฟา บาน สายยู เงาเท้า เสื้อฟ้าลายขาว โต๊ะ จอ แก้วกาแฟ เก้าอี้ มือถือขวา UI แชต'
    asset=f'ADAPT {env} เป็น{place} • MISSING '+props
    motion_id=None if m=='—' else m
    if motion_id: assert states[motion_id]!='MISSING'
    actors=cast(i)
    people=[roster[k]+' ADAPT' for k in actors]
    leadActor=people[0].split()[0] if people else None
    voice=next((who for who,ids in [('แถบบีม',(3,46,47)),('เสียงในสาย',(26,)),('กาย',(8,18,30,40)),('บีมหลังประตู',(10,32,41,42,43,44))] if i in ids),'ผู้เล่า') if text else '—'
    notes=state(i)+' • '+screen(i)
    s=dict(t,id=sid,takeId=t['id'],scene=scene,tc=tc(f)+'–'+tc(end),visual=visual,camera=camera,
           acting=acting,motion=motion_id,motionStatus=states.get(m,'MANUAL'),motionByActor={leadActor:m} if motion_id else {},
           cast=people,storyTime=clock(i),view=place,voiceSource=voice,continuityNote=state(i),playback=17<=i<=24 or i in (26,51),environmentLayers=layers,environment=env,candidateFiles=files,
           assetNeeds=asset,sfx=sfx,bgm=sound(i),pause=f'หัว {lead}f ท้าย {tail}f' if text else f'งดพากย์ {n}f',
           lead=lead,tail=tail,voiceWindow=window,continuity=notes,transition='ค้างต่อ' if i in (1,6,8,12,14,15,18,19,35,36,37,41,43,44,45,46) else 'ตัดดำท้าย' if i==51 else 'คัต',
           renderReady=False,status='HOLD • รอ 00 ตรวจบท ภาพ สิทธิ์และเสียง')
    s['pictureRefs']={16:['S13'],20:['S13','S19'],31:['S07'],42:['S07'],51:['S37']}.get(i,[])
    s['sourceEP1']={1:53,2:50,3:51,4:6,5:8,7:49,12:46,18:41,21:43,22:42,23:38,24:31,26:25}.get(i)
    s['soundRefs']=[]
    s['bodyLayer']='กาย 02/02A ฟุบแยกชั้น ไม่ขยับ' if i in (13,14,15,16,20,28,29) else None
    s['chatState']=dict(screen=screen(i),network='online' if 17<=i<=22 or i==26 else None if i in (4,5) or i>=48 else 'offline',beamOpened=35<=i<=47,notification='คนที่อ่านคนสุดท้าย… กำลังถือมือถืออ่านข้อความนี้อยู่ไง' if i==45 else None,groupQueue='pending' if (i<=16 or i==23 or 25<=i<=47) and i not in (4,5,26) else None,receipt='03:00' if i in (37,38,39,51) else None)
    s['manualAction']={15:'แยกมาสก์นิ้วและเสื้อ ไม่ยุบไหล่',19:'ฟุบโดยไม่ชนแก้ว',41:'เงาถอย',45:'ขยายจอจำลอง',51:'ใช้สถานะเดิม'}.get(i)
    if i==15:s['maskWindow']=[ev[0][0],ev[1][0]]
    if i==16:s['reflectionLayers']=['ร่างฟุบ','เก้าอี้']
    if i==51:s['receiptReplayOf']='S37'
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
assert len(shots)==51 and f==165.5*24
assert all(a['f1']+1==b['f0'] for a,b in zip(shots,shots[1:]))
events={label:k for x in shots for k,label in x['syncEvents']}
order='sigh turn body contact through past water pain slump dark memoryPing unlock noCall lock later unlockChat openBeam receipt retreat gone lastPing viewer finalRead black'.split()
assert all(events[a]<events[b] for a,b in zip(order,order[1:]))
assert entry['lastBanner'].endswith(shots[2]['spokenText']) and entry['clock'] in clock(1)
assert shots[0]['cast']==ep1['shots'][52]['cast']
assert all(takes[i-1]['cacheKey']==ep1['takes'][j-1]['cacheKey'] for i,j in [(3,51),(26,25)])
assert [s['id'] for s in shots if s['chatState']['notification']]==['S45']
assert all(x['chatState']['network']=='offline' for x in shots[26:47])
assert not any(x['chatState']['beamOpened'] for x in shots[:34])
assert ' '.join(x['spokenText'] for x in shots[45:47])==shots[44]['chatState']['notification']
assert shots[46]['f1']-shots[29]['f0']<60*24
links=dict(previous=ep1['id'],sha256=hashlib.sha256(previous.read_bytes()).hexdigest(),entry=entry,receipt='03:00',device='01:07',reusableCues={'S03':'S51','S26':'S25'})
assert all(set(x['motionByActor'])<={a.split()[0] for a in x['cast']} for x in shots)
assert all(len(x['cast'])==len(set(x['cast'])) for x in shots)
p=dict(id=code,title=title,version='R2',series='Bank54',gate='HOLD',scriptStatus='PROPOSAL',fps=24,
       frameConvention='zero-based inclusive, tc end exclusive',sourceSHA256=hashlib.sha256(source).hexdigest(),
       originalSHA256=hashlib.sha256((D/'original.json').read_bytes()).hexdigest(),refs=dict(system='dcf9752',bankSHA256=original['workbookSHA256'],motion='8cd2269'),
       tts=dict(enabled=False,input='takes',model=model,profileOverrides={},reuseOnly=[],unresolved=[]),
       continuityFrom=links,perceptionEvents=events,shots=shots,takes=takes,beats=beats,mixWindows=windows,totalFrames=f)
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
