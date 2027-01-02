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

code = 'BANK54_P04_03'
name = code+'_R2'
title = 'กระจกโค้งกะดึก'
source = (D/'shots.psv').read_bytes()
motion = json.loads(subprocess.check_output(['git','show','8cd2269:creative/library/motion/motions.json'],cwd=root))
states = {m['id']:m['status'] for m in motion['motions']}
roster={'ต':'ตั้ม 13/13A','ญ':'หญิงเสื้อขาว 14/14A','ม':'เมย์ 02/02A','ร':'ไรเดอร์ 21/21A','ล':'ลูกค้า 26/26A','ค':'คนถือมือถือ 01/01A','ผ':'ผู้โดยสาร 24/24A'}
assert {x.split()[-1] for x in roster.values()} <= set(json.loads((root/'episodes/continuity/pairs.json').read_text()))
original = json.loads((D/'original.json').read_text())
assert [r[0] for r in original['rows']]==list(range(1,44))
roles = {'D':'deadpan','B':'conversational','C':'normal','S':'suspense'}
stages={1:'ตรงนั้น',2:'กฎบนรถไฟ',7:'กะดึก',12:'ตีสองครึ่ง',17:'คำถาม',24:'เสียงประตู',29:'คนเป็น',36:'หลังชั้นขนม',40:'ใครเปิดประตู',44:'เปลี่ยนกะ',49:'คนในกระจก'}
def clock(i):
    if i==1:return 'ล่วงหน้า S36'
    if i<=6:return 'สาธิตกฎ'
    if i<=11:return 'ก่อนเกิดเหตุ'
    if i==40:return 'ย้อน S26'
    return 'อังคาร 02:30 เป็นต้นไป' if i<44 else 'อังคาร 06:00'
def view(i):
    if 2<=i<=6:return 'T17','รถไฟฟ้ากลางคืน'
    if i==7:return 'T34','หน้าร้านปากซอย'
    return 'T38','ร้านสะดวกซื้อ ใช้เฉพาะแนวเคาน์เตอร์เป็นต้นแบบ'
def cast(i):
    return ('ร คผ คผ ค ผค - ต ต ต ลต ตล ญ ญต ญ ญ ญ ญ ญ ต ตญ ตญ ญต ญ ญ ต ต ต ต รต - รต ต ต รต ร ร ต - ญ รญต ตร ญต ญ ม มต ต ต ม ม มต ม มต'.split()[i-1]).replace('-','')
def mirror(i):
    if 2<=i<=5:return 'หน้าต่างสะท้อนเฉพาะคนถือมือถือ'
    if i in (14,15):return 'บานตู้แช่เห็นป้าย ไม่มีหญิงเสื้อขาว'
    if i in (30,38):return 'ครอปมุมอับ ไม่มีคน'
    return {10:'ตั้มและลูกค้า',29:'ตั้มและไรเดอร์',49:'เมย์เท่านั้น'}.get(i,'หลบผิวสะท้อน')
def tc(f):
    return f'{f//1440:02}:{f//24%60:02}+{f%24:02}'

def sound(i):
    if 2<=i<=6:return 'จังหวะจากล้อรถไฟ ลดใต้เสียงเล่า'
    return 'ใช้เสียงร้านจริง งดดนตรีและเสียงหลอกตอนเห็นผี'
