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

code = 'BANK54_P05_02'
name = code+'_R2'
title = 'อย่าปล่อยให้มืดเกินสามวินาที'
source = (D/'shots.psv').read_bytes()
motion = json.loads(subprocess.check_output(['git','show','8cd2269:creative/library/motion/motions.json'],cwd=root))
states = {m['id']:m['status'] for m in motion['motions']}
roster={'จ':'เจมส์ 02/02A','ล':'ลุงยาม 22/22A','พ':'พนักงาน 13/13A','ค':'เพื่อน 01/01A','ห':'ลูกหอ 14/14A'}
assert {x.split()[-1] for x in roster.values()} <= set(json.loads((root/'episodes/continuity/pairs.json').read_text()))
original = json.loads((D/'original.json').read_text())
assert [r[0] for r in original['rows']]==list(range(1,32))
roles = {'D':'deadpan','B':'conversational','C':'normal','S':'suspense'}
stages={1:'ใครลงมา',3:'สามวินาที',8:'พนักงานดีเด่น',14:'หน่วยละแปด',17:'ห้าวินาที',23:'คลิปเดียว',29:'อีกสองนาที',31:'ชั้นห้า',37:'สี่ทุ่มตรง',39:'สบายมาก',44:'พื้นปูน',49:'คำเตือน',52:'ก่อนออกจากบ้าน'}
def clock(i):
    if i<=2:return 'ล่วงหน้า S35 และ S41'
    if i<=13:return 'สาธิตกฎและเรื่องในออฟฟิศ'
    if i<=19:return 'ก่อน 21:45'
    if i<=28:return '21:45 ถึงก่อน 21:58'
    if i<=30:return '21:58 ถึง 21:59:25'
    if i<=36:return '21:59:45 ถึงก่อน 22:00'
    return '22:00:00–05' if i==37 else 'หลังไฟสำรองติด'
def view(i):
    if i==1 or 32<=i<=38:return 'T43','ตู้ลิฟต์ปิดทึบ'
    if 3<=i<=5 or 23<=i<=30:return 'T26','ห้องพัก'
    if 6<=i<=13:return 'T27','สำนักงาน'
    if i in (14,51):return 'T19','หน้าหอและร้าน'
    return 'T43','โถงชั้นห้า' if i==31 else 'ล็อบบี้ชั้นหนึ่งและป้อม'
def cast(i):
    if 3<=i<=5:return 'พ'
    if i<=2:return 'จ'
    if i<=5:return ''
    if i<=8:return 'พ'
    if i<=10:return 'พค'
    if i<=13:return 'คพ' if i==11 else 'ค'
    if i==14:return 'ห'
    if i in (19,20,21,39,40,43,44,48,52):return 'ลจห' if i==20 else 'ล' if i in (44,48,52) else 'ลจ'
    if i in (37,53):return ''
    return 'จล' if i in (22,45,46,47,49,50,51) else 'จ'
def state(i):
    if i<=2:return 'ล่วงหน้า ซ่อนเงาใต้กรอบ'
    if i<=5:return 'แสงจอคุ้มครอง'
    if i<=13:return 'ไทเส้นเดิม เงาแยกท่าจากคน เงาไม่มีเสียง'
    if i<=22:return 'เจมส์ถือข้าวขวา เป้สายซ้ายลุ่ย ลุงถือไฟฉายขวา'
    if i<=30:return 'ห้องชั้นห้า สายลุ่ยซ้าย มือถือไม่ได้ชาร์จ'
    if i<=36:return 'เป้บนหลัง มือถือขวา ปุ่มลิฟต์ซ้าย จอดับ S35'
    if i==37:return 'ดับทุกแหล่งแสง 120f สลับหลังผ่าน 72f'
    return 'ร่างเดิมในแสง จอดับ เป้เดิม เงาเจมส์ไร้เสียง' if i<=51 else 'ไม่เห็นเงาลุง'
def tc(f):
    return f'{f//1440:02}:{f//24%60:02}+{f%24:02}'

def sound(i):
    return 'งดเพลง แยกเสียงเครื่องออกจากลมหายใจ เงาเงียบ' if i>=31 else 'ใช้เสียงสถานที่ เงาเงียบ'
