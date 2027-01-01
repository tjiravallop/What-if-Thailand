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

code = 'BANK54_P03_06'
name = code+'_R2'
title = 'หลอดความอดทน 0%'
source = (D/'shots.psv').read_bytes()
motion = json.loads(subprocess.check_output(['git','show','8cd2269:creative/library/motion/motions.json'],cwd=root))
states = {m['id']:m['status'] for m in motion['motions']}
roster={'ป':'เป้ 13/13A','ศ':'ศักดิ์ 24/24A','พ':'เพื่อน 26/26A','ก':'ลูกค้า 02/02A','ร':'ป้า 27/27A','ธ':'ประธาน 14/14A','บ':'ผู้บริหาร 01/01A'}
assert {x.split()[-1] for x in roster.values()} <= set(json.loads((root/'episodes/continuity/pairs.json').read_text()))
original = json.loads((D/'original.json').read_text())
assert [r[0] for r in original['rows']]==list(range(1,20))
roles = {'D':'deadpan','B':'conversational','C':'normal','S':'suspense'}
stages={1:'ตั้งใจโดนด่า',2:'สิทธิ์หนึ่งนาที',8:'คนรับฝาก',10:'จันทร์เช้า',15:'อย่าเพิ่งรีสตาร์ต',18:'ตัวเลขผิด',21:'นาทีของเป้',26:'ส่วนต่าง',31:'งานที่ฝาก',37:'เลขอีกตัว',39:'เต็มร้อย'}
def clock(i):
    if i==1:return 'ล่วงหน้าตอนเที่ยง'
    if i<=7:return 'สาธิตกฎ'
    if i<=9:return 'สามปีที่ผ่านมา'
    if i<=17:return 'จันทร์เช้า'
    return 'จันทร์เที่ยง'
def view(i):
    if i==10:return 'T25','ทางขึ้นรถไฟฟ้า'
    if i in (11,12):return 'T25','รถเมล์ร้อนเฉพาะแนวฝูงชน ต้องสร้างภายในใหม่'
    if i in (7,13,14):return 'T38','ร้านกาแฟ'
    if i==41:return 'T46','โถงลิฟต์'
    return 'T46','ห้องประชุม' if i==1 or (i>=18 and i!=31) else 'สำนักงาน'
def cast(i):
    return ('ปศ พ พ - - - พก ป ศป ป ปพ ป ปก รป ป พป ป ปศธบ ปศ ศป ปศ ศป ศป ปศ ป - - ธศ - - ป ธบ ศป ปธ ธบ ศป ปศ ปศ ศป ป ป'.split()[i-1]).replace('-','')
def gauge(i):
    if i==1:return 3
    if i<8:return None
    return next(value for k,value in [(39,100),(21,0),(17,3),(16,5),(15,10),(14,45),(12,75),(10,100),(9,96),(8,80)] if i>=k)
def tc(f):
    return f'{f//1440:02}:{f//24%60:02}+{f%24:02}'

def sound(i):
    if i in (21,39):return 'งดเพลงและพากย์ ให้ระฆังชัด'
    if 21<i<39:return 'เวลาเดินจริง ใช้ล้อ รีโมต กระดาษและติ๊กแทนดนตรี'
    return 'จังหวะตลกจากเสียงสถานที่ เบาใต้ผู้เล่า'
