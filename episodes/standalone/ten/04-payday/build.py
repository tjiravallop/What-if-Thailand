"""Build review files locally. No API calls."""
import sys, json, hashlib
from pathlib import Path
D=Path(__file__).resolve().parent
R=D.parents[3]
sys.path.insert(0,str(R/'.agents/skills/wit-production/scripts'))
import tts
src=D/'shots.psv'
pid='ST10_04_V1'
series=dict(voiceSeries='what_if_thailand',fps=24,width=1080,height=1920)
plan=dict(id='ST10_04',title='เงินเดือนออกแล้ว',version='V1',gate='HOLD',scriptStatus='IDEA_APPROVED_SCRIPT_REVIEW',
 source=str(src.relative_to(R)),sourceSHA256=hashlib.sha256(src.read_bytes()).hexdigest(),
 series=series,fps=24,totalFrames=3240,frameConvention='f0,f1 inclusive; tc end exclusive',
 tts=dict(enabled=False,input='takes',model='gemini-3.8-flash-tts',profileOverrides={},reuseOnly=[],unresolved=[],note='Offline review only. Keep silent takes. Do not prepend another signature.'),
 mixWindows=[],proposedEventNames=['disclaimer','titleIn','titleOut','twinReveal','promo'],
 syncNote='คิวเสียงใช้เฟรมรวมทั้งเรื่อง ลดบรรยากาศใต้คำพากย์ เสียงเงินเข้ากับโปรใช้ติ๊งเดียวกัน เสียงเงินออกใช้ตุ๊บแห้ง',
 shots=[],takes=[],beats=[])
roles={'B':'conversational','C':'suspense','D':'deadpan'}
cast={'P':('ปอนด์','01/01A'),'F':('เงินเก็บ','01/01A'),'L':('ป้าค่าเช่า','10/10A'),'W':('ค่าน้ำ','09/09A'),'E':('ค่าไฟ','05/05A'),'V':('ค่างวดรถ','07/07A'),'C':('บัตรเครดิต','14/C02'),'I':('ผ่อนสินค้า','21/21A'),'T':('สตรีมมิง','02/02A')}
plan['castExceptions']=[dict(pair='01/01A',roles=['ปอนด์','เงินเก็บ'],shots=['S28','S30'],reason='ตัวตนเดียวกัน สร้างคนละ instance เสื้อกรมใหม่กับเสื้อซีดแยกกัน')]
# One ledger row per confirmed transaction. S35 is a preview only.
ledger=[(1,'เงินเดือน',25000),(8,'ค่าเช่า',-7500),(9,'น้ำ',-200),(10,'ไฟ',-1000),(11,'รถ',-5800),(12,'บัตรเครดิต',-6000),(17,'ผ่อนสินค้า',-3990),(22,'สตรีมมิง',-390),(42,'กระปุกออมเงิน',-120)]
plan['ledger']=[]
balance=0
for idx,item,delta in ledger:
 balance+=delta
 plan['ledger'].append(dict(shot=f'S{idx:02}',item=item,delta=delta,balance=balance))
assert balance==0 and plan['ledger'][-2]['balance']==120 and 99+18*194+399==3990
base='creative/environments/handoff/'
catalog=(R/'creative/pose_rig/p9/scenes/catalog.js').read_text()
pairs=(R/'episodes/S01-story/cast.csv').read_text()
assert all(p in pairs for _,p in cast.values())
def tc(n):
 return f'{n//1440:02}:{n//24%60:02}+{n%24:02}'
