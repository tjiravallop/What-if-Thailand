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

code = 'BANK54_P03_02'
name = code+'_R2'
title = 'ห้ามจอดรถหลังเที่ยงคืน'
source = (D/'shots.psv').read_bytes()
motion = json.loads(subprocess.check_output(['git','show','8cd2269:creative/library/motion/motions.json'],cwd=root))
states = {m['id']:m['status'] for m in motion['motions']}
roster={'น':'นนท์ 13/13A','ร':'ไรเดอร์ 21/21A','ผ':'หญิงผมเปียก 14/14A','ป':'พนักงาน 02/02A'}
assert {x.split()[-1] for x in roster.values()} <= set(json.loads((root/'episodes/continuity/pairs.json').read_text()))
original = json.loads((D/'original.json').read_text())
assert [r[0] for r in original['rows']]==list(range(1,18))
roles = {'D':'deadpan','B':'conversational','C':'normal','S':'suspense'}
stages={1:'จอดช่วย',2:'กฎหลังเที่ยงคืน',8:'คืนของนนท์',13:'รถพ่วง',16:'โค้งม้าลาย',19:'กระจกกลาง',23:'แปดกิโล',28:'ใต้เสาไฟ',31:'แรงเฉื่อย',36:'สองทาง',40:'เหนือเบรก'}
mirrors={3,19,20,22,26,40}
def clock(i):
    if i==1:return 'ภาพล่วงหน้า 00:36'
    if i<=9:return 'กฎสมมติหลังเที่ยงคืน'
    for stop,label in [(11,'23:28'),(12,'23:35'),(13,'23:45'),(14,'23:45 → 00:14'),(15,'00:15'),(22,'00:16'),(26,'00:17'),(27,'00:24 → 00:36')]:
        if i<=stop:return label
    return '00:36 • ยืดเวลาตัดสินใจ' if i>=36 else '00:36'
def view(i):
    if i in (10,11):return 'T46','สำนักงาน'
    if i in (8,9):return 'T34','แยก / ปั๊ม'
    if i in (2,4,5,6,7,13,15,21,25,29,30,33,38,39):return 'T19','ถนนและผังจำลอง'
    return 'T32','รถพวงมาลัยขวา'
def cast(i):
    if i==9:return 'ป'
    if i in (1,29,30,32,37,41):return 'ร'
    if i in (3,20,26):return 'ผ'
    if i==40:return 'นผร'
    if i in mirrors:return 'นผ'
    if i<=8 or i in (38,39):return ''
    return 'น'
def state(i):
    if i==1 or i>=31:return 'ดับ • ไหล' if i!=31 else 'ดับที่ +7 • ไหล'
    if i<=11:return 'นอกเหตุการณ์'
    if i in (13,14):return 'เดินเบา • จอดก่อนรับเงา'
    if i>=27:return 'สะอึก • วิ่ง'
    return 'ติด • วิ่ง'
def tc(f):
    return f'{f//1440:02}:{f//24%60:02}+{f%24:02}'

def sound(i):
    if i==1 or i>=31:return 'งดดนตรี เหลือยาง ลม และลมหายใจ ห้ามเติมเสียงเบรก'
    if i>=16:return 'ลดเสียงพื้นหลังให้ได้ยินเบาะ แอร์ และน้ำหยด'
    return 'จังหวะจากสภาพแวดล้อมและเครื่องยนต์'
