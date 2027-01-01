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

code = 'BANK54_P02_04'
name = code+'_R2'
title = 'แบตเตอรี่ความอดทน'
source = (D/'shots.psv').read_bytes()
motion = json.loads(subprocess.check_output(['git','show','8cd2269:creative/library/motion/motions.json'],cwd=root))
states = {m['id']:m['status'] for m in motion['motions']}
assert '13/13A' in json.loads((root/'episodes/continuity/pairs.json').read_text())
original = json.loads((D/'original.json').read_text())
assert [r[0] for r in original['rows']]==list(range(1,28))
roles = {'D':'deadpan','B':'conversational','C':'normal','S':'suspense'}
stages={1:'ไปดูบอลเถอะ',2:'แบตของใคร',5:'สรุปยอด',10:'ชานม',12:'เอ็งก็เห็นใช่มั้ย',
        21:'สองวันต่อมา',24:'สี่ปี',27:'ตอบไปก่อน',32:'ไม่เป็นไร',37:'เต็มร้อย',40:'โต๊ะริมหน้าต่าง'}
roster={'กานต์':'13/13A','หัวหน้า':'24/24A','ต้อม':'01/01A','เพื่อน':'26/26A','มิ้นท์':'14/14A'}
assert set(roster.values())<=set(json.loads((root/'episodes/continuity/pairs.json').read_text()))
# Only Kan's view can carry another person's gauge. An absent overlay is not a zero.
meters={3:('หัวหน้า',60,60),6:('หัวหน้า',60,30),7:('หัวหน้า',30,30),9:('หัวหน้า',30,65),
        10:('เพื่อน',40,55),12:('ต้อม',20,20),15:('ต้อม',20,20),16:('หัวหน้า',65,65),
        18:('ต้อม',20,20),19:('ต้อม',20,100),22:('ต้อม',100,100),26:('มิ้นท์',85,85),
        35:('มิ้นท์',85,85),36:('มิ้นท์',85,100),40:('มิ้นท์',100,100),44:('มิ้นท์',100,100)}
def meter(i):
    if i not in meters: return None
    actor,a,b=meters[i]
    return dict(viewer='กานต์',subject=actor,before=a,after=b,
                mode='blink' if i in (19,36) else 'hold' if a==b else 'ramp')
cast_rows=('กานต์ กานต์ หัวหน้า กานต์ กานต์/หัวหน้า หัวหน้า หัวหน้า กานต์ หัวหน้า เพื่อน/กานต์ กานต์ '
           'ต้อม หัวหน้า/ต้อม/กานต์ กานต์ ต้อม หัวหน้า กานต์ ต้อม ต้อม กานต์ ต้อม/หัวหน้า ต้อม กานต์ '
           'มิ้นท์/กานต์ มิ้นท์/กานต์ มิ้นท์ กานต์ กานต์/มิ้นท์ กานต์ กานต์ กานต์/มิ้นท์ - กานต์ มิ้นท์/กานต์ '
           'มิ้นท์ มิ้นท์ กานต์ ต้อม/มิ้นท์ กานต์ มิ้นท์ มิ้นท์/กานต์ กานต์ มิ้นท์ มิ้นท์').split()
assert len(cast_rows)==44
def tc(f):
    return f'{f//1440:02}:{f//24%60:02}+{f%24:02}'

def sound(i):
    if i==1 or i>=27 or 13<=i<=23: return 'เสียงห้องจริง งดดนตรี'
    if i<=12: return 'เสนอจังหวะเคาะเบาจากปากกา เว้นมุกก่อนปิดสไลด์'
    return 'เสนอคอร์ดอุ่นสั้น ๆ เบาใต้บท หยุดก่อนแจ้งเตือน'

