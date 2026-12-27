"""Offline P0 handoff. A planning board and a single renderable Stage shot."""
import argparse
import csv
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
AUDIO = ROOT/'production/audio/narrative_v2'
sys.path.insert(0, str(AUDIO))
import offline_mock as audio
import studio


def stamp(f):
    ms = round(f*1000/24)
    return f'00:00:{ms//1000:02},{ms%1000:03}'


def build(out):
    plan = audio.read('hospital_24s.json')
    audio.validate(plan)
    with (HERE/'board.csv').open() as src:
        board = list(csv.DictReader(src))
    voices = plan['voice']
    require = audio.require
    require([s['voice'] for s in board] == [v['id'] for v in voices], 'voice binding')
    require([s['id'] for s in board] == [f'HQ{i:02}' for i in range(1,8)], 'shot IDs')
    require(plan['duration_ms']==24000 and plan['fps']==24, 'pilot duration')
    require(voices[0]['start']==0 and voices[0]['end']==voices[1]['start']==3000
            and voices[1]['left']=='ถ้าเกิดว่า' and voices[2]['end']==10000, 'signature')
    pairs = set(json.loads(studio.catalog())['pairs'])
    profile = audio.tts.load_profiles(AUDIO/'voice_profile_v2.json')
    spoken = {q['id']:q for q in audio.shots(plan,profile) if q.get('speech')}
    subs = []
    stage = []
    for i, (s,v) in enumerate(zip(board,voices)):
        start = round(v['start']*.024)
        voice_end = round(v['end']*.024)
        end = round(voices[i+1]['start']*.024) if i+1<len(voices) else 576
        reveal = int(s['reveal_frame'])
        pause = round(v['pause_ms']*.024)
        require(start < reveal-pause <= reveal < voice_end <= end, s['id'])
        require(set(s['cast'].split()) <= pairs, s['cast'])
        s.update(start=start,end=end,voice_end=voice_end,reveal_frame=reveal)
        cc = [(start,reveal-pause,v['left']+'…'), (reveal,voice_end,v['right'])]
        for a,b,line in cc:
            subs.append(f'{len(subs)+1}\n{stamp(a)} --> {stamp(b)}\n{line}\n')
        if s['route']=='F3':
            require((ROOT/'creative/environments/handoff'/s['asset']/'far.png').is_file(),s['asset'])
            continue
        require(s['route']=='stage_25d' and s['id']=='HQ02' and s['asset']=='corridor_v1',s['id'])
        # The 2D shots retain all prop interaction and zombie motion.
        q = dict(spoken[v['id']], id=s['id'], frames=end-start, mode='stage_25d')
        q['captions'] = [[a-start,b-start,text] for a,b,text in cc]
        q['stage'] = dict(preset=s['asset'],style=dict(material='unlit',ink='#0B1C29'),
                          fog=dict(near=5.6,far=28,color='#9ac1c5'),
                          camera=dict(preset='dolly',target='nurse',framing='medium',
                                      yaw=15,**{'from':2.35,'to':1.32}))
        q['actors'] = [dict(id='nurse',pair=s['cast'],rig='p9',motion='look',
                            at=[.22,0,-2.3],yaw=325,height=1.64,face='worry')]
        stage.append(q)
    require(len(stage)==1 and stage[0]['frames']==72,'HQ02')
    episode = dict(series=dict(width=1080,height=1920,fps=24,font='Noto Sans Thai',burnSubs=True),
                   shots=stage,status='Stage test only')
    # Guide-only. No synthesis requests from the camera fixture.
    cues = audio.tts.extract_cues(HERE,episode,episode['series'],stage,profile)
    episode['tts_lock'] = dict(allow_generate=[],cues={
        c['id']:{k:c[k] for k in ('character','voice','cache_key')} for c in cues})
    foot = next(e for e in plan['events'] if e['id']=='foot')
    at = round(foot['start']*.024)-board[1]['start']
    require(foot['asset']=='step' and 0<=at and at+6<=stage[0]['frames'],'guide footstep')
    episode['tracks'] = [dict(at=at,fx='step',gain=10**(foot['gain_db']/20))]
    studio.validate(HERE,episode,episode['series'],stage)
    if out:
        out.mkdir(parents=True,exist_ok=True)
        with (out/'board.csv').open('w',encoding='utf-8-sig',newline='') as stream:
            w=csv.DictWriter(stream,fieldnames=board[0])
            w.writeheader()
            w.writerows(board)
        (out/'pilot.srt').write_text('\n'.join(subs))
        (out/'audio-plan.json').write_bytes((AUDIO/'hospital_24s.json').read_bytes())
        demo = out/'HQ02'
        demo.mkdir(exist_ok=True)
        (demo/'episode.json').write_text(json.dumps(episode,indent=2,ensure_ascii=False)+'\n')
        (demo/'voice_profiles.json').write_bytes((AUDIO/'voice_profile_v2.json').read_bytes())
    print('Hospital queue • 576f, 7 VO, 14 phrases, 6 F3 plans + 1 Stage shot (72f)')


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--out',type=Path)
    build(parser.parse_args().out)
