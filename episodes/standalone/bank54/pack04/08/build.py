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

code = 'BANK54_P04_08'
name = code+'_R2'
title = 'สายเดียวจาก 000-000-0000 • ตอนที่ 1'
source = (D/'shots.psv').read_bytes()
motion = json.loads(subprocess.check_output(['git','show','8cd2269:creative/library/motion/motions.json'],cwd=root))
states = {m['id']:m['status'] for m in motion['motions']}
roster={'จ':'เจต 02/02A','ม':'มุก 01/01A','ต':'โต้ง 13/13A','ล':'ลุงหมาย 05/05A'}
assert {x.split()[-1] for x in roster.values()} <= set(json.loads((root/'episodes/continuity/pairs.json').read_text()))
original = json.loads((D/'original.json').read_text())
assert [r[0] for r in original['rows']]==list(range(1,50))
roles = {'D':'deadpan','B':'conversational','C':'normal','S':'suspense'}
stages={1:'อย่าเปิด',2:'หนึ่งสายในเจ็ดวัน',10:'ชุดแต่งงาน',16:'สองทางขึ้น',22:'ข้าวต้ม',28:'ศูนย์สิบตัว',31:'คำขอพร',37:'ขอเข้าไป',41:'รอยยับ',43:'เพื่อนหน้าห้อง',46:'สายที่สอง',49:'ป.ล.',53:'ปลายเตียง',57:'ประวัติสาย'}
def clock(i):
    if i==1:return 'ล่วงหน้า S53'
    if i==32:return 'เดือนก่อน'
    if i in (54,55):return 'ย้อน 21:00 ตามคำบอกสายสอง'
    if 47<=i<=60:return '01:18:20 + เวลาสายสอง'
    return next(v for k,v in [(46,'01:18:17'),(43,'01:18'),(41,'หลังตัดสายแรก'),(28,'01:10'),(27,'หลังโต้งกลับ'),(22,'21:00'),(20,'คืนเกิดเหตุ 22:00'),(19,'เย็นวันนี้'),(18,'คืนเกิดเหตุ 00:30 หลังข้ามวัน'),(16,'เย็นวันนี้'),(15,'คืนเกิดเหตุ 20:00'),(12,'คืนเกิดเหตุ'),(10,'สี่วันหลังมุกเสีย'),(2,'ภาพสาธิต') ] if i>=k)
def view(i):
    if i in (14,16,17,18,19,20,21,44,48,57,58):return 'T43','โถงคอนโด ลิฟต์และบันได'
    if i in (26,32,33,34,35,41,42,55):return 'T26','ห้องนอนและหิ้ง'
    if i==12:return 'T26','ที่พักระยองและระเบียงว่าง'
    if 2<=i<=9:return 'T26','ภาพประกอบกฎ'
    return 'T26','ห้องชั้นสิบห้า โต๊ะข้างบานและครัว'
def cast(i):
    if i==18:return "ต"  # Silhouette only, no visible identity
    if i==37:return "จ"
    return ('จ - - - - - - - - จม ม จ - - จ ลจ ลจ - ลจ ต - ตจ ต ต ตจ ต จ - จ จ จ มจ จ จ จ จ - จ จ จ จ จ จ ต จ จ จ ต จ จ จ จ จ จ ต จ ต ต จ จ'.split()[i-1]).replace('-','')
def state(i):
    if i==1:return 'ใช้ช่วง S53 ห้ามโชว์เวลาเต็ม'
    if i<10:return 'กฎในเรื่องสมมติ ไม่ใช่หน้าจอจริง'
    if i<=21:return 'ชั้นเก้าห้องโต้ง ชั้นสิบห้าห้องเจต กล้องเสียเฉพาะโถงชั้นสิบห้า'
    if i<=26:return 'ยังไม่เห็นด้านหลังคำขอพร'
    if i==32:return 'อดีต อ่านเฉพาะหน้าแรกเงียบ ๆ'
    if i in (54,55):return 'ภาพตามคำบอก ยังไม่ยืนยันตัวตน'
    if i<=40:return 'โซ่ล็อก กระดาษใต้ฐาน'
    if i<=49:return 'โซ่ล็อก กระดาษหงายหน้าเมื่อวางโต๊ะ'
    return 'โซ่ล็อก กระดาษหงายหลัง มือถือเจตขวา'
