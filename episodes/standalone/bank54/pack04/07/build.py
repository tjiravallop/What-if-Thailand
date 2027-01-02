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

code = 'BANK54_P04_07'
name = code+'_R2'
title = 'ใบสั่งศาลพระภูมิ'
source = (D/'shots.psv').read_bytes()
motion = json.loads(subprocess.check_output(['git','show','8cd2269:creative/library/motion/motions.json'],cwd=root))
states = {m['id']:m['status'] for m in motion['motions']}
roster={'ต':'ต้า 23/23A','จ':'เจ้าที่ 03/03A','น':'นักศึกษา 13/13A','ข':'คนขับ 02/02A','ส':'ชายสูท 24/24A'}
assert {x.split()[-1] for x in roster.values()} <= set(json.loads((root/'episodes/continuity/pairs.json').read_text()))
original = json.loads((D/'original.json').read_text())
assert [r[0] for r in original['rows']]==list(range(1,25))
roles = {'D':'deadpan','B':'conversational','C':'normal','S':'suspense'}
stages={1:'ค่าปรับ',2:'ขอทาง',5:'สามวัน',10:'รอบสุดท้าย',13:'ทันไหม',17:'ตีหนึ่ง',22:'วันทำเงิน',24:'ภารโรง',29:'พลบค่ำ',33:'ไม้กวาด',36:'ใบสีทอง',39:'เสียงที่ศาล',43:'ทำไมไม่เปลี่ยนเอง',47:'อีกขวด'}
def clock(i):
    if i==1:return 'ล่วงหน้า S19'
    if i in (23,40):return 'ย้อนศุกร์หลังฝน'
    if i==41:return 'ย้อนเสาร์พลบค่ำ'
    return next(v for k,v in [(29,'อาทิตย์พลบค่ำ'),(24,'อาทิตย์บ่าย'),(17,'เสาร์ 01:00'),(10,'ศุกร์กลางคืน'),(2,'สาธิตกฎ')] if i>=k)
def view(i):
    if i in (1,5) or 17<=i<=22:return 'T26','ประตูห้องเช่า'
    if i in (4,6,8,9):return 'T19','ผังสาธิตกฎ'
    if 10<=i<=12:return 'T34','ร้านอาหารหลังฝน'
    if i in (31,41):return 'T32','แนวมองคนขับไปปากซอย'
    if i==34:return 'T31','คนขับที่กระจกข้าง'
    return 'T34','ทางแยกก่อนโค้งและลานศาล'
def cast(i):
    return ('ต - จ - - - ส - - ต ต ต ต ต ต จ ต ต ต ต ต ต ต ต ต ต ต ต - ต น นข ต ข น ต ต ต ต จ น ต ต ตจ ตจ ต ต ต -'.split()[i-1]).replace('-','')
def state(i):
    if i==1:return state(19)
    if i<=9:return 'สาธิตกฎ แยกใบตัวอย่างจากใบต้า'
    if i in (23,40,41) or i<=16:return 'โคมศาลดับ สัญญาณจราจรทำงานปกติ'
    if i<=22:return 'ใบติดบาน' if i==17 else 'ดึงใบออก S18 ถือขวา พับเก็บหลัง S22'
    if i<=28:return 'ใบเหลืองอกซ้าย โคมใหม่ติดตั้งเสร็จ S28 ยังไม่เปิด'
    if i<=36:return 'โคมติดส่องปากซอย ใบเหลืองอกซ้าย'
    if i==37:return 'ใบเหลืองเปลี่ยนทองแล้วสลาย'
    return 'โคมติด กระเป๋าเสื้อว่าง'
def tc(f):
    return f'{f//1440:02}:{f//24%60:02}+{f%24:02}'

def sound(i):
    if 29<=i<=38:return 'งดดนตรี แยกเสียงเครื่อง เบรก ไม้ตก กระดาษ และลมหายใจ'
    return 'ใช้จังหวะจากเสียงสถานที่ ลดใต้พากย์'
