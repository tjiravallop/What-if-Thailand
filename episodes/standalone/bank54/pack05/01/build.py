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

code = 'BANK54_P05_01'
name = code+'_R2'
title = 'อย่าแกล้งทำเป็นไม่เห็น'
source = (D/'shots.psv').read_bytes()
motion = json.loads(subprocess.check_output(['git','show','8cd2269:creative/library/motion/motions.json'],cwd=root))
states = {m['id']:m['status'] for m in motion['motions']}
roster={'อ':'เอก 02/02A','ต':'ต้อม 13/13A','พ':'พี่ร่วมงาน 01/01A','ช':'ช่าง 22/22A','ฮ':'ชายฮู้ด 21/21A','ค':'คนเดิน 14/14A','บ':'เจ้าของห้องตัวอย่าง 24/24A'}
assert {x.split()[-1] for x in roster.values()} <= set(json.loads((root/'episodes/continuity/pairs.json').read_text()))
original = json.loads((D/'original.json').read_text())
assert [r[0] for r in original['rows']]==list(range(1,29))
roles = {'D':'deadpan','B':'conversational','C':'normal','S':'suspense'}
stages={1:'ข้อความจากห้องตรงข้าม',2:'แค่ทำเป็นไม่เห็น',7:'บิลหาย',10:'ไฟเตือน',13:'สองร้อย',16:'ไฟไหน',19:'ของบนโต๊ะ',26:'ห้าทุ่ม',30:'ทำอีกแล้ว',33:'ช่องประตู',37:'รอดแล้ว',40:'ห้อง 504',44:'รอยก้างปลา'}
def clock(i):
    if i==1:return 'ล่วงหน้า S42'
    if i==6:return 'ย้อน S02–03'
    if i==23:return 'ย้อน S20'
    return next(v for k,v in [(26,'คืนถัดมา 23:00'),(19,'เช้าหลังรถเสีย'),(16,'ภายในเดือนเดียวกัน'),(10,'วันทำงาน'),(2,'สาธิตกฎ')] if i>=k)
def view(i):
    if i in (10,11,12,17,18):return 'T32','หน้าปัดรถเอก'
    if i==16:return 'T19','กลางแยก'
    if 26<=i<=33:return 'T43','ทางเดินหอชั้นห้า'
    if 2<=i<=6 or 13<=i<=15 or 19<=i<=25:return 'T27','โต๊ะทำงานและทางเดินสำนักงาน'
    return 'T26','ห้องตัวอย่าง' if 7<=i<=9 else 'ห้อง 505'
def cast(i):
    if i==18:return 'ช'
    return ('อ ค - - - ค บ บ - อ อ - ตอ ต - อ ช - อ - อ พ ตอ อ อ อ อ ฮ ฮ อ - อ อ อ อ อ อ อ อ อ อ อ อ - - อ - -'.split()[i-1]).replace('-','')
def state(i):
    if i==1:return 'เงื่อนงำแชตเท่านั้น'
    if i<=9:return 'ภาพสาธิต แยกจากตัวเอก'
    if i in (10,11,17):return 'ไฟเตือนจริงยังติด'
    if i in (12,18):return 'เฉพาะมุมเอก ไฟเตือนถูกซ่อน'
    if i==23:return 'ย้อนมุมพี่ร่วมงาน เห็นต้อมยกของ'
    if i<=25:return 'เครื่องสีส้มเคลื่อนตามมือแม้ซ่อนต้อม' if i>=19 else 'ลบต้อมจากการรับรู้ตั้งแต่ S15'
    if i<=29:return 'ชายฮู้ดยังมองเห็น บันไดเปียก'
    if i<=33:return 'ซ่อนชายทั้งหมด บาน 505 เปิดท้าย S33'
    if i<=35:return 'บานเปิด เอกชิดซ้าย ชายผ่านขวา S35'
    return 'บานปิด ล็อกแล้ว ชายอยู่ในห้อง' if i<48 else 'ดำ'
def tc(f):
    return f'{f//1440:02}:{f//24%60:02}+{f%24:02}'

def sound(i):
    if i==1 or i>=30:return 'งดดนตรีและเสียงตรงจากชายฮู้ด เหลือเสียงห้องและของที่ถูกขยับ'
    return 'ใช้เสียงสถานที่ แยกเสียงคนกับวัตถุไว้คนละแทร็ก'
