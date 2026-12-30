"""Build review files locally. No API calls."""
import sys, json, hashlib
from pathlib import Path
D=Path(__file__).resolve().parent
R=D.parents[3]
sys.path.insert(0,str(R/'.agents/skills/wit-production/scripts'))
import tts
src=D/'shots.psv'
pid='ST10_06_V1'
series=dict(voiceSeries='what_if_thailand',fps=24,width=1080,height=1920)
plan=dict(id='ST10_06',title='พนักงานดีเด่น',version='V1',gate='HOLD',scriptStatus='IDEA_APPROVED_SCRIPT_REVIEW',
 source=str(src.relative_to(R)),sourceSHA256=hashlib.sha256(src.read_bytes()).hexdigest(),
 series=series,fps=24,totalFrames=3240,frameConvention='f0,f1 inclusive; tc end exclusive',
 tts=dict(enabled=False,input='takes',model='gemini-3.8-flash-tts',profileOverrides={},reuseOnly=[],unresolved=[],note='Offline review only. Keep silent takes. Do not prepend another signature.'),
 mixWindows=[],proposedEventNames=['disclaimer','titleIn','titleOut','voteReveal','midnight'],
 syncNote='คิวเสียงใช้เฟรมรวมทั้งเรื่อง ลดบรรยากาศใต้คำพากย์ ทวนเสียงยืนยันคู่กับเสียงเก้าอี้เลื่อน',
 shots=[],takes=[],beats=[])
roles={'B':'conversational','C':'suspense','D':'deadpan'}
cast={'A':('เอกบ้าน','01/01A'),'B':('เอกงาน','01/01A'),'H':('หัวหน้า','05/05B'),'C':('เพื่อน','14/C02'),'G':('ฝน','09/09A')}
plan['castExceptions']=[dict(pair='01/01A',roles=['เอกบ้าน','เอกงาน'],shots=['S01','S04','S08','S09'],reason='ร่างแยก แยกเสื้อผ้า ข้อมือและ instance')]
plan['identityEvents']=[dict(time='22:00',event='สิทธิ์หลักไปที่เอกงานหลังได้สามเสียง'),dict(time='22:10',event='เอกงานยืนยันยกเลิกร่างสำรอง'),dict(time='00:00',event='เอกบ้านหายไป')]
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
 lead=3 if talk and i not in [2,3,4,5,25,30,37,38,40] else 0
 tail=(9 if i in [2,5,12,18,22,30,40] else 4) if talk else 0
 budget=frames-lead-tail if talk else 0
 window=[start+lead,end-tail] if talk else None
 names={cast[k][0]:cast[k][1] for k in actors if k!='-'}
 office=i in (13,14,15,16,17,19,20,23,27,28,29)
 env='UI' if i in (24,25,26,37,38) else 'T34' if i==39 else 'OFFICE' if office else 'T26'
 files=[base+env+'/far.png'] if env.startswith('T') else []
 furniture=base+'props_library/EP002_Furniture_Props/'
 if office:files.append(furniture+'furn_office_swivel_chair.png')
 if env=='T26':files.extend([furniture+'furn_gaming_chair.png',furniture+'furn_gaming_desk_dual_monitor.png'])
 assert all((R/f).is_file() for f in files)
 need=[prop,{'T26':'ปรับห้องเอกและมุมจอเกม','OFFICE':'สร้างสำนักงาน มุมพัก และเวทีตามฉาก','T34':'ปรับหน้าอาคารกลางคืน','UI':'วาดหน้าระบบร่างแยกสมมติ'}[env]]
 assert (len(names)!=len(set(names.values())))==(sid in plan['castExceptions'][0]['shots'])
 event={1:'disclaimer',3:'titleIn',5:'titleOut',38:'voteReveal',42:'midnight'}.get(i)
 sync=[[start,event]] if event else []
 pause=f'นำ {lead}f • ท้าย {tail}f' if talk else 'งดพากย์ทั้งช็อต'
 status='HOLD • '+('ตรวจเสียงและภาพ' if talk else 'ตรวจภาพและ SFX')
 cue={6:'ปั้กปฏิเสธ',8:'ยืนยันคู่',10:'เก้าอี้คืนตัว',18:'ล้อครูด',38:'เฉลยสามเสียง',42:'เที่ยงคืน',44:'ล้อครูดแบบ S18'}.get(i,sfx)
 shot=dict(id=sid,scene=scene,visual=visual,tc=tc(start)+'–'+tc(end+1),f0=start,f1=end,frames=frames,
 sourceLine=role+'　'+text if talk else '',role=role if talk else '—',roles=[role] if talk else [],lead=lead,tail=tail,
 camera=cam,motion=None if motion=='–' else motion,acting=acting,sfx=sfx,direction=direction,anchor=f'F{start} {cue}',
 environment=env,assetNeeds=prop,cast=names,candidateFiles=files,requestedAssets=need,renderReady=False,
 spokenText=text,speaker=label,voice=voice,status=status,timingNote='รอวัดเทคจริง' if talk else 'SFX only',
 voiceWindow=window,voiceBudgetFrames=budget,pause=pause,syncEvents=sync,mixNotes=[],
 segments=[dict(role=role,text=text,firstFrame=window[0],lastFrame=window[1])] if talk else [],
 takeIds=[tid],takeId=tid)
 shot['identity']=dict(primary='เอกบ้าน' if i<=30 else 'เอกงาน',reveal=i>=38,home='หายไป' if i>=42 else 'สำรอง' if i>=31 else 'หลัก',work='หลัก' if i>=31 else 'ยังไม่สร้าง' if i==7 else 'หมดรอบ' if i==10 else 'สำรอง')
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
md=['# พนักงานดีเด่น • บทกำกับ V1','ตลกร้ายไซไฟ • 02:15 • ผู้เล่าคนเดียว Charon • รอ 00 ตรวจบทและช็อต','','เอกเสื้อเทาอยู่บ้าน • เอกเสื้อฟ้าไปทำงาน • หัวหน้า เพื่อนร่วมงาน ฝนแฟนเอก • ผู้เล่าถ่ายทอดคำพูดทั้งหมด','']
last=''
for s in shots:
 if last!=s['scene']:
  last=s['scene'];md+=['## '+last,'']
 md+=['**'+s['id']+' · '+s['tc']+'** '+s['visual'],'','> '+s['speaker']+'　'+s['spokenText'] if s['spokenText'] else '*เว้นเสียงพูด*','','กล้อง '+s['camera']+' • '+s['acting']+' • เสียง '+s['sfx']+' • '+s['direction'],'']
(D/'SCRIPT.md').write_text('\n'.join(md))
(D/'voice.txt').write_text('\n\n'.join(t['speech'] for t in takes if t.get('speech'))+'\n')
