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

code = 'BANK54_P04_09'
name = code+'_R2'
title = 'สายเดียวจาก 000-000-0000 • ตอนจบ'
source = (D/'shots.psv').read_bytes()
motion = json.loads(subprocess.check_output(['git','show','8cd2269:creative/library/motion/motions.json'],cwd=root))
states = {m['id']:m['status'] for m in motion['motions']}
roster={'จ':'เจต 02/02A','ม':'มุก 01/01A','ต':'โต้ง 13/13A','ล':'ลุงหมาย 05/05A','ก':'ตำรวจหนึ่ง 16/16A','ข':'ตำรวจสอง 16/16B'}
assert {x.split()[-1] for x in roster.values()} <= set(json.loads((root/'episodes/continuity/pairs.json').read_text()))
original = json.loads((D/'original.json').read_text())
assert [r[0] for r in original['rows']]==list(range(1,44))
roles = {'D':'deadpan','B':'conversational','C':'normal','S':'suspense'}
prev=json.loads((D/'../08/BANK54_P04_08_R2.json').read_text())
handoff=prev['handoff']
assert handoff==dict(call2RemainingFrames=600,chainLocked=True,paperSide='back',phoneHand='right',logStart='01:14',logDuration='02:58')
assert prev['shots'][-1]['callElapsedFrames']+prev['shots'][-1]['frames']==155*24
stages={1:'ยี่สิบห้าวินาที',3:'คำใต้เบอร์',6:'ประโยคสุดท้าย',9:'หลังสายตัด',12:'โซ่',17:'ชั้นสิบห้า',20:'อีกทางขึ้น',25:'ประวัติสาย',29:'กระดาษสองด้าน',31:'สายแรก',34:'คืนก่อนมุกเสีย',39:'สี่วัน',45:'เบอร์เดิม',48:'คำตอบของเจต'}
def clock(i):
    if i<=8:
        minute,second=divmod(20*60+55+f//24,60)
        return f'01:{minute:02}:{second:02}+{f%24:02}'
    return next(v for k,v in [(45,'คืนถัดมา 01:10'),(44,'คืนถัดมา'),(43,'ย้อนสายที่สอง'),(42,'ย้อนโซ่ตึง สลับคืนถัดมา'),(41,'สี่วันที่เจตรอ'),(39,'คืนถัดมา'),(38,'ย้อน 21:00'),(37,'ภาพอธิบาย'),(34,'คืนก่อนมุกเสีย'),(33,'ภาพอธิบาย'),(31,'ย้อนสายแรก 01:10'),(29,'ย้อน 21:00'),(25,'หลังควบคุมตัว'),(23,'ย้อน 01:17'),(21,'คืนเกิดเหตุ'),(20,'เย็นก่อนรับสาย'),(10,'หลังสายตัด'),(9,'01:21:20')] if i>=k)
def view(i):
    if i in (2,4,10,11,14,17,18,20,21,22,23,24):return 'T43','โถง ลิฟต์และบันได'
    if 25<=i<=28:return 'T39','โต๊ะหลักฐานจำลอง'
    if i in (29,30,34,35,36,38,39,40,41,44,45,46,47,48,49,50):return 'T26','ห้องนอน หิ้งและโต๊ะข้างเตียง'
    return 'T26','ห้องชั้นสิบห้า โต๊ะข้างบานและครัว'
def cast(i):
    return ('จ ต จ ต จ จ - จ จ ต ต ตจ จ ต จ - ลกข ตกขจ จ ตลจ ล ต ลต ล - - - - ต ต จ จ - ม ม ม - จต จ จ จ จ จ จ - จ จ จ จ -'.split()[i-1]).replace('-','')
def state(i):
    if i<=4:return 'ซ้ายเจตแตะโซ่ ขวาถือสาย โต้งชูประวัติ 01:14 / 02:58'
    if i<=10:return 'ซ้ายพ้นโซ่ เครื่องเจตมือขวา บานยังปิด'
    if i==11:return 'ปลดเฉพาะกลอนดิจิทัล'
    if i==12:return 'บานเปิดติดโซ่ มือขวายังถือเครื่อง'
    if i<=17:return 'มือถือบนโต๊ะ กระดาษหงายหลัง โซ่ตึงยังไม่หลุด'
    if i<=19:return 'บานกลับมาปิด ฐานโซ่เผยอ'
    if i<=24:return 'แยกคืนเกิดเหตุกับคืนจับกุม กล้องชั้นเก้าใช้งานได้'
    if i<=28:return 'ประวัติสายโต้งเป็นชื่อผู้ติดต่อที่ตั้งเอง'
    if i<=30:return 'โต้งอ่านหลังแผ่นเงียบ ๆ'
    if i<=33:return 'ภาพย้อนสายแรก ไม่มีสายเข้าใหม่'
    if i<=37:return 'มุกอ่านด้านหน้าเท่านั้น'
    if i==38:return 'หลังมุกเสีย ข้อมูลนอกขอบเขตผีเลียนเสียง'
    if i in (42,43):return 'ภาพย้อน ไม่ใช่การโทรเพิ่ม'
    if i<45:return 'กระดาษทั้งสองด้าน แหวน และคอมเปิด'
    if i<=47:return 'ไม่รับสายแม้บรรทัดรองเป็นไม่ทราบเครือข่าย'
    return 'มือถือคว่ำ ปิดคอมก่อนปิดโคม'
def tc(f):
    return f'{f//1440:02}:{f//24%60:02}+{f%24:02}'

def sound(i):
    if i<=9:return 'ต่อเสียงสายสองจากตอนแรก ตัดตรงครบสามนาทีเท่านั้น'
    if i<=19:return 'ใช้โลหะ ไม้ ลิฟต์ และระยะฝีเท้า งดดนตรี'
    return 'เน้นเสียงสัมผัสและเสียงห้อง ลดใต้เสียงพากย์'
shots,takes,beats,windows=[],[],[],[]
f=0
for i,row in enumerate(source.decode().splitlines(),1):
    sec,visual,camera,acting,sfx,m,role,text,direction,events=row.split('|')
    sid=f'S{i:02}'
    if i in stages: scene=stages[i]
    n=int(float(sec)*24)
    end=f+n
    lead=(22 if i==48 else 2) if text else 0
    tail=({8:8,50:10}.get(i,4)) if text else 0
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
    props='มือถือเจตเคสเข้ม โต๊ะ กระดาษสองหน้า ประตูดิจิทัล โซ่ ตาแมว'
    if env=='T43':props='โถงชั้น 15 บันได ลิฟต์ จอชั้นเก้า มือถือโต้งเคสใส ประตู'
    if env=='T39':props='มือถือสองเครื่องของโต้ง รายการเงินจำลอง ภาพฐานโซ่'
    if i in (29,30,34,35,36,37,38):props+=' หิ้งและไมโครเวฟ'
    if i>=39:props+=' รูปคู่ แหวน โคมไฟ เตียง โน้ตบุ๊ก'
    asset=f'ADAPT {env} เป็น{place} • MISSING '+props
    motion_id=None if m=='—' else m
    if motion_id: assert states[motion_id]!='MISSING'
    actors=cast(i)
    people=[roster[k]+' ADAPT' for k in actors]
    leadActor=people[0].split()[0] if people else None
    voice=next((who for who,ids in [('มุก',(6,7,8,35,36,43)),('โต้ง',(14,15)),('ลุงหมาย',(17,)),('ผีเลียนเสียง',(32,)),('เจต',(48,))] if i in ids),'ผู้เล่า') if text else '—'
    notes='เจตด้านใน โต้งด้านนอก ประตูทางซ้ายเปิดเข้า'
    if 20<=i<=38:notes='แยกเวลาตามป้าย ห้ามใช้ภาพย้อนเป็นเหตุใหม่'
    if i>=39:notes='รักษารอยยับบนกระดาษและด้านคำขอพร เว้นพื้นที่ว่างของมุก'
    timer=155*24+f if i<=9 else None
    notes+=' • '+state(i)
    s=dict(t,id=sid,takeId=t['id'],scene=scene,tc=tc(f)+'–'+tc(end),visual=visual,camera=camera,
           acting=acting,motion=motion_id,motionStatus=states.get(m,'MANUAL'),motionByActor={leadActor:m} if motion_id else {},
           cast=people,storyTime=clock(i),view=place,voiceSource=voice,continuityNote=state(i),callElapsedFrames=timer,playback=i in (*range(20,25),*range(29,33),34,35,36,38,41,42,43),environmentLayers=layers,environment=env,candidateFiles=files,
           assetNeeds=asset,sfx=sfx,bgm=sound(i),pause=f'หัว {lead}f ท้าย {tail}f' if text else f'งดพากย์ {n}f',
           lead=lead,tail=tail,voiceWindow=window,continuity=notes,transition='ค้างต่อ' if i in (7,10,13,15,26,35,39,45,49) else 'ตัดดำท้าย' if i==50 else 'คัต',
           renderReady=False,status='HOLD • รอ 00 ตรวจบท ภาพ สิทธิ์และเสียง')
    s['pictureRefs']={4:['S02'],16:['S12'],27:['S04'],42:['S12'],47:['S03']}.get(i,[])
    s['soundRefs']={42:['S12']}.get(i,[])
    if i==18:s['motionByActor'].update({'เจต':'push','ตำรวจหนึ่ง':'grab','ตำรวจสอง':'stop'})
    s['part1Refs']={1:[60],2:[58],4:[58],20:[19],21:[20],22:[18],29:[26],30:[55],31:[28],32:[39],38:[54,55],43:[53],45:[28]}.get(i,[])
    if timer is not None:
        s['storyTime']+=f' • ใช้สาย {timer//1440:02}:{timer//24%60:02}+{timer%24:02}'
    extraMotion={17: 'แยกเส้นทางตำรวจสองนาย', 18: 'แยกคีย์บานประตูกับมือเจต'}.get(i)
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
assert len(shots)==50 and f==165*24
assert all(a['f1']+1==b['f0'] for a,b in zip(shots,shots[1:]))
assert shots[8]['syncEvents']==[[handoff['call2RemainingFrames'],'disconnect']]
assert shots[8]['callElapsedFrames']==180*24 and shots[7]['voiceWindow'][1]<600
for now,old in [(32,39),(43,53)]:
    assert takes[now-1]['cacheKey']==prev['takes'][old-1]['cacheKey']
    assert shots[now-1]['frames']==prev['shots'][old-1]['frames']
def offsets(x):return [(k-x['f0'],label) for k,label in x['syncEvents']]
for now,old in [(29,26),(43,53)]:assert offsets(shots[now-1])==offsets(prev['shots'][old-1])
events=[label for x in shots for _,label in x['syncEvents']]
assert events.count('key')==4 and events.count('disconnect')==1
assert events.index('unlock')<events.index('catch')<events.index('ding')<events.index('decline')
assert shots[-1]['voiceWindow'][1]<shots[-1]['syncEvents'][0][0]
assert all(len(x['cast'])==len(set(x['cast'])) for x in shots)
p=dict(id=code,title=title,version='R2',series='Bank54',gate='HOLD',scriptStatus='PROPOSAL',fps=24,
       frameConvention='zero-based inclusive, tc end exclusive',sourceSHA256=hashlib.sha256(source).hexdigest(),
       originalSHA256=hashlib.sha256((D/'original.json').read_bytes()).hexdigest(),refs=dict(system='dcf9752',bank='91394f7',motion='8cd2269'),
       tts=dict(enabled=False,input='takes',model=model,profileOverrides={},reuseOnly=[],unresolved=[]),
       part=2,previous=prev['id'],handoffIn=handoff,callEndFrame=600,shots=shots,takes=takes,beats=beats,mixWindows=windows,totalFrames=f)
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