shots,takes,beats,windows=[],[],[],[]
f=0
for i,row in enumerate(source.decode().splitlines(),1):
    sec,visual,camera,acting,sfx,m,role,text,direction,events=row.split('|')
    sid=f'S{i:02}'
    if i in stages: scene=stages[i]
    n=int(float(sec)*24)
    end=f+n
    lead,tail=(2,10 if i==43 else 16 if i==17 else 4) if text else (0,0)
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
    office=2<=i<=23
    env=None if office else 'T26'
    files=[] if office else ['creative/environments/handoff/T26/scene.json']
    assert all((root/x).exists() for x in files)
    asset=('MISSING ออฟฟิศ ห้องประชุม โต๊ะกินข้าว รีโมต ถุงชา แฟ้ม ซองลาออก กล่อง โทรศัพท์'
           if office else 'ADAPT T26 • MISSING กระจก ต่างหู เชิ้ต เสื้อบอล รองเท้าสองคู่ มือถือสองเคส กระเป๋า')
    if i in meters or i==38: asset+=' • MISSING แถบเปอร์เซ็นต์ผูกตำแหน่งหัว'
    motion_id=None if m=='—' else m
    people=cast_rows[i-1].split('/') if cast_rows[i-1]!='-' else []
    if i in (1,30,37) and 'มิ้นท์' not in people: people.append('มิ้นท์')
    if i>=39: asset+=' กุญแจ • เชิ้ตสวมอยู่ เสื้อบอลบนเก้าอี้'
    if motion_id: assert people and states[motion_id]!='MISSING'
    notes='กานต์เห็นเฉพาะแถบของคนอื่นที่มีต่อเขา ห้ามแสดงของตัวเองหรือกลับเลขในกระจก'
    if 12<=i<=23: notes='ต้อมซ้าย กานต์ขวา มือขวาคว่ำจอก่อนแบตต้อมเปลี่ยน แฟ้มกลับไปกับต้อม'
    if i==1 or i>=24: notes='มิ้นท์ต่างหูคู่เดิม มือถือขวา กานต์ถือเสื้อบอลซ้ายหลัง S29 วางก่อนหยิบเชิ้ต S39'
    if i in (19,36): notes='ตรงกันทุกเฟรมที่ +12 ดับ +16 เต็ม ห้ามใส่เสียงไต่ระดับ'
    s=dict(t,id=sid,takeId=t['id'],scene=scene,tc=tc(f)+'–'+tc(end),visual=visual,camera=camera,
           acting=acting,motion=motion_id,motionStatus=states.get(m,'MANUAL'),motionByActor={people[0]:m} if motion_id else {},
           cast=[a+' '+roster[a]+' ADAPT' for a in people],meter=meter(i),environment=env,candidateFiles=files,
           assetNeeds=asset,sfx=sfx,bgm=sound(i),pause=f'หัว {lead}f ท้าย {tail}f' if text else f'งดพากย์ {n}f',
           lead=lead,tail=tail,voiceWindow=window,continuity=notes,transition='ค้างต่อ' if i in (19,36) else 'ตัดดำท้าย' if i==44 else 'คัต',
           renderReady=False,status='HOLD • รอ 00 ตรวจบท ภาพ สิทธิ์และเสียง')
    s['pictureRefs']={1:['S37'],38:['S19','S36']}.get(i,[])
    s['soundRefs']={36:['S19'],23:['S10']}.get(i,[])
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
assert len(windows)==36 and len(shots)==44 and f==140*24
assert shots[-2]['voiceWindow'][1]<shots[-2]['syncEvents'][0][0]
assert not shots[-1]['spokenText'] and shots[-1]['syncEvents']==[[f-31,'door'],[f-12,'black']]
assert all(a['f1']+1==b['f0'] for a,b in zip(shots,shots[1:]))
assert shots[0]['frames']==shots[36]['frames']
last={}
for i,(actor,a,b) in meters.items():
    assert actor!='กานต์' and actor in cast_rows[i-1] and last.get(actor,a)==a
    last[actor]=b
    if a!=b and b==100:
        shot=shots[i-1]
        assert not shot['spokenText'] and shot['frames']==60
        assert [(k-shot['f0'],ev) for k,ev in shot['syncEvents']]==[(12,'blink'),(16,'full')]
assert last=={'หัวหน้า':65,'ต้อม':100,'เพื่อน':55,'มิ้นท์':100}
p=dict(id=code,title=title,version='R2',series='Bank54',gate='HOLD',scriptStatus='PROPOSAL',fps=24,
       frameConvention='zero-based inclusive, tc end exclusive',sourceSHA256=hashlib.sha256(source).hexdigest(),
       originalSHA256=hashlib.sha256((D/'original.json').read_bytes()).hexdigest(),refs=dict(system='dcf9752',bank='91394f7',motion='8cd2269'),
       tts=dict(enabled=False,input='takes',model=model,profileOverrides={},reuseOnly=[],unresolved=[]),
       shots=shots,takes=takes,beats=beats,mixWindows=windows,totalFrames=f)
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