shots,takes,beats,windows=[],[],[],[]
f=0
for i,row in enumerate(source.decode().splitlines(),1):
    sec,visual,camera,acting,sfx,m,role,text,direction,events=row.split('|')
    sid=f'S{i:02}'
    if i in stages: scene=stages[i]
    n=int(float(sec)*24)
    end=f+n
    lead=2 if text else 0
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
    props={'T43':'ตู้ลิฟต์ เลขชั้น ไฟ ป้ายตัดไฟ ป้อมและไฟฉาย','T26':'มือถือ ตู้ ปลั๊ก โต๊ะทำงาน ข้าวกล่อง','T27':'ไท คอม นาฬิกา ใบเวลา เงาแยก','T19':'หน้าหอ ร้านสะดวกซื้อไร้โลโก้'}[env]
    if i<=2 or 15<=i<=51:props+=' เป้สายซ้ายลุ่ย มือถือ โน้ตบุ๊ก'
    if 45<=i<=47:props+=' เงาแยกผูกส้น'
    asset=f'ADAPT {env} เป็น{place} • MISSING '+props
    motion_id=None if m=='—' else m
    if motion_id: assert states[motion_id]!='MISSING'
    actors=cast(i)
    people=[roster[k]+' ADAPT' for k in actors]
    leadActor=people[0].split()[0] if people else None
    voice=next((who for who,ids in [('เจมส์',(22,23,24,28,36)),('ลุงยาม',(21,40)),('ร่างเจมส์',(41,42,50))] if i in ids),'ผู้เล่า') if text else '—'
    notes=state(i)+' • ลิฟต์ซ้าย ทางออกขวา' if i>=39 else state(i)
    s=dict(t,id=sid,takeId=t['id'],scene=scene,tc=tc(f)+'–'+tc(end),visual=visual,camera=camera,
           acting=acting,motion=motion_id,motionStatus=states.get(m,'MANUAL'),motionByActor={leadActor:m} if motion_id else {},
           cast=people,storyTime=clock(i),view=place,voiceSource=voice,continuityNote=state(i),playback=i in (1,2),environmentLayers=layers,environment=env,candidateFiles=files,
           assetNeeds=asset,sfx=sfx,bgm=sound(i),pause=f'หัว {lead}f ท้าย {tail}f' if text else f'งดพากย์ {n}f',
           lead=lead,tail=tail,voiceWindow=window,continuity=notes,transition='ค้างต่อ' if i in (10,17,25,45,46) else 'ตัดดำท้าย' if i==53 else 'คัต',
           renderReady=False,status='HOLD • รอ 00 ตรวจบท ภาพ สิทธิ์และเสียง')
    s['pictureRefs']={1:['S35'],2:['S41'],10:['S07'],30:['S22'],46:['S11']}.get(i,[])
    s['soundRefs']={1:['S35'],2:['S41']}.get(i,[])
    s['manualAction']={7:'แยกแขนเงา',10:'กุมหัว',11:'เงาทุบสองที',37:'ดำเต็มเฟรม',45:'คุกเข่าผูกส้น',46:'เงาทุบสองที',47:'เงาอ้าปาก'}.get(i)
    if 3<=i<=5:
        s['manualAction']='มือและเท้าพนักงาน 13 แยกนิ้วเงาในตู้ ถอยเมื่อแสงจอถึงข้อเท้า'
        s['assetNeeds']+=' นิ้วเงาแยกชั้น'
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
assert len(shots)==53 and f==170*24
assert all(a['f1']+1==b['f0'] for a,b in zip(shots,shots[1:]))
events={label:k for x in shots if not x['playback'] for k,label in x['syncEvents']}
assert [events[k]-events['dark'] for k in 'crank1 crank2 threshold swap breath light'.split()]==[24,48,72,73,96,120]
assert events['dark']-shots[30]['f0']==15*24
assert not shots[36]['spokenText'] and shots[36]['frames']==120
assert all(events[b]-events[a]==15 for a,b in [('deskHit','deskHit2'),('hit','hit2')])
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
