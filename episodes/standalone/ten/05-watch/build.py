"""Build review files locally. No API calls."""
import sys, json, hashlib
from pathlib import Path
D=Path(__file__).resolve().parent
R=D.parents[3]
sys.path.insert(0,str(R/'.agents/skills/wit-production/scripts'))
import tts
src=D/'shots.psv'
pid='ST10_05_V1'
series=dict(voiceSeries='what_if_thailand',fps=24,width=1080,height=1920)
plan=dict(id='ST10_05',title='อย่าหันไปมอง',version='V1',gate='HOLD',scriptStatus='IDEA_APPROVED_SCRIPT_REVIEW',
 source=str(src.relative_to(R)),sourceSHA256=hashlib.sha256(src.read_bytes()).hexdigest(),
 series=series,fps=24,totalFrames=3240,frameConvention='f0,f1 inclusive; tc end exclusive',
 tts=dict(enabled=False,input='takes',model='gemini-3.8-flash-tts',profileOverrides={},reuseOnly=[],unresolved=[],note='Offline review only. Keep silent takes. Do not prepend another signature.'),
 mixWindows=[],proposedEventNames=['disclaimer','titleIn','titleOut','lensReveal','liveReveal'],
 syncNote='คิวเสียงใช้เฟรมรวมทั้งเรื่อง ลดบรรยากาศใต้คำพากย์ ติ๊กเมื่อยอดเปลี่ยนตามคิว ปล่อยภาพเล่าหลัง S40',
 shots=[],takes=[],beats=[])
roles={'B':'conversational','C':'suspense','D':'deadpan'}
cast={'M':('เมย์','09/09A'),'A':('ชายเสื้อเทา','01/01A'),'B':('ผู้โดยสารเสื้อฟ้า','W16/T16'),'C':('ผู้โดยสารเสื้อครีม','14/C02'),'D':('เพื่อนบ้าน','27/27A')}
# Changes occur at the first frame of each shot, except for the two mid-shot cuts.
changes={1:37,2:0,3:0,6:3,8:1,11:0,12:1,13:0,18:1,22:5,26:37,30:37,31:0,38:1284}
plan['gazeEvents']=[]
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
 lead=3 if talk and i not in [3,4,16,32,36,38] else 0
 tail=(9 if i in [9,11,19,22,25,28,31,35,40] else 4) if talk else 0
 budget=frames-lead-tail if talk else 0
 window=[start+lead,end-tail] if talk else None
 names={cast[k][0]:cast[k][1] for k in actors if k!='-'}
 env='T17' if 3<=i<=11 else 'LIFT' if i in (12,13) else 'MONITOR' if i>=43 else 'T27'
 files=[base+env+'/'+x for x in ('scene.json','far.png')] if env.startswith('T') else []
 assert all((R/f).is_file() for f in files)
 need=[prop,{'T17':'ปรับรถไฟฟ้ากลางคืน','T27':'ดัดแปลงคอนโดเมย์ ตู้ขวา ชั้นตรงข้าม ม่านท้ายห้อง','LIFT':'สร้างลิฟต์และทางเดินใหม่','MONITOR':'จอคอมกับหน้าถ่ายทอดสมมติ ใช้ภาพมุมชั้นเดิม'}[env]]
 if i in changes:count=changes[i]
 before=count
 if i in (27,45):count=0 if i==27 else 1285
 view='liveUI' if i>=43 else 'shelf' if i in (15,21,37,42) else 'insert' if i in (16,39,40,41) else 'perception'
 events=[]
 if i in changes or i in (27,45):
  events=[dict(frame=start+{27:36,45:12}.get(i,0),value=count)]
  plan['gazeEvents'].extend(events)
 event={1:'disclaimer',3:'titleIn',5:'titleOut',41:'lensReveal',43:'liveReveal'}.get(i)
 sync=[[start,event]] if event else []
 pause=f'นำ {lead}f • ท้าย {tail}f' if talk else 'งดพากย์ทั้งช็อต'
 status='HOLD • '+('ตรวจเสียงและภาพ' if talk else 'ตรวจภาพและ SFX')
 cue={1:'เห็น 37',2:'หลบมิด',15:'มุมชั้นครั้งแรก',27:'ซ้ำภาพเปิด',37:'มุมชั้นครั้งที่สาม',41:'เห็นเลนส์',43:'เผยขอบจอ',44:'ข้อความ',45:'จอดำท้าย 24f'}.get(i,sfx)
 shot=dict(id=sid,scene=scene,visual=visual,tc=tc(start)+'–'+tc(end+1),f0=start,f1=end,frames=frames,
 sourceLine=role+'　'+text if talk else '',role=role if talk else '—',roles=[role] if talk else [],lead=lead,tail=tail,
 camera=cam,motion=None if motion=='–' else motion,acting=acting,sfx=sfx,direction=direction,anchor=f'F{start} {cue}',
 environment=env,assetNeeds=prop,cast=names,candidateFiles=files,requestedAssets=need,renderReady=False,
 spokenText=text,speaker=label,voice=voice,status=status,timingNote='รอวัดเทคจริง' if talk else 'SFX only',
 voiceWindow=window,voiceBudgetFrames=budget,pause=pause,syncEvents=sync,mixNotes=[],
 segments=[dict(role=role,text=text,firstFrame=window[0],lastFrame=window[1])] if talk else [],
 takeIds=[tid],takeId=tid)
 shot['gaze']=dict(layer=view,first=before,last=count,changes=events,displayUntil=end-24 if i==45 else end)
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
md=['# อย่าหันไปมอง • บทกำกับ V1','ระทึกขวัญ • 02:15 • ผู้เล่าคนเดียว Charon • รอ 00 ตรวจบทและช็อต','','เมย์ พนักงานออฟฟิศวัยทำงานที่เพิ่งย้ายเข้าคอนโด • ผู้โดยสารสามคนและเพื่อนบ้าน • เสียงพูดทั้งหมดผ่านผู้เล่า','']
last=''
for s in shots:
 if last!=s['scene']:
  last=s['scene'];md+=['## '+last,'']
 md+=['**'+s['id']+' · '+s['tc']+'** '+s['visual'],'','> '+s['speaker']+'　'+s['spokenText'] if s['spokenText'] else '*เว้นเสียงพูด*','','กล้อง '+s['camera']+' • '+s['acting']+' • เสียง '+s['sfx']+' • '+s['direction'],'']
(D/'SCRIPT.md').write_text('\n'.join(md))
(D/'voice.txt').write_text('\n\n'.join(t['speech'] for t in takes if t.get('speech'))+'\n')
