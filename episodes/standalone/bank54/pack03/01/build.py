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

code = 'BANK54_P03_01'
name = code+'_R1'
title = 'โควต้าคำว่า “ไม่เป็นไร”'
source = (D/'shots.psv').read_bytes()
motion = json.loads(subprocess.check_output(['git','show','8cd2269:creative/library/motion/motions.json'],cwd=root))
states = {m['id']:m['status'] for m in motion['motions']}
roster={'ต':'ต้น 13/13A','พ':'รุ่นพี่ 02/02A','ช':'คนชน 01/01A','ป':'ป้า 27/27A','ห':'หัวหน้า 24/24A','ว':'วิน 21/21A','ข':'พี่ห้องบน 26/26A'}
assert {x.split()[-1] for x in roster.values()} <= set(json.loads((root/'episodes/continuity/pairs.json').read_text()))
original = json.loads((D/'original.json').read_text())
assert [r[0] for r in original['rows']]==list(range(1,14))
roles = {'D':'deadpan','B':'conversational','C':'normal','S':'suspense'}
stages={1:'หยดเดียว',2:'วันละสามครั้ง',4:'ฝนปรอย',8:'เช้าวันนี้',11:'กาแฟ',15:'กะเพรา',20:'ห้ามพูด',26:'ไม่พูดแล้ว',29:'อีกสองนาที',34:'เที่ยงคืน',38:'ห้านาที',41:'สิบเท่า'}
speakers={6:'รุ่นพี่',12:'คนชน',13:'ต้น',15:'ต้น',17:'ป้า',18:'ต้น',21:'ต้น',23:'หัวหน้า',24:'ต้น',31:'พี่ห้องบน',36:'ต้น'}
# Minute labels in the story, independent of frame offsets in the edit.
def timepair(i):
    if i in (8,9,10,39):minute=445
    elif i in (1,29,30,31,32,33):minute=1433
    elif i==34:minute=1434
    elif i>=35:minute=1435
    else:return None
    def fmt(m):return f'{m//60%24:02}:{m%60:02}'
    return dict(real=fmt(minute),wall=fmt(minute+5),offsetMinutes=5)
def clock(i):
    if i==1:return 'ภาพล่วงหน้า'
    if 4<=i<=7:return 'สัปดาห์ก่อน'
    if i==39:return 'ย้อนเช้าวันนี้'
    if i<=10:return 'เช้า'
    if i<=14:return 'ก่อน 08:30'
    if i<=19:return 'เที่ยง'
    if i<=21:return 'บ่าย'
    if i<=25:return '17:30'
    if i<=28:return 'ค่ำ'
    return 'ก่อนเที่ยงคืนจริง'
def view(i):
    if 4<=i<=7:return ('T30','ทางเท้าหน้าออฟฟิศ')
    if 11<=i<=14:return ('T25','ชานชาลา')
    if 15<=i<=19:return ('T29','ร้านตามสั่ง')
    if 20<=i<=25:return ('T46','สำนักงาน')
    if i==26:return ('T30','ปากซอย')
    if i==27:return ('T38','ร้านสะดวกซื้อ')
    return ('T26','คอนโด')
def cast(i):
    if 4<=i<=7:return 'พ'
    return {11:'ตช',12:'ชต',13:'ตช',15:'ตป',16:'ปต',17:'ปต',18:'ตป',22:'หต',23:'หต',24:'ตห',25:'ตห',26:'ตว',30:'ตข',31:'ขต',36:'ตข',37:'ตข'}.get(i,'ต')
used=0
def tc(f):
    return f'{f//1440:02}:{f//24%60:02}+{f%24:02}'

def sound(i):
    if i==1 or i>=29:return 'งดดนตรี คุมเสียงเข็ม หยดน้ำ และช่วงเงียบตอนเห็นมือถือ'
    return 'ใช้เสียงสถานที่รับจังหวะมุก งดเสียงระบบนับโควต้า'
