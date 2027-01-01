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

code = 'BANK54_P03_04'
name = code+'_R2'
title = 'ลิฟต์น้ำหนักเกินหลังเที่ยงคืน • ภาค 2'
source = (D/'shots.psv').read_bytes()
motion = json.loads(subprocess.check_output(['git','show','8cd2269:creative/library/motion/motions.json'],cwd=root))
states = {m['id']:m['status'] for m in motion['motions']}
roster={'ภ':'ภูมิ 01/01A','ญ':'หญิงถือถุง 14/14A'}
prior=(D.parent/'03/BANK54_P03_03_R2.json').read_bytes()
part1=json.loads(prior)
bridge=part1['part2']
assert bridge['anchor']=='S39' and bridge['remainingFrames']==120 and bridge['floor']==14
assert bridge['sourceFrame']==part1['shots'][38]['f1']
assert {x.split()[-1] for x in roster.values()} <= set(json.loads((root/'episodes/continuity/pairs.json').read_text()))
original = json.loads((D/'original.json').read_text())
assert [r[0] for r in original['rows']]==list(range(1,14))
roles = {'D':'deadpan','B':'conversational','C':'normal','S':'suspense'}
stages={1:'มือที่ค้างอยู่',2:'กฎลิฟต์',6:'ห้าวินาทีสุดท้าย',9:'ออกมาสองคน',13:'ทางหนีไฟ',18:'อีกสองเมตร',21:'ของในถุง',24:'เสียงเดิม',28:'ยื่นมือ',31:'เปิดให้ครั้งแรก',34:'ประตูปิด',37:'คุณจะเลือกอะไร'}
refs={2:'S22',3:'S24',4:'S09',5:'S39',24:'S29',25:'S16',31:'S15'}
def cast(i):
    if i in (4,9,22,23):return ''
    if i in (20,26):return 'ภ'
    if i in (24,25):return 'ญภ'
    if i in (31,32,33) or i>=35:return 'ภ'
    return 'ญภ' if i in (1,7,18,19,28,29,30) else 'ภญ'
def clock(i):
    if i==1:return 'ล่วงหน้า • หน้าบันได'
    if i in refs:return 'ทวนภาคแรก '+refs[i]
    if 6<=i<=8:return {6:'00:01:04',7:'00:01:06',8:'00:01:08'}[i]
    if 19<=i<=30:return 'ยืดจังหวะขณะถุงหลุด'
    return 'หลังออกจากลิฟต์'
def view(i):
    if i in refs or i in (6,7):return 'ลิฟต์ 14' if i not in (25,31,4) else 'ล็อบบี้ชั้น 1' if i!=4 else 'ผังจำลอง'
    if 8<=i<=15:return 'โถง 14'
    if i>=35:return 'ชานพักด้านใน'
    return 'ประตูหนีไฟ 14'
def bag(i):
    if i in (4,31):return 'ไม่ปรากฏ'
    if i in refs or 6<=i<=17:return 'แขนซ้าย • ปากพับ'
    if i in (18,19):return 'หลุดซ้าย ไถลไปทางขวา'
    if i in (20,21):return 'ปากคลาย ของเริ่มไหล'
    return 'ถุงแฟบ ของอยู่ฝั่งโถง'
def door(i):
    if i in refs:return 'ภาพทวน'
    if 6<=i<=15:return 'ยังปิด'
    if i==16:return 'ขวาดันบาร์'
    if i==34:return 'ปล่อยขวา บานปิด'
    return 'ปิดสนิท' if i>=35 else 'ขวาค้ำบาน • ซ้ายว่าง'
def tc(f):
    return f'{f//1440:02}:{f//24%60:02}+{f%24:02}'

def sound(i):
    if i in (6,7):return 'ต่อเสียงเตือนภาคแรก หยุดเมื่อเท้าพ้นพร้อมกัน'
    if 11<=i<=19:return 'ใช้ฝีเท้าสองคนกับเสียงลากไล่ระยะ งดดนตรี'
    return 'คุมเสียงจริงใต้ผู้เล่า งดดนตรีและเสียงตกใจเสริม'
