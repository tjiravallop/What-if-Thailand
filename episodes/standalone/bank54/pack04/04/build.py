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

code = 'BANK54_P04_04'
name = code+'_R2'
title = 'ชื่อเดียวก่อนตีสี่'
source = (D/'shots.psv').read_bytes()
motion = json.loads(subprocess.check_output(['git','show','8cd2269:creative/library/motion/motions.json'],cwd=root))
states = {m['id']:m['status'] for m in motion['motions']}
roster={'ก':'กานต์ 13/13A','ฟ':'ฟ้า 02/02A','ม':'แม่ 27/27A','ว':'วิน 21/21A'}
assert {x.split()[-1] for x in roster.values()} <= set(json.loads((root/'episodes/continuity/pairs.json').read_text()))
original = json.loads((D/'original.json').read_text())
assert [r[0] for r in original['rows']]==list(range(1,38))
roles = {'D':'deadpan','B':'conversational','C':'normal','S':'suspense'}
stages={1:'พูดชื่อฟ้า',2:'หันหลัง',4:'นัดเดินกลับ',8:'อีกสามก้าว',13:'แชตใหม่',17:'หน้าบ้าน',22:'ชื่อแรก',26:'มือแม่',29:'ทะเล',35:'ก่อนตีสี่',40:'คนที่เดินออกไป',44:'หูแก้ว',49:'คำนั้น'}
def clock(i):
    if i==1:return 'ล่วงหน้า S33'
    if i in (27,30,31):return 'อดีต'
    if i==49:return 'ความทรงจำ S39'
    if 36<=i<=39:return f'03:59:{50+(f-shots[35]["f0"])/24:04.1f}' if i>36 else '03:59:50.0'
    return next(v for k,v in [(44,'เช้า'),(40,'หลังเลือก'),(35,'03:59'),(24,'03:55 เป็นต้นไป'),(17,'หลังกลับถึงบ้าน'),(4,'คืนวันศุกร์'),(2,'ภาพประกอบกฎ')] if i>=k)
def view(i):
    if i in (2,7,8,9,10,11,12,13,15):return 'T34','ซอยกลางคืน'
    if 4<=i<=6:return 'T30','วินหน้าร้าน'
    if i in (14,31,44,45,46,47,48,50,51):return 'T28','โต๊ะกินข้าว'
    if i in (3,16):return 'T26','กราฟิกผังบ้าน'
    if i==27:return 'T26','มุมล้างจานร้านอาหาร'
    if i==30:return 'T26','มุมแพ็กเสื้อ'
    return 'T26','โถงประตูหน้าบ้าน'
def cast(i):
    return ('ฟก ก - กว ก กว ก ก ก ก ก - ก มฟ ก - กฟม - - กมฟ ม ก ก - ก มก ม ฟม ฟม ฟ มฟ ฟก ฟก มก ก กมฟ กมฟ ก ก กฟม มก มฟก มกฟ กฟ กฟ ฟ ก กฟ ก ฟ กฟ'.split()[i-1]).replace('-','')
def state(i):
    if i in (3,16):return 'ผังสาธิตเท่านั้น'
    if i in (27,30,31):return 'อดีต แยกชุดจากคืนนี้'
    if i==1 or 18<=i<=38:return 'ล็อกครบ' if i==1 or i>=19 else 'ล็อกทีละจุด'
    if i in (39,49):return 'ปลดกลอนหน้าเท่านั้น'
    if i<=17:return 'ยังไม่ล็อก'
    if i<=41:return 'บานปิด ปลดแล้ว'
    if i<=43:return 'เริ่มเปิด' if i==42 else 'ปิดหลังแม่ผ่าน'
    return 'เก้าอี้แม่ว่าง'
def tc(f):
    return f'{f//1440:02}:{f//24%60:02}+{f%24:02}'

def sound(i):
    if i in (1,49) or 19<=i<=39:return 'เว้นดนตรี คุมเสียงทุบต่ำกว่าคำพูด ตัดตามการย้อนภาพ'
    return 'ใช้เสียงสถานที่ ไม่มีดนตรี'
