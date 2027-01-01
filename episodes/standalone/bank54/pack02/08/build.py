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

code = 'BANK54_P02_08'
name = code+'_R2'
title = 'ช่องสี่หลังตีสอง • ภาค 1'
source = (D/'shots.psv').read_bytes()
motion = json.loads(subprocess.check_output(['git','show','8cd2269:creative/library/motion/motions.json'],cwd=root))
states = {m['id']:m['status'] for m in motion['motions']}
roster={'ต':'ต้น 02/02A','ห':'หัวหน้า 24/24A'}
assert {x.split()[-1] for x in roster.values()} <= set(json.loads((root/'episodes/continuity/pairs.json').read_text()))
original = json.loads((D/'original.json').read_text())
assert [r[0] for r in original['rows']]==list(range(1,36))
roles = {'D':'deadpan','B':'conversational','C':'normal','S':'suspense'}
stages={1:'ยามอีกคน',2:'คืนแรก',7:'ลองช่องสี่',13:'เข้าเวรคนเดียว',17:'ตีสอง',21:'เร็วไปสามวิ',25:'ตามหาคนพูด',29:'หน้าลิฟต์',33:'ดูหน้าดี ๆ',37:'เงยหน้า',41:'1204'}
corridor={1,29,30,34,35,39,40,41,42}
feed={1,26,27,28,29,30,32,34,35,36,43}
def clock(i):
    if i in (1,43):return 'ภาพอ้างอิงหลังตีสอง'
    if i<=12 or i==24:return 'ก่อนเริ่มกะ'
    if i<17:return 'ก่อนตีสอง'
    return '02:00' if i==17 else 'หลังตีสอง'
def view(i):
    if i==36:return 'CCTV 01 + 12 พร้อมกัน'
    if i in feed:return 'CCTV 01' if i in (26,27,43) else 'CCTV 12'
    if i in (7,11):return 'ชานพัก 02'
    if i>=39:return 'ทางเดิน 12'
    if i>=17:return 'ป้อม 01 ตามการรับรู้ของต้น'
    return 'ป้อม 01'
def voice_source(i):
    if i in (10,11):return 'หัวหน้าผ่านวอ'
    if i in (18,19,22,23,33,37,38):return 'เสียงคล้ายเอกผ่านวอ'
    if i in (8,21,31,32):return 'ต้นกดส่ง'
    if i==36:return 'ต้นพึมพำ'
    if i in (12,24):return 'หัวหน้าในป้อม' if i==12 else 'ทวนกฎในใจ'
    return 'ผู้เล่า'
def tc(f):
    return f'{f//1440:02}:{f//24%60:02}+{f%24:02}'

def sound(i):
    if i in (8,9,10,21,22,32,33):return 'งดดนตรี เว้นย่านเสียงวอ'
    if i>=34:return 'งดดนตรี เปลี่ยนระยะพัดลมเป็นนีออน'
    return 'บรรยากาศอาคาร กดเสียงห้องใต้พากย์'
