"""Build review files locally. No API calls."""
import sys, json, hashlib
from pathlib import Path
D=Path(__file__).resolve().parent
R=D.parents[3]
sys.path.insert(0,str(R/'.agents/skills/wit-production/scripts'))
import tts
src=D/'shots.psv'
pid='ST10_09_V1'
series=dict(voiceSeries='what_if_thailand',fps=24,width=1080,height=1920)
plan=dict(id='ST10_09',title='คะแนนความดี',version='V1',gate='HOLD',scriptStatus='IDEA_APPROVED_SCRIPT_REVIEW',
 source=str(src.relative_to(R)),sourceSHA256=hashlib.sha256(src.read_bytes()).hexdigest(),
 series=series,fps=24,totalFrames=3240,frameConvention='f0,f1 inclusive; tc end exclusive',
 tts=dict(enabled=False,input='takes',model='gemini-3.8-flash-tts',profileOverrides={},reuseOnly=[],unresolved=[],note='Offline review only. Keep silent takes. Do not prepend another signature.'),
 mixWindows=[],proposedEventNames=['disclaimer','titleIn','titleOut','offline','online','publish','award','blockLens','cutBlack'],
 syncNote='คิวเสียงใช้เฟรมรวมทั้งเรื่อง ลดบรรยากาศใต้คำพากย์ ทวนเสียงติ๊งตอนก้องได้แต้ม งดเสียงรางวัลช่วงไข่ดาว',
 shots=[],takes=[],beats=[])
roles={'B':'conversational','C':'suspense','D':'deadpan'}
cast={'D':('เดช','02/02A'),'K':('ก้อง','14/C02'),'P':('ป้านิด','10/10A'),'L':('ลุงร้านส้ม','03/03B'),'N':('เจ้าหน้าที่','19/19A')}
plan['pointsRule']=dict(bahtPerPoint=1,eggTHB=10,offline='[12:00,12:15)',posted='12:16',credit='ผู้เผยแพร่หลังเปิดระบบ',initial=dict(dech=9,kong=0))
kong=cash=0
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
 lead=3 if talk and i not in [1,2,3,4,15,32,37] else 0
 tail=(9 if i in [6,10,20,24,27,37,44,45] else 4) if talk else 0
 budget=frames-lead-tail if talk else 0
 window=[start+lead,end-tail] if talk else None
 names={cast[k][0]:cast[k][1] for k in actors if k!='-'}
 env='T34'
 files=[base+env+'/'+layer+'.png' for layer in ('far','near')]
 location='แผงข้าว' if 7<=i<=10 or i>=31 else 'ทางเดินประตูสาม' if 11<=i<=24 else 'หน้าตลาด'
 need=[prop,'ดัดแปลง T34 เป็นตลาดช่วง'+('เย็น' if i>=30 else 'เที่ยง')+' • '+location]
 assert all((R/f).is_file() for f in files)
 assert len(names)==len(set(names.values()))
 event={1:'disclaimer',2:'titleIn',5:'titleOut',12:'offline',25:'online',29:'publish',36:'award',44:'blockLens'}.get(i)
 sync=[[start,event]] if event else []
 if i==45:sync.append([end+1,"cutBlack"])
 pause=f'นำ {lead}f • ท้าย {tail}f' if talk else 'งดพากย์ทั้งช็อต'
 status='HOLD • '+('ตรวจเสียงและภาพ' if talk else 'ตรวจภาพและ SFX')
 cue={3:'แต้มแรก',12:'หยุดบันทึก',25:'กลับมาออนไลน์',33:'ติ๊งจากขวา',36:'แสนแต้ม',44:'บังเลนส์'}.get(i,sfx)
 shot=dict(id=sid,scene=scene,visual=visual,tc=tc(start)+'–'+tc(end+1),f0=start,f1=end,frames=frames,
 sourceLine=role+'　'+text if talk else '',role=role if talk else '—',roles=[role] if talk else [],lead=lead,tail=tail,
 camera=cam,motion=None if motion=='–' else motion,acting=acting,sfx=sfx,direction=direction,anchor=f'F{start} {cue}',
 environment=env,assetNeeds=prop,cast=names,candidateFiles=files,requestedAssets=need,renderReady=False,
 spokenText=text,speaker=label,voice=voice,status=status,timingNote='รอวัดเทคจริง' if talk else 'SFX only',
 voiceWindow=window,voiceBudgetFrames=budget,pause=pause,syncEvents=sync,mixNotes=[],
 segments=[dict(role=role,text=text,firstFrame=window[0],lastFrame=window[1])] if talk else [],
 takeIds=[tid],takeId=tid)
 clock=next(t for idx,t in [(30,'เย็น'),(29,'12:16'),(25,'12:15'),(23,'12:11'),(21,'12:07'),(13,'ช่วงปิด'),(12,'12:00'),(11,'11:59:58'),(1,'ก่อนเที่ยง')] if i>=idx)
 earned={3:1,36:100000}.get(i,0)
 redeemed={3:1,37:100000}.get(i,0)
 kong+=earned-redeemed
 cash+=redeemed
 shot['score']=dict(time=clock,online=not 12<=i<=24,dech=9,kong=kong,kongEarned=earned,kongRedeemed=redeemed,totalRedeemedTHB=cash,eggGift=i>=41)
 assert kong>=0 and (not earned or shot['score']['online'])
 if i==32:shot['mixNotes']=['ถ่ายทอดคำพูดลูกสาวผ่านโทรศัพท์']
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
assert kong==0 and cash==100001 and shots[35]['score']['kong']==100000
assert len(cues)==sum(bool(t.get('speech')) for t in takes)
print(len(shots),start,len(cues),'speech',sum(t['cache']=='ตรวจไฟล์เดิม' for t in takes),'local candidates')
(D/(pid+'.json')).write_text(json.dumps(plan,ensure_ascii=False,indent=2)+'\n')
md=['# คะแนนความดี • บทกำกับ V1','ตลกร้ายเสียดสี • 02:15 • ผู้เล่าคนเดียว Charon • รอ 00 ตรวจบทและช็อต','','เดช • ก้อง • ป้านิด • ลุงร้านส้ม • เจ้าหน้าที่ • ผู้เล่าถ่ายทอดคำพูดทั้งหมด','']
last=''
for s in shots:
 if last!=s['scene']:
  last=s['scene'];md+=['## '+last,'']
 md+=['**'+s['id']+' · '+s['tc']+'** '+s['visual'],'','> '+s['speaker']+'　'+s['spokenText'] if s['spokenText'] else '*เว้นเสียงพูด*','','กล้อง '+s['camera']+' • '+s['acting']+' • เสียง '+s['sfx']+' • '+s['direction'],'']
(D/'SCRIPT.md').write_text('\n'.join(md))
(D/'voice.txt').write_text('\n\n'.join(t['speech'] for t in takes if t.get('speech'))+'\n')