shots,takes,beats,windows=[],[],[],[]
f=0
for i,row in enumerate(source.decode().splitlines(),1):
    sec,visual,camera,acting,sfx,m,role,text,direction,events=row.split('|')
    sid=f'S{i:02}'
    if i in stages: scene=stages[i]
    n=int(float(sec)*24)
    end=f+n
    lead=2 if text else 0
    tail=({38:22,39:48,49:48,51:18}.get(i,4)) if text else 0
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
    props={'T28':'แก้วมีหู เก๊กฮวย โต๊ะ เก้าอี้สามตัว ชามสองใบ','T30':'วิน ถุงข้าวต้ม โทรศัพท์ แชต','T34':'ร้าน เสาไฟ ถุงข้าวต้ม มือถือ เงาสูงยิ้ม'} .get(env,'ประตูกระจก กลอน รอยร้าว เงาและนิ้วซีด นาฬิกา ถุงตกข้างบาน')
    if i in (3,16):props='ผังบ้านและทางไปโรงแรม'
    if i==27:props='อ่างล้างจาน ผ้ากันเปื้อน'
    if i==30:props='พัสดุ รูปแต่งงาน เสื้อ'
    if i==31:props+=' เอกสารผ่อนบ้าน'
    asset=f'ADAPT {env} เป็น{place} • MISSING '+props
    motion_id=None if m=='—' else m
    if motion_id: assert states[motion_id]!='MISSING'
    actors=cast(i)
    people=[roster[k]+' ADAPT' for k in actors]
    leadActor=people[0].split()[0] if people else None
    voice=next((who for who,ids in [('ฟ้า',(1,5,6,13,14,29,32,33)),('เสียงเลียนฟ้า',(10,)),('กานต์',(11,17,22,38,39,49)),('แม่',(26,34,41,42))] if i in ids),'ผู้เล่า') if text else '—'
    notes='กานต์ซ้ายหิ้วถุง ขวาใช้โทรศัพท์ เดินเข้าซอยซ้ายไปขวา เงาเป็นเลเยอร์แยก'
    if i in (3,16):notes='ภาพกฎ ไม่เกิดในเวลาจริง'
    if i==1 or i>=17:notes='ประตูซ้าย แม่จับซ้ายกานต์ตั้งแต่ S26 ฟ้าจับขวา S32 ปล่อยก่อนรั้ง S40 ร้าวแรก S25 ขยาย S35'
    if i==27:notes='แมตช์มือแม่ ไม่ใช้ชุดเดียวกับคืนนี้'
    if i==30:notes='ฟ้าชุดทำงานที่บ้าน'
    if i in (14,31) or (i>=44 and i!=49):notes='หัวโต๊ะแม่กลางภาพ กานต์ซ้าย ฟ้าขวา แก้วหูเดียวกัน หมุนเข้าหาผู้รับ'
    notes+=' • '+state(i)
    s=dict(t,id=sid,takeId=t['id'],scene=scene,tc=tc(f)+'–'+tc(end),visual=visual,camera=camera,
           acting=acting,motion=motion_id,motionStatus=states.get(m,'MANUAL'),motionByActor={leadActor:m} if motion_id else {},
           cast=people,storyTime=clock(i),view=place,voiceSource=voice,doorNote=state(i),playback=i in (1,27,30,31,49),environmentLayers=layers,environment=env,candidateFiles=files,
           assetNeeds=asset,sfx=sfx,bgm=sound(i),pause=f'หัว {lead}f ท้าย {tail}f' if text else f'งดพากย์ {n}f',
           lead=lead,tail=tail,voiceWindow=window,continuity=notes,transition='ค้างต่อ' if i in (5,9,32,44,47) else 'ตัดดำท้าย' if i==51 else 'คัต',
           renderReady=False,status='HOLD • รอ 00 ตรวจบท ภาพ สิทธิ์และเสียง')
    s['pictureRefs']={1:['S33'],27:['S26'],28:['S26'],31:['S14'],39:['S18'],44:['S14'],45:['S31'],49:['S39'],50:['S45']}.get(i,[])
    s['soundRefs']={1:['S33'],19:['S08'],45:['S31'],49:['S39']}.get(i,[])
    extraMotion={23: 'ลดมือกานต์ก่อนนิ้วเงาเคาะ', 40: 'ปล่อยมือแยกก่อนรั้งฟ้า'}.get(i)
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
assert len(shots)==51 and f==167*24
assert all(a['f1']+1==b['f0'] for a,b in zip(shots,shots[1:]))
assert shots[38]['f1']+1-shots[35]['f0']==240
assert shots[38]['voiceWindow'][1]<shots[38]['syncEvents'][0][0]<shots[38]['syncEvents'][1][0]
assert shots[-1]['voiceWindow'][1]<shots[-1]['syncEvents'][0][0]
def offsets(i):return [k-shots[i-1]['f0'] for k,_ in shots[i-1]['syncEvents']]
assert offsets(8)==offsets(19)==[6,28,50]
for a,b in [(1,33),(49,39)]:
    assert takes[a-1]['cacheKey']==takes[b-1]['cacheKey']
    assert offsets(a)==offsets(b)
    assert all(shots[a-1][k]==shots[b-1][k] for k in ('frames','acting','sfx','camera','spokenText'))
assert all('ม' not in cast(i) for i in range(44,52))
assert all(len(x['cast'])==len(set(x['cast'])) for x in shots)
p=dict(id=code,title=title,version='R2',series='Bank54',gate='HOLD',scriptStatus='PROPOSAL',fps=24,
       frameConvention='zero-based inclusive, tc end exclusive',sourceSHA256=hashlib.sha256(source).hexdigest(),
       originalSHA256=hashlib.sha256((D/'original.json').read_bytes()).hexdigest(),refs=dict(system='dcf9752',bank='91394f7',motion='8cd2269'),
       tts=dict(enabled=False,input='takes',model=model,profileOverrides={},reuseOnly=[],unresolved=[]),
       deadlineFrame=shots[38]['f1']+1,choiceShot='S39',shots=shots,takes=takes,beats=beats,mixWindows=windows,totalFrames=f)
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
