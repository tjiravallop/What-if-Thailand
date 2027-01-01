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

code = 'BANK54_P02_03'
name = code+'_R1'
title = 'ค่าลัดคิว'
source = (D/'shots.psv').read_bytes()
motion = json.loads(subprocess.check_output(['git','show','8cd2269:creative/library/motion/motions.json'],cwd=root))
states = {m['id']:m['status'] for m in motion['motions']}
assert '13/13A' in json.loads((root/'episodes/continuity/pairs.json').read_text())
original = json.loads((D/'original.json').read_text())
assert [r[0] for r in original['rows']]==list(range(1,30))
roles = {'D':'deadpan','B':'conversational','S':'suspense'}
stages = {1:'แซงสี่คน',4:'กฎร้านข้าวแกง',8:'ก่อนสี่โมงครึ่ง',10:'คอสะพาน',15:'คิวหกสิบเอ็ด',
          21:'ฝากพี่หน่อย',26:'แค่คืบเดียว',32:'ลืมนับอะไร',38:'ถึงคิวแล้ว'}
roster={'บอย':'01/01A','ป้า':'27/27A','แม่ค้า':'14/14A','เอก':'24/24A','ร่มเหลือง':'26/26A'}
assert set(roster.values())<=set(json.loads((root/'episodes/continuity/pairs.json').read_text()))
def hh(minute):
    return f'{minute//60:02}:{minute%60:02}'