shots,takes,beats,windows=[],[],[],[]
f=0
for i,row in enumerate(source.decode().splitlines(),1):
    sec,visual,camera,acting,sfx,m,role,text,direction,events=row.split('|')
    sid=f'S{i:02}'
    if i in stages: scene=stages[i]
    n=int(float(sec)*24)
    end=f+n
    lead=(12 if i==48 else 2) if text else 0
    tail=4 if text else 0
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
    props={'T32':'หน้าปัดแยกไฟเตือน อู่','T19':'รถจอด ไฟฉุกเฉิน','T27':'ประตูกระจก โต๊ะ คอม เก้าอี้ หูฟัง แบตสีส้ม','T43':'หอ บันได 504/505 ชุดฮู้ด ลายดอกยาง','T26':'เตียง โซฟา โต๊ะ พรม โซ่ ถาดร่ม รอยรองเท้า'}[env]
    if 7<=i<=9:props='บิลค่าไฟ พัดลม'
    if i==1 or i>=26:props+=' ถุงอาหาร ร่ม กุญแจ มือถือ แชตจำลอง'
    asset=f'ADAPT {env} เป็น{place} • MISSING '+props
    motion_id=None if m=='—' else m
    if motion_id: assert states[motion_id]!='MISSING'
    actors=cast(i)
    people=[roster[k]+' ADAPT' for k in actors]
    leadActor=people[0].split()[0] if people else None
    voice=next((who for who,ids in [('เอก',(11,18,21,25,30,32,37)),('ต้อม',(14,)),('ช่าง',(17,)),('พี่ร่วมงาน',(22,23)),('แชต 504',(1,40,41,42))] if i in ids),'ผู้เล่า') if text else '—'
    notes='แยกชั้นคนและวัตถุ ซ่อนเฉพาะเป้าหมายของผู้มอง'
    if i>=26:notes='ห้อง 504 ตรงข้าม 505 ถุงคล้องซ้าย ร่มลงถาดซ้าย กุญแจขวา'
    if i>=30:notes+=' • หลังลบไม่เห็นคน เงาหรือภาพสะท้อน ห้ามมีเสียงเท้าฮู้ด'
    if i>=36:notes='ชายอยู่ด้านใน ซ่อนร่าง เงา ภาพสะท้อนและเสียงตรง รองเท้าบนพรมหลัง S38 ร่มอยู่ในถาดซ้าย เปิดพื้นขวาที่ S45'
    notes+=' • '+state(i)
    s=dict(t,id=sid,takeId=t['id'],scene=scene,tc=tc(f)+'–'+tc(end),visual=visual,camera=camera,
           acting=acting,motion=motion_id,motionStatus=states.get(m,'MANUAL'),motionByActor={leadActor:m} if motion_id else {},
           cast=people,storyTime=clock(i),view=place,voiceSource=voice,continuityNote=state(i),playback=i in (1,6,23),environmentLayers=layers,environment=env,candidateFiles=files,
           assetNeeds=asset,sfx=sfx,bgm=sound(i),pause=f'หัว {lead}f ท้าย {tail}f' if text else f'งดพากย์ {n}f',
           lead=lead,tail=tail,voiceWindow=window,continuity=notes,transition='ค้างต่อ' if i in (2,7,11,14,19,29,35,40,45,46) else 'ตัดดำท้าย' if i==48 else 'คัต',
           renderReady=False,status='HOLD • รอ 00 ตรวจบท ภาพ สิทธิ์และเสียง')
    s['pictureRefs']={1:['S42'],3:['S02'],6:['S02'],12:['S10'],15:['S14'],18:['S17'],23:['S20'],31:['S28'],44:['S38'],45:['S28'],47:['S46']}.get(i,[])
    s['soundRefs']={1:['S42'],6:['S03'],23:['S20']}.get(i,[])
    s['hiddenActor']={3:'ค',15:'ต',20:'ต'}.get(i,'ฮ' if 30<=i<=47 else None)
    if s['hiddenActor']:s['hiddenActor']=roster[s['hiddenActor']]
    s['manualAction']={20:'ยกของด้วยมือซ่อน',23:'เทียบจังหวะยก S20',35:'เส้นทางชายฮู้ดผ่านหลังเอกก่อนบานปิด',47:'เพิ่มรอยเดียวจากส้นถึงปลาย'}.get(i)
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
assert len(shots)==48 and f==146*24
assert all(a['f1']+1==b['f0'] for a,b in zip(shots,shots[1:]))
assert takes[0]['cacheKey']==takes[41]['cacheKey']
def local(i):return [(k-shots[i-1]['f0'],label) for k,label in shots[i-1]['syncEvents']]
assert local(20)==local(23)==[(10,'scrape'),(19,'lift')]
assert local(1)==local(42)
events={label:k for x in shots if not x['playback'] for k,label in x['syncEvents']}
order='hoodHidden open neighbor draft close lock chain lastPrint black'.split()
assert all(events[a]<events[b] for a,b in zip(order,order[1:]))
assert all('ฮ' not in cast(i) for i in range(30,49))
assert 'ต' not in cast(20) and 'ต' in cast(23)
assert all(set(x['motionByActor'])<={a.split()[0] for a in x['cast']} for x in shots)
assert all(len(x['cast'])==len(set(x['cast'])) for x in shots)
p=dict(id=code,title=title,version='R2',series='Bank54',gate='HOLD',scriptStatus='PROPOSAL',fps=24,
       frameConvention='zero-based inclusive, tc end exclusive',sourceSHA256=hashlib.sha256(source).hexdigest(),
       originalSHA256=hashlib.sha256((D/'original.json').read_bytes()).hexdigest(),refs=dict(system='dcf9752',bankSHA256=original['workbookSHA256'],motion='8cd2269'),
       tts=dict(enabled=False,input='takes',model=model,profileOverrides={},reuseOnly=[],unresolved=[]),
       perceptionEvents=events,shots=shots,takes=takes,beats=beats,mixWindows=windows,totalFrames=f)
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
