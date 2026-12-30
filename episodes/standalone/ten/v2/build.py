"""Compile only ST10 V2. V1 JSON is read-only. No synthesis or rendering."""
import hashlib
import itertools
import json
import re
import sys
from decimal import Decimal
from pathlib import Path

from cuts import LOOK, NOTES, STAGE, VISUAL, WORDS

D = Path(__file__).resolve().parent
ROOT = D.parents[3]
sys.path.insert(0, str(ROOT/'.agents/skills/wit-production/scripts'))
import tts

FPS = 24
EMOTION = {'B':'conversational','C':'suspense','D':'deadpan'}
def tc(f):
    return f'{f//1440:02}:{f//24%60:02}+{f%24:02}'

def timing():
    result = {}
    for line in (D/'durations.txt').read_text().splitlines():
        if len(line)==2 and line.isdigit():
            rows=result[int(line)]=[]
        elif line.strip():
            frames=[Decimal(t)*FPS for t in line.split()]
            assert all(f>=0 and int(f)==f for f in frames)
            rows.append(list(map(int,frames)))
    return result

def retime_special(n,i,s,old,p,starts):
    start,end=s['f0'],s['f1']
    if n==5:
        g=s['gaze']
        for event in g['changes']:
            event['frame']=start+({27:18,45:12}.get(i,0))
        g['displayUntil']=end-(24 if i==45 else 0)
        p['gazeEvents'].extend(g['changes'])
    if n==7:
        # The journey has explicit time jumps. Last 45 s are continuous.
        k,seconds=next((k,t) for k,t in [(31,45),(19,90),(13,180),(7,240),(1,300)] if i>=k)
        delta=start-starts[k]
        assert delta%FPS==0
        left=seconds-delta//FPS
        display=f'{left//60:02}:{left%60:02}'
        s['alert'].update(seconds=left,display=display)
        s['visual']=re.sub(r'\d\d:\d\d',display,s['visual'],count=1)
    if n==10 and i in (*range(15,25),*range(37,46)):
        s['phone']['elapsedSec']=(start-starts[15 if i<=24 else 37])/FPS
    sync=[]
    for frame,key in s['syncEvents']:
        if key=='cutBlack':
            frame=end+1
        elif key=='titleOut':
            frame=10*FPS
        elif key=='hangUp':
            frame=4*FPS
        else:
            frame=start+(frame-old)
        sync.append([frame,key])
    s['syncEvents']=sync