start,deadline=15*60+40,16*60+30
ahead,service,lanes=60,3,4
penalty=ahead*service
turn=start+ahead//lanes*service
assert turn+service<deadline<start+penalty
ledger=dict(charges=[dict(shot='S'+sid,passed=n,unitMinutes=u,minutes=n*u)
                     for sid,n,u in [('01',4,3),('12',20,2),('27',ahead,service)]],
            blockedUntil=hh(start+penalty),deadline=hh(deadline),
            batches=[dict(first=i*lanes+1,last=(i+1)*lanes,start=hh(start+i*service),end=hh(start+(i+1)*service))
                     for i in range(ahead//lanes+1)])
assert [c['minutes'] for c in ledger['charges']]==[12,40,180]
assert ledger['batches'][-1]==dict(first=61,last=64,start='16:25',end='16:28')
assert ledger['blockedUntil']=='18:40'
clock={15:930,16:930,17:930,20:932,23:939,26:939,27:940,28:940,32:940,33:940,34:943,37:982,38:985,39:985,40:985,41:988,42:990,43:990}
def tc(f):
    return f'{f//1440:02}:{f//24%60:02}+{f%24:02}'

def sound(i):
    if i<=14: return 'เสนอจังหวะเบาจากช้อนและไฟเลี้ยว เว้นเสียงติ๊ง'
    if i<=25: return 'ใช้เสียงแอร์และโถงเป็นพื้น จังหวะจากเครื่องพิมพ์'
    if i<=31: return 'งดดนตรี เปิดพื้นที่เสียงตราและค่าลัดคิว'
    return 'ใช้เสียงเรียกคิวและตราทำจังหวะ ตัดเหลือห้องช่วงท้าย'

shots,takes,beats,windows=[],[],[],[]
f=0
for i,row in enumerate(source.decode().splitlines(),1):
    sec,visual,camera,acting,sfx,m,role,text,direction,events=row.split('|')
    sid=f'S{i:02}'
    if i in stages: scene=stages[i]
    n=int(float(sec)*24)
    end=f+n
    lead,tail=(14 if i==28 else 2,14 if i==43 else 4) if text else (0,0)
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
    env='T34' if i<=9 else 'T31' if i in (13,14) else 'T19' if i<=14 else 'T37'
    files=['creative/environments/handoff/'+env+'/scene.json']
    assert all((root/x).exists() for x in files)
    props=('ร้านข้าวแกงกลางวัน ตู้แกง ทัพพี จาน แฟ้มฟ้า คิวคนอีกสาม' if i<=9 else
           'คอสะพาน ไหล่ทาง รถเงิน รถ 20 คัน' if i<=14 else
           'โถงเขตสมมติ 4 ช่อง โต๊ะข้าง ตราสี่ชุดและตราเอก แฟ้มฟ้า ร่มเหลือง บัตร 061/062 ป้ายคิว ฝูงชน')
    asset='ADAPT '+env+' • MISSING '+props
    motion_id=None if m=='—' else m
    if motion_id: assert states[motion_id]!='MISSING'
    leadActor={1:'ป้า',5:'ป้า',6:'แม่ค้า',17:'ร่มเหลือง',26:'เอก',27:'เอก',29:'เอก',31:'เอก',40:'ร่มเหลือง'}.get(i,'บอย')
    people=[leadActor] if motion_id else []
    if i in (1,2,5,6,7): people+=['บอย','ป้า','แม่ค้า']
    if i in (21,23,25,26,27,28,29,31): people+=['บอย','เอก']
    if i in (17,24,40,41): people+=['ร่มเหลือง']
    if i==40:people+=['บอย']
    notes='ป้าอยู่นอกแถวหลังถูกปรับ บอยหัวแถว แฟ้มติดดาวขาว'
    if 10<=i<=14: notes='รถเงินอยู่ช่องพัก ทิศรถขวาไปซ้าย นับรถที่ถูกข้าม 20 คัน'
    if i>=15: notes='บอย 061 แฟ้มซ้าย บัตรขวาหรือซองใส ร่มเหลือง 062 ช่องเรียง 1–4 ซ้ายไปขวา'
    if 25<=i<=31: notes='โต๊ะเอกแยกจากสี่ช่อง ไม่ลงตราบนแฟ้มบอย คืนแฟ้ม S29'
    s=dict(t,id=sid,takeId=t['id'],scene=scene,tc=tc(f)+'–'+tc(end),visual=visual,camera=camera,
           acting=acting,motion=motion_id,motionStatus=states.get(m,'MANUAL'),motionByActor={leadActor:m} if motion_id else {},
           cast=[a+' '+roster[a]+' ADAPT' for a in dict.fromkeys(people)],storyTime=hh(clock[i]) if i in clock else None,environment=env,candidateFiles=files,
           assetNeeds=asset,sfx=sfx,bgm=sound(i),pause=f'หัว {lead}f ท้าย {tail}f' if text else f'งดพากย์ {n}f',
           lead=lead,tail=tail,voiceWindow=window,continuity=notes,transition='ทาบภาพ' if i in (27,34,41,43) else 'ตัดดำท้าย' if i==43 else 'คัต',
           renderReady=False,status='HOLD • รอ 00 ตรวจบท ภาพ สิทธิ์และเสียง')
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
assert len(shots)==43 and f==139*24
assert shots[-1]['voiceWindow'][1]<shots[-1]['syncEvents'][0][0]
assert all(a['f1']+1==b['f0'] for a,b in zip(shots,shots[1:]))
assert [s['id'] for s in shots if any(e=='fee' for _,e in s['syncEvents'])]==[c['shot'] for c in ledger['charges']]
for i in (38,43):
    assert hh(start+penalty-clock[i])+':00' in shots[i-1]['visual']
assert shots[37]['storyTime']==hh(turn) and shots[40]['storyTime']==hh(turn+service)
p=dict(id=code,title=title,version='R1',series='Bank54',gate='HOLD',scriptStatus='PROPOSAL',fps=24,
       frameConvention='zero-based inclusive, tc end exclusive',sourceSHA256=hashlib.sha256(source).hexdigest(),
       originalSHA256=hashlib.sha256((D/'original.json').read_bytes()).hexdigest(),refs=dict(system='dcf9752',bank='91394f7',motion='8cd2269'),
       tts=dict(enabled=False,input='takes',model=model,profileOverrides={},reuseOnly=[],unresolved=[]),
       queueLedger=ledger,shots=shots,takes=takes,beats=beats,mixWindows=windows,totalFrames=f)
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