shots,takes,beats,windows=[],[],[],[]
f=0
for i,row in enumerate(source.decode().splitlines(),1):
    sec,visual,camera,acting,sfx,m,role,text,direction,events=row.split('|')
    sid=f'S{i:02}'
    if i in stages: scene=stages[i]
    n=int(float(sec)*24)
    end=f+n
    lead=2 if text else 0
    tail=(14 if i==41 else 4) if text else 0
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
    props='แฟ้ม ไดรฟ์ โปรเจกเตอร์ รีโมต เอกสารจำลอง' if i==1 or i>=18 else 'โต๊ะ แฟ้ม คอมเก่าและกราฟิกกฎ'
    if 10<=i<=12:props='บัตรรถไฟฟ้า รถเมล์ร้อน ราว ป้ายอโศก'
    if i in (7,13,14):props='แก้วกาแฟ โพยสั่ง'
    if i==40:props='ตั๋วรถเมล์'
    if i==41:props='ประตูลิฟต์'
    asset=f'ADAPT {env} เป็น{place} • MISSING หลอด เวลา {props}'
    motion_id=None if m=='—' else m
    if motion_id: assert states[motion_id]!='MISSING'
    actors=cast(i)
    people=[roster[k]+' ADAPT' for k in actors]
    leadActor=people[0].split()[0] if people else None
    voice={20:'ศักดิ์',24:'เป้',38:'เป้'}.get(i,'ผู้เล่า') if text else '—'
    if i==21:start=f
    countdown=[start+1440-f,start+1440-end] if 21<=i<=38 else None
    notes='เป้ซ้าย ศักดิ์ขวา จอหลังศักดิ์ ร่างสรุปแยกจากหลักฐานจริง'
    if 2<=i<=7:notes='กติกาสมมติ หลอดตัวอย่างแยกจากเป้'
    if 8<=i<=17:notes='แสดงเฉพาะค่าปลายช็อตที่กำกับ เป้หงุดหงิดจริง ไม่แกล้งโกรธ'
    if countdown:notes+=f' • เหลือ {countdown[0]/24:g} → {countdown[1]/24:g} วิ หลอดศูนย์'
    if i==31:notes+=' • ภาพประกอบอดีต ไม่หยุดนาฬิกา ไม่แสดงหลอดอดีต'
    if i>=39:notes='ครบเวลา หลอดเต็ม จอปิด ไดรฟ์อยู่กับเป้'
    s=dict(t,id=sid,takeId=t['id'],scene=scene,tc=tc(f)+'–'+tc(end),visual=visual,camera=camera,
           acting=acting,motion=motion_id,motionStatus=states.get(m,'MANUAL'),motionByActor={leadActor:m} if motion_id else {},
           cast=people,storyTime=clock(i),view=place,voiceSource=voice,patienceEndPct=gauge(i),remainingFrames=countdown,playback=i==1,environmentLayers=layers,environment=env,candidateFiles=files,
           assetNeeds=asset,sfx=sfx,bgm=sound(i),pause=f'หัว {lead}f ท้าย {tail}f' if text else f'งดพากย์ {n}f',
           lead=lead,tail=tail,voiceWindow=window,continuity=notes,transition='ค้างต่อ' if i in (6,17,21,27,38) else 'ตัดดำท้าย' if i==41 else 'คัต',
           renderReady=False,status='HOLD • รอ 00 ตรวจบท ภาพ สิทธิ์และเสียง')
    s['pictureRefs']={1:['S19'],35:['S18'],37:['S19','S26'],39:['S21']}.get(i,[])
    s['soundRefs']={1:['S19'],39:['S21'],40:['S12']}.get(i,[])
    if i==23:
        assert states['f3.walk']!='MISSING'
        s['motionByActor']['เป้']='f3.walk'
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
assert len(shots)==41 and f==139*24
assert all(a['f1']+1==b['f0'] for a,b in zip(shots,shots[1:]))
assert shots[-1]['voiceWindow'][1]<shots[-1]['syncEvents'][0][0]
assert shots[0]['frames']==shots[18]['frames']==72 and shots[0]['cast']==shots[18]['cast']
bells=[k for x in shots for k,e in x['syncEvents'] if e.startswith('bell')]
assert bells==[start,start+1440] and shots[37]['remainingFrames']==[72,0]
assert all(x['patienceEndPct']==0 for x in shots[20:38]) and gauge(39)==100
assert all(x['remainingFrames'][1]==y['remainingFrames'][0] for x,y in zip(shots[20:37],shots[21:38]))
assert 48000-18000==30000 and sum(x!=y for x,y in zip('18900','18000'))==1
p=dict(id=code,title=title,version='R2',series='Bank54',gate='HOLD',scriptStatus='PROPOSAL',fps=24,
       frameConvention='zero-based inclusive, tc end exclusive',sourceSHA256=hashlib.sha256(source).hexdigest(),
       originalSHA256=hashlib.sha256((D/'original.json').read_bytes()).hexdigest(),refs=dict(system='dcf9752',bank='91394f7',motion='8cd2269'),
       tts=dict(enabled=False,input='takes',model=model,profileOverrides={},reuseOnly=[],unresolved=[]),
       timer=dict(bellFrames=bells,durationSeconds=60),documents=dict(draft=18900,actual=18000,claim=48000,refund=30000),shots=shots,takes=takes,beats=beats,mixWindows=windows,totalFrames=f)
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