shots,takes,beats,windows=[],[],[],[]
f=0
for i,row in enumerate(source.decode().splitlines(),1):
    sec,visual,camera,acting,sfx,m,role,text,direction,events=row.split('|')
    sid=f'S{i:02}'
    if i in stages: scene=stages[i]
    n=int(float(sec)*24)
    end=f+n
    lead=2 if text else 0
    tail=(14 if i==42 else 4) if text else 0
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
    layers=[env]+(['T31'] if i in mirrors else [])
    files=[f'creative/environments/handoff/{e}/scene.json' for e in layers]
    assert all((root/x).exists() for x in files)
    props='รถเก๋ง ไฟหน้าปัด แป้นเบรก กระจกกลาง ถนนกลางคืน'
    if i in mirrors:props+=' เบาะหลังเฉพาะในกรอบกระจก ผมเปียก'
    if i in (10,11):props='โต๊ะงาน แล็ปท็อป กุญแจ'
    if 2<=i<=7:props+=' ผังกฎ ไอคอนคน'
    if i in (8,9):props+=' ไฟเหลือง ปั๊ม ม่านทึบ'
    if 13<=i<=16:props+=' รถพ่วง ทางลัด ม้าลายแก้บน'
    if i==1 or i>=28:props+=' โค้งบังกำแพง เสาไฟ มอเตอร์ไซค์ยางแบน กล่องไรเดอร์ แชต'
    asset='ADAPT '+'+'.join(layers)+' • MISSING '+props
    motion_id=None if m=='—' else m
    if motion_id: assert states[motion_id]!='MISSING'
    actors=cast(i)
    people=[roster[k]+' ADAPT' for k in actors]
    leadActor=people[0].split()[0] if people else None
    voice={11:'หัวหน้าในแชต',12:'นนท์คิด',35:'ข้อความภรรยา'}.get(i,'ผู้เล่า') if text else '—'
    notes='พวงมาลัยขวา เส้นทางเดินหน้าต่อเนื่อง'
    if 2<=i<=9:notes='กติกาในโลกสมมติ ภาพสาธิตแยกจากรถนนท์'
    if i in (10,11):notes='โต๊ะนนท์มีไฟเพียงจุดเดียว'
    if i in mirrors:notes+=' • เงาเฉพาะในกระจกกลาง T31 เป็นภาพซ้อน กลับภาพครั้งเดียว'
    if i==1 or i>=28:notes+=' • ไรเดอร์บนไหล่ทางซ้าย ล้อหมุนตลอด ห้ามผ่านเสาไฟ'
    if i in (38,39):notes='แผนผังสมมติเท่านั้น กำแพงทึบตัดแนวสายตา รถจริงยังไหลก่อนถึงเสา'
    s=dict(t,id=sid,takeId=t['id'],scene=scene,tc=tc(f)+'–'+tc(end),visual=visual,camera=camera,
           acting=acting,motion=motion_id,motionStatus=states.get(m,'MANUAL'),motionByActor={leadActor:m} if motion_id else {},
           cast=people,storyTime=clock(i),view=place,voiceSource=voice,mirrorOnly=i in mirrors,car=state(i),hypothetical=i in (38,39),playback=i==1,environmentLayers=layers,environment=env,candidateFiles=files,
           assetNeeds=asset,sfx=sfx,bgm=sound(i),pause=f'หัว {lead}f ท้าย {tail}f' if text else f'งดพากย์ {n}f',
           lead=lead,tail=tail,voiceWindow=window,continuity=notes,transition='ค้างต่อ' if i in (6,19,26,34,38,41) else 'ตัดดำท้าย' if i==42 else 'คัต',
           renderReady=False,status='HOLD • รอ 00 ตรวจบท ภาพ สิทธิ์และเสียง')
    s['pictureRefs']={1:['S32'],22:['S19'],26:['S20'],35:['S34'],39:['S38'],40:['S26'],42:['S36']}.get(i,[])
    s['soundRefs']={1:['S32'],16:['S02'],26:['S17'],40:['S19'],42:['S33']}.get(i,[])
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
assert len(shots)==42 and f==130*24
assert all(a['f1']+1==b['f0'] for a,b in zip(shots,shots[1:]))
assert shots[-1]['voiceWindow'][1]<shots[-1]['syncEvents'][0][0]
assert shots[0]['frames']==shots[31]['frames']==72 and shots[0]['cast']==shots[31]['cast']
assert all(('หญิงผมเปียก' in str(x['cast']))==x['mirrorOnly'] for x in shots)
assert all('ไหล' in x['car'] for x in shots[30:])
assert [x['id'] for x in shots if x['hypothetical']]==['S38','S39']
assert [x['id'] for x in shots for _,ev in x['syncEvents'] if ev=='stall']==['S31']
p=dict(id=code,title=title,version='R2',series='Bank54',gate='HOLD',scriptStatus='PROPOSAL',fps=24,
       frameConvention='zero-based inclusive, tc end exclusive',sourceSHA256=hashlib.sha256(source).hexdigest(),
       originalSHA256=hashlib.sha256((D/'original.json').read_bytes()).hexdigest(),refs=dict(system='dcf9752',bank='91394f7',motion='8cd2269'),
       tts=dict(enabled=False,input='takes',model=model,profileOverrides={},reuseOnly=[],unresolved=[]),
       decision=dict(blindBendMetres=50,arrival="unresolved",firstLight="05:30 approx"),shots=shots,takes=takes,beats=beats,mixWindows=windows,totalFrames=f)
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
