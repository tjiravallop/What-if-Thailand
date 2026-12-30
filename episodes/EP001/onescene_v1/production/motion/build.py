"""Compile the production plan from pinned read-only inputs. All ends exclusive."""
import csv, json, subprocess, re
from pathlib import Path
root=Path(__file__).resolve().parent
load=lambda p:json.loads(p.read_text(encoding='utf8'))
def git(ref,path):
    return subprocess.check_output(['git','show',ref+':'+path]).decode()
lib='8cd2269400fc04c0a4b38467a153d91ffd67b66c'
art='3ee4ab8e78d555af20c33192d2cb2072fdb53529'
base='47b18b5d95b998103aa06649b626fa7e152a0288'
path='episodes/EP001/onescene_v1/production/EP001_V5_1.json'
src=json.loads(git(base,path))
assert src==load(root.parent/'EP001_V5_1.json')
def library(p):return json.loads(git(lib,'creative/library/motion/'+p))
db={a['id']:a for a in library('motions.json')['motions']}
book=library('emotional/catalog.json')
polish='creative/p3g/motion/'
touch={k['frame']:k for k in json.loads(git(lib,polish+'v4/touch.json'))}
route=[]
for row in csv.DictReader(git(lib,polish+'G03.csv').splitlines()):
    f=int(row['frame'])
    route.append(dict(frame=f,at=[float(row[k]) for k in 'xyz'],yaw=float(row['hipYaw']),
        shoulderYaw=float(row['shoulderYaw']),gazeYaw=float(row['gazeYaw']),support=row['support'],
        leftTouch=touch.get(f,{}).get('weight',0),autoYaw=False))
assert [x['frame'] for x in route]==list(range(1032,1224))
assert [x['frame'] for x in touch.values() if x['contact']]==[1126,1127,1128]
# CSV is the root path. Use support from the exact lower-body solver for the turn.
land=json.loads(re.search(r'const land=(\[.*?\])',git(lib,polish+'steps.cjs'))[1])
board=json.loads(re.search(r'const contacts=(\[.*?\]\])',git(lib,polish+'polish.cjs'),re.S)[1].replace('// frame, stance, world X, lateral foot offset in preview pixels','').replace(',.',',0.'))
contacts={f:('L' if n%2 else 'R') for n,f in enumerate(land) if f>=1032}
contacts.update({f:'L' if side==1 else 'R' for f,side,_,_ in board})
for row in route:
    f=row['frame']
    row['rootSupport']=row['support']
    if 1164<=f<1223:row['support']=contacts[max(k for k in contacts if k<=f)]
takes={t['id']:{k:t[k] for k in ['first','last','f0','f1','voiceBudgetFrames','spokenText','delivery','speaker','preset']} for t in src['takes']}
plan=dict(source=base,library=lib,expression=art,gate=src['gate'],ttsPending=src['tts']['pending'],
          fps=24,totalFrames=3240,anchors=src['anchors'],takes=takes,shots=[],bindings={},g03Route=route)
# Timeline cues are authored only for this edit. No duplication of underlying motion.
locks={8:{400:"dusk"},1:{24:'pan_orange'},2:{36:'grab_in',48:'grab_out'},12:{624:'orange_in'},
 13:{684:'grip_left',696:'release_radio'},14:{742:'save_full',744:'finger_mask'},
 20:{1118:'hand_up',1125:'plant_L',1126:'touch_R',1129:'release_shoulder',1135:'hips',1136:'hand_clear'},
 21:{1164:'cut_train',1176:'step_L',1190:'step_R',1200:'step_L',1208:'pivot',1216:'pivot',1222:'pivot'},
 45:{2904:'lift_L',2922:'touch_R',2926:'pull',2940:'button'},
 46:{2994:'badge_still'},47:{3024:'replay',3031:'hold_742'},
 48:{3120:'still',3132:'chin_only'},49:{3227:'freeze',3239:'black'}}
face={4:'หยุดนิ้วก่อนย้ายตา',7:'มองเฉย ไม่เล่นมุก',12:'ตาลงก่อนคาง',26:'คลายกราม ยิ้มข้างเดียว',
 28:'ขมวดทีละข้าง',29:'เจ็บแต่ยังยืน',31:'ตานิ่ง กัดกราม ไม่กรีดร้อง',33:'ห้ามขยับปาก',
 39:'กลืน แยกปากนิดเดียว',44:'เหลือบลง กลั้นหายใจ',48:'คางเท่านั้น',49:'ห้ามเห็นตา'}