shots,takes,beats,windows=[],[],[],[]
f=0
for i,row in enumerate(source.decode().splitlines(),1):
    sec,visual,camera,acting,sfx,m,role,text,direction,events=row.split('|')
    sid=f'S{i:02}'
    if i in stages: scene=stages[i]
    n=int(float(sec)*24)
    end=f+n
    lead=(14 if i==12 else 2) if text else 0
    tail=(14 if i==52 else 6 if i==43 else 4) if text else 0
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
    props='ป้ายสมมติ หน้าต่างแยกเงา มือถือ' if env=='T17' else 'หน้าร้านไร้ตรา รถตั้ม' if env=='T34' else 'ฉากร้าน ชั้นขนม ประตู ตู้แช่ กระจกโค้งแยกเงา เครื่องคิดเงิน'
    if i in (1,36,34,35):props+=' ธนบัตร'
    if i==8:props+=' ใบผ่อนรถ'
    if 29<=i<=36:props+=' ขวดน้ำ'
    if 25<=i<=28:props+=' ผ้า'
    if 10<=i<=28:props+=' ถุงขนม ลูกอม'
    asset=f'ADAPT {env} เป็น{place} • MISSING '+props
    motion_id=None if m=='—' else m
    if motion_id: assert states[motion_id]!='MISSING'
    actors=cast(i)
    people=[roster[k]+' ADAPT' for k in actors]
    leadActor=people[0].split()[0] if people else None
    voice=next((who for who,ids in [('ไรเดอร์',(1,35,36)),('ตั้ม',(11,20,21,27,32,33,34,46,47)),('หญิงเสื้อขาว',(17,18,23,43)),('เมย์',(45,51,52))] if i in ids),'ผู้เล่า') if text else '—'
    notes='เคาน์เตอร์ซ้าย ชั้นขนมกลาง ตู้แช่หลังขวา หญิงไม่มีภาพสะท้อน'
    if 2<=i<=6:notes='คนถือมือถือมีเงา ผู้โดยสารข้างกันไม่มีเงา'
    if 24<=i<=41 or i==1:notes+=' • หญิงยังอยู่ในร้าน ไรเดอร์เห็นจากปลายเคาน์เตอร์ ตั้มมองตรงไม่ถึง'
    if i>=44:notes='เมย์ฝั่งลูกค้า ตั้มหลังเครื่อง ไม่มีเงาตั้ม งดเผยก่อน S49'
    notes+=' • '+mirror(i)
    s=dict(t,id=sid,takeId=t['id'],scene=scene,tc=tc(f)+'–'+tc(end),visual=visual,camera=camera,
           acting=acting,motion=motion_id,motionStatus=states.get(m,'MANUAL'),motionByActor={leadActor:m} if motion_id else {},
           cast=people,storyTime=clock(i),view=place,voiceSource=voice,mirrorNote=mirror(i),playback=i in (1,40),environmentLayers=layers,environment=env,candidateFiles=files,
           assetNeeds=asset,sfx=sfx,bgm=sound(i),pause=f'หัว {lead}f ท้าย {tail}f' if text else f'งดพากย์ {n}f',
           lead=lead,tail=tail,voiceWindow=window,continuity=notes,transition='ค้างต่อ' if i in (14,21,25,46,51) else 'ตัดดำท้าย' if i==52 else 'คัต',
           renderReady=False,status='HOLD • รอ 00 ตรวจบท ภาพ สิทธิ์และเสียง')
    s['pictureRefs']={1:['S36'],29:['S10'],30:['S29'],38:['S30'],40:['S26'],43:['S17'],47:['S17'],49:['S10'],51:['S20'],52:['S22']}.get(i,[])
    s['soundRefs']={1:['S36'],26:['S12'],31:['S11'],40:['S26'],44:['S12'],52:['S22']}.get(i,[])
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
assert len(shots)==52 and f==3996
assert all(a['f1']+1==b['f0'] for a,b in zip(shots,shots[1:]))
for i in (43,52):
    x=shots[i-1]
    assert x['voiceWindow'][1]<x['syncEvents'][0][0]
assert takes[0]['cacheKey']==takes[35]['cacheKey']
assert all(shots[0][k]==shots[35][k] for k in ('frames','acting','sfx','camera','spokenText'))
assert shots[21]['frames']==108 and not shots[21]['spokenText']
assert [i for i,x in enumerate(shots,1) if any(e.startswith('door') for _,e in x['syncEvents'])]==[12,26,40,44]
for i in (12,26,40,44):
    x=shots[i-1]
    assert [(k-x['f0'],e) for k,e in x['syncEvents']]==[(0,'doorA'),(10,'doorB')]
assert [cast(i) for i in (10,29,30,38,49)]==['ลต','รต','','','ม']
assert all(len(x['cast'])==len(set(x['cast'])) for x in shots)
p=dict(id=code,title=title,version='R2',series='Bank54',gate='HOLD',scriptStatus='PROPOSAL',fps=24,
       frameConvention='zero-based inclusive, tc end exclusive',sourceSHA256=hashlib.sha256(source).hexdigest(),
       originalSHA256=hashlib.sha256((D/'original.json').read_bytes()).hexdigest(),refs=dict(system='dcf9752',bank='91394f7',motion='8cd2269'),
       tts=dict(enabled=False,input='takes',model=model,profileOverrides={},reuseOnly=[],unresolved=[]),
       doorEntries={'S12':'หญิงเสื้อขาว','S26':'ไรเดอร์','S44':'เมย์'},shots=shots,takes=takes,beats=beats,mixWindows=windows,totalFrames=f)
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
