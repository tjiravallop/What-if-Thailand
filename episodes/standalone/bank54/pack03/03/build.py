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

code = 'BANK54_P03_03'
name = code+'_R1'
title = 'ลิฟต์น้ำหนักเกินหลังเที่ยงคืน • ภาค 1'
source = (D/'shots.psv').read_bytes()
motion = json.loads(subprocess.check_output(['git','show','8cd2269:creative/library/motion/motions.json'],cwd=root))
states = {m['id']:m['status'] for m in motion['motions']}
roster={'ภ':'ภูมิ 01/01A','ญ':'หญิงถือถุง 14/14A','ล':'ลูกบ้าน 24/24A'}
assert {x.split()[-1] for x in roster.values()} <= set(json.loads((root/'episodes/continuity/pairs.json').read_text()))
original = json.loads((D/'original.json').read_text())
assert [r[0] for r in original['rows']]==list(range(1,19))
roles = {'D':'deadpan','B':'conversational','C':'normal','S':'suspense'}
stages={1:'สองคน',2:'กฎหลังเที่ยงคืน',10:'ยี่สิบแปดชั้น',14:'รอด้วย',19:'ชั้นที่ไม่มีใครกด',22:'หนึ่งนาที',28:'แม่รออยู่',33:'ใครจะออก',36:'สิบห้าวินาที',40:'ห้าวินาทีสุดท้าย'}
def cast(i):
    if 2<=i<=9:return ''
    if i==10:return 'ล'
    if i in (11,12,13):return 'ภ'
    return 'ญภ' if i in (14,16,17,28,29,30,31,35,37) else 'ภญ'
def clock(i,elapsed):
    if i==1:return 'ล่วงหน้า • 00:00:09'
    if i<=9:return 'กฎสมมติ'
    if i<=21:return ['หลังเที่ยงคืน','23:58:55','23:59:02','23:59:06','23:59:08','23:59:10','23:59:31','23:59:35','23:59:38 → 23:59:59','00:00:00','00:00:03','00:00:06'][i-10]
    sec=9+elapsed//24
    return f'00:{sec//60:02}:{sec%60:02}'
def view(i):
    if 2<=i<=9:return 'กราฟิกสาธิต'
    if i==10:return 'บันไดหนีไฟ'
    if 11<=i<=17:return 'ชั้น 1'
    if i in (18,19):return 'กำลังขึ้น'
    return 'ชั้น 14'
def bag(i):
    if 2<=i<=13:return '—'
    if i in (31,32,33,34):return 'ตัก • ซ้ายกอดไว้'
    return 'แขนซ้าย • ปากถุงพับ'
def tc(f):
    return f'{f//1440:02}:{f//24%60:02}+{f%24:02}'

