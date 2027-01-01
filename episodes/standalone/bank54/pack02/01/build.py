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

code = 'BANK54_P02_01'
name = code+'_R1'
title = 'วงเล็บความจริง'
source = (D/'shots.psv').read_bytes()
motion = json.loads(subprocess.check_output(['git','show','8cd2269:creative/library/motion/motions.json'],cwd=root))
states = {m['id']:m['status'] for m in motion['motions']}
assert '13/13A' in json.loads((root/'episodes/continuity/pairs.json').read_text())
original = json.loads((D/'original.json').read_text())
assert [r[0] for r in original['rows']]==list(range(1,27))
roles = {'D':'deadpan','B':'conversational','C':'normal'}
stages = {1:'เต็มใจ',4:'กฎเก้าโมง',7:'เพื่อนและหนี้',13:'โบนัส',16:'ช่องโหว่',
          22:'คืนดูบอล',27:'แม่',33:'อ่านอีกครั้ง',38:'คราวนี้จะตอบยังไง'}
def tc(f):
    return f'{f//1440:02}:{f//24%60:02}+{f%24:02}'

def sound(i):
    if i<=3: return 'งดดนตรี • ให้จำเสียงวงเล็บ'
    if i<=15: return 'จังหวะเคาะโต๊ะเบา เว้นตอนวงเล็บและม่าน'
    if i<=26: return 'เสียงสถานที่เท่านั้น ให้เสียงโทรและทีวีพามุก'
    return 'งดดนตรี • เว้นช่องให้ได้ยินเสียงห้อง'

shots,takes,beats,windows=[],[],[],[]
f=0
for i,row in enumerate(source.decode().splitlines(),1):
    sec,visual,camera,acting,sfx,m,role,text,direction,events=row.split('|')
    sid=f'S{i:02}'
    if i in stages: scene=stages[i]
    n=int(float(sec)*24)
    end=f+n
    lead,tail=(10 if i==12 else 2,14 if i==39 else 4) if text else (0,0)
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
    office=i<22
    props='มือถือเคสเหลือง UI แชตสมมติ'
    if i<=21: props+=' โต๊ะออฟฟิศ ฉากกั้น ม่าน ปฏิทิน'
    else: props+=' หัวเตียง รีโมต ทีวีกราฟิกบอล รูปพ่อแม่'
    asset=('MISSING ออฟฟิศ • ' if office else 'ADAPT T26 • ')+'MISSING '+props
    env=None if office else 'T26'
    files=[] if office else ['creative/environments/handoff/T26/scene.json']
    assert all((root/x).exists() for x in files)
    motion_id=None if m=='—' else m
    on_screen=i not in (3,14,35,36,39)
    if motion_id: assert on_screen and states[motion_id]!='MISSING'
    notes=('คงโต๊ะและฝั่งมือขวา' if office else 'มือขวาถือเครื่อง รีโมตอยู่ซ้ายจนวาง S26')
    if i in (17,18,23,38,39): notes='เทียบปุ่มโทรขวาบนกับช่องร่างล่าง S17–18 / S23 / S38–39'
    if 27<=i<=37: notes='แม่ซ้าย ลูกขวา เวลา 19:26 หลังเปิดระบบ แม่หนึ่งฟอง ห้ามเติมวงเล็บให้แม่'
    s=dict(t,id=sid,takeId=t['id'],scene=scene,tc=tc(f)+'–'+tc(end),visual=visual,camera=camera,
           acting=acting,motion=motion_id,motionStatus=states.get(m,'UI'),motionByActor={'นนท์':m} if motion_id else {},
           cast=['นนท์ 13/13A ADAPT'] if on_screen else [],environment=env,candidateFiles=files,
           assetNeeds=asset,sfx=sfx,bgm=sound(i),pause=f'หัว {lead}f ท้าย {tail}f' if text else f'งดพากย์ {n}f',
           lead=lead,tail=tail,voiceWindow=window,continuity=notes,transition='ค้างต่อ' if i==36 else 'ตัดดำท้าย' if i==39 else 'คัต',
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
assert len(shots)==39 and f==134*24
assert shots[35]['frames']==72 and not shots[35]['spokenText']
assert shots[-1]['voiceWindow'][1]<shots[-1]['syncEvents'][0][0]
assert all(a['f1']+1==b['f0'] for a,b in zip(shots,shots[1:]))
assert [s['id'] for s in shots if any(e=='bracket' for _,e in s['syncEvents'])]==['S01','S09','S11','S14','S32']
assert all(t['spokenText'] in original['rows'][17][2] for t in takes[27:29])
p=dict(id=code,title=title,version='R1',series='Bank54',gate='HOLD',scriptStatus='PROPOSAL',fps=24,
       frameConvention='zero-based inclusive, tc end exclusive',sourceSHA256=hashlib.sha256(source).hexdigest(),
       originalSHA256=hashlib.sha256((D/'original.json').read_bytes()).hexdigest(),refs=dict(system='dcf9752',bank='91394f7',motion='8cd2269'),
       tts=dict(enabled=False,input='takes',model=model,profileOverrides={},reuseOnly=[],unresolved=[]),
       shots=shots,takes=takes,beats=beats,mixWindows=windows,totalFrames=f)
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
