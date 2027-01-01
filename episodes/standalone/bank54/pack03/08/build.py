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

code = 'BANK54_P03_08'
name = code+'_R2'
title = 'คืนไฟดับที่เขาใหญ่ (EP.1)'
source = (D/'shots.psv').read_bytes()
motion = json.loads(subprocess.check_output(['git','show','8cd2269:creative/library/motion/motions.json'],cwd=root))
states = {m['id']:m['status'] for m in motion['motions']}
roster={'ก':'ก้อง 13/13A','ท':'ก้องถือเทียน 13/13A','ห':'ก้องจากโถง 13/13A','ม':'มิ้นท์ 14/14A','บ':'เบียร์ 01/01A','ฟ':'ฟ้า 02/02A'}
assert {x.split()[-1] for x in roster.values()} <= set(json.loads((root/'episodes/continuity/pairs.json').read_text()))
original = json.loads((D/'original.json').read_text())
assert [r[0] for r in original['rows']]==list(range(1,19))
roles = {'D':'deadpan','B':'conversational','C':'normal','S':'suspense'}
stages={1:'คนสุดท้าย',2:'กติกาคืนไฟดับ',10:'ริมสระ',15:'สี่ทุ่มครึ่ง',19:'หลังมือขวา',23:'ถึงคิวมิ้นท์',28:'นิ้วที่สาม',32:'หลอดในครัว',36:'หลังประตู',38:'ก้องอีกคน'}
def clock(i):
    if i==1:return 'ล่วงหน้าจาก S30'
    if i<=9:return 'สาธิตกฎ'
    if i<=14 or i==34:return 'เสาร์หัวค่ำ' if i!=34 else 'ย้อนหัวค่ำ'
    return 'เสาร์ 22:30 ไฟดับ' if i==15 else 'หลัง 22:30 ไฟยังดับ'
def view(i):
    if i==2 or i in (10,11,12,14):return 'T34','นอกวิลล่าริมสระ'
    if i in (13,34):return 'T28','ครัววิลล่า'
    if 3<=i<=9:return 'T26','ภาพสาธิตกฎ'
    return 'T29','ห้องนั่งเล่นและโถงด้านขวา'
def cast(i):
    return ('มท - - - - - - - - กมบฟ บฟ มก กม ฟบ ม ม ทมบฟ - ท ท บท ฟท มท มบ บม มบ ทบฟ บฟทม ทม มท มทบฟ บ ท กม บฟท - - หทบ ห ท ทหบฟ'.split()[i-1]).replace('-','')
def candle(i):
    if i==1 or (i>=27 and i!=34):return 'ก้องถือซ้าย'
    if i<17 or i==34:return 'นอกเหตุการณ์'
    if i in (17,18,22,23,24):return 'กลางโต๊ะ'
    if i in (25,26):return 'เบียร์'
    return 'ก้องถือซ้าย'
def tc(f):
    return f'{f//1440:02}:{f//24%60:02}+{f%24:02}'

