"""Compile Z05 V2 from frozen plans without synthesizing audio."""
from pathlib import Path
import sys,json,hashlib,re
from copy import deepcopy
from edits import edits
D=Path(__file__).resolve().parent
root=D.parents[3]
sys.path.insert(0,str(root/'.agents/skills/wit-production/scripts'))
import tts
audit=[l.split('|') for l in (D.parent/'audit-v1/findings.psv').read_text().splitlines()]
assert set(edits)==set(range(1,len(audit)+1)) and len(audit)==31
def tc(f):return f'{f//1440:02}:{f//24%60:02}+{f%24:02}'
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
rig=root/'creative/pose_rig'
catalog='\n'.join((rig/file).read_text() for file in ('poses.js','motion.js','extra-motions.js','zombie-motions.js'))
# Actor-specific starting poses only. Custom hand and prop contacts still require staging.
bases={
 (1,40):{'ลุงชาญ':'walkSlow','ป้าติ๋ม':'idleBreath'},
 (2,22):{'เมย์':'squat'},(2,23):{'ต้น':'stealthWalk'},
 (3,27):{'ป้าสมพร':'walkSlow','อาสา':'walkSlow'},(3,38):{'ป้าสมพร':'chair'},
 (4,20):{'พี่หมึก':'walkSlow','พนักงาน':'walkSlow'},(4,37):{'พนักงาน':'idleBreath'},
 (5,16):{'แพร':'walkBrisk'},(5,38):{'แพร':'chair'}}
def compile_plan(n):
    ep=f'{n:02}'
    src=next(D.parent.glob(ep+'-*/*_V1.json'))
    old=json.loads(src.read_text())
    p=deepcopy(old)
    dest=D/ep
    dest.mkdir(exist_ok=True)
    p.update(version='V2',sourceSHA256=sha(src),revisionSHA256=sha(D/'edits.py'),source=src.name,
             mixWindows=[],scriptStatus='V2 รอ 00 ตรวจ',motionNote='ฐานท่าเสนอแยกคน • ต้องทดสอบ contact ก่อนใช้')
    sh=p['shots']
    actions=[]
    for ix,(e,level,area,ids,title,issue,proposal) in enumerate(audit,1):
        if e!=ep:continue
        evidence=[]
        for i,fields in edits[ix].items():
            s=sh[i-1]
            for key,val in fields.items():
                if isinstance(val,str) and val.startswith('+ '):val=s[key]+val[1:]
                assert s[key]!=val,(ix,i,key)
                s[key]=val
            evidence.append(s['id']+' '+ ' / '.join(str(s[k]) for k in fields if k in ('visual','spokenText','direction','acting','sfx','camera','motion') and s[k]))
        actions.append([ix,ep,level,title,' • '.join(evidence),'รอตรวจภาพ/เสียงจริง' if level=='ทดสอบ' else 'ปรับในแผนแล้ว'])
    sh[2]['visual']+=' • ชื่อ WHAT IF THAILAND เหนือซับไทยถึงท้าย S04'
    if n in (1,2,4):sh[3]['role']='C'
    if n==1:
        sh[36]['cast'].append('ลุงชาญ 30/30A')
        sh[36]['frames']=60
        sh[38]['frames']=96
        sh[39]['sfx']='เปิดบาน ตัดข้ามลงท่า น้ำกระเพื่อม'
    if n==2:
        sh[18]['visual']='ต่อจาก S01 เห็นมือเมย์ยังประคองเบาะ ต้นเสื้อเหลืองหยุดครึ่งยืน'
        sh[18]['sfx']='สปริงตึงค้าง ไม่ดีดซ้ำ'
        sh[18]['camera']='ขยายจากภาพ S01 ให้เห็นมือกับหน้าต้น'
    if n==5:
        sh[38]['visual']='นนท์มองภาพค้างบนจอกล้องข้างมือถือแล้วหันไปทางเงาเท้าแพร'
        sh[38].update(camera='เลื่อนจากขอบอ่างลงพื้น',acting='เม้มปาก')
        sh[39]['visual']='แพรวางมือบนตัก ตัดไปมือนนท์ค้างบนกลอน แถบแดงครึ่งเดียว'
    f=0
    for i,(s,t,b) in enumerate(zip(sh,p['takes'],p['beats']),1):
        original=old['shots'][i-1]
        end=f+s['frames']
        w=s['spokenText']
        sid=s['id']
        tid=f'Z05_{ep}_V2_{sid}'
        lead,tail=(s['lead'],s['tail']) if w else (0,0)
        ev=[[end-8 if k=='cutBlack' else f+at-original['f0'],k] for at,k in original['syncEvents']]
        if (n,i)==(2,22):ev=[[f,'seatRelease'],[end-tail,'seatSoft']]
        if (n,i)==(2,19):ev=[[f,'seatHold']]
        if (n,i)==(1,17):ev.append([end-6,'switchClick'])
        if (n,i)==(2,35):ev.append([end-8,'seatSnap'])
        assert all(f<=x<end for x,k in ev)
        role=s['role'] if w else '—'
        s.update(id=sid,takeId=tid,role=role,speaker='ผู้เล่า' if w else '—',f0=f,f1=end-1,tc=tc(f)+'–'+tc(end),
                 lead=lead,tail=tail,delay=lead,voiceBudgetFrames=end-f-lead-tail if w else 0,
                 voiceWindow=[f+lead,end-tail-1] if w else None,syncEvents=ev,
                 pause=(f'นำ {lead}f ท้าย {tail}f'+(' พักที่ …' if '…' in w else '')) if w else 'งดพากย์')
        actors=bases.get((n,i),{}).copy()
        if s['motion']:
            zombie=next(c for c in s['cast'] if 'Z02' in c or 'เงาบอย' in c)
            actors[zombie]=s['motion']
        for who,mid in actors.items():
            assert any(c.startswith(who) for c in s['cast']) and re.search(r'\b'+mid+':',catalog),(n,i,who,mid)
        s['motionByActor']=actors
        if w:
            assert s['style'].endswith(original['direction'])
            s.update(speech=w,emotion={'B':'conversational','C':'suspense','D':'deadpan'}[role],
                     style=s['style'].removesuffix(original['direction'])+s['direction'])
            p['mixWindows'].append(s['voiceWindow'])
        else:
            for key in ['character','speech','style','emotion','voice']:s.pop(key,None)
        t.clear()
        t.update({k:s[k] for k in ('shotIds','role','speaker','spokenText','f0','f1','frames','delay','voiceBudgetFrames','direction','syncEvents','character','voice','speech','style','emotion') if k in s},id=tid)
        b.update(f0=f,f1=end-1)
        f=end
    p['totalFrames']=f
    profiles=tts.load_profiles(series_cfg=p['series'],episode_dir=dest)
    cues=tts.extract_cues(dest,p,p['series'],p['takes'],profiles)
    index={c['id']:c for c in cues}
    for t in p['takes']:
        if t.get('speech'):
            c=index[t['id']]
            assert t['speech']==c['speech_text'] and t['direction'] in c['style']
            t.update(cacheKey=c['cache_key'],normalizedPreview=c['speech_text'])
    if n==5:
        p['takes'][26]['reuseFrom']=p['takes'][1]['id']
        assert p['takes'][26]['cacheKey']==p['takes'][1]['cacheKey']
    return old,p,actions