shots,takes,beats,windows=[],[],[],[]
f=0
for i,row in enumerate(source.decode().splitlines(),1):
    sec,visual,camera,acting,sfx,m,role,text,direction,events=row.split('|')
    sid=f'S{i:02}'
    if i in stages: scene=stages[i]
    n=int(float(sec)*24)
    end=f+n
    lead=2 if text else 0
    tail=({49:40}.get(i,4)) if text else 0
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
    props='ศาล โคมแยกไฟ สัญญาณ เส้นหยุด ปากซอย รถเก๋ง มอเตอร์ไซค์ หมวก'
    if env=='T26':props='บานห้อง หมวก ใบเหลือง โทรศัพท์'
    if env=='T19':props='กราฟิกค่าปรับและปฏิทิน'
    if 10<=i<=12:props='กล่องอาหาร รถไรเดอร์ หมวก โทรศัพท์'
    if i in (3,16,40,44,45):props+=' ชุดขาว มือโปร่ง สมุดวิญญาณ'
    if 24<=i<=48 and i not in (40,41):props+=' ไม้กวาด ที่ตัก น้ำแดง เศษแก้ว ถุง หลอดใหม่'
    if 24<=i<=37:props+=' ใบเหลือง'
    asset=f'ADAPT {env} เป็น{place} • MISSING '+props
    motion_id=None if m=='—' else m
    if motion_id: assert states[motion_id]!='MISSING'
    actors=cast(i)
    people=[roster[k]+' ADAPT' for k in actors]
    leadActor=people[0].split()[0] if people else None
    voice=next((who for who,ids in [('ต้า',(1,18,19,20,21,22,25,27,28,43)),('คนขับ',(34,)),('นักศึกษา',(35,)),('เจ้าที่',(39,40,41,42,44,46))] if i in ids),'ผู้เล่า') if text else '—'
    notes='รถหลักซ้ายไปขวา เส้นหยุดอยู่ก่อนโค้ง ศาลขวาข้างปากซอย โคมคนละดวงกับไฟจราจร'
    if i in (1,5) or 17<=i<=22:notes='บานเดิม ใบช่องค่าปรับมีสองงาน เส้นตายวันอาทิตย์'
    if i<=9 and i!=1:notes='สาธิตกฎ แยกจากเหตุการณ์จริง'
    if 10<=i<=12:notes='ดูจอตอนจอด สวมหมวกก่อนเคลื่อนรถ'
    if 29<=i<=35:notes+=' • รถเก๋งหยุดก่อนถึงมอเตอร์ไซค์ ไม่มีการสัมผัส'
    if i in (42,43,44,45,46):notes+=' • ต้าถือไม้ขวา มือเจ้าที่ทะลุด้ามโดยไม้ไม่ขยับ'
    notes+=' • '+state(i)
    s=dict(t,id=sid,takeId=t['id'],scene=scene,tc=tc(f)+'–'+tc(end),visual=visual,camera=camera,
           acting=acting,motion=motion_id,motionStatus=states.get(m,'MANUAL'),motionByActor={leadActor:m} if motion_id else {},
           cast=people,storyTime=clock(i),view=place,voiceSource=voice,continuityNote=state(i),playback=i in (1,23,40,41),environmentLayers=layers,environment=env,candidateFiles=files,
           assetNeeds=asset,sfx=sfx,bgm=sound(i),pause=f'หัว {lead}f ท้าย {tail}f' if text else f'งดพากย์ {n}f',
           lead=lead,tail=tail,voiceWindow=window,continuity=notes,transition='ค้างต่อ' if i in (13,19,26,31,36,44) else 'ตัดดำท้าย' if i==49 else 'คัต',
           renderReady=False,status='HOLD • รอ 00 ตรวจบท ภาพ สิทธิ์และเสียง')
    s['pictureRefs']={1:['S19'],23:['S15'],29:['S25'],37:['S18'],38:['S16'],40:['S16'],41:['S31'],42:['S29'],45:['S44'],49:['S02']}.get(i,[])
    s['soundRefs']={1:['S19'],14:['S02'],23:['S15'],37:['S16'],40:['S16'],47:['S11'],49:['S02']}.get(i,[])
    extraMotion={31: 'คีย์ล้อหน้าที่ขอบแสง', 32: 'หยุดรถเว้นช่องว่าง'}.get(i)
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
assert len(shots)==49 and f==159*24
assert all(a['f1']+1==b['f0'] for a,b in zip(shots,shots[1:]))
assert takes[0]['cacheKey']==takes[18]['cacheKey']
assert all(shots[0][k]==shots[18][k] for k in ('frames','acting','sfx','camera','spokenText'))
events={}
for x in shots:
    for k,label in x['syncEvents']:events.setdefault(label,[]).append(k)
keys='amber red cross lampOn visible brake stop broom gold dissolve sigh through black'.split()
assert all(len(events[k])==1 for k in keys)
assert all(events[a][0]<events[b][0] for a,b in zip(keys,keys[1:]))
assert len(events['horn'])==9
for i in (2,14,49):
    h=[k for k,label in shots[i-1]['syncEvents'] if label=='horn']
    assert [k-h[0] for k in h]==[0,10,20]
assert shots[-1]['voiceWindow'][1]<events['black'][0]
assert all(len(x['cast'])==len(set(x['cast'])) for x in shots)
p=dict(id=code,title=title,version='R2',series='Bank54',gate='HOLD',scriptStatus='PROPOSAL',fps=24,
       frameConvention='zero-based inclusive, tc end exclusive',sourceSHA256=hashlib.sha256(source).hexdigest(),
       originalSHA256=hashlib.sha256((D/'original.json').read_bytes()).hexdigest(),refs=dict(system='dcf9752',bank='91394f7',motion='8cd2269'),
       tts=dict(enabled=False,input='takes',model=model,profileOverrides={},reuseOnly=[],unresolved=[]),
       roadEvents=events,shots=shots,takes=takes,beats=beats,mixWindows=windows,totalFrames=f)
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