shots,takes,beats,windows=[],[],[],[]
f=0
for i,row in enumerate(source.decode().splitlines(),1):
    sec,visual,camera,acting,sfx,m,role,text,direction,events=row.split('|')
    sid=f'S{i:02}'
    if i in stages: scene=stages[i]
    n=int(float(sec)*24)
    end=f+n
    lead={33:12,35:18,22:0,10:0}.get(i,2) if text else 0
    tail=(14 if i==43 else 12 if i==36 else 4) if text else 0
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
    ids=['T43'] if i in corridor|{7,11,28,32} else ['T46','T43'] if i in (17,36,38) else ['T46']
    env=ids[0]
    files=[f'creative/environments/handoff/{x}/scene.json' for x in ids]
    assert all((root/x).exists() for x in files)
    props=('วอ CH04 ' if i in (27,36,43) else 'วอเทปเหลือง CH04 ')+('จอสด ' if i in feed else '')
    if 'T43' in ids:props+='โถงชั้นสอง บันได' if i in (7,11) else 'ลิฟต์ ไฟฉุกเฉิน ประตูไม้ ป้าย 1204'
    if 'T46' in ids:props+=' ป้อมกระจก พัดลม กาแฟ ใบลาออก สมุดเวร CCTV'
    asset='ADAPT ลบป้ายโรงพยาบาล '+'+'.join(ids)+' • MISSING '+props
    motion_id=None if m=='—' else m
    if motion_id: assert states[motion_id]!='MISSING'
    actors='หต' if i in (5,12,24) else 'ตห' if i in (2,13) else 'ห' if i in (7,11) else '' if i==26 else 'ต'
    cast=[roster[k]+' ADAPT' for k in actors]
    leadActor=cast[0].split()[0] if cast else None
    notes='ป้อม • กาแฟซ้าย พัดลมขวา ต้นถือวอขวา เมาส์ซ้าย'
    if 14<=i<=19:notes='วอวางขวาจอ เทปหันออก ใบลาออกทับสมุด'
    if i in (7,11):notes='หัวหน้าถือเครื่องอีกตัวที่ชั้น 2'
    if i in feed:notes='กล้องคงที่ ไม่กลับซ้ายขวา • ต้น 01 นั่ง ต้น 12 ยืน ใช้แบบเดียวกัน'
    if 37<=i<=42:notes='วอขวาต่อเนื่อง ป้ายทองขวาวงกบ อ่านเลขได้ตั้งแต่ S41'
    if i==43:notes='ย้อน S27 จบด้วยภาพค้าง ไม่อ้างว่ายังมีคนอยู่ตอนลงไป'
    if i in (27,36,43):
        props='ชั้น 01 วอไม่มีเทป มุมบนบิ่น • ชั้น 12 เทปเหลือง'
        asset+=' • '+props
        notes+=' • '+props
    if i==17:notes+=' • ไฟชั้น 12 กลับมาติดที่ +19'
    s=dict(t,id=sid,takeId=t['id'],scene=scene,tc=tc(f)+'–'+tc(end),visual=visual,camera=camera,
           acting=acting,motion=motion_id,motionStatus=states.get(m,'MANUAL'),motionByActor={leadActor:m} if motion_id else {},
           cast=cast,storyTime=clock(i),view=view(i),voiceSource=voice_source(i) if text else '—',playback=i in (1,24,43),environmentLayers=ids,environment=env,candidateFiles=files,
           assetNeeds=asset,sfx=sfx,bgm=sound(i),pause=f'หัว {lead}f ท้าย {tail}f' if text else f'งดพากย์ {n}f',
           lead=lead,tail=tail,voiceWindow=window,continuity=notes,transition='ค้างต่อ' if i in (9,11,19,23,32,38) else 'ตัดดำท้าย' if i==43 else 'คัต',
           renderReady=False,status='HOLD • รอ 00 ตรวจบท ภาพ สิทธิ์และเสียง')
    s['pictureRefs']={1:['S29'],24:['S12'],27:['S15'],36:['S27','S35'],43:['S27']}.get(i,[])
    s['soundRefs']={1:['S29'],24:['S12'],27:['S16'],39:['S38'],43:['S42']}.get(i,[])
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
assert len(shots)==43 and f==135*24
assert all(a['f1']+1==b['f0'] for a,b in zip(shots,shots[1:]))
assert shots[-1]['voiceWindow'][1]<shots[-1]['syncEvents'][0][0]
def mark(i,key):
    return next(n for n,e in shots[i-1]['syncEvents'] if e==key)
timing=[]
for start,reply,lag in [(9,10,72),(22,22,0),(33,33,0)]:
    release=mark(start,'release')
    rx=mark(reply,'rx')
    assert rx-release==lag
    timing.append(dict(release=release,rx=rx,delayFrames=lag,speech=shots[reply-1]['voiceWindow'][0]))
assert mark(33,'word')==mark(33,'rx')+12
assert shots[8]['frames']==72 and not shots[8]['spokenText']
assert shots[0]['frames']==shots[28]['frames']==72
assert all(shots[k-1]['cast']==shots[34]['cast'] for k in (1,27,29,36,42,43))
p=dict(id=code,title=title,version='R2',series='Bank54',gate='HOLD',scriptStatus='PROPOSAL',fps=24,
       frameConvention='zero-based inclusive, tc end exclusive',sourceSHA256=hashlib.sha256(source).hexdigest(),
       originalSHA256=hashlib.sha256((D/'original.json').read_bytes()).hexdigest(),refs=dict(system='dcf9752',bank='91394f7',motion='8cd2269'),
       tts=dict(enabled=False,input='takes',model=model,profileOverrides={},reuseOnly=[],unresolved=[]),
       channel=4,radioTiming=timing,part2Anchor="S42",shots=shots,takes=takes,beats=beats,mixWindows=windows,totalFrames=f)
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
