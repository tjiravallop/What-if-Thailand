"""Build review files locally. No API calls."""
import sys, json, hashlib
from pathlib import Path
D=Path(__file__).resolve().parent
R=D.parents[3]
sys.path.insert(0,str(R/'.agents/skills/wit-production/scripts'))
import tts
src=D/'shots.psv'
pid='ST10_10_V1'
series=dict(voiceSeries='what_if_thailand',fps=24,width=1080,height=1920)
plan=dict(id='ST10_10',title='วันนี้ลูกจะกลับบ้านไหม',version='V1',gate='HOLD',scriptStatus='IDEA_APPROVED_SCRIPT_REVIEW',
 source=str(src.relative_to(R)),sourceSHA256=hashlib.sha256(src.read_bytes()).hexdigest(),
 series=series,fps=24,totalFrames=3240,frameConvention='f0,f1 inclusive; tc end exclusive',
 tts=dict(enabled=False,input='takes',model='gemini-3.8-flash-tts',profileOverrides={},reuseOnly=[],unresolved=[],note='Offline review only. Keep silent takes. Do not prepend another signature.'),
 mixWindows=[],proposedEventNames=['disclaimer','titleIn','titleOut','potCall','demolitionReveal','lastCall','potReturn','motherVoice','potHit','hangUp','cutBlack'],
 syncNote='คิวเสียงใช้เฟรมรวมทั้งเรื่อง ลดบรรยากาศใต้คำพากย์ ใช้เสียงเคาะชุดเดียวกัน S17 S19 S39 ตัดดำโดยสายยังเปิด',
 shots=[],takes=[],beats=[])
