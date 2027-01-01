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

code = 'BANK54_P03_05'
name = code+'_R2'
title = 'ค่าจ้างคำด่า'
source = (D/'shots.psv').read_bytes()
motion = json.loads(subprocess.check_output(['git','show','8cd2269:creative/library/motion/motions.json'],cwd=root))
states = {m['id']:m['status'] for m in motion['motions']}
roster={'ก':'เก่ง 13/13A','บ':'บอย 01/01A','พ':'เพื่อน 26/26A','ป':'ป้าร้านข้าว 02/02A','ม':'แม่บอย 27/27A','น':'พยาบาล 14/14A'}
assert {x.split()[-1] for x in roster.values()} <= set(json.loads((root/'episodes/continuity/pairs.json').read_text()))
original = json.loads((D/'original.json').read_text())
assert [r[0] for r in original['rows']]==list(range(1,15))
roles = {'D':'deadpan','B':'conversational','C':'normal','S':'suspense'}
stages={1:'สองพันที่ขาด',2:'ค่าจ้างคำด่า',9:'โต๊ะว่าง',12:'คนละคน',19:'สามเดือน',21:'ไข่ดาว',26:'แบงก์ร้อย',28:'เสื้อซีด',33:'ใบเสร็จ',37:'ข้าวอีกกล่อง'}
def clock(i):
    if i==1 or 21<=i<=27:return 'ศุกร์เย็น'
    if i<=8:return 'ตัวอย่างกฎ'
    if i==9:return 'ปลายเดือนที่สาม'
    if i<=11:return 'สามเดือนก่อน'
    if i<=20:return 'ช่วงสะสมเงิน'
    return 'ย้อนก่อนศุกร์ → ศุกร์เย็น' if i==36 else 'เสาร์เช้า'
def view(i):
    if i in (8,37):return 'T38','เคาน์เตอร์ขายข้าว'
    if i in (9,19,20):return 'T28','ห้องพักกินข้าว'
    if i in (10,11,12):return 'T46','โถงลิฟต์สำนักงาน'
    if 16<=i<=18:return 'T34','หน้าร้านข้าวแกง'
    if i<28 or i==36:return 'T46','สำนักงาน'
    return 'T46','โรงพยาบาล โถงรอตรวจ' if i<=29 else 'โรงพยาบาล หน้าห้องผ่าตัด'
def cast(i):
    if i==36:return 'บ'
    return ('กบ กพ ก พ พก พก ก ก พกบ ก บก กบ ก ก บพ กป กป กป ก กบ บก กบ บก บก บก กบ ก บม บมก ก ก บก - กน บ บก บ บก บก กบ บก กบ'.split()[i-1]).replace('-','')
def balance(i):
    if i==1 or 21<=i<=23:return 798000
    if i==17 or i==18:return 10000
    if 24<=i<=27:return 800000
    if i>=31 and i!=36:return 0
    return None
def tc(f):
    return f'{f//1440:02}:{f//24%60:02}+{f%24:02}'

def sound(i):
    if i in (17,24):return 'เว้นพื้นเสียงให้ติ๊ดและเงินเข้าแยกกัน'
    if i>=28:return 'งดดนตรีและเงินเข้า ให้ห้องจริงกับช้อนพาอารมณ์'
    return 'ใช้จังหวะเครื่องใช้ในสำนักงานและเสียงห้องแทนเพลง'