# Source frame windows, not whole-scene replacements.
replay={2:[13,36,48,684,695],47:[14,3024,3072,736,742]}
aliases={'radio_hit':'S11.radio','gate_beep':'S25.reader'}
for line in (root/'cues.txt').read_text().splitlines()[1:]:
    num,actors,props,crowd,transition,events=line.split('|')
    i=int(num);s=src['shots'][i-1];a=s['f0'];b=s['f1']+1
    assert s['id']=='S'+num and i==len(plan['shots'])+1
    out={k:s[k] for k in ['id','takeId','visual','camera','acting','assetNeeds','sfx']}
    out["channels"]=load(root/"channels.json")[num]
    out['audioActors']={19:'FALL',20:'G03',21:'G03',45:'G03',46:'G03'}.get(i)
    out.update(start=a,end=b,actors=[],props=[] if props=='-' else props.split('/'),
      crowdAction=crowd,transition=transition,audioEvents=[],keys=locks.get(i,{}))
    if i in replay:
        shot,start,end,first,last=replay[i]
        out['replay']=dict(sourceShot=f'S{shot:02}',start=start,end=end,first=first,last=last,flip=False,fullBeforeCrop=True)
    for raw in actors.split(';') if actors!='-' else []:
        actor,motions,e,value,target=raw.split()
        if motions in ("g.radioDrop","g.swing"):
            plan["bindings"][motions]=dict(source=db[motions]["source"],status=db[motions]["status"],domain="prop",waypoint=None,adapter=False)
            out["propMotion"]={("RADIO" if actor=="RADIO" else "BADGE"):motions}
            if actor=="RADIO":continue
            motions="f3.idleBreath"
        zombie=actor=='GUARD' and i<=13
        pair='W05/T05' if actor=='G03' else ('05/Z05' if zombie else '05/05A') if actor=='GUARD' else None
        ids=motions.split('+')
        for key in ids:
            r=db[key]
            assert r['status']!='MISSING'
            plan['bindings'][key]=dict(source=r['source'],status=r['status'],domain=r['domain'],
               waypoint=r.get('oneScene',{}).get('motion'),adapter=bool(r.get('adapter')))
        hidden=i in [2,3,5,11,14,20,21,23,25,27,30,33,36,45,46,47,49] or i==48 or (actor=='G03' and i>=41)
        onset=min(8,(b-a)//4);release=0 if i in [33,43,44,45,46,48,49] else 4
        cue=dict(emotion=e,intensity=int(value),actingStyle='Subtle' if actor in ('HERO','G03') else 'Cinematic',
                 onsetFrames=onset,holdFrames=b-a-onset-release,releaseFrames=release)
        out['actors'].append(dict(actorId=actor,pair=pair,zombie=zombie,motionIds=ids,
          gazeTarget=target.split('>'),body=dict(**cue,bodyAction=book[e][0],gazeTarget=None),
          facialExpression=dict(**cue,gazeTarget=[0,0],blink=[],fxMode='off'),
          faceNote=face.get(i,e) if actor=={7:'DRIVER',29:'GUARD',48:'G03',49:'G03'}.get(i,'HERO') else e,applyFace=not hidden and not zombie,lipSync=False))
    for token in events.split() if events!='-' else []:
        f,name=token.split(':');frame=int(f.rstrip('*'))
        assert a<=frame<b,(i,token)
        out['audioEvents'].append(dict(frame=frame,event=name,flexible=f.endswith('*'),actor=("G03" if name=="G03_stop" else "HERO" if name=="HERO_stop" else out["audioActors"]),sampleRef=aliases.get(name)))
        if name in ("counter_steps","door_close","rain_duck"):out["audioEvents"][-1]["actor"]=None
    for f,foot in contacts.items():
        if not a<=f<b:continue
        cue=next((k for k in out['audioEvents'] if k['frame']==f and k['event'] in ('brake_stop','foot_contact')),None)
        if not cue:
            cue=dict(frame=f,event='foot_contact',flexible=False,sampleRef=None)
            out['audioEvents'].append(cue)
        cue.update(actor='G03',foot=foot,surface='train_floor' if f>=1164 else 'landing_tile' if f>=1114 else 'concrete_stairs')
    out['audioEvents'].sort(key=lambda k:k['frame'])
    out.pop('audioActors')
    plan['shots'].append(out)
assert len(plan['shots'])==49
plan['castAliases']={'G03':'g03_w05_t05','CAM':'ผู้ถ่ายคลิปอโศก','HERO':'ตัวเอก','G01':'ลุงเสื้อส้ม','G02':'เสื้อเทา','GUARD':'รปภ.คนเดียวต่างเวลา','RIDER':'ผู้โดยสารรถเมล์','VENDOR':'แม่ค้า','DRIVER':'คนขับ','UP':'คนสวนขึ้น','FRONT':'หัวแถวประจำฉาก','BACK':'ท้ายแถวประจำฉาก','STREET':'คนหนีบนถนน','FALL':'คนล้ม','QUEUE':'คิววิน','PASSENGERS':'ผู้โดยสาร T17'}
plan['propAliases']={'BADGE':'prop_g03_card_yellow_tape','RADIO':'RADIO01','PHONE':'โทรศัพท์ HERO','PHONE_CAM':'โทรศัพท์ CAM','FARE_CARD':'บัตรโดยสาร HERO'}
plan['blocking']={'G03':{'cut':1164,'height':1.68,'supportSource':'creative/p3g/motion/G03.csv','poseSources':['steps.cjs','polish.cjs','v4.cjs'],'contactLocal_m':[.165,1.240,.020],'badgeOutLocal_m':[.155,1.155,.015]}}
plan['dependencies']={'S02':'S13 full frames 684..695 crop','S03':'S11 audio only','S47':'S14 full frames 736..742; S11 audio only','S46':'S14 F742 fold registration'}
plan['shots'][45]['holdBadgeFrom']=2994
plan['shots'][48]['holdBadgeFrom']=3192
print(len(takes),len(plan['bindings']),sum(len(s['actors']) for s in plan['shots']))
from jsonschema.validators import validator_for
for field,schema in [('body',library('emotional/emotion.schema.json')),('facialExpression',json.loads(git(art,'creative/library/expression/adaptive.schema.json')))]:
    validator=validator_for(schema)(schema)
    for shot in plan['shots']:
        for actor in shot['actors']:
            validator.validate(actor[field])
rows=['# EP001 V5.1 · Motion Plan','',
      '24 fps · รวมเฟรมท้าย · * ขยับตามเสียงได้ภายในขอบคิว · สีหน้าตามอารมณ์ เว้นแต่กำกับเพิ่ม · FX ปิด',
      '', '| ช็อต / F / Take | การแสดง | Actor · Motion · Body /100 · Face · Gaze | ต่อท่า / คีย์ล็อก | Prop | Crowd | Audio |',
      '|---|---|---|---|---|---|---|']
for s in plan['shots']:
    tracks=[]
    for a in s['actors']:
        b=a['body']
        face_note=a['faceNote'] if a['applyFace'] else 'ปิด'
        tracks.append(f"{a['actorId']} · {', '.join(a['motionIds'])} · {b['emotion']} {b['intensity']} · {face_note} · {' → '.join(a['gazeTarget'])}")
    props=s['props']+[f'{k} → {v}' for k,v in s.get('propMotion',{}).items()]
    audio=[f"{e['frame']}{'*' if e['flexible'] else ''} {e['event']} {e.get('foot','')}" for e in s['audioEvents']]
    cut=[s['transition']]+[f'F{k} {v}' for k,v in s['keys'].items()]
    cols=[f"{s['id']} F{s['start']}–{s['end']-1} {s['takeId'] or '—'}",s['acting'],*['<br>'.join(x) for x in (tracks,cut,props)],s['crowdAction'],'<br>'.join(audio) or s['sfx']]
    rows.append('| '+' | '.join(str(x or '—').replace('|','&#124;').replace('\n','<br>') for x in cols)+' |')
rows+=['','## Motion Library @ 8cd2269','','| ID | Status | Source |','|---|---|---|']
for k,v in sorted(plan['bindings'].items()):
    rows.append(f"| {k} | {v['status']} | {v['source']} |")
(root/'PLAN.md').write_text('\n'.join(rows)+'\n')
(root/'motion-manifest.json').write_text(json.dumps(plan,ensure_ascii=False,indent=2)+'\n')
