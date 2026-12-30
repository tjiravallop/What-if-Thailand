"""Build review files locally. No API calls."""
import sys, json, hashlib
from pathlib import Path
D=Path(__file__).resolve().parent
R=D.parents[3]
sys.path.insert(0,str(R/'.agents/skills/wit-production/scripts'))
import tts
src=D/'shots.psv'
pid='ST10_07_V1'
series=dict(voiceSeries='what_if_thailand',fps=24,width=1080,height=1920)
plan=dict(id='ST10_07',title='ห้านาทีก่อนตาย',version='V1',gate='HOLD',scriptStatus='IDEA_APPROVED_SCRIPT_REVIEW',
 source=str(src.relative_to(R)),sourceSHA256=hashlib.sha256(src.read_bytes()).hexdigest(),
 series=series,fps=24,totalFrames=3240,frameConvention='f0,f1 inclusive; tc end exclusive',
 tts=dict(enabled=False,input='takes',model='gemini-3.8-flash-tts',profileOverrides={},reuseOnly=[],unresolved=[],note='Offline review only. Keep silent takes. Do not prepend another signature.'),
 mixWindows=[],proposedEventNames=['disclaimer','titleIn','titleOut','shopOut','gateIn','cutBlack'],
 syncNote='คิวเสียงใช้เฟรมรวมทั้งเรื่อง ลดบรรยากาศใต้คำพากย์ ใช้เสียงเตือนเดียวกันที่ร้านและป้อม',
 shots=[],takes=[],beats=[])
roles={'B':'conversational','C':'suspense','D':'deadpan'}
cast={'T':('ต้น','02/02A'),'P':('ป้า','10/10A'),'W':('พี่วิน','07/07A'),'G':('ลุงยาม','05/05A')}
plan['alertRule']=dict(event=17,radiusM=100,shopPhonesM=0,guardPhoneM=220,ownerIncluded=True,initialSeconds=300,clock='shot start, live even over flashbacks; cut at exclusive end')
positions=[0]*18+[83,87,92,96,100,101,108,110,110,115,120,124,201,206,211,216]+[220]*11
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
 lead=3 if talk and i not in [1,2,3,4,25,32,41] else 0
 tail=(9 if i in [6,8,12,23,30,39,44] else 4) if talk else 0
 budget=frames-lead-tail if talk else 0
 window=[start+lead,end-tail] if talk else None
 names={cast[k][0]:cast[k][1] for k in actors if k!='-'}
 env='T34'
 files=[base+env+'/'+layer+'.png' for layer in ('far','near')]
 location='ร้านโจ๊ก' if i<=14 or i in (16,18,20,22,24,25,37) else 'ป้อมประตูสอง' if i in (15,17,29) or i>=31 else 'แนวรั้วทางเท้า'
 need=[prop,'ดัดแปลง T34 เป็นตลาดเช้า • '+location]
 assert all((R/f).is_file() for f in files)
 need=[prop,{'T26':'ปรับห้องเอกและมุมจอเกม','OFFICE':'สร้างสำนักงาน มุมพัก และเวทีตามฉาก','T34':'ปรับหน้าอาคารกลางคืน','UI':'วาดหน้าระบบร่างแยกสมมติ'}[env]]
 assert len(names)==len(set(names.values()))
 event={1:'disclaimer',2:'titleIn',5:'titleOut',24:'shopOut',29:'gateIn'}.get(i)
 sync=[[start,event]] if event else ([[end+1,"cutBlack"]] if i==45 else [])
 pause=f'นำ {lead}f • ท้าย {tail}f' if talk else 'งดพากย์ทั้งช็อต'
 status='HOLD • '+('ตรวจเสียงและภาพ' if talk else 'ตรวจภาพและ SFX')
 cue={1:'เตือนที่ร้าน',24:'พ้นเขตร้าน',29:'เตือนที่ป้อม',45:'เหลือสามวินาที'}.get(i,sfx)
 shot=dict(id=sid,scene=scene,visual=visual,tc=tc(start)+'–'+tc(end+1),f0=start,f1=end,frames=frames,
 sourceLine=role+'　'+text if talk else '',role=role if talk else '—',roles=[role] if talk else [],lead=lead,tail=tail,
 camera=cam,motion=None if motion=='–' else motion,acting=acting,sfx=sfx,direction=direction,anchor=f'F{start} {cue}',
 environment=env,assetNeeds=prop,cast=names,candidateFiles=files,requestedAssets=need,renderReady=False,
 spokenText=text,speaker=label,voice=voice,status=status,timingNote='รอวัดเทคจริง' if talk else 'SFX only',
 voiceWindow=window,voiceBudgetFrames=budget,pause=pause,syncEvents=sync,mixNotes=[],
 segments=[dict(role=role,text=text,firstFrame=window[0],lastFrame=window[1])] if talk else [],
 takeIds=[tid],takeId=tid)
 x=positions[i-1]
 remaining=next(seconds-3*(i-k) for k,seconds in [(31,45),(25,75),(19,120),(13,180),(7,240),(1,300)] if i>=k)
 shot['alert']=dict(seconds=remaining,display=f'{remaining//60:02}:{remaining%60:02}',xM=x,shop=x<=100,gate=220-x<=100,memory=i in (37,38))
 assert (x<=100)==(i<=23) and (220-x<=100)==(i>=29)
 assert remaining>=3 and (not shots or shots[-1]['alert']['seconds']>=remaining+3)
 shots.append(shot)
 plan['beats'].append(dict(id=sid,f0=start,f1=end))
 take=dict(id=tid,shotIds=[sid],role=shot['role'],speaker=label,spokenText=text,f0=start,f1=end,frames=frames,delay=lead,
 voiceBudgetFrames=budget,direction=direction,syncEvents=sync,cache='งดพากย์')
 if talk:
  take.update(character='NARRATOR',voice=voice,emotion=roles[role],speech=text)
  plan['mixWindows'].append(window)
 takes.append(take);start=end+1
assert remaining==3 and start==3240 and len(shots)==45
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
md=['# ห้านาทีก่อนตาย • บทกำกับ V1','ระทึกขวัญ • 02:15 • ผู้เล่าคนเดียว Charon • รอ 00 ตรวจบทและช็อต','','ต้น • ป้าขายโจ๊ก • พี่วิน • ลุงยาม • ผู้เล่าถ่ายทอดคำพูดทั้งหมด','']
last=''
for s in shots:
 if last!=s['scene']:
  last=s['scene'];md+=['## '+last,'']
 md+=['**'+s['id']+' · '+s['tc']+'** '+s['visual'],'','> '+s['speaker']+'　'+s['spokenText'] if s['spokenText'] else '*เว้นเสียงพูด*','','กล้อง '+s['camera']+' • '+s['acting']+' • เสียง '+s['sfx']+' • '+s['direction'],'']
(D/'SCRIPT.md').write_text('\n'.join(md))
(D/'voice.txt').write_text('\n\n'.join(t['speech'] for t in takes if t.get('speech'))+'\n')
