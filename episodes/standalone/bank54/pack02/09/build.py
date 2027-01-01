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

code = 'BANK54_P02_09'
name = code+'_R2'
title = 'ช่องสี่หลังตีสอง • ภาค 2'
source = (D/'shots.psv').read_bytes()
motion = json.loads(subprocess.check_output(['git','show','8cd2269:creative/library/motion/motions.json'],cwd=root))
states = {m['id']:m['status'] for m in motion['motions']}
roster={'ต':'ต้น 02/02A','ง':'เงาชุดยาม 21/21A'}
prior=(D.parent/'08/BANK54_P02_08_R2.json').read_bytes()
part1=json.loads(prior)
assert part1['part2Anchor']=='S42' and part1['channel']==4
assert {x.split()[-1] for x in roster.values()} <= set(json.loads((root/'episodes/continuity/pairs.json').read_text()))
original = json.loads((D/'original.json').read_text())
assert [r[0] for r in original['rows']]==list(range(1,30))
roles = {'D':'deadpan','B':'conversational','C':'normal','S':'suspense'}
stages={1:'อย่าเปิด',4:'ยามสองชั้น',7:'ห้องช่าง',12:'ทางหนีไฟ',17:'คนรับกะ',21:'ปิดไฟ',24:'สามวินาที',28:'ใครสั่ง',32:'ทางลง',35:'กระจกป้อม'}
past={4:'S36',26:'S41',27:None,33:None,29:'S09'}
def clock(i):
    return 'ภาพก่อนหน้า' if i in past else 'หลังตีสอง • คืนเดียวกัน'
def view(i):
    if i==33:return 'ภาพย้อน • แสงลงบันได'
    if i==4:return 'CCTV 01 + 12'
    if i<=11 or i in (26,27):return 'ชั้น 12'
    if i<=15:return 'บันได 12 → 01'
    if i==29:return 'ป้อม 01 ตอนลองวอ'
    if i>=34 or i==17:return 'CCTV 01'
    return 'ชั้น 01'
def voice_source(i):
    if i in (1,7,9,10,11,32,33):return 'วอ • เสียงห้องช่าง'
    if i in (8,22,23,31):return 'ต้นกดส่ง'
    if i in (25,26,27):return 'วอ • เอกใน 1204'
    return 'ผู้เล่า'
def device(i):
    if i==33:return 'นอกภาพ • ย้อนเฉพาะจอ'
    if i==4:return '01 มุมบิ่น • 12 เทปเหลือง'
    if i in (17,26,27):return 'นอกกรอบ / ภาพแทรก'
    if i==18:return 'ขวา → โต๊ะ'
    if 19<=i<=21:return 'บนโต๊ะขวาจอ'
    if i==22:return 'โต๊ะ → ขวา'
    if i>=36:return 'ขวาเทปเหลือง • เงาถือเครื่องมุมบิ่นไฟแดง'
    return 'ขวาเทปเหลือง'
def tc(f):
    return f'{f//1440:02}:{f//24%60:02}+{f%24:02}'

def sound(i):
    if 12<=i<=16:return 'ใช้จังหวะเท้าและหางเสียงโถงบันได'
    if i>=24:return 'งดดนตรี เก็บระยะเสียงพัดลมกับคลื่นวอ'
    return 'งดดนตรี รักษาคำพากย์เหนือเสียงอาคาร'