start=0
shots=plan['shots'];takes=plan['takes']
for line in src.read_text().splitlines():
 if line.startswith('# '):
  scene=line[2:];continue
 sec,role,actors,visual,cam,motion,acting,sfx,prop,direction,words=line.split('|')
 i=len(shots)+1;sid=f'S{i:02}';tid=pid+'_'+sid
 frames=int(float(sec)*24);end=start+frames-1
 assert motion=='–' or "['"+motion+"'," in catalog or (motion=="walk" and "walk:" in (R/"creative/pose_rig/p9/motion/motion.js").read_text()),motion
 talk=role!='N';assert talk==(words!='-')
 text=words if talk else '';voice='Charon' if talk else None
 label='ผู้เล่า '+role if talk else '—'
 lead=3 if talk and i not in [3,4,16,32,35,44] else 0
 tail=(9 if i in [6,7,15,21,27,33,38,41,44] else 4) if talk else 0
 budget=frames-lead-tail if talk else 0
 window=[start+lead,end-tail] if talk else None
 names={cast[k][0]:cast[k][1] for k in actors if k!='-'}
 ui=i in (1,38,40,42)
 env='UI' if ui else 'T34' if i in (4,44) else 'T26'
 files=[] if ui else [base+env+'/'+x for x in ('scene.json','far.png')]
 assert all((R/f).is_file() for f in files)
 need=[prop,{'T26':'ดัดแปลงห้องกับทางเดินหน้าประตูสีฟ้า','T34':'ดัดแปลงหน้าปากซอย แสงเช้าแห้งและเงาแถวคิว','UI':'วาด UI การเงินและร้านสมมติ'}[env]]
 if 'F' in actors:need.append('ชุดเงินเก็บ เสื้อซีด ถุงผ้า')
 if len(set(names.values()))<len(names):
  assert actors=='PF' and sid in plan['castExceptions'][0]['shots']
 event={1:'disclaimer',3:'titleIn',5:'titleOut',30:'twinReveal',37:'promo'}.get(i)
 sync=[[start,event]] if event else []
 pause=f'นำ {lead}f • ท้าย {tail}f' if talk else 'งดพากย์ทั้งช็อต'
 status='HOLD • '+('ตรวจเสียงและภาพ' if talk else 'ตรวจภาพและ SFX')
 cue={1:'ติ๊งเงินเข้า',22:'ยอดเหลือ 120',28:'ติ่งหูซ้ายคู่',30:'สองปอนด์',35:'รอยืนยัน ยังไม่หัก',37:'ติ๊งเดียวกับ S01',42:'จ่าย 120 เหลือ 0',45:'เปิดชั้นหมูเก่า'}.get(i,sfx)
 shot=dict(id=sid,scene=scene,visual=visual,tc=tc(start)+'–'+tc(end+1),f0=start,f1=end,frames=frames,
 sourceLine=role+'　'+text if talk else '',role=role if talk else '—',roles=[role] if talk else [],lead=lead,tail=tail,
 camera=cam,motion=None if motion=='–' else motion,acting=acting,sfx=sfx,direction=direction,anchor=f'F{start} {cue}',
 environment=env,assetNeeds=prop,cast=names,candidateFiles=files,requestedAssets=need,renderReady=False,
 spokenText=text,speaker=label,voice=voice,status=status,timingNote='รอวัดเทคจริง' if talk else 'SFX only',
 voiceWindow=window,voiceBudgetFrames=budget,pause=pause,syncEvents=sync,mixNotes=[],
 segments=[dict(role=role,text=text,firstFrame=window[0],lastFrame=window[1])] if talk else [],
 takeIds=[tid],takeId=tid)
 shot['balanceTHB']=next(x['balance'] for x in reversed(plan['ledger']) if x['shot']<=sid)
 shot['transaction']=next((x for x in plan['ledger'] if x['shot']==sid),None)
 shots.append(shot)
 plan['beats'].append(dict(id=sid,f0=start,f1=end))
 take=dict(id=tid,shotIds=[sid],role=shot['role'],speaker=label,spokenText=text,f0=start,f1=end,frames=frames,delay=lead,
 voiceBudgetFrames=budget,direction=direction,syncEvents=sync,cache='งดพากย์')
 if talk:
  take.update(character='NARRATOR',voice=voice,emotion=roles[role],speech=text)
  plan['mixWindows'].append(window)
 takes.append(take);start=end+1
assert start==3240 and len(shots)==45
profiles=tts.load_profiles(series_cfg=series,episode_dir=D)
cues=tts.extract_cues(D,plan,series,takes,profiles)
byid={c['id']:c for c in cues}
for t in takes:
 if not t.get('speech'):continue
 c=byid[t['id']]
 assert c['voice']=='Charon' and c['shot_start']==t['f0'] and c['speech_text']
 wav,_=tts._cache_paths(tts.default_cache_dir(),c['cache_key'])
 t.update(cacheKey=c['cache_key'],normalizedPreview=c['speech_text'],cache='ตรวจไฟล์เดิม' if wav.is_file() or c['manual_src'] else 'ไม่พบในเครื่อง • ตรวจ VM')
assert len(cues)==sum(bool(t.get('speech')) for t in takes)
print(len(shots),start,len(cues),'speech',sum(t['cache']=='ตรวจไฟล์เดิม' for t in takes),'local candidates')
(D/(pid+'.json')).write_text(json.dumps(plan,ensure_ascii=False,indent=2)+'\n')
md=['# เงินเดือนออกแล้ว • บทกำกับ V1','ตลกร้ายเสียดสี • 02:15 • ผู้เล่าคนเดียว Charon • รอ 00 ตรวจบทและช็อต','','ปอนด์ พนักงานเงินเดือน • เจ้าหนี้แต่ละรายมีร่างเป็นคน • เงินเก็บใช้หน้าเดียวกับปอนด์ แต่เสื้อเก่ากว่า','']
last=''
for s in shots:
 if last!=s['scene']:
  last=s['scene'];md+=['## '+last,'']
 md+=['**'+s['id']+' · '+s['tc']+'** '+s['visual'],'','> '+s['speaker']+'　'+s['spokenText'] if s['spokenText'] else '*เว้นเสียงพูด*','','กล้อง '+s['camera']+' • '+s['acting']+' • เสียง '+s['sfx']+' • '+s['direction'],'']
(D/'SCRIPT.md').write_text('\n'.join(md))
(D/'voice.txt').write_text('\n\n'.join(t['speech'] for t in takes if t.get('speech'))+'\n')
