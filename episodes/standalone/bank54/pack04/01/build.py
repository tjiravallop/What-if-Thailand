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

code = 'BANK54_P04_01'
name = code+'_R2'
title = 'ภาษีคำว่า “ไม่เป็นไร”'
source = (D/'shots.psv').read_bytes()
motion = json.loads(subprocess.check_output(['git','show','8cd2269:creative/library/motion/motions.json'],cwd=root))
states = {m['id']:m['status'] for m in motion['motions']}
roster={'บ':'บาส 13/13A','พ':'พลอย 14/14A','ล':'ลุง 24/24A','ค':'ลูกค้า 01/01A','ข':'คนขับ 21/21A','จ':'เพื่อน 26/26A','ห':'หัวหน้า 24/24A','ส':'คนแซง 02/02A','ช':'คนเดิน 21/21A'}
assert {x.split()[-1] for x in roster.values()} <= set(json.loads((root/'episodes/continuity/pairs.json').read_text()))
original = json.loads((D/'original.json').read_text())
assert [r[0] for r in original['rows']]==list(range(1,27))
roles = {'D':'deadpan','B':'conversational','C':'normal','S':'suspense'}
stages={1:'ทำไมยิ้ม',2:'ด่าลุงเถอะ',10:'เงินหนึ่งแสน',13:'ลองของ',17:'ยิ่งเจ็บยิ่งได้',24:'นัดที่ลืม',29:'ครบรอบห้าปี',32:'วันเกิด',36:'ครบแสน',40:'กลับห้อง',43:'เพื่อเรา',48:'ราคาเดิม'}
def clock(i):
    if i==1:return 'ล่วงหน้าจาก S34'
    return next(text for start,text in [(40,'คืนขอแต่งงาน'),(36,'สัปดาห์ถัดมา'),(32,'เดือนสาม เช้าหลังวันเกิด'),(29,'เดือนสอง คืนครบรอบ'),(24,'เดือนแรก สองทุ่ม'),(20,'วันหยุด'),(17,'สี่ทุ่ม'),(13,'วันถัดมา'),(12,'เย็นก่อนเริ่มเก็บเงิน'),(10,'สามเดือนก่อน'),(2,'ตัวอย่างกฎ') ] if i>=start)
def view(i):
    if 2<=i<=8 or i==20:return 'T38','ร้านตามสั่ง' if i<20 else 'แถวรอหน้าร้านดัง'
    if i in (9,24,27,28):return 'T32','รถบาสจอดข้างทาง' if i!=9 else 'รถตัวอย่าง'
    if 13<=i<=16:return 'T34','ทางเดินสยาม'
    if i in (21,22):return 'T32','ลานจอดรถห้าง'
    if i==39:return 'T38','หน้าร้านแหวน'
    if i in (40,42):return 'T26','โถงและตู้เสื้อผ้าคอนโด'
    if i in (12,25,26,29,30,31,33) or i>=41:return 'T28','โต๊ะกินข้าวคอนโด'
    return 'T46','ออฟฟิศ'
def cast(i):
    return ('บ ลค ลค ลค - คล คล ลค ข บจ บ บพ บช บช บ บ หบ บห - บส บ บ บ บ พ พ บ บ บพ พบ บ บ พ บ บจ หบจ บหจ บ บ บ - บ บ บ - บ - - บ บ - บ'.split()[i-1]).replace('-','')
transfers={8:'ลุง → ลูกค้า',9:'คนปาด → คนขับ 500',15:'คนชน → บาส 0',19:'หัวหน้า → บาส 1,500',20:'คนแซง → บาส 800',23:'เจ้าของรถ → บาส',27:'บาส → พลอย 2,500',31:'บาส → พลอย 400',34:'บาส → พลอย 0',38:'หัวหน้า → บาส ครบเป้าก่อนซื้อแหวน',48:'บาส → พลอย 0'}
def tc(f):
    return f'{f//1440:02}:{f//24%60:02}+{f%24:02}'

def sound(i):
    if i>=40:return 'งดเพลง ได้ยินเสียงห้องกับปลายสาย ไม่เติมช้อนหรือเสียงคนอื่น'
    if i>=24:return 'ลดดนตรีใต้คำพลอย เสียงเงินออกเหมือนเดิมแม้ยอดเป็นศูนย์'
    return 'จังหวะเบาจากเสียงสถานที่ แยกเสียงรับสั้นกับเสียงจ่ายคู่'