def compile_episode(n,rows):
    src=next(D.parent.glob(f'{n:02}-*/ST10_{n:02}_V1.json'))
    p=json.loads(src.read_text())
    inputs=[src,D/'durations.txt',D/'cuts.py',D/'build.py']
    groups=[list(g) for _,g in itertools.groupby(p['shots'],key=lambda s:s['scene'])]
    assert list(map(len,groups))==list(map(len,rows)),n
    output=D/f'{n:02}'
    output.mkdir(exist_ok=True)
    series=p['series']
    profiles=tts.load_profiles(series_cfg=series,episode_dir=output)
    _,profile=tts._find_series_profile(profiles,series)
    _,char=tts._resolve_character_profile(profiles,profile,'NARRATOR','Charon')
    p.update(version='V2',shots=[],takes=[],beats=[],mixWindows=[],removedShots=[],
             artDirection=LOOK[n-1],source=str(inputs[1].relative_to(ROOT)),
             sourceSHA256=hashlib.sha256(inputs[1].read_bytes()).hexdigest(),
             inputs={str(f.relative_to(ROOT)):hashlib.sha256(f.read_bytes()).hexdigest() for f in inputs})
    if n==5:
        p.update(gazeEvents=[],syncNote='ตรึงกล้องชั้นเดิม ปิดคำพากย์หลัง S38 จบด้วยเสียงพัดลมผ่านจอ')
    if n==10:
        p['phoneRule']['sameTakes'][1]=['S02','S08','S09','S16']
    starts={}
    cursor=0
    for s,length in zip(itertools.chain(*groups),itertools.chain(*rows)):
        sid=s['id']
        i=int(sid[1:])
        if length==0:
            assert not s['syncEvents'] and not s.get('transaction')
            p['removedShots'].append(sid)
            continue
        start=starts[i]=cursor
        cursor+=length
        old=s['f0']
        s.update(f0=start,f1=cursor-1,frames=length,tc=tc(start)+'–'+tc(cursor))
        s['visual']=VISUAL[n].get(i,s['visual'])
        s.update(STAGE.get((n,i),{}))
        if 'assetNeeds' in STAGE.get((n,i),{}):
            s['requestedAssets']=[s['assetNeeds']]+[x for x in s['requestedAssets'] if x.startswith(('สร้าง','ดัดแปลง','ปรับ','MISSING'))]
        retime_special(n,i,s,old,p,starts)
        words=WORDS[n].get(i,s['spokenText'])
        talk=bool(words)
        role=s['role'] if talk else '—'
        if (n==6 and i in [37,38]) or (n==10 and i in [2,8,9,16,40]):
            role='B'
        if talk:
            note=NOTES.get(n,{}).get(i,s['direction'])
        elif s['spokenText']:
            note='เว้นเสียงพูด'
        else:
            note=s['direction']
        lead,tail=(2,4) if talk else (0,0)
        if talk and (start<=240 or length<=42):
            lead,tail=0,2
        if n==10 and i in (2,8,9,16):
            lead,tail=(length-24,0) if i in (8,9) else (0,length-24)
        budget=length-lead-tail if talk else 0
        window=[start+lead,cursor-tail-1] if talk else None
        speaker='ผู้เล่า '+role if talk else '—'
        tid=f"{p['id']}_V2_{sid}"
        s.update(sourceLine=role+'　'+words if talk else '',role=role,roles=[role] if talk else [],
                 lead=lead,tail=tail,direction=note,anchor=f"F{start} {s['sfx']}",spokenText=words,
                 speaker=speaker,voice='Charon' if talk else None,voiceWindow=window,voiceBudgetFrames=budget,
                 status='HOLD • รอภาพและเสียง' if talk else 'HOLD • รอภาพและ SFX',
                 timingNote='รอวัดเทคจริง' if talk else 'SFX only',
                 pause=f'นำ {lead}f • ท้าย {tail}f' if talk else 'งดพากย์ทั้งช็อต',
                 segments=[dict(role=role,text=words,firstFrame=window[0],lastFrame=window[1])] if talk else [],
                 takeIds=[tid],takeId=tid)
        t=dict(id=tid,shotIds=[sid],role=role,speaker=speaker,spokenText=words,f0=start,f1=cursor-1,
               frames=length,delay=lead,voiceBudgetFrames=budget,direction=note,syncEvents=s['syncEvents'],
               cache='ตรวจ VM ก่อนเจน' if talk else 'งดพากย์')
        if talk:
            base=char.get('style','').strip()
            if n==10 and i in (1,15,37,40):
                base='Use the same native Thai narrator, with natural Bangkok pronunciation. No sarcasm.'
            style=base+'\nพูดภาษาไทยอย่างเป็นธรรมชาติ ออกเสียงเฉพาะบทพูด '+note
            t.update(character='NARRATOR',voice='Charon',emotion=EMOTION[role],speech=words,style=style.strip())
            p['mixWindows'].append(window)
        p['shots'].append(s)
        p['beats'].append(dict(id=sid,f0=start,f1=cursor-1))
        p['takes'].append(t)
    p['totalFrames']=cursor
    # Events on a cut belong to the incoming frame, never to a finished shot.
    events=sorted(ev for shot in p['shots'] for ev in shot['syncEvents'])
    for shot,take in zip(p['shots'],p['takes']):
        shot['syncEvents']=take['syncEvents']=[
            [frame,key] for frame,key in events
            if shot['f0']<=frame<=shot['f1'] or (key=='cutBlack' and frame==cursor==shot['f1']+1)]

    cues=tts.extract_cues(output,p,series,p['takes'],profiles)
    byid={c['id']:c for c in cues}
    for t in p['takes']:
        if t.get('speech'):
            cue=byid[t['id']]
            assert t['direction'] in cue['style']
            t.update(cacheKey=cue['cache_key'],normalizedPreview=cue['speech_text'])
    return p,output

def write(p,out):
    stem=p['id']+'_V2'
    (out/(stem+'.json')).write_text(json.dumps(p,indent=2,ensure_ascii=False)+'\n')
    (out/'voice.txt').write_text('\n\n'.join(t['speech'] for t in p['takes'] if t.get('speech'))+'\n')
    totals=p['totalFrames']
    md=[f"# {p['title']} • {stem}",f"{len(p['shots'])} ช็อต • {tc(totals)} • {totals} เฟรม @24fps • รอรีวิว",p['artDirection']]
    for scene,group in itertools.groupby(p['shots'],key=lambda s:s['scene']):
        md.append('## '+scene)
        for s in group:
            md.extend([f"**{s['id']}　{s['tc']}**　{s['visual']}",'> '+(s['spokenText'] or 'เว้นเสียงพูด'),
                       ' • '.join([s['camera'],s['acting'],s['sfx'],s['direction']])])
    (out/'SCRIPT.md').write_text('\n\n'.join(md)+'\n')
    print(stem,tc(totals),len(p['shots']),len(p['mixWindows']),p['removedShots'])

if __name__=='__main__':
    for n,rows in timing().items():
        write(*compile_episode(n,rows))