shots,takes,beats,windows=[],[],[],[]
f=0
for i,row in enumerate(source.decode().splitlines(),1):
    sec,visual,camera,acting,sfx,m,role,text,direction,events=row.split('|')
    sid=f'S{i:02}'
    if i in stages: scene=stages[i]
    n=int(float(sec)*24)
    end=f+n
    lead={1:0,9:0,22:19,25:9,32:0}.get(i,2) if text else 0
    tail=(14 if i==39 else 4) if text else 0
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
    ids=['T46','T43'] if i in (4,16,22,23,33) else ['T43'] if i<=15 or i in (26,27) else ['T46']
    env=ids[0]
    files=[f'creative/environments/handoff/{x}/scene.json' for x in ids]
    assert all((root/x).exists() for x in files)
    props='วอเทปเหลือง CH04 '+('จอสด ' if i in (17,22,33) or i>=34 else '')
    if 'T43' in ids:props+=' บันได ชานพัก ราว บาร์ประตู' if 12<=i<=16 else ' ป้ายห้องช่าง กลอนแม่เหล็ก ลิฟต์ ประตู 1204 ไฟทางลง'
    if 'T46' in ids:props+=' ป้อม กระจก กาแฟ ใบลาออก สมุดเวร พัดลม สวิตช์ 12 CCTV'
    if i==4 or i>=36:props+=' เงาและวอไร้เทปมุมบิ่น ไฟแดง'
    asset='ADAPT ลบป้ายโรงพยาบาล '+'+'.join(ids)+' • MISSING '+props
    motion_id=None if m=='—' else m
    if motion_id: assert states[motion_id]!='MISSING'
    actors='ตง' if i>=36 else '' if i in (17,26,27,33) else 'ต'
    cast=[roster[k]+' ADAPT' for k in actors]
    leadActor='ต้น'
    notes='ลิฟต์ซ้าย ป้ายทองขวาวงกบ ห้องช่างตรงข้าม บันไดขวา'
    if 12<=i<=16:notes='ลง 11 ช่วงชั้น ไม่ย้อนขึ้น มือซ้ายเปิดประตูและจับราว'
    if i>=17 and i not in (26,27):notes='กาแฟซ้าย พัดลมขวา ใบลาออกทับสมุดเวร'
    if i>=21 and i not in past:notes+=' • สวิตช์ 12 ลงค้าง'
    if i>=36:notes+=' • เงาเฉพาะกระจก ห้ามปรากฏตรง ๆ หรือเผยหน้า'
    notes+=' • '+device(i)
    if i==33:notes='ย้อนแสงบันไดจาก S22–23 ขณะวอปัจจุบันยังพูด'
    if i==29:notes='ภาพ P1.S09 ขวาถือวอเทปเหลือง เข็มวินาทีเดิน 3 ช่อง'
    s=dict(t,id=sid,takeId=t['id'],scene=scene,tc=tc(f)+'–'+tc(end),visual=visual,camera=camera,
           acting=acting,motion=motion_id,motionStatus=states.get(m,'MANUAL'),motionByActor={leadActor:m} if motion_id else {},
           cast=cast,storyTime=clock(i),view=view(i),voiceSource=voice_source(i) if text else '—',playback=i in past,radioProp=device(i),environmentLayers=ids,environment=env,candidateFiles=files,
           assetNeeds=asset,sfx=sfx,bgm=sound(i),pause=f'หัว {lead}f ท้าย {tail}f' if text else f'งดพากย์ {n}f',
           lead=lead,tail=tail,voiceWindow=window,continuity=notes,transition='ค้างต่อ' if i in (8,9,10,23,24,31,32,38) else 'ตัดดำท้าย' if i==39 else 'คัต',
           renderReady=False,status='HOLD • รอ 00 ตรวจบท ภาพ สิทธิ์และเสียง')
    s['pictureRefs']={1:['P1.S42'],4:['P1.S36'],17:['P1.S15'],19:['P1.S16'],24:['P1.S09'],26:['P1.S41'],27:['S09','S10'],37:['P1.S27'],29:['P1.S09'],32:['S24'],33:['S22','S23'],35:['S17'],38:['S35']}.get(i,[])
    s['soundRefs']={1:['P1.S42'],4:['P1.S27'],17:['P1.S16'],24:['P1.S09'],32:['S09'],38:['S17']}.get(i,[])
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
assert len(shots)==39 and f==121*24
assert all(a['f1']+1==b['f0'] for a,b in zip(shots,shots[1:]))
assert shots[-1]['voiceWindow'][1]<shots[-1]['syncEvents'][0][0]
def mark(i,key):
    return next(n for n,e in shots[i-1]['syncEvents'] if e==key)
timing=[]
for start,reply,lag in [(9,9,0),(24,25,72),(32,32,0)]:
    release=mark(start,'release')
    rx=mark(reply,'rx')
    assert rx-release==lag
    timing.append(dict(release=release,rx=rx,delayFrames=lag,speech=shots[reply-1]['voiceWindow'][0]))
assert shots[23]['frames']==part1['shots'][8]['frames']==72 and not shots[23]['spokenText']
assert shots[0]['cast']==part1['shots'][41]['cast']
assert mark(22,'pick')<mark(22,'press')<shots[21]['voiceWindow'][0]
assert mark(21,'off')<mark(22,'lightDown')<mark(23,'lightArrive')<mark(32,'rx')
assert [e for sh in shots for _,e in sh['syncEvents'] if e in ('set','off','pick')]==['set','off','pick']
assert all(('เงาชุดยาม' in str(sh['cast']))==(i>=36) for i,sh in enumerate(shots,1))
for i,sh in enumerate(shots,1):
    for ref in sh['pictureRefs']+sh['soundRefs']:
        assert ref.split('.')[-1] in [x['id'] for x in (part1['shots'] if ref.startswith('P1.') else shots[:i-1])]
p=dict(id=code,title=title,version='R2',series='Bank54',gate='HOLD',scriptStatus='PROPOSAL',fps=24,
       frameConvention='zero-based inclusive, tc end exclusive',sourceSHA256=hashlib.sha256(source).hexdigest(),
       originalSHA256=hashlib.sha256((D/'original.json').read_bytes()).hexdigest(),refs=dict(system='dcf9752',bank='91394f7',motion='8cd2269'),
       tts=dict(enabled=False,input='takes',model=model,profileOverrides={},reuseOnly=[],unresolved=[]),
       channel=4,radioTiming=timing,previous=dict(id=part1["id"],sha256=hashlib.sha256(prior).hexdigest(),anchor="S42"),shots=shots,takes=takes,beats=beats,mixWindows=windows,totalFrames=f)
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