shots,takes,beats,windows=[],[],[],[]
f=0
for i,row in enumerate(source.decode().splitlines(),1):
    sec,visual,camera,acting,sfx,m,role,text,direction,events=row.split('|')
    sid=f'S{i:02}'
    if i in stages: scene=stages[i]
    n=int(float(sec)*24)
    end=f+n
    lead=(14 if i==31 else 2) if text else 0
    tail=(14 if i==52 else 4) if text else 0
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
    props='มือถือ แฟ้ม สมุดเงินเก็บ' if env=='T46' else 'รถ ประตู รอยสี' if env=='T32' else 'โต๊ะอาหาร จานคู่ กุญแจฟ้า' if env=='T28' else 'ร้านและภาชนะ' if env=='T38' else 'ตู้เสื้อผ้า ประตู' if env=='T26' else 'ทางเดินและฝูงชน'
    if i>=39:props+=' แหวน กล่อง ดอกไม้'
    asset=f'ADAPT {env} เป็น{place} • MISSING หน้าจอสมมติ '+props
    motion_id=None if m=='—' else m
    if motion_id: assert states[motion_id]!='MISSING'
    actors=cast(i)
    people=[roster[k]+' ADAPT' for k in actors]
    leadActor=people[0].split()[0] if people else None
    voice={4:'ลุง',7:'ลูกค้า',14:'บาส',18:'บาส',22:'บาส',26:'พลอย',28:'บาสคิด',30:'พลอย',33:'พลอย',35:'บาส',37:'บาส',40:'บาส',43:'บาส',44:'บาส',46:'พลอยปลายสาย',47:'พลอยปลายสาย'}.get(i,'ผู้เล่า') if text else '—'
    notes='แสดงยอดแต่ละรายการ แยกทิศด้วยชื่อและลูกศร ไม่ใช้สีอย่างเดียว'
    if 2<=i<=9:notes='สาธิตกติกา ไม่รวมในยอดเงินเก็บของบาส'
    if i==1:notes='ภาพล่วงหน้า ห้ามเห็นยอด ไม่คิดซ้ำ'
    if i in (12,25,26,29,30,31,33) or i>=40:notes='บาสซ้าย พลอยขวา กุญแจฟ้าฝั่งขวา จานและช้อนลดลงแต่ละนัด'
    if i>=40:notes+=' • พลอยไม่อยู่ในห้อง ใช้เสียงปลายสายเท่านั้น ไม่โชว์ยอดคงเหลือ'
    if i==34:notes="จอพ้นภาพเหมือน S01 เผยยอดศูนย์เฉพาะ S35"
    s=dict(t,id=sid,takeId=t['id'],scene=scene,tc=tc(f)+'–'+tc(end),visual=visual,camera=camera,
           acting=acting,motion=motion_id,motionStatus=states.get(m,'MANUAL'),motionByActor={leadActor:m} if motion_id else {},
           cast=people,storyTime=clock(i),view=place,voiceSource=voice,transfer=transfers.get(i,'—'),playback=i==1,environmentLayers=layers,environment=env,candidateFiles=files,
           assetNeeds=asset,sfx=sfx,bgm=sound(i),pause=f'หัว {lead}f ท้าย {tail}f' if text else f'งดพากย์ {n}f',
           lead=lead,tail=tail,voiceWindow=window,continuity=notes,transition='ค้างต่อ' if i in (7,16,30,35,45,47,51) else 'ตัดดำท้าย' if i==52 else 'คัต',
           renderReady=False,status='HOLD • รอ 00 ตรวจบท ภาพ สิทธิ์และเสียง')
    s['pictureRefs']={1:['S34'],25:['S12'],29:['S25'],33:['S29'],41:['S12'],49:['S34'],51:['S41']}.get(i,[])
    s['soundRefs']={1:['S34'],19:['S15'],20:['S15'],23:['S15'],25:['S12'],31:['S27'],34:['S27'],38:['S15'],48:['S27']}.get(i,[])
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
assert len(shots)==52 and f==171*24
assert all(a['f1']+1==b['f0'] for a,b in zip(shots,shots[1:]))
assert shots[-1]['voiceWindow'][1]<shots[-1]['syncEvents'][0][0]
assert all(shots[0][k]==shots[33][k] for k in ('frames','cast','camera','acting','environment'))
assert all('พ' not in cast(i) for i in range(40,53))
assert [i for i in transfers if '→ พลอย' in transfers[i]]==[27,31,34,48]
assert [sum(e=='plate' for _,e in shots[i-1]['syncEvents']) for i in (25,30,33,41)]==[2,1,0,0]
assert not shots[4]['spokenText'] and shots[4]['syncEvents'][0][1]=='bleep'
assert not shots[47]['spokenText'] and [e for _,e in shots[47]['syncEvents']]==['endCall','debit']
assert all(len(s['cast'])==len({c.split()[1] for c in s['cast']}) for s in shots)
p=dict(id=code,title=title,version='R2',series='Bank54',gate='HOLD',scriptStatus='PROPOSAL',fps=24,
       frameConvention='zero-based inclusive, tc end exclusive',sourceSHA256=hashlib.sha256(source).hexdigest(),
       originalSHA256=hashlib.sha256((D/'original.json').read_bytes()).hexdigest(),refs=dict(system='dcf9752',bank='91394f7',motion='8cd2269'),
       tts=dict(enabled=False,input='takes',model=model,profileOverrides={},reuseOnly=[],unresolved=[]),
       savingsGoalTHB=100000,basToPloyTHB=[2500,400,0,0],shots=shots,takes=takes,beats=beats,mixWindows=windows,totalFrames=f)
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
