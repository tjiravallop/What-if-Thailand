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

code = 'BANK54_P04_02'
name = code+'_R2'
title = 'ห้องเช่าเลขสีแดง'
source = (D/'shots.psv').read_bytes()
motion = json.loads(subprocess.check_output(['git','show','8cd2269:creative/library/motion/motions.json'],cwd=root))
states = {m['id']:m['status'] for m in motion['motions']}
roster={'ว':'วิน 13/13A','พ':'พีท 01/01A','ต':'ผู้เช่าตัวอย่าง 26/26A'}
assert {x.split()[-1] for x in roster.values()} <= set(json.loads((root/'episodes/continuity/pairs.json').read_text()))
original = json.loads((D/'original.json').read_text())
assert [r[0] for r in original['rows']]==list(range(1,36))
roles = {'D':'deadpan','B':'conversational','C':'normal','S':'suspense'}
stages={1:'คนละพันห้า',2:'จอหน้าห้อง',9:'ค่าเช่า',14:'สัญญา',18:'คืนวันศุกร์',23:'สายที่ไม่มีคนรับ',27:'เคาะสามครั้ง',32:'ข้าวต้ม',37:'สามสิบวินาที',43:'เตียงขวา',47:'เที่ยงคืน',50:'นับอีกครั้ง',52:'ประกาศใหม่'}
def clock(i):
    if 37<=i<=46:return f'ศุกร์ 23:59:{30+(f-ringFrame)/24:04.1f}'
    return next(v for k,v in [(52,'สัปดาห์ถัดมา'),(48,'หลังเที่ยงคืน'),(47,'เสาร์ 00:00:00'),(36,'ศุกร์ 23:58'),(27,'ศุกร์ 23:57'),(26,'ศุกร์ 23:57 ก่อนเคาะ'),(24,'ศุกร์ 23:45'),(23,'ศุกร์ 23:30'),(20,'ศุกร์ 22:30'),(18,'ศุกร์ 20:00'),(15,'สามเดือนแรก'),(10,'วันเช่าห้อง'),(2,'สาธิตกฎและราคา'),(1,'ประกาศแรก')] if i>=k)
def view(i):
    if i in (2,3,4,11,12,13,18,19,50,51):return 'T43','โถงนอกประตู'
    if i==10:return 'T26','ที่พักเดิมก่อนย้าย'
    if i==20:return 'T34','กันสาดที่ทำงาน'
    if i in (1,9,52,53):return 'T26','ภาพประกาศเช่า'
    if 5<=i<=8:return 'T26','ผังสาธิต'
    return 'T26','ห้องสองเตียง'
def cast(i):
    return ('- - ต - - - - - ว พว วพ - วพ วพ วพ พว วพ ว ว พ ว ว ว ว ว ว ว ว วพ วพ วพ พ พ พ พว วพ ว วพ วพ ว วพ - - พว ว ว ว วพ วพ - - - -'.split()[i-1]).replace('-','')
def count(i):
    if i<11 or i>=52:return None
    if i in (11,12,18):return [0,2]
    if i<=17:return [2,2]
    if i<=28:return [1,2]
    if i<=50:return [1,3]
    return [0,4]
def visible(i):
    return i in (11,12,13,18,19,50,51)
def label(i):
    if not count(i):return '—'
    g,r=count(i)
    return f'คน {g} ผี {r} • '+('เห็นจอ' if visible(i) else 'ข้อมูลทีม ห้ามขึ้นจอ')
def tc(f):
    return f'{f//1440:02}:{f//24%60:02}+{f%24:02}'

def sound(i):
    if i>=52:return 'เสียงประกาศเดิม งดดนตรี ทิ้งท้ายด้วยเคาะประตู'
    if i>=27:return 'จอนับเงียบตลอด งดดนตรี แยกเสียงฝน พัดลม และเสียงหลังบาน'
    return 'จังหวะจากรถไฟและเสียงห้อง ลดใต้คำเล่า'
