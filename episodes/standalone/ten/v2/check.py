"""Offline regression checks and optional local WAV gate (--require-audio)."""
import argparse
import json
from collections import Counter

from build import D, ROOT, compile_episode, timing, tts, tc

def fits(item,take):
    return (item.get('start_frame')==take['delay'] and
            item.get('end_frame',float('inf'))<=take['delay']+take['voiceBudgetFrames'])

def check_story(n,p,by):
    at=lambda i:by[i]['f0']
    span=lambda i:p['totalFrames']-at(i)
    if n==4:
        balance=0
        for t in p['ledger']:
            balance+=t['delta']
            assert by[int(t['shot'][1:])]['transaction']==t and balance==t['balance']
        assert balance==0 and by[22]['balanceTHB']==120
    if n==5:
        assert [x['value'] for x in p['gazeEvents']]==[37,0,0,3,1,0,1,0,1,5,37,0,37,0,1284,1285]
        for s in by.values():
            assert all(s['f0']<=e['frame']<=s['gaze']['displayUntil'] for e in s['gaze']['changes'])
        assert all(not by[i]['voice'] for i in range(39,46))
    if n==6:
        assert [at(42)-at(i) for i in (36,37,40,41)]==[20*24,17*24,7*24,4*24]
        assert all(s['identity']['reveal']==(i>=38) for i,s in by.items())
    if n==7:
        last=301
        for i,s in by.items():
            a=s['alert']
            assert (a['xM']<=100)==a['shop']==(i<=23)
            assert (220-a['xM']<=100)==a['gate']==(i>=29)
            assert last>=a['seconds']
            last=a['seconds']-s['frames']/24
            if i>=31:
                assert span(i)==a['seconds']*24
        assert last==0 and span(31)==45*24
    if n==8:
        assert by[26]['memory']['power']=='สะดุด' and by[45]['memory']['power']=='ปิด'
        assert [i for i,s in by.items() if s['memory']['chair']]==[22,31,37,45]
    if n==9:
        assert at(12)-at(11)==48
        for i,s in by.items():
            r=s['score']
            assert r['online']==(i<12 or i>=25) and r['dech']==9
            assert r['kong']==(100000 if i==36 else 0)
            assert r['totalRedeemedTHB']==(0 if i<3 else 1 if i<37 else 100001)
    if n==10:
        assert span(37)==648 and at(3)==96
        assert at(17)-at(15)==at(39)-at(37)==144
        for i in (17,19,39):
            assert [f-at(i) for f,k in by[i]['syncEvents'] if k=='potHit']==[3,14,43]
        assert all(s['phone']['state']=='เปิดสาย' for i,s in by.items() if i>=37)
    keys={int(t['shotIds'][0][1:]):t.get('cacheKey') for t in p['takes']}
    if n==8:
        assert keys[4] and keys[4]==keys[44]
    if n==10:
        assert keys[1]==keys[15]==keys[37]!=keys[40]
        assert keys[2]==keys[8]==keys[9]==keys[16]

def main(strict):
    totals=Counter()
    keys=set()
    cast=(ROOT/'episodes/S01-story/cast.csv').read_text()
    catalog=(ROOT/'creative/pose_rig/p9/scenes/catalog.js').read_text()
    motion=(ROOT/'creative/pose_rig/p9/motion/motion.js').read_text()
    for n,rows in timing().items():
        p,d=compile_episode(n,rows)
        assert p==json.loads((d/(p['id']+'_V2.json')).read_text()), 'Rebuild first or check voice profiles'
        assert len(p['shots'])==len(p['takes'])==len(p['beats'])
        by={int(s['id'][1:]):s for s in p['shots']}
        assert len(by)==len(p['shots']) and p['gate']=='HOLD' and not p['tts']['enabled']
        check_story(n,p,by)
        cursor=0
        events={}
        exceptions={i for a in p.get('castExceptions',[]) for i in a['shots']}
        for s,t,b in zip(p['shots'],p['takes'],p['beats']):
            assert s['f0']==t['f0']==b['f0']==cursor
            cursor+=s['frames']
            assert s['f1']==t['f1']==b['f1']==cursor-1 and s['frames']==t['frames']>0
            assert s['tc']==tc(s['f0'])+'–'+tc(cursor)
            assert b['id']==s['id'] and t['shotIds']==[s['id']] and s['takeId']==t['id']
            assert s['spokenText']==t.get('speech','') and not s['renderReady']
            assert all((ROOT/f).is_file() for f in s['candidateFiles'])
            assert all(v in cast for v in s['cast'].values())
            m=s['motion']
            assert not m or "['"+m+"'," in catalog or (m=='walk' and 'walk:' in motion),m
            assert (len(set(s['cast'].values()))!=len(s['cast']))==(s['id'] in exceptions)
            assert s['syncEvents']==t['syncEvents']
            for frame,key in s['syncEvents']:
                assert key in p['proposedEventNames']
                assert s['f0']<=frame<cursor or (frame==cursor==p['totalFrames'] and key=='cutBlack')
                events[key]=frame
            if s['voice']:
                assert s['voiceWindow']==[s['f0']+s['lead'],s['f1']-s['tail']]
                assert t['voiceBudgetFrames']==s['frames']-t['delay']-s['tail']>0
                assert t['direction'] in t['style'] and t['voice']=='Charon'
                keys.add(t['cacheKey'])
                wav,_=tts._cache_paths(tts.default_cache_dir(),t['cacheKey'])
                totals['cacheHits']+=int(wav.is_file())
            else:
                assert not s['segments'] and not s['voiceWindow'] and 'style' not in t
        assert events['titleIn']==(96 if n==10 else 72) and events['titleOut']==240
        assert cursor==p['totalFrames']
        assert p['mixWindows']==[s['voiceWindow'] for s in by.values() if s['voice']]
        assert (d/'voice.txt').read_text().strip().split('\n\n')==[t['speech'] for t in p['takes'] if t.get('speech')]
        result=tts.check_timeline(d,p,p['series'],p['takes'],tts.load_profiles(series_cfg=p['series'],episode_dir=d))
        takes={t['id']:t for t in p['takes']}
        for item in result['items']:
            totals[item['status']]+=1
            if item['status']!='TTS_MISSING' and not fits(item,takes[item['id']]):
                print('Over voice window',item['id'])
                totals['overBudget']+=1
        totals.update(episodes=1,shots=len(by),frames=cursor,cues=len(result['items']))
    print(dict(totals),'unique keys',len(keys))
    assert not totals['overBudget'] and not totals['TTS_TOO_LONG'] and not totals['TTS_OVERLAP']
    if strict and totals['TTS_MISSING']:
        raise SystemExit('HOLD • missing audio')

if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('--require-audio',action='store_true')
    main(cli.parse_args().require_audio)
