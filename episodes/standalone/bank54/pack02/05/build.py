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

code = 'BANK54_P02_05'
name = code+'_R2'
title = 'ผู้เช่าร่วม'
source = (D/'shots.psv').read_bytes()
motion = json.loads(subprocess.check_output(['git','show','8cd2269:creative/library/motion/motions.json'],cwd=root))
states = {m['id']:m['status'] for m in motion['motions']}
assert {'14/14A','27/27A'} <= set(json.loads((root/'episodes/continuity/pairs.json').read_text()))
original = json.loads((D/'original.json').read_text())
assert [r[0] for r in original['rows']]==list(range(1,30))
roles = {'D':'deadpan','B':'conversational','C':'normal','S':'suspense'}
stages={1:'มือใคร',2:'ห้อง 407',8:'ลืมปิดฝา',12:'คืนที่เจ็ด',17:'ลองจับคนละเมอ',21:'ตีสามสิบห้า',
        25:'เล่นย้อนหลัง',30:'เห็นทั้งผืน',36:'กระดาษพับ',39:'อีกสองพัน',43:'ผืนใหม่'}
# Playback footage represents a sleeping subject. Live morning reaction is separate.
clip={1,27,28,29,30,32,33,34,35}
aunt=clip|{23,24}
def world(i):
    if i in clip: return 'เล่นย้อนหลัง • คืน 8 • 03:15'
    if i<=7:return 'วันย้ายเข้า'
    if i<=11:return 'คืนแรก' if i==8 else 'เช้าแรก'
    if i<=16:return 'คืน 7 • 03:15'
    if i<=24:return 'คืน 8 • ก่อนหลับ' if i<20 else 'คืน 8 • หลังหลับ'
    if i<=42:return 'เช้าหลังคืน 8'
    return 'คืน 9' if i<=45 else 'เช้าหลังคืน 9'
def covers(i):
    if i==1 or i==29:return 'ฟ้า • กำลังยก'
    if i in (21,22,23,24,27,28):return 'ฟ้า • พื้นซ้ายเตียง'
    if i in (43,44,45):return 'ฟ้า • เตียง / เหลือง • ตู้'
    if i>=46:return 'ฟ้าล่าง เหลืองบน • เตียง'
    return 'ฟ้า • เตียง' if i>=7 else 'ยังไม่เปิดภาพผ้า'
def tc(f):
    return f'{f//1440:02}:{f//24%60:02}+{f%24:02}'

def sound(i):
    if i==1 or 12<=i<=16 or 21<=i<=30: return 'งดดนตรี ใช้เสียงห้องและระยะไมค์'
    if i<=20: return 'บรรยากาศห้องเช่า ใช้จังหวะของใช้จริง'
    if i<=35: return 'เสนอคอร์ดอุ่นต้นฉบับเบา เว้นเสียงกึกและรีโมต'
    return 'งดดนตรี รักษาเสียงห้องถึงท้าย'

