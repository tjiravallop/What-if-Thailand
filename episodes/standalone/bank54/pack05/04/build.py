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

code = 'BANK54_P05_04'
name = code+'_R2'
title = 'เสียงเหรียญของแม่'
source = (D/'shots.psv').read_bytes()
motion = json.loads(subprocess.check_output(['git','show','8cd2269:creative/library/motion/motions.json'],cwd=root))
states = {m['id']:m['status'] for m in motion['motions']}
roster={'ก':'ก้อง 13/13A','ม':'แม่ 27/27A','ป':'ป้าข้างบ้าน 14/14A','ช':'ช่างไม้ 22/22A','พ':'เพื่อน 02/02A'}
assert {x.split()[-1] for x in roster.values()} <= set(json.loads((root/'episodes/continuity/pairs.json').read_text()))
original = json.loads((D/'original.json').read_text())
assert [r[0] for r in original['rows']]==list(range(1,22))
roles = {'D':'deadpan','B':'conversational','C':'normal','S':'suspense'}
stages={1:'สองเรื่อง สองที',4:'เสียงที่คนฟังได้ยิน',7:'สายจากบ้าน',10:'ปีใหม่',14:'ป้าข้างบ้าน',19:'รั้วหลังบ้าน',22:'เสียงในทีวี',29:'มีอะไรปิดบังไหม',32:'เช้าวันเสาร์',37:'หลังผ้าใบ',41:'กล้องที่เสีย',46:'รอฟัง',48:'เชยไหมลูก',53:'อีกสักครั้ง'}
def clock(i):
    return next(v for k,v in [(38,'สายวันเสาร์ในร้าน'),(33,'สายวันเสาร์หน้าบ้าน'),(32,'ตีห้าวันเสาร์'),(22,'สัปดาห์ถัดมา ก่อนวันเสาร์'),(19,'คืนที่ป้าโทรมา'),(14,'ปัจจุบัน ป้าโทรหา'),(10,'ปีใหม่เกือบสองปีก่อน'),(7,'หลายเดือนในกรุงเทพฯ'),(1,'ตัวอย่างกฎ')] if i>=k)
def view(i):
    if i<=2:return 'T26','ห้องเพื่อน'
    if i<=6:return 'T34','หน้าร้านในเมือง'
    if i in (7,9,14,18):return 'T27','ออฟฟิศก้อง'
    if i in (8,23,24,28,30):return 'T28','บ้านแม่'
    if i==32:return 'T32','รถก้องยามเช้า'
    if 19<=i<=31:return 'T26','ห้องก้อง'
    if i>=37:return 'T29','โรงรถปรับเป็นร้านกาแฟ'
    return 'T34','ลานโรงรถเดิม' if i<=13 else 'หน้าบ้านต่างจังหวัด'
def cast(i):
    return 'พ พ ก ก ก ก ก ม ก กม กม กม ม ก ปช มช ป ก ก มก ก ก ม มก ก ก ก มก ก ม ก ก ก ก ก ก ก ช - ม ม มก ม ม ม ก ก ม กม กม มก มก กมช กม'.split()[i-1].replace('-','')
def state(i):
    return next(v for k,v in [(54,'สองมือคนละมุม ป้ายตรงท้ายภาพ'),(49,'ฝุ่นขาวจากเสื้อแม่ติดก้อง ป้ายยังเอียง'),(46,'งดเหรียญระหว่างคำจริงและคำถาม'),(41,'มือถือแม่เครื่องเดิม เสื้อแม่เปื้อนขาว ป้ายเอียง'),(38,'แนวเคาน์เตอร์ตามภาพปีใหม่ ห้ามอ่านป้ายก่อน S40'),(33,'รั้วหลังผุ โรงรถหน้า ผ้าใบปิดก่อน S37'),(32,'ก้องเดินทางคนเดียว'),(19,'ก้องถือมือถือซ้าย แม่ใช้เครื่องเดิม เสียงเหรียญอยู่ฝั่งก้อง'),(14,'ป้าพูดสิ่งที่เชื่อ ซ่อนอาชีพชาย ไม่ตีเหรียญ'),(10,'ย้อนไปปีใหม่ เสาซ้ายบิ่น ยังไม่มีผ้าใบ'),(7,'เงินโอนเดือนละแปดพัน'),(1,'เพื่อนโกหกสองเรื่อง ก้องเป็นผู้ได้ยิน ไม่มีเหรียญจริง') ] if i>=k)
def tc(f):
    return f'{f//1440:02}:{f//24%60:02}+{f%24:02}'

def sound(i):
    return 'งดเพลงและเสียงโลหะอื่น เปิดที่ให้เสียงเหรียญและช่วงรอฟัง'