roles={'B':'conversational','C':'suspense','D':'deadpan'}
cast={'T':('ตั้ม','02/02A'),'M':('แม่','27/27A'),'A':('ป้าข้างบ้าน','10/10A')}
plan['phoneRule']=dict(hour='18:00',sameTakes=[['S01','S15','S37'],['S02','S16']],pot=['S17','S19','S39'],motherVoice='S40',finalCall='open through cut')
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
 lead=3 if talk and i not in [1,2,3,4,15,16,37,38] else 0
 tail=(9 if i in [2,11,16,23,32,38,40,44] else 4) if talk else 0
 if i in (2,16):tail=frames-24
 budget=frames-lead-tail if talk else 0
 window=[start+lead,end-tail] if talk else None
 names={cast[k][0]:cast[k][1] for k in actors if k!='-'}
 memory=i in (19,20,21,22,41)
 env='T28' if memory else 'T26' if i<=25 else 'T19' if i==26 else 'T31' if i==27 else 'T32' if i==28 else None
 files=[base+env+'/far.png'] if env else []
 location='ครัวในความทรงจำ' if memory else 'ห้องเช่า' if i<=25 else 'ถนนออกเมือง' if i==26 else 'รถจอดข้างทาง' if i==27 else 'รถเข้าซอย' if i==28 else 'ที่ดินบ้านเลขที่ 18'
 need=[prop,('ดัดแปลง '+env if env else 'MISSING วาดฉากใหม่')+' • '+location]
 assert all((R/f).is_file() for f in files)
 assert len(names)==len(set(names.values()))
 event={1:'disclaimer',3:'titleIn',5:'titleOut',17:'potCall',32:'demolitionReveal',37:'lastCall',39:'potReturn',40:'motherVoice'}.get(i)
 sync=[[start,event]] if event else []
 if i==2:sync.append([start+24,'hangUp'])
 if i==45:sync.append([end+1,"cutBlack"])
 pause=f'นำ {lead}f • ท้าย {tail}f' if talk else 'งดพากย์ทั้งช็อต'
 status='HOLD • '+('ตรวจเสียงและภาพ' if talk else 'ตรวจภาพและ SFX')
 cue={17:'เคาะผ่านสาย',19:'เคาะในครัว',39:'เคาะผ่านสาย',40:'เสียงแม่',45:'ไม่วางสาย'}.get(i,sfx)
 shot=dict(id=sid,scene=scene,visual=visual,tc=tc(start)+'–'+tc(end+1),f0=start,f1=end,frames=frames,
 sourceLine=role+'　'+text if talk else '',role=role if talk else '—',roles=[role] if talk else [],lead=lead,tail=tail,
 camera=cam,motion=None if motion=='–' else motion,acting=acting,sfx=sfx,direction=direction,anchor=f'F{start} {cue}',
 environment=env or 'MISSING',assetNeeds=prop,cast=names,candidateFiles=files,requestedAssets=need,renderReady=False,
 spokenText=text,speaker=label,voice=voice,status=status,timingNote='รอวัดเทคจริง' if talk else 'SFX only',
 voiceWindow=window,voiceBudgetFrames=budget,pause=pause,syncEvents=sync,mixNotes=[],
 segments=[dict(role=role,text=text,firstFrame=window[0],lastFrame=window[1])] if talk else [],
 takeIds=[tid],takeId=tid)
 day=next(t for k,t in [(25,'เสาร์'),(13,'ศุกร์'),(10,'พฤหัส'),(9,'พุธ'),(8,'อังคาร'),(7,'จันทร์'),(1,'ก่อนสัปดาห์นี้')] if i>=k)
 callStart=shots[36]['f0'] if i>37 else start if i==37 else shots[14]['f0'] if 16<=i<=24 else start if i==15 else None
 elapsed=(start-callStart)//24 if callStart is not None else None
 state='สายเข้า' if i in (14,36) else 'วางที่ 4 วิ' if i in (2,8,9,10) else 'ตัดสาย' if i==24 else 'เปิดสาย' if elapsed is not None or i in (1,7) else '—'
 shot['phone']=dict(day=day,location=location,flashback=memory,state=state,elapsedSec=elapsed,motherHeard=i>=40)
 if i in (1,15,37):shot['mixNotes']=['เสียงกลางเทคเดียว กรองแบนด์โทรศัพท์']
 if i==40:shot['mixNotes']=['เสียงแม่จากสาย เบาและใกล้ ไม่ใช้โทนระบบ']
 if i in (17,19,39):
  for offset in [3,14,43]:sync.append([start+offset,'potHit'])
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
assert takes[0]['cacheKey']==takes[14]['cacheKey']==takes[36]['cacheKey']
assert takes[1]['cacheKey']==takes[15]['cacheKey']
assert shots[16]['phone']['elapsedSec']==shots[38]['phone']['elapsedSec']==6
assert shots[-1]['phone']['elapsedSec']==24
assert len(cues)==sum(bool(t.get('speech')) for t in takes)
print(len(shots),start,len(cues),'speech',sum(t['cache']=='ตรวจไฟล์เดิม' for t in takes),'local candidates')
(D/(pid+'.json')).write_text(json.dumps(plan,ensure_ascii=False,indent=2)+'\n')
md=['# วันนี้ลูกจะกลับบ้านไหม • บทกำกับ V1','ลึกลับอบอุ่น • 02:15 • ผู้เล่าคนเดียว Charon • รอ 00 ตรวจบทและช็อต','','ตั้ม • แม่ • ป้าข้างบ้าน • เสียงกลางของบ้าน • ผู้เล่าถ่ายทอดคำพูดทั้งหมด','']
last=''
for s in shots:
 if last!=s['scene']:
  last=s['scene'];md+=['## '+last,'']
 md+=['**'+s['id']+' · '+s['tc']+'** '+s['visual'],'','> '+s['speaker']+'　'+s['spokenText'] if s['spokenText'] else '*เว้นเสียงพูด*','','กล้อง '+s['camera']+' • '+s['acting']+' • เสียง '+s['sfx']+' • '+s['direction'],'']
(D/'SCRIPT.md').write_text('\n'.join(md))
(D/'voice.txt').write_text('\n\n'.join(t['speech'] for t in takes if t.get('speech'))+'\n')