shots,takes,beats,windows=[],[],[],[]
f=0
for i,row in enumerate(source.decode().splitlines(),1):
    sec,visual,camera,acting,sfx,m,role,text,direction,events=row.split('|')
    sid=f'S{i:02}'
    if i in stages: scene=stages[i]
    n=int(float(sec)*24)
    end=f+n
    lead=2 if text else 0
    tail=(14 if i==38 else 4) if text else 0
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
    if i==6:anchor=f
    remaining=bridge['remainingFrames']-(f-anchor) if 6<=i<=8 else None
    place=view(i)
    layers=[] if i==4 else ['T43']
    env=layers[0] if layers else None
    files=[f'creative/environments/handoff/{key}/scene.json' for key in layers]
    assert all((root/x).exists() for x in files)
    asset='MISSING ผังจำลองลิฟต์' if not env else 'ADAPT T43 โถง • MISSING ลิฟต์ นาฬิกา ถุง ราว ป้ายเขียว ประตูหนีไฟ บาร์ ชานพัก ไอเย็น'
    if i==1 or i>=20 and i not in refs:asset+=' พาวเวอร์แบงก์ ทิชชู กระเป๋าซิปเปิด ตลับแป้ง ลิปสติก'
    if i==20:asset+=' รองเท้าภูมิแยกชั้น'
    motion_id=None if m=='—' else m
    if motion_id: assert states[motion_id]!='MISSING'
    actors=cast(i)
    people=[roster[k]+' ADAPT' for k in actors]
    leadActor=people[0].split()[0] if people else None
    voice='หญิงถือถุง' if i in (1,29) else 'ภูมิ' if i==33 else 'ผู้เล่า' if text else '—'
    notes='ภูมิซ้าย นาฬิกาซ้าย หญิงขวา ถุงซ้าย • '+bag(i)
    if i in refs:notes='ภาพเดิม P1.'+refs[i]+' • '+bag(i)
    elif 8<=i<=15:notes='ทางออกขวา วิ่งเข้าลึกแล้วตัดข้างซ้ายไปขวา • '+bag(i)
    elif i==1 or i>=16:notes=door(i)+' • '+bag(i)+' • นาฬิกาภูมิซ้าย'
    mapping={leadActor:m} if motion_id else {}
    if i in (8,13,14,15):mapping={name.split()[0]:m for name in people}
    s=dict(t,id=sid,takeId=t['id'],scene=scene,tc=tc(f)+'–'+tc(end),visual=visual,camera=camera,
           acting=acting,motion=motion_id,motionStatus=states.get(m,'MANUAL'),motionByActor=mapping,
           cast=people,storyTime=clock(i),view=place,voiceSource=voice,bag=bag(i),remainingFrames=remaining,door=door(i),playback=i in refs or i==1,environmentLayers=layers,environment=env,candidateFiles=files,
           assetNeeds=asset,sfx=sfx,bgm=sound(i),pause=f'หัว {lead}f ท้าย {tail}f' if text else f'งดพากย์ {n}f',
           lead=lead,tail=tail,voiceWindow=window,continuity=notes,transition='ค้างต่อ' if i in (6,7,18,19,20,21,28,32,33,34) else 'ตัดดำท้าย' if i==38 else 'คัต',
           renderReady=False,status='HOLD • รอ 00 ตรวจบท ภาพ สิทธิ์และเสียง')
    s['pictureRefs']=['P1.'+refs[i]] if i in refs else {1:['S29'],6:['P1.S39'],26:['S23'],32:['S31'],38:['S35']}.get(i,[])
    s['soundRefs']={1:['S29'],6:['P1.S39'],19:['P1.S16'],24:['P1.S29'],25:['P1.S16'],28:['S11'],31:['P1.S15']}.get(i,[])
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
assert len(shots)==38 and f==110*24
assert all(a['f1']+1==b['f0'] for a,b in zip(shots,shots[1:]))
assert shots[-1]['voiceWindow'][1]<shots[-1]['syncEvents'][0][0]
assert shots[5]['cast']==part1['shots'][38]['cast']
assert [s['remainingFrames'] for s in shots[5:8]]==[120,72,24]
assert shots[7]['syncEvents'][:2]==[[anchor+96,'bothOut'],[anchor+96,'alarmOff']]
assert shots[0]['frames']==shots[28]['frames']==72 and shots[0]['spokenText']==shots[28]['spokenText']
assert takes[0]['cacheKey']==takes[28]['cacheKey']
assert shots[32]['spokenText']==original['rows'][10][2].split('“')[-1].split('”')[0]
for i,src in refs.items():
    hold={2:24,5:72}.get(i,0)
    shots[i-1]['freezeFrames']=hold
    assert shots[i-1]['frames']-hold<=part1['shots'][int(src[1:])-1]['frames']
assert all(s['motionByActor'].keys()=={'ภูมิ','หญิงถือถุง'} for s in shots[12:15])
handoff=dict(id=part1['id'],sha256=hashlib.sha256(prior).hexdigest(),anchor=bridge['anchor'],resume=anchor,exitFrame=anchor+96)
p=dict(id=code,title=title,version='R2',series='Bank54',gate='HOLD',scriptStatus='PROPOSAL',fps=24,
       frameConvention='zero-based inclusive, tc end exclusive',sourceSHA256=hashlib.sha256(source).hexdigest(),
       originalSHA256=hashlib.sha256((D/'original.json').read_bytes()).hexdigest(),refs=dict(system='dcf9752',bank='91394f7',motion='8cd2269'),
       tts=dict(enabled=False,input='takes',model=model,profileOverrides={},reuseOnly=[],unresolved=[]),
       previous=handoff,shots=shots,takes=takes,beats=beats,mixWindows=windows,totalFrames=f)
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
