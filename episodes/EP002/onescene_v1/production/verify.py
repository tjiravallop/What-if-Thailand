"""Read-only: compare both packages, recalculate TTS keys and inspect local WAVs."""
import json
import wave
from pathlib import Path
from openpyxl import load_workbook
from build import OUT, ROOT, LEGACY, SRC, tts, transcript

def check():
    wb=load_workbook(OUT/'EP002_V4_1.xlsx',read_only=True)
    originals=[row.split('|')[3].strip() for row in SRC.read_text(encoding='utf8').splitlines() if row.startswith('| **S')]
    versions=[]
    for stem,sheet in [('EP002_V4',4),('EP002_V4_1',3)]:
        plan=json.loads((OUT/(stem+'.json')).read_text(encoding='utf8'))
        versions.append(plan)
        shots,takes=plan['shots'],plan['takes']
        assert len(shots)==53 and [s['sourceLine'] for s in shots]==originals
        assert plan['gate']=='HOLD' and not plan['tts']['enabled']
        for group in (shots,takes,plan['beats']):
            assert [f for x in group for f in range(x['f0'],x['f1']+1)]==list(range(3360))
        assert [sid for t in takes for sid in t['shotIds']]==[s['id'] for s in shots]
        assert len({s['id'] for s in shots})==53
        for row,s in zip(list(wb.worksheets[sheet].values)[1:],shots,strict=True):
            assert not s['renderReady'] and row[0]==s['id'] and row[5]==(s['spokenText'] or '—')
            assert row[14]==s['sfx'] and row[6]==s['speaker'] and row[7]==(s['voice'] or ('รอยืนยัน' if s['spokenText'] else '—'))
            assert s['frames']==s['f1']-s['f0']+1
            if s['spokenText']:
                assert s['voiceBudgetFrames']==s['frames']-s['tail']-s['lead']-sum(b-a+1 for a,b in s.get('pauseFrames',[]))
        assert shots[45]['voiceWindow'][1]==2843 and shots[49]['voiceWindow'][1]==3107
        assert shots[52]['voiceWindow']==[3312,3355]
        assert all(not shots[n-1]['spokenText'] for n in (23,32,35,36,43,44,48,49))
        profiles=tts.load_profiles(episode_dir=LEGACY[1].parent,ep_cfg=plan)
        cs=tts.extract_cues(OUT/plan['version'],plan,plan['series'],takes,profiles)
        assert len(cs)==33 and len(plan['tts']['unresolved'])==8
        for c,t in zip(cs,[t for t in takes if t.get('speech')],strict=True):
            assert c['id']==t['id'] and c['cache_key']==t['cacheKey'] and c['voice']==t['voice']
            assert c['speech_text']==t['spokenText']==' '.join(s['spokenText'] for s in shots if s['takeId']==t['id'])
            assert c['shot_start']==t['f0'] and c['delay']==t['delay']
        print(stem,'OK • 53 shots • 3360f • 33 matched voice presets')
    old,new=versions
    assert old['beats']==new['beats']
    for a,b in zip(old['shots'],new['shots'],strict=True):
        for key in ('scene','visual','camera','acting','sfx','role','voice','tc','assetNeeds'):
            assert a[key]==b[key]
    assert transcript(new)==(OUT/'EP002_V4_1.txt').read_text(encoding='utf8')
    assert (OUT/'EP002_V4_1.html').read_text(encoding='utf8').count('<details>')==53
    spoken=[t for t in new['takes'] if t['spokenText']]
    assert [row[5] for row in list(wb.worksheets[5].values)[1:]]==[t['spokenText'] for t in spoken]
    print('Changed',sum(a['spokenText']!=b['spokenText'] for a,b in zip(old['shots'],new['shots'])))
    print('Cache',tts.default_cache_dir())
    for t in spoken:
        if 'cacheKey' not in t:continue
        wav,meta=tts._cache_paths(tts.default_cache_dir(),t['cacheKey'])
        if wav.exists() or meta.exists():
            print(t['id'],wav,'metadata:',meta.exists())
            if wav.exists():
                with wave.open(str(wav)) as w:
                    print('WAV seconds',w.getnframes()/w.getframerate(),'target',t['voiceBudgetFrames']/24)
        for f in LEGACY:
            for cue_id in t['legacyIds']:
                candidate=f.parent/'voice'/(cue_id+'.wav')
                if candidate.exists():print('Verify manifest and audition before use:',candidate)
    wb.close()

if __name__=='__main__':
    check()