shots,takes,beats,windows=[],[],[],[]
f=0
for i,row in enumerate(source.decode().splitlines(),1):
    sec,visual,camera,acting,sfx,m,role,text,direction,events=row.split('|')
    sid=f'S{i:02}'
    if i in stages: scene=stages[i]
    n=int(float(sec)*24)
    end=f+n
    lead=(12 if i==47 else 2) if text else 0
    tail=(44 if i==53 else 4) if text else 0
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
    if i==37:ringFrame=f
    env,place=view(i)
    layers=[env]
    files=[f'creative/environments/handoff/{env}/scene.json']
    assert all((root/x).exists() for x in files)
    props='จอคนและวิญญาณ กลอนมือ กลอนระบบ บัตร' if env=='T43' else 'เสื้อกันฝน หมวก รถจอด' if env=='T34' else 'เตียงคู่ ระเบียง ตู้ พัดลม ช้อนสองคัน แชต นาฬิกา'
    if i in (1,9,52,53):props='โพสต์เช่าจำลอง วิวรถไฟฟ้า'
    if 5<=i<=8:props='ผังสาธิตและไอคอนคู่'
    if i in (15,16,17,48,49):props+=' เงาสองชั้นแยกจากพีท'
    if 29<=i<=49:props+=' ชุดเปียก แอ่งน้ำ กลอนแยกสองชุด'
    asset=f'ADAPT {env} เป็น{place} • MISSING '+props
    motion_id=None if m=='—' else m
    if motion_id: assert states[motion_id]!='MISSING'
    actors=cast(i)
    people=[roster[k]+' ADAPT' for k in actors]
    leadActor=people[0].split()[0] if people else None
    voice={21:'แชตพีท',22:'แชตพีท',28:'พีทหลังประตู',31:'วิน',32:'วิน',35:'พีทใต้ผ้า',38:'วิน',39:'ตำรวจปลายสาย',40:'ตำรวจปลายสาย',41:'ตำรวจปลายสาย',53:'ประกาศผู้ให้เช่า'}.get(i,'ผู้เล่า') if text else '—'
    notes='จออยู่ด้านโถงเท่านั้น ช่องซ้ายคนเขียว ช่องขวาวิญญาณแดง มีคำและรูปกำกับ'
    if i<=9:notes='กราฟิกประกาศและตัวอย่างกฎ ไม่ใช่ยอดห้องจริง'
    if 14<=i<=49 and i not in (18,19,20):notes='วินเตียงซ้าย พีทเตียงขวา ประตูซ้ายหน้า ระเบียงหลัง ตู้อีกมุม'
    if 27<=i<=49:notes+=' • ห้ามเห็นจอหน้าห้องแม้ในเงาสะท้อน'
    if 29<=i<=49:notes+=' • พีทชุดเปียก มือเปล่า เงาเดิมสองร่างห้ามใช้หน้าพีท'
    if i in (50,51):notes+=' • โถงไร้คน บานปิดตลอด'
    if i in (52,53):notes='ใช้ภาพเดิม เปลี่ยนราคาและเงื่อนไข ไม่มีผู้เช่าใหม่ในภาพ'
    s=dict(t,id=sid,takeId=t['id'],scene=scene,tc=tc(f)+'–'+tc(end),visual=visual,camera=camera,
           acting=acting,motion=motion_id,motionStatus=states.get(m,'MANUAL'),motionByActor={leadActor:m} if motion_id else {},
           cast=people,storyTime=clock(i),view=place,voiceSource=voice,roomEnd=count(i),panelVisible=visible(i),panelNote=label(i),playback=False,environmentLayers=layers,environment=env,candidateFiles=files,
           assetNeeds=asset,sfx=sfx,bgm=sound(i),pause=f'หัว {lead}f ท้าย {tail}f' if text else f'งดพากย์ {n}f',
           lead=lead,tail=tail,voiceWindow=window,continuity=notes,transition='ค้างต่อ' if i in (4,6,8,12,27,28,35,51) else 'ตัดดำท้าย' if i==53 else 'คัต',
           renderReady=False,status='HOLD • รอ 00 ตรวจบท ภาพ สิทธิ์และเสียง')
    s['pictureRefs']={11:['S01'],19:['S12'],32:['S22'],44:['S15'],48:['S15'],50:['S12'],51:['S50'],52:['S01']}.get(i,[])
    s['soundRefs']={36:['S16'],43:['S31'],48:['S15'],52:['S01'],53:['S27']}.get(i,[])
    if i==29:s['motionByActor']['พีท']='f3.walk'
    if i==13:s['motionByActor']['พีท']='f3.walk'
    if i in (15,16,17,48,49):s['shadowLayers']=['ระเบียง','ตู้']
    extraMotion={48: 'แยกเงาสองชั้น ตู้และระเบียง พีทนิ่ง', 49: 'เงาเดินเข้าแยกจากพีท'}.get(i)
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
assert len(shots)==53 and f==171*24
assert all(a['f1']+1==b['f0'] for a,b in zip(shots,shots[1:]))
assert shots[-1]['voiceWindow'][1]<shots[-1]['syncEvents'][0][0]
assert shots[46]['syncEvents'][0]==[ringFrame+30*24,'lock']
assert shots[46]['voiceWindow'][0]>shots[46]['syncEvents'][1][0]
assert [i for i in range(18,52) if visible(i)]==[18,19,50,51]
assert [count(i) for i in (18,19,29,50,51)]==[[0,2],[1,2],[1,3],[1,3],[0,4]]
assert all(len(x['syncEvents'])==3 and all(e=='knock' for _,e in x['syncEvents']) for x in (shots[26],shots[52]))
assert not any('พ' in cast(i) for i in range(21,29))
assert all(len(x['cast'])==len(set(x['cast'])) for x in shots)
p=dict(id=code,title=title,version='R2',series='Bank54',gate='HOLD',scriptStatus='PROPOSAL',fps=24,
       frameConvention='zero-based inclusive, tc end exclusive',sourceSHA256=hashlib.sha256(source).hexdigest(),
       originalSHA256=hashlib.sha256((D/'original.json').read_bytes()).hexdigest(),refs=dict(system='dcf9752',bank='91394f7',motion='8cd2269'),
       tts=dict(enabled=False,input='takes',model=model,profileOverrides={},reuseOnly=[],unresolved=[]),
       rentTHB=[3000,2000],occupants=[2,4],incident='23:15',call='23:59:30',midnightFrame=ringFrame+720,shots=shots,takes=takes,beats=beats,mixWindows=windows,totalFrames=f)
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