shots,takes,beats,windows=[],[],[],[]
f=0
for i,row in enumerate(source.decode().splitlines(),1):
    sec,visual,camera,acting,sfx,m,role,text,direction,events=row.split('|')
    sid=f'S{i:02}'
    if i in stages: scene=stages[i]
    n=int(float(sec)*24)
    end=f+n
    lead=2 if text else 0
    tail=(14 if i==43 else 4) if text else 0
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
    files=[f'creative/environments/handoff/{env}/scene.json']
    assert all((root/x).exists() for x in files)
    props={'T26':'กระจก โทรศัพท์ กุญแจ นาฬิกาเข็ม ประตู ฝ้า ถัง น้ำ','T30':'เมฆฝน ร่ม' if i<8 else 'รถวิน หมวก ป้ายซอย','T25':'กาแฟ คราบสองหยด รถไฟ','T29':'กะเพรา ถั่ว ช้อน','T46':'จอ กระดาษเตือน แฟ้ม กระเป๋า','T38':'แก้วไร้หลอด ชั้นสินค้า'}[env]
    asset='ADAPT '+env+' เป็น'+place+' • MISSING '+props
    motion_id=None if m=='—' else m
    if motion_id: assert states[motion_id]!='MISSING'
    actors=cast(i)
    people=[roster[k]+' ADAPT' for k in actors]
    leadActor=people[0].split()[0]
    voice=speakers.get(i,'ผู้เล่า') if text else '—'
    hit=voice=='ต้น' and 'ไม่เป็นไร' in text
    used+=int(hit)
    count=3 if i==1 else 0 if i==39 else used
    notes='ไม่มีเลขโควต้าหรือเสียงระบบ • '
    if i==1 or 29<=i<=38 or i>=40:notes+='ถังข้างตู้ ยกมือซ้าย S32 วาง S36 มือขวาปิดปาก S32–34 มือถืออยู่หัวเตียงจน S38 ฝ้าเสียหายเหนือถัง'
    elif 4<=i<=7:notes+='ฝนเฉพาะรุ่นพี่คนละวันกับต้น'
    elif 11<=i<=27:notes+='เชิ้ตขาว คราบซ้ายสองหยดตั้งแต่ S11 ถึงก่อนเปลี่ยนเสื้อที่บ้าน'
    elif i==28:notes+='เสื้อยืด วางเครื่องคว่ำหัวเตียง'
    else:notes+='นาฬิกาเร็วห้านาที หน้าปัดและตำแหน่งเดิม ห้ามกลับเลข'
    s=dict(t,id=sid,takeId=t['id'],scene=scene,tc=tc(f)+'–'+tc(end),visual=visual,camera=camera,
           acting=acting,motion=motion_id,motionStatus=states.get(m,'MANUAL'),motionByActor={leadActor:m} if motion_id else {},
           cast=people,storyTime=clock(i),view=place,voiceSource=voice,quotaAfter=count,quotaHit=hit,clocks=timepair(i),playback=i in (1,4,5,6,7,39),environment=env,candidateFiles=files,
           assetNeeds=asset,sfx=sfx,bgm=sound(i),pause=f'หัว {lead}f ท้าย {tail}f' if text else f'งดพากย์ {n}f',
           lead=lead,tail=tail,voiceWindow=window,continuity=notes,transition='ค้างต่อ' if i in (6,12,17,23,33,34,38) else 'ตัดดำท้าย' if i==43 else 'คัต',
           renderReady=False,status='HOLD • รอ 00 ตรวจบท ภาพ สิทธิ์และเสียง')
    s['pictureRefs']={1:['S33'],25:['S20'],29:['S09'],33:['S32'],39:['S08','S09'],40:['S38'],42:['S33']}.get(i,[])
    s['soundRefs']={1:['S33'],10:['S08'],39:['S08'],43:['S33']}.get(i,[])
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
assert len(shots)==43 and f==130*24
assert all(a['f1']+1==b['f0'] for a,b in zip(shots,shots[1:]))
assert shots[-1]['voiceWindow'][1]<shots[-1]['syncEvents'][0][0]
assert [s['id'] for s in shots if s['quotaHit']]==['S13','S18','S24','S36']
assert [s['quotaAfter'] for s in shots if s['quotaHit']]==[1,2,3,4]
assert timepair(36)==timepair(38)==dict(real='23:55',wall='00:00',offsetMinutes=5)
assert shots[0]['frames']==shots[32]['frames']==72
assert shots[0]['syncEvents'][0][0]==shots[32]['syncEvents'][0][0]-shots[32]['f0']
assert shots[33]['frames']==72 and not shots[37]['spokenText']
p=dict(id=code,title=title,version='R1',series='Bank54',gate='HOLD',scriptStatus='PROPOSAL',fps=24,
       frameConvention='zero-based inclusive, tc end exclusive',sourceSHA256=hashlib.sha256(source).hexdigest(),
       originalSHA256=hashlib.sha256((D/'original.json').read_bytes()).hexdigest(),refs=dict(system='dcf9752',bank='91394f7',motion='8cd2269'),
       tts=dict(enabled=False,input='takes',model=model,profileOverrides={},reuseOnly=[],unresolved=[]),
       quota=dict(limit=3,multiplier=10,reset="00:00 real",visible=False),shots=shots,takes=takes,beats=beats,mixWindows=windows,totalFrames=f)
(D/(name+'.json')).write_text(json.dumps(p,ensure_ascii=False,indent=2)+'\n')
words=[t['spokenText'] for t in takes if t['spokenText']]
(D/'voice.txt').write_text('\n'.join(words)+'\n')
md=['# '+title+' • R1','', 'ผู้เล่าชาย Charon คนเดียว • รอรีวิว • อ่านเฉพาะย่อหน้าบทพากย์','']
for i,s in enumerate(shots,1):
    if i in stages: md+=['## '+s['tc'][:8]+' · '+s['scene'],'']
    md+=[s['spokenText'] or '> '+s['visual']+' — '+s['pause'],'']
md+=['## ตารางกำกับ • 24 fps','','คิว / เฟรมรวมท้าย | ภาพ / กล้อง | ท่าทาง / คัต | พากย์ / จังหวะ | เสียง / จุดซิงก์','---|---|---|---|---']
for s in shots:
    md.append(f"{s['id']} {s['tc']} F{s['f0']}–{s['f1']} | {s['visual']} · {s['camera']} | {s['acting']} · {s['transition']} | {s['spokenText']} · {s['direction']} · {s['pause']} | {s['sfx']} · {s['syncEvents']}")
(D/'SCRIPT.md').write_text('\n'.join(md)+'\n')
print(f,len(words),len(set(c['cache_key'] for c in cues.values())),sum(tts._cache_paths(tts.default_cache_dir(),c['cache_key'])[0].exists() for c in cues.values()))