shots,takes,beats,windows=[],[],[],[]
f=0
for i,row in enumerate(source.decode().splitlines(),1):
    sec,visual,camera,acting,sfx,m,role,text,direction,events=row.split('|')
    sid=f'S{i:02}'
    if i in stages: scene=stages[i]
    n=int(float(sec)*24)
    end=f+n
    lead=2 if text else 0
    tail=(14 if i==42 else 4) if text else 0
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
    props='จอมือถือ บัตรคำ กราฟิกสาธิต' if 2<=i<=8 else 'กล่องข้าว ไข่ดาว แบงก์ร้อย'
    if 9<=i<=20:props='ลิฟต์ เครื่องพิมพ์ รีมกระดาษ' if 10<=i<=15 else 'รถจักรยานยนต์' if 16<=i<=18 else 'โต๊ะ ถ้วยบะหมี่ ปฏิทิน'
    if 28<=i<=35:props='ที่นั่ง ป้าย ใบเสร็จ บัตรเก่ง'
    asset=f'ADAPT {env} เป็น{place} • MISSING ยอดแดง {props}'
    motion_id=None if m=='—' else m
    if motion_id: assert states[motion_id]!='MISSING'
    actors=cast(i)
    people=[roster[k]+' ADAPT' for k in actors]
    leadActor=people[0].split()[0] if people else None
    voice={15:'บอย',23:'บอย',25:'บอย',27:'เก่ง',39:'บอย'}.get(i,'ผู้เล่า') if text else '—'
    notes='เก่งเสื้อซีดซ้าย บอยขวา ยอดแดงเฉพาะเงินจากคำด่าที่ยังไม่ใช้'
    if i==36:notes='เฉพาะมือบอย ไม่มีตัวเลขหรือเสียงเงินเข้าซ้ำ'
    if 2<=i<=8:notes='สาธิตแยกจากยอดสะสมจริง'
    if i in (17,24):notes+=' • ติ๊ด 8f เงินเข้า 8f ต่อคำ ไม่ใส่ข้อความหยาบ'
    if i==26:notes+=' • เงินสดส่วนตัวไม่ลดยอดแดง'
    if i>=28 and i!=36:notes+=' • แม่บอยมาตรวจ แม่เก่งอยู่ในห้องผ่าตัด ไม่ใช้ริกซ้ำ'
    if i>=38:notes+=' • กล่องใหม่ ไข่สองใบ แบ่งคนละใบ ไม่มีเงินเข้า'
    s=dict(t,id=sid,takeId=t['id'],scene=scene,tc=tc(f)+'–'+tc(end),visual=visual,camera=camera,
           acting=acting,motion=motion_id,motionStatus=states.get(m,'MANUAL'),motionByActor={leadActor:m} if motion_id else {},
           cast=people,storyTime=clock(i),view=place,voiceSource=voice,balanceEndTHB=balance(i),playback=i in (1,36),environmentLayers=layers,environment=env,candidateFiles=files,
           assetNeeds=asset,sfx=sfx,bgm=sound(i),pause=f'หัว {lead}f ท้าย {tail}f' if text else f'งดพากย์ {n}f',
           lead=lead,tail=tail,voiceWindow=window,continuity=notes,transition='ค้างต่อ' if i in (7,24,31,40,41) else 'ตัดดำท้าย' if i==42 else 'คัต',
           renderReady=False,status='HOLD • รอ 00 ตรวจบท ภาพ สิทธิ์และเสียง')
    s['pictureRefs']={1:['S22'],12:['S10'],30:['S20'],36:['S15','S24'],38:['S22']}.get(i,[])
    s['soundRefs']={1:['S22'],24:['S17'],38:['S22']}.get(i,[])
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
assert len(shots)==42 and f==139*24
assert all(a['f1']+1==b['f0'] for a,b in zip(shots,shots[1:]))
assert shots[-1]['voiceWindow'][1]<shots[-1]['syncEvents'][0][0]
assert shots[0]['frames']==shots[21]['frames']==72 and shots[0]['cast']==shots[21]['cast']
for i,count in [(17,1),(24,2)]:
    row=shots[i-1]
    ev=row['syncEvents']
    assert not row['spokenText'] and [e for _,e in ev]==['bleep','credit']*count
    assert all(a+8<=b for (a,_),(b,_) in zip(ev,ev[1:])) and ev[-1][0]+8<=row['f1']+1
assert balance(23)+2000==balance(24)==balance(27)==800000
assert all(balance(i)==0 for i in range(38,43))
assert not any(e=='credit' for x in shots[24:] for _,e in x['syncEvents'])
p=dict(id=code,title=title,version='R2',series='Bank54',gate='HOLD',scriptStatus='PROPOSAL',fps=24,
       frameConvention='zero-based inclusive, tc end exclusive',sourceSHA256=hashlib.sha256(source).hexdigest(),
       originalSHA256=hashlib.sha256((D/'original.json').read_bytes()).hexdigest(),refs=dict(system='dcf9752',bank='91394f7',motion='8cd2269'),
       tts=dict(enabled=False,input='takes',model=model,profileOverrides={},reuseOnly=[],unresolved=[]),
       payment=dict(perWordTHB=1000,afterBoyTHB=[799000,800000],surgeryTHB=800000,finalTHB=0),shots=shots,takes=takes,beats=beats,mixWindows=windows,totalFrames=f)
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