def elapsed(i,start):
    if 29<=i<=40:return start-shots[28]['f0'] if i>29 else 0
    if not 47<=i<=60:return None
    origin,sec=next((a,b) for a,b in [(52,122),(49,86),(48,43),(47,0)] if i>=a)
    return sec*24+(start-shots[origin-1]['f0'] if i>origin else 0)
def tc(f):
    return f'{f//1440:02}:{f//24%60:02}+{f%24:02}'

def sound(i):
    if i>=28 or i==1:return 'งดดนตรี ใช้เสียงสายแคบ โต้งลอดบาน และเสียงห้อง แยกทิศ'
    return 'ลดเสียงสถานที่ใต้คำเล่า เน้นไมโครเวฟคู่'
shots,takes,beats,windows=[],[],[],[]
f=0
for i,row in enumerate(source.decode().splitlines(),1):
    sec,visual,camera,acting,sfx,m,role,text,direction,events=row.split('|')
    sid=f'S{i:02}'
    if i in stages: scene=stages[i]
    n=int(float(sec)*24)
    end=f+n
    lead=2 if text else 0
    tail=(8 if i==60 else 4) if text else 0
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
    props='โทรศัพท์เจตเคสเข้ม แชต รูปคู่ โต๊ะ ประตูดิจิทัล โซ่ ตาแมว'
    if env=='T43':props='โถง ลิฟต์ บันได กล้อง ประตูชั้น 15'
    if i in (22,23,24,25,26,54,55,56):props+=' ถุงข้าวต้ม ชาม ไมโครเวฟ'
    if i in (26,31,32,33,34,35,41,42,55):props+=' หิ้ง ฐานพระ เตียง'
    if i>=41 or i in (8,32,34,35):props+=' กระดาษสองหน้า'
    if i>=43:props+=' มือถือโต้งเคสใส ตาแมว'
    if i==18:props+=' เงาชายหมวกแก๊ป'
    if 2<=i<=9:props='กราฟิกกฎและจอจำลอง'
    asset=f'ADAPT {env} เป็น{place} • MISSING '+props
    motion_id=None if m=='—' else m
    if motion_id: assert states[motion_id]!='MISSING'
    actors=cast(i)
    people=[roster[k]+' ADAPT' for k in actors]
    leadActor=people[0].split()[0] if people else None
    voice=next((who for who,ids in [('สายแรก',(29,30,34,35,37,38,39)),('สายสอง',(1,47,53,54,55)),('เจต',(31,36)),('โต้ง',(23,24,25,44,45,48,49,50,51,57)),('ลุงหมาย',(17,18,19))] if i in ids),'ผู้เล่า') if text else '—'
    notes='คุมสองเส้นทาง ลิฟต์กับบันได ห้ามระบุตัวชายสวมหมวก'
    if i<10:notes='ภาพกฎเท่านั้น' if i>1 else 'ยืม S53'
    if 22<=i<=27:notes='ครัวซ้าย ห้องนอนขวา เก็บมุมปลายเตียงไว้ย้อน'
    if i>=28:notes='ประตูซ้าย โซ่กับกลอนดิจิทัลแยกกัน ไม่ปลดทั้งคู่'
    if i>=43 and i not in (54,55):notes+=' • โต้งนอกบาน เจตอยู่ในห้อง'
    if i in (54,55):notes='ย้อนก่อนคล้องโซ่ ครัวซ้าย ห้องนอนขวา'
    if i==58:notes+=' • แถวรองสีเทามีอยู่จริง เบลอไว้ก่อน'
    timer=elapsed(i,f)
    notes+=' • '+state(i)
    s=dict(t,id=sid,takeId=t['id'],scene=scene,tc=tc(f)+'–'+tc(end),visual=visual,camera=camera,
           acting=acting,motion=motion_id,motionStatus=states.get(m,'MANUAL'),motionByActor={leadActor:m} if motion_id else {},
           cast=people,storyTime=clock(i),view=place,voiceSource=voice,continuityNote=state(i),callElapsedFrames=timer,playback=i in (1,12,13,14,15,18,20,21,32,54,55),environmentLayers=layers,environment=env,candidateFiles=files,
           assetNeeds=asset,sfx=sfx,bgm=sound(i),pause=f'หัว {lead}f ท้าย {tail}f' if text else f'งดพากย์ {n}f',
           lead=lead,tail=tail,voiceWindow=window,continuity=notes,transition='ค้างต่อ' if i in (28,31,34,38,50,59) else 'ตัดดำท้าย' if i==60 else 'คัต',
           renderReady=False,status='HOLD • รอ 00 ตรวจบท ภาพ สิทธิ์และเสียง')
    s['pictureRefs']={1:['S53'],27:['S22'],34:['S32'],42:['S34'],50:['S42'],53:['S27'],54:['S25'],55:['S26'],58:['S44']}.get(i,[])
    s['soundRefs']={1:['S53'],21:['S16'],46:['S28'],54:['S26'],55:['S42']}.get(i,[])
    if timer is not None:
        s['storyTime']+=f' • ใช้สาย {timer//1440:02}:{timer//24%60:02}+{timer%24:02}'
    if i==25:s['motionByActor']['เจต']='f3.walk'
    if i==48:s['cast'].append(roster['จ']+' ADAPT')
    if i in (45,48,49,52):s['transition']='ข้ามเวลาต้นช็อต'
    extraMotion={25: 'เจตถือถุงไปครัว โต้งเดินอีกฝั่ง'}.get(i)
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
assert len(shots)==60 and f==205*24
assert all(a['f1']+1==b['f0'] for a,b in zip(shots,shots[1:]))
assert takes[0]['cacheKey']==takes[52]['cacheKey']
assert all(shots[0][k]==shots[52][k] for k in ('frames','acting','sfx','camera','spokenText'))
def local(i):return [(k-shots[i-1]['f0'],label) for k,label in shots[i-1]['syncEvents']]
assert local(26)==local(54)==[(56,'beep'),(66,'beep')]
assert shots[32]['frames']==48 and not shots[32]['spokenText']
assert shots[-1]['voiceWindow'][1]<shots[-1]['syncEvents'][0][0]
for group in (shots[28:40],shots[46:]):
    assert all(a['callElapsedFrames']+a['frames']<=b['callElapsedFrames'] for a,b in zip(group,group[1:]))
remaining=180*24-shots[-1]['callElapsedFrames']-shots[-1]['frames']
assert remaining==25*24
assert all(len(x['cast'])==len(set(x['cast'])) for x in shots)
p=dict(id=code,title=title,version='R2',series='Bank54',gate='HOLD',scriptStatus='PROPOSAL',fps=24,
       frameConvention='zero-based inclusive, tc end exclusive',sourceSHA256=hashlib.sha256(source).hexdigest(),
       originalSHA256=hashlib.sha256((D/'original.json').read_bytes()).hexdigest(),refs=dict(system='dcf9752',bank='91394f7',motion='8cd2269'),
       tts=dict(enabled=False,input='takes',model=model,profileOverrides={},reuseOnly=[],unresolved=[]),
       part=1,handoff=dict(call2RemainingFrames=remaining,chainLocked=True,paperSide="back",phoneHand="right",logStart="01:14",logDuration="02:58"),shots=shots,takes=takes,beats=beats,mixWindows=windows,totalFrames=f)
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
