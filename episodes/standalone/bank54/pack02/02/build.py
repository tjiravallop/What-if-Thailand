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

code = 'BANK54_P02_02'
name = code+'_R2'
title = 'กล้องล่วงหน้าสิบนาที'
source = (D/'shots.psv').read_bytes()
motion = json.loads(subprocess.check_output(['git','show','8cd2269:creative/library/motion/motions.json'],cwd=root))
states = {m['id']:m['status'] for m in motion['motions']}
assert {'02/02A','24/24A','21/21A'} <= set( json.loads((root/'episodes/continuity/pairs.json').read_text()))
original = json.loads((D/'original.json').read_text())
assert [r[0] for r in original['rows']]==list(range(1,26))
roles = {'D':'deadpan','B':'conversational','S':'suspense'}
stages = {1:'ตีสองตรง',4:'กล้องสามร้อย',9:'ลุงถอยจริง',13:'หลังมุม',16:'ยังทัน',
          23:'อีกสิบนาที',27:'ผิดบาน',33:'เวลาบนรูป',38:'เก้านาทีของใคร'}
# All times are HH:MM labels, not frame-accurate diegetic timestamps.
live = {1:120,3:120,6:480,7:480,16:120,24:124,25:124,**{i:124 for i in range(27,34)}}
def clock(i):
    if i in live:
        return dict(mode='live',now=live[i],feed=live[i]+10,muted=True)
    if i in (34,35,36,40):
        return dict(mode='still',source='S33',capture=124,feed=134,now=124 if i==34 else 125)
    return None

def tc(f):
    return f'{f//1440:02}:{f//24%60:02}+{f%24:02}'

def sound(i):
    if i<=15: return 'ไม่มีดนตรี • แยกเสียงกระถางจริงกับภาพเงียบ'
    if i<=25: return 'เสนอเสียงเบสต่ำต้นฉบับเบา เว้นตอนลงกลอน ตัดก่อน S26'
    return 'งดดนตรี • รักษาระยะเสียงห้องจริง'

shots,takes,beats,windows=[],[],[],[]
f=0
for i,row in enumerate(source.decode().splitlines(),1):
    sec,visual,camera,acting,sfx,m,role,text,direction,events=row.split('|')
    sid=f'S{i:02}'
    if i in stages: scene=stages[i]
    n=int(float(sec)*24)
    end=f+n
    lead,tail=(2,4) if text else (0,0)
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
    room=i in (1,2,17,18,23,24,26,33,35,37,41,42,43)
    env='T26' if room else None
    files=['creative/environments/handoff/T26/scene.json'] if room else []
    assert all((root/x).exists() for x in files)
    props=('ADAPT T26 • MISSING เตียง ม่าน ประตู มือถือ UI กล้อง' if room else
           'MISSING บ้านหลังมุม ลาน รั้ว กล้อง โซ่ ประตูไม้ กลอนครัว โต๊ะ กุญแจกระดิ่ง กระเป๋า')
    if 5<=i<=12 or i==38: props+=' • กระถางแดง/ฟ้า กระบะ แก้วกาแฟ สายยาง'
    if i in (1,3,16,27,28,29,30,31,32,33,34,40): props+=' • ฮู้ด หมวกแถบขาว คีม ภาพกล้อง'
    motion_id=None if m=='—' else m
    if motion_id: assert states[motion_id]!='MISSING'
    who='ชายหมวกดำ' if i in (16,28,29,30,31,32) else 'ลุง' if i==8 else 'ป๊อป'
    roster={'ป๊อป':'02/02A','ชายหมวกดำ':'21/21A','ลุง':'24/24A'}
    people=[who] if motion_id or i==42 else []
    if i in (1,3,33,34,40): people.append('ชายหมวกดำ')
    if i==34: people.append('ป๊อป')
    if i==38: people=[]
    notes='บ้านซ้าย รั้วขวา กล้องชายคาด้านข้าง ภาพกล้องไม่มีเสียง'
    if 6<=i<=12 or i==38: notes='อนาคตแดงล้ม ของจริงฟ้าล้ม มุมรถและรอยดินเดิม'
    if 18<=i<=22: notes='เครื่องในกระเป๋า มือว่างก่อนจับราวและล็อกโซ่สองรอบ'
    if 28<=i<=34: notes='คนร้ายอยู่ในลาน มือขวาถือของ ซ้ายดันบานแล้วชี้ ไม่ผ่านรั้ว'
    if 35<=i<=40: notes='ภาพจับจาก S33 เวลา 02:14 คงที่ เวลาจริง 02:05'
    if i>=41: notes='เครื่องยังอยู่ขวา ซ้ายถอนจากลูกบิด ประตูปิดจนดำ'
    s=dict(t,id=sid,takeId=t['id'],scene=scene,tc=tc(f)+'–'+tc(end),visual=visual,camera=camera,
           acting=acting,motion=motion_id,motionStatus=states.get(m,'MANUAL'),motionByActor={who:m} if motion_id else {},
           cast=[a+' '+roster[a]+' ADAPT' for a in people],clock=clock(i),environment=env,candidateFiles=files,
           assetNeeds=props,sfx=sfx,bgm=sound(i),pause=f'หัว {lead}f ท้าย {tail}f' if text else f'งดพากย์ {n}f',
           lead=lead,tail=tail,voiceWindow=window,continuity=notes,transition='ทาบภาพ' if i in (10,38,39) else 'ตัดดำท้าย' if i==43 else 'คัต',
           renderReady=False,status='HOLD • รอ 00 ตรวจบท ภาพ สิทธิ์และเสียง')
    s['pictureRefs']={16:['S01'],33:['S32'],34:['S13','S32'],35:['S33'],36:['S33'],
                      38:['S07','S11'],39:['S21','S05'],40:['S33']}.get(i,[])
    s['soundRefs']={16:['S01'],38:['S11'],42:['S15']}.get(i,[])
    if i in (10,11):s['continuity']+=' • รถลุงเคลื่อนต่อเนื่องเป็นเลเยอร์แยก'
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
for i,s in enumerate(shots):
    assert all(0<int(k[1:])<=i for k in s['pictureRefs']+s['soundRefs'])
    assert s['renderReady'] is False
assert len(windows)==35
assert len(shots)==43 and f==134*24
assert all(a['f1']+1==b['f0'] for a,b in zip(shots,shots[1:]))
assert all(not s['spokenText'] for s in shots[-2:])
assert shots[-1]['syncEvents']==[[f-24,'black']]
assert all(clock(i)['feed']-clock(i)['now']==10 for i in live)
assert clock(35)['feed']==clock(33)['feed']==clock(40)['feed']
assert clock(36)['feed']-clock(36)['now']==9
assert [e[0]-shots[14]['f0'] for e in shots[14]['syncEvents']]==[20,26]
assert [e[0]-shots[41]['f0'] for e in shots[41]['syncEvents']]==[26,32]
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
