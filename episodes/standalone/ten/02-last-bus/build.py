"""Build review files locally. No API calls."""
import sys, json, hashlib
from pathlib import Path
D=Path(__file__).resolve().parent
R=D.parents[3]
sys.path.insert(0,str(R/'.agents/skills/wit-production/scripts'))
import tts
src=D/'shots.psv'
pid='ST10_02_V1'
series=dict(voiceSeries='what_if_thailand',fps=24,width=1080,height=1920)
plan=dict(id='ST10_02',title='ผู้โดยสารคนสุดท้าย',version='V1',gate='HOLD',scriptStatus='IDEA_APPROVED_SCRIPT_REVIEW',
 source=str(src.relative_to(R)),sourceSHA256=hashlib.sha256(src.read_bytes()).hexdigest(),
 series=series,fps=24,totalFrames=3240,frameConvention='f0,f1 inclusive; tc end exclusive',
 tts=dict(enabled=False,input='takes',model='gemini-3.8-flash-tts',profileOverrides={},reuseOnly=[],unresolved=[],note='Offline review only. Keep silent takes. Do not prepend another signature.'),
 mixWindows=[],proposedEventNames=['disclaimer','titleIn','titleOut','mirrorLabel','emptyBusBell'],
 syncNote='คิวเสียงใช้เฟรมรวมทั้งเรื่อง ลดบรรยากาศใต้คำพากย์ ให้เสียงกริ่งกับเสียงแตรนำภาพตามคิว',
 shots=[],takes=[],beats=[])
roles={'B':'conversational','C':'suspense','D':'deadpan'}
cast={'D':('ลุงชาญ','02/02B'),'P':('พี่เสื้อครีม','01/C01'),'A':('ป้าร่มเหลือง','27/27A'),'W':('สาวกระเป๋าแดง','09/09A'),'R':('ชายเสื้อฝน','21/21A')}
base='creative/environments/handoff/'
bus=base+'b01/vehicles_v02/B06_public_transport/props/bus_cream_red.png'
bridge=base+'b01/revision3/r2/T12/props/bridge_rail.png'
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
 lead=3 if talk and i not in [3,4,39,42] else 0
 tail=(9 if i in [7,8,16,17,22,31,39,42] else 4) if talk else 0
 budget=frames-lead-tail if talk else 0
 window=[start+lead,end-tail] if talk else None
 names={cast[k][0]:cast[k][1] for k in actors if k!='-'}
 exterior=i in (11,25,35,36,37,38,39,40,42,43,44)
 env='BLACK' if i==45 else 'T34' if i==11 else 'T19' if exterior else 'BUS_INTERIOR'
 files=[] if i==45 else [bus]
 if exterior:files+=[base+env+'/far.png']
 if exterior and i!=11:files.append(bridge)
 if i in (25,35,36,44):files.append(base+'props_library/T19_HighAngle_Side/t19_side_bus_bmta_cream_red.png')
 if i in (42,43):files.append(base+'props_library/T19_HighAngle_Front/t19_front_bus_bmta_cream_red.png')
 assert all((R/f).exists() for f in files)
 need=[] if i==45 else [prop,{'T34':'ดัดแปลงป้ายรับคนกลางฝน','T19':'วาดลานลาด เชิงสะพาน กระจกโค้ง ศาลาและราวกลางคืน','BUS_INTERIOR':'สร้างภายในรถครีมแดงและกระจกยาว'}[env]]
 if 'R' in actors:need.append('ชุดคลุมฝนดำมีฮู้ด')
 event={1:'disclaimer',3:'titleIn',5:'titleOut',40:'mirrorLabel',41:'emptyBusBell'}.get(i)
 sync=[[start+(8 if i==41 else 0),event]] if event else []
 pause=f'นำ {lead}f • ท้าย {tail}f' if talk else 'งดพากย์ทั้งช็อต'
 status='HOLD • '+('ตรวจเสียงและภาพ' if talk else 'ตรวจภาพและ SFX')
 cue={9:'ป้ายแรกดับ',20:'ข้อความสะพาน',40:'อ่านเหนือลุง',45:'ดำสนิท'}.get(i,sfx)
 if i in (1,41):cue='กริ่งที่ F'+str(start+8)
 shot=dict(id=sid,scene=scene,visual=visual,tc=tc(start)+'–'+tc(end+1),f0=start,f1=end,frames=frames,
 sourceLine=role+'　'+text if talk else '',role=role if talk else '—',roles=[role] if talk else [],lead=lead,tail=tail,
 camera=cam,motion=None if motion=='–' else motion,acting=acting,sfx=sfx,direction=direction,anchor=f'F{start+8 if i in (1,41) else start} {sfx if i in (1,41) else cue}',
 environment=env,assetNeeds=prop,cast=names,candidateFiles=files,requestedAssets=need,renderReady=False,
 spokenText=text,speaker=label,voice=voice,status=status,timingNote='รอวัดเทคจริง' if talk else 'SFX only',
 voiceWindow=window,voiceBudgetFrames=budget,pause=pause,syncEvents=sync,mixNotes=[],
 segments=[dict(role=role,text=text,firstFrame=window[0],lastFrame=window[1])] if talk else [],
 takeIds=[tid],takeId=tid)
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
md=['# ผู้โดยสารคนสุดท้าย • บทกำกับ V1','ลึกลับระทึกขวัญ • 02:15 • ผู้เล่าคนเดียว Charon • รอ 00 ตรวจบทและช็อต','','ลุงชาญขับรถเที่ยวสุดท้าย • พี่เสื้อครีมลงตลาด • ป้าร่มเหลืองลงวัด • สาวกระเป๋าแดงลงอู่ • ชายเสื้อฝนดำไม่มีป้าย','']
last=''
for s in shots:
 if last!=s['scene']:
  last=s['scene'];md+=['## '+last,'']
 md+=['**'+s['id']+' · '+s['tc']+'** '+s['visual'],'','> '+s['speaker']+'　'+s['spokenText'] if s['spokenText'] else '*เว้นเสียงพูด*','','กล้อง '+s['camera']+' • '+s['acting']+' • เสียง '+s['sfx']+' • '+s['direction'],'']
(D/'SCRIPT.md').write_text('\n'.join(md))
(D/'voice.txt').write_text('\n\n'.join(t['speech'] for t in takes if t.get('speech'))+'\n')