shots,takes,beats,windows=[],[],[],[]
f=0
for i,row in enumerate(source.decode().splitlines(),1):
    sec,visual,camera,acting,sfx,m,role,text,direction,events=row.split('|')
    sid=f'S{i:02}'
    if i in stages: scene=stages[i]
    n=int(float(sec)*24)
    end=f+n
    lead,tail=(2,14 if i==48 else 4) if text else (0,0)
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
    env='T27'
    files=['creative/environments/handoff/T27/scene.json']
    assert all((root/x).exists() for x in files)
    props=('ป้าย 407 ประกาศ ใบเสร็จ เคสใส กระเป๋า' if 2<=i<=7 else
           'ถุงดอกเหลือง ขวดน้ำ ปลั๊ก ไฟฉาย' if 8<=i<=16 else
           'โน้ต กระเป๋าเงิน ใบเสร็จ มือถือและแชต' if 36<=i<=42 else
           'ผ้าฟ้า ผ้าเหลืองลายดอก มือจับตู้' if i>=43 else
           'ผ้าฟ้า มือถือ REC พัดลม รีโมต แอร์ ถุงและโน้ต')
    asset='ADAPT T27 ห้องเช่า • MISSING '+props
    motion_id=None if m=='—' else m
    if motion_id: assert states[motion_id]!='MISSING'
    leadActor='ป้าอ้วน' if i in aunt else 'ฟ้า'
    cast=[] if i in (14,15,37,38,40) else ['ฟ้า 14/14A ADAPT']
    if i in aunt:cast.append('ป้าอ้วน 27/27A ADAPT')
    state='หลับ' if i in aunt or i in (8,20,21,22,45) else 'ตื่นระหว่างช็อต' if i in (12,25,46) else 'ตื่น'
    notes='ตู้ซ้าย เตียงขวา โต๊ะตรงข้ามปลายเตียง มือถือเคสใสเครื่องเดียว'
    if 12<=i<=16:notes='หลังตื่นไม่มีใครให้เห็น ถุงอยู่มุมผนัง ลายเดิมกับ S34'
    if i in clip:notes='ฟ้าหลับจริง ภาพบันทึกคืนแปด เลนส์มือถือเดิม ครอปได้ ห้ามกลับแกน'
    if 36<=i<=42:notes='เช้า โน้ตจากโต๊ะ ใบรับเงินจากเคสใส อย่าสลับกระดาษ'
    if i>=43:notes='ผืนใหม่สีเหลืองดอกเล็ก ไม่เผยใครย้ายในคืนสุดท้าย'
    s=dict(t,id=sid,takeId=t['id'],scene=scene,tc=tc(f)+'–'+tc(end),visual=visual,camera=camera,
           acting=acting,motion=motion_id,motionStatus=states.get(m,'MANUAL'),motionByActor={leadActor:m} if motion_id else {},
           cast=cast,storyTime=world(i),sleepState=state,blankets=covers(i),playback=i in clip,environment=env,candidateFiles=files,
           assetNeeds=asset,sfx=sfx,bgm=sound(i),pause=f'หัว {lead}f ท้าย {tail}f' if text else f'งดพากย์ {n}f',
           lead=lead,tail=tail,voiceWindow=window,continuity=notes,transition='ค้างต่อ' if i in (30,38) else 'ตัดดำท้าย' if i==48 else 'คัต',
           renderReady=False,status='HOLD • รอ 00 ตรวจบท ภาพ สิทธิ์และเสียง')
    s['pictureRefs']={1:['S29']}.get(i,[])
    s['soundRefs']={1:['S29'],27:['S22'],28:['S12'],34:['S12']}.get(i,[])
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
assert len(shots)==48 and f==150*24
assert shots[-1]['voiceWindow'][1]<shots[-1]['syncEvents'][0][0]
assert all(a['f1']+1==b['f0'] for a,b in zip(shots,shots[1:]))
assert shots[0]['frames']==shots[28]['frames']
assert all(s['sleepState']=='หลับ' for s in shots if any('ป้าอ้วน' in a for a in s['cast']))
assert all(s['motion']!='sleepWake' for s in shots if s['sleepState']=='หลับ')
assert all('ป้าอ้วน' not in str(s['cast']) for s in shots[35:])
assert ' '.join(t['spokenText'] for t in takes[36:38])==original['rows'][25][2].strip('“”')
assert 22+len([ev for _,ev in shots[32]['syncEvents'] if ev=='up'])==26
assert all('ฟ้าล่าง' in s['blankets'] for s in shots[-3:])
for i in (12,28,34):
    a,b=[e for e in shots[i-1]['syncEvents'] if e[1]=='knock']
    assert b[0]-a[0]==8 and a[1]==b[1]=='knock'
p=dict(id=code,title=title,version='R2',series='Bank54',gate='HOLD',scriptStatus='PROPOSAL',fps=24,
       frameConvention='zero-based inclusive, tc end exclusive',sourceSHA256=hashlib.sha256(source).hexdigest(),
       originalSHA256=hashlib.sha256((D/'original.json').read_bytes()).hexdigest(),refs=dict(system='dcf9752',bank='91394f7',motion='8cd2269'),
       tts=dict(enabled=False,input='takes',model=model,profileOverrides={},reuseOnly=[],unresolved=[]),
       rent=dict(total=4000,depositCredit=2000,firstPayment=2000,balance=0),shots=shots,takes=takes,beats=beats,mixWindows=windows,totalFrames=f)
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