cols='ตอน|ฉาก|Shot|TC|เฟรม|วินาที|ภาพ|คำพากย์|เสียง|กำกับ|เว้น|งบเสียงวิ|ท่าเสนอ / การแสดง|กล้อง|เสียงประกอบ|ตัวละคร|ฉากและพร็อพ|สถานะ'.split('|')
def row(p,s):
    bases=' • '.join(a+' '+m for a,m in s['motionByActor'].items())
    return [p['id'][-2:],s['scene'],s['id'],s['tc'],f"{s['f0']}–{s['f1']}",s['frames']/24,s['visual'],s['spokenText'] or '—',
            'Charon' if s['spokenText'] else '—',s['direction'],s['pause'],s['voiceBudgetFrames']/24,
            (bases+' • ' if bases else '')+s['acting'],s['camera'],s['sfx'],', '.join(s['cast']) or '—',s['assetNeeds'],s['status']]
def build():
    allrows,actions,delta=[],[],[]
    for n in range(1,6):
        old,p,notes=compile_plan(n)
        actions+=notes
        dest=D/f'{n:02}'
        rows=[row(p,s) for s in p['shots']]
        allrows.extend(rows)
        md=['# '+p['title']+' • V2 • '+tc(p['totalFrames'])+' • Charon • 24 fps • HOLD']
        for j in range(8):
            g=[r for r in rows if r[1].startswith(str(j+1))]
            md+=['','## '+g[0][1],'',' | '.join(cols[2:]),' | '.join(['---']*(len(cols)-2))]
            md+=[' | '.join(map(str,r[2:])) for r in g]
        for a,b in zip(old['shots'],p['shots']):
            for k in ('visual','camera','acting','motion','frames','spokenText','direction','sfx','role','lead','tail','assetNeeds','cast'):
                if a[k]!=b[k]:delta.append([f'{n:02}',a['id'],k,str(a[k]),str(b[k])])
        (dest/(p['id']+'_V2.json')).write_text(json.dumps(p,indent=2,ensure_ascii=False)+'\n')
        (dest/'SCRIPT.md').write_text('\n'.join(md)+'\n')
        (dest/'voice.txt').write_text(''.join(r[7]+'\n' for r in rows if r[7]!='—'))
        print(n,p['totalFrames'],tc(p['totalFrames']),len(p['mixWindows']))
    actions.sort()
    (D/'REVIEW.md').write_text('# Z05 V2 • เทียบ Audit R1 ตามเลขบรรทัด\n\nลำดับ | ตอน | ระดับ | ประเด็น | ปรับแล้ว | สถานะ\n---|---|---|---|---|---\n'+'\n'.join(' | '.join(map(str,r)) for r in actions)+'\n')
    return allrows,actions,delta
if __name__=='__main__':build()