coins={1:49,2:41,20:56,24:51,26:41,28:82,31:57,51:0}
shots,takes,beats,windows=[],[],[],[]
f=0
for i,row in enumerate(source.decode().splitlines(),1):
    sec,visual,camera,acting,sfx,m,role,text,direction,events=row.split('|')
    sid=f'S{i:02}'
    if i in stages: scene=stages[i]
    n=int(float(sec)*24)
    end=f+n
    lead=(42 if i==40 else 2) if text else 0
    tail=(n-coins[i] if i in coins else 4) if text else 0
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
    props={'T26':'โทรศัพท์ ผ้านวม แผนที่' if i<=2 else 'จอคุยสาย ช้อน กุญแจ โซฟา','T28':'ทีวี ปฏิทิน โทรศัพท์แม่','T27':'โต๊ะ จอโอนเงินจำลอง','T32':'ถนนเช้ามืด','T29':'โรงรถ เสาบิ่น เคาน์เตอร์ เครื่องชง ป้ายลายมือ มือถือแม่ สีขาว สมุด ใบเสร็จ','T34':'ร้านและกราฟิกเสียง' if i<=6 else 'โรงรถ เสาบิ่น รั้วสนิม ผ้าใบ กล่อง'}[env]
    if i in coins:props+=' เสียงเหรียญเดียวกัน'
    asset=f'ADAPT {env} เป็น{place} • MISSING '+props
    motion_id=None if m=='—' else m
    if motion_id: assert states[motion_id]!='MISSING'
    actors=cast(i)
    people=[roster[k]+' ADAPT' for k in actors]
    leadActor=people[0].split()[0] if people else None
    voice=next((who for who,ids in [('เพื่อน',(1,2)),('ก้อง',(11,12,19,25,27,29,50)),('แม่',(20,24,26,28,31,42,43,44,45,48,52)),('ป้าข้างบ้าน',(15,16,17)),('ช่างไม้',(23,))] if i in ids),'ผู้เล่า') if text else '—'
    notes=state(i)
    if i in coins:notes+=' • เหรียญที่หู'+('แม่' if i==51 else 'ก้อง')+' ซิงก์ท้ายคำจริงเมื่อได้เสียง'
    s=dict(t,id=sid,takeId=t['id'],scene=scene,tc=tc(f)+'–'+tc(end),visual=visual,camera=camera,
           acting=acting,motion=motion_id,motionStatus=states.get(m,'MANUAL'),motionByActor={leadActor:m} if motion_id else {},
           cast=people,storyTime=clock(i),view=place,voiceSource=voice,continuityNote=state(i),playback=10<=i<=13,environmentLayers=layers,environment=env,candidateFiles=files,
           assetNeeds=asset,sfx=sfx,bgm=sound(i),pause=f'หัว {lead}f ท้าย {tail}f' if text else f'งดพากย์ {n}f',
           lead=lead,tail=tail,voiceWindow=window,continuity=notes,transition='ค้างต่อ' if i in (10,11,29,39,45,49,50) else 'ตัดดำท้าย' if i==54 else 'คัต',
           renderReady=False,status='HOLD • รอ 00 ตรวจบท ภาพ สิทธิ์และเสียง')
    s['pictureRefs']={35:['S10','S16'],39:['S12'],41:['S26'],43:['S09'],46:['S04'],54:['S40']}.get(i,[])
    s['soundRefs']=['S01'] if i in coins and i!=1 else ['S16'] if i==35 else []
    s['coinListener']=('แม่' if i==51 else 'ก้อง') if i in coins else None
    s['manualAction']={12:'ลากแนวเคาน์เตอร์',37:'เปิดมุมผ้า',49:'กอดและถ่ายฝุ่นเสื้อ',52:'แตะต้นแขน',54:'สองมือหมุนป้ายตรง'}.get(i)
    if i in (20,24,28):
        cut=ev[0][0]
        s['environmentLayers']=['T28','T26']
        s['environment']='T28'
        s['view']='บ้านแม่ → ห้องก้อง'
        s['candidateFiles']=[f'creative/environments/handoff/{k}/scene.json' for k in s['environmentLayers']]
        s['assetNeeds']='ADAPT T28 → T26 • MISSING ทีวี ปฏิทิน มือถือสองเครื่อง โซฟา เสียงเหรียญ'
        s['cuts']=[dict(f0=f,f1=cut-1,actor='แม่',environment='T28'),dict(f0=cut,f1=end-1,actor='ก้อง',environment='T26')]
    if i in coins:s['soundSync']='วางเหรียญหลังหางพยางค์จริง ตรวจคำว่าลูกและป้า เลื่อนตามเทกโดยคงผู้ฟังเดิม'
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
assert len(shots)==54 and f==180*24
assert all(a['f1']+1==b['f0'] for a,b in zip(shots,shots[1:]))
events={label:k for x in shots for k,label in x['syncEvents']}
assert [x['coinListener'] for x in shots if x['coinListener']]==['ก้อง']*7+['แม่']
hits=[(i,k,label) for i,x in enumerate(shots,1) for k,label in x['syncEvents'] if label.startswith('coin')]
assert [(i,k-shots[i-1]['f0']) for i,k,_ in hits]==list(coins.items())
for number,(i,k,label) in enumerate(hits,1):
    assert label==f'coin{number}'
    assert not any(a<=k<=b for a,b in windows)
    assert 0<k-shots[49 if i==51 else i-1]['voiceWindow'][1]<=5
assert events['pull']<events['sign']<events['listen']<events['hug']<events['coin8']<events['smile']<events['straight']
assert not shots[45]['spokenText'] and shots[45]['frames']==72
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