def sound(i):
    if i in (1,26,29,30,31,36):return 'ถอนเสียงฝน เหลือเฉพาะเสียงที่กำกับ งดเพลง'
    if i>=15 and i!=34:return 'ฝนด้านกระจกซ้าย ไม้ครูดและทุบทางขวา ฟังแยกได้เมื่อรวมโมโน'
    return 'บรรยากาศจริง ลดใต้ผู้เล่า งดเสียงชี้ตัวล่วงหน้า'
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
    if i==14:layers.append('T28')
    files=[f'creative/environments/handoff/{key}/scene.json' for key in layers]
    assert all((root/x).exists() for x in files)
    props='เทียน เคสเหลือง เก้าอี้ ประตูกระจกและบานทึบ เงา'
    if 2<=i<=9:props='แผนภาพบ้าน เงาสลับคน หน้ากาก กราฟิกกฎ'
    if 10<=i<=14 or i==34:props='สระ เตา ลำโพง หลอดยาสีฟ้า เคาน์เตอร์'
    asset='ADAPT '+'+'.join(layers)+' เป็น'+place+' • MISSING '+props
    motion_id=None if m=='—' else m
    if motion_id: assert states[motion_id]!='MISSING'
    actors=cast(i)
    people=[roster[k]+' ADAPT' for k in actors]
    leadActor=people[0].split()[0] if people else None
    voice={1:'มิ้นท์',19:'ก้องถือเทียน',24:'มิ้นท์',28:'เบียร์',30:'มิ้นท์',33:'ก้องถือเทียน',34:'ก้องถือเทียน',39:'ก้องจากโถง',40:'ก้องจากโถง นอกกรอบ'}.get(i,'ผู้เล่า') if text else '—'
    notes='ก้องซ้าย มิ้นท์ขวา ประตูกระจกออกนอกบ้านซ้าย ห้องเก็บของขวา'
    if 2<=i<=9:notes='แผนภาพสมมติ ชี้ถูกสลายเป็นควัน ชี้ผิดถูกเงาดึง'
    if i in (12,13,34):notes='หลังมือขวามิ้นท์ ห้ามกลับภาพ หลอดฟ้าอยู่ครัวต่อถึง EP2'
    if i==1 or 19<=i<=31:notes+=' • ทดสอบขวา ไม่เห็นสัมผัสไฟ ไม่มีแผลหรือเลือด'
    if i>=32 and i!=34:notes+=' • เหลือแต่เคสเหลืองบนพรม เก้าอี้ขวาพ้นบานตั้งแต่ S37'
    if i>=38:notes+=' • ก้องทั้งคู่ใช้หน้าชุดเดียวกัน คนซ้ายถือเทียนตั้ง คนขวามือเปล่าเหงื่อเต็มหน้า'
    notes+=' • เทียนท้ายช็อต '+candle(i)
    s=dict(t,id=sid,takeId=t['id'],scene=scene,tc=tc(f)+'–'+tc(end),visual=visual,camera=camera,
           acting=acting,motion=motion_id,motionStatus=states.get(m,'MANUAL'),motionByActor={leadActor:m} if motion_id else {},
           cast=people,storyTime=clock(i),view=place,voiceSource=voice,candleEnd=candle(i),playback=i in (1,34),castSlots=list(actors),environmentLayers=layers,environment=env,candidateFiles=files,
           assetNeeds=asset,sfx=sfx,bgm=sound(i),pause=f'หัว {lead}f ท้าย {tail}f' if text else f'งดพากย์ {n}f',
           lead=lead,tail=tail,voiceWindow=window,continuity=notes,transition='ค้างต่อ' if i in (8,18,26,29,30) else 'ตัดดำท้าย' if i==41 else 'คัต',
           renderReady=False,status='HOLD • รอ 00 ตรวจบท ภาพ สิทธิ์และเสียง')
    s['pictureRefs']={1:['S30'],34:['S13'],37:['S17'],41:['S38']}.get(i,[])
    s['soundRefs']={1:['S30'],31:['S08'],34:['S13'],36:['S15'],41:['S36']}.get(i,[])
    if i==28:s['motionByActor']['ฟ้า']='point'
    if 29<=i<=31:
        s['motionByActor']['ก้องถือเทียน']='point'
        s['continuity']+=' • ยกขวา S29 ชี้ครบ S31 +6f ซ้ายถือเทียนตลอด'
    if i==31:s['motionByActor'].update({'เบียร์':'point','ฟ้า':'point'})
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
assert len(shots)==41 and f==133*24
assert all(a['f1']+1==b['f0'] for a,b in zip(shots,shots[1:]))
assert shots[-1]['voiceWindow'][1]<shots[-1]['syncEvents'][0][0]
assert all(shots[0][k]==shots[29][k] for k in ('spokenText','cast','frames','candleEnd','direction'))
assert all(len(set(x['castSlots']))==len(x['castSlots']) for x in shots)
assert all('ม' not in cast(i) for i in range(32,42) if i!=34)
assert [i for i in range(1,42) if 'ท' in cast(i) and 'ห' in cast(i)]==[38,41]
assert all('ห' not in cast(i) for i in range(1,38))
assert all(candle(i)=='ก้องถือซ้าย' for i in range(27,42) if i!=34)
assert [e for _,e in shots[30]['syncEvents']]==['vote','gone','drop']
assert all('ยาชา' not in x['spokenText'] for x in shots[:33])
p=dict(id=code,title=title,version='R2',series='Bank54',gate='HOLD',scriptStatus='PROPOSAL',fps=24,
       frameConvention='zero-based inclusive, tc end exclusive',sourceSHA256=hashlib.sha256(source).hexdigest(),
       originalSHA256=hashlib.sha256((D/'original.json').read_bytes()).hexdigest(),refs=dict(system='dcf9752',bank='91394f7',motion='8cd2269'),
       tts=dict(enabled=False,input='takes',model=model,profileOverrides={},reuseOnly=[],unresolved=[]),
       handoff=dict(part=1,nextPart=2,slots=roster,phone='เคสเหลืองบนพรม',tube='เคาน์เตอร์ครัว',power='ดับ',door='ห้องเก็บของเปิด ประตูกระจกปิด'),shots=shots,takes=takes,beats=beats,mixWindows=windows,totalFrames=f)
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