def sound(i):
    if i==1 or 22<=i<=39:return 'เตือนต่อเนื่อง ลดระดับใต้คำ ห้ามรีสตาร์ตหรือเพิ่มเสียงนับ'
    if i>=40:return 'พักเสียงเตือนในภาพค้างเท่านั้น'
    return 'ใช้เสียงลิฟต์และอาคารคุมจังหวะ'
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
    if i==22:anchor=f
    elapsed=min(f-anchor,55*24) if i>=22 else None
    frozen=i>=40
    place=view(i)
    layers=[] if 2<=i<=9 else ['T43']
    env=layers[0] if layers else None
    files=[f'creative/environments/handoff/{key}/scene.json' for key in layers]
    assert all((root/x).exists() for x in files)
    asset='MISSING ผังจำลองตู้ลิฟต์และไอคอน' if not env else 'ADAPT T43 โถง • MISSING ลิฟต์ แผงปุ่ม ไฟแดง นาฬิกา ถุงพับ ราว ป้ายทางออก'
    if i==10:asset='ADAPT T43 • MISSING บันไดหนีไฟและราว'
    motion_id=None if m=='—' else m
    if motion_id: assert states[motion_id]!='MISSING'
    actors=cast(i)
    people=[roster[k]+' ADAPT' for k in actors]
    leadActor=people[0].split()[0] if people else None
    voice='หญิงถือถุง' if i in (14,17,28,29,30,31) else 'ผู้เล่า' if text else '—'
    notes='จากโถง ภูมิซ้าย นาฬิกาซ้าย กดขวา หญิงขวาถุงแขนซ้าย ไม่เห็นของข้างใน'
    if 2<=i<=9:notes='ผังสมมติแยกจากเหตุการณ์จริง ไม่วาดตัววิญญาณ'
    if 10<=i<=13:notes='ลูกบ้านขึ้นบันไดคนละเส้นทางกับภูมิ' if i==10 else 'ภูมิเข้าจากล็อบบี้ ปุ่มอยู่ซ้ายภาพจากโถง'
    if i==1 or i>=22:notes+=' • เปิดค้าง ไม่มีเท้าข้ามเส้น ปุ่มดับ'
    if frozen:notes+=' • หยุดเวลาเพื่อถามผู้ชม ห้ามเล่นต่อ'
    s=dict(t,id=sid,takeId=t['id'],scene=scene,tc=tc(f)+'–'+tc(end),visual=visual,camera=camera,
           acting=acting,motion=motion_id,motionStatus=states.get(m,'MANUAL'),motionByActor={leadActor:m} if motion_id else {},
           cast=people,storyTime=clock(i,elapsed),view=place,voiceSource=voice,bag=bag(i),elapsedFrames=elapsed,remainingFrames=None if elapsed is None else 1440-elapsed,editorHold=frozen,playback=i==1,environmentLayers=layers,environment=env,candidateFiles=files,
           assetNeeds=asset,sfx=sfx,bgm=sound(i),pause=f'หัว {lead}f ท้าย {tail}f' if text else f'งดพากย์ {n}f',
           lead=lead,tail=tail,voiceWindow=window,continuity=notes,transition='ค้างต่อ' if i in (6,18,22,29,30,39,40,41) else 'ตัดดำท้าย' if i==42 else 'คัต',
           renderReady=False,status='HOLD • รอ 00 ตรวจบท ภาพ สิทธิ์และเสียง')
    s['pictureRefs']={1:['S22'],26:['S15'],39:['S24'],40:['S39'],41:['S39'],42:['S39']}.get(i,[])
    s['soundRefs']={1:['S22'],20:['S03'],26:['S15'],29:['S16'],33:['S08']}.get(i,[])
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
assert shots[0]['frames']==shots[21]['frames']==72 and shots[0]['cast']==shots[21]['cast']
assert all(shots[i-1]['f0']-anchor==sec*24 for i,sec in [(22,0),(28,20),(36,45),(39,53),(40,55)])
assert all(x['remainingFrames']==120 and x['storyTime']=='00:01:04' for x in shots[39:])
assert all(x['cast'] and len(x['cast'])==2 for x in shots[21:])
assert all(x['bag']!='—' for x in shots[13:])
assert [e for x in shots for _,e in x['syncEvents'] if e.startswith('floor')]==['floor28','floor22']
handoff=dict(anchor='S39',sourceFrame=shots[38]['f1'],floor=14,alarmStart=anchor,remainingFrames=120,
             door='เปิดค้าง',pose='ภูมิเท้าขวาลงในตู้ หญิงยืนชิดราว ถุงซ้าย ขวาว่าง',alarm='ต่อเสียงเตือนเมื่อกลับเข้าเวลาจริง')
p=dict(id=code,title=title,version='R1',series='Bank54',gate='HOLD',scriptStatus='PROPOSAL',fps=24,
       frameConvention='zero-based inclusive, tc end exclusive',sourceSHA256=hashlib.sha256(source).hexdigest(),
       originalSHA256=hashlib.sha256((D/'original.json').read_bytes()).hexdigest(),refs=dict(system='dcf9752',bank='91394f7',motion='8cd2269'),
       tts=dict(enabled=False,input='takes',model=model,profileOverrides={},reuseOnly=[],unresolved=[]),
       part2=handoff,shots=shots,takes=takes,beats=beats,mixWindows=windows,totalFrames=f)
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
