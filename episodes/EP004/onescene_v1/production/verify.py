"""Read-only V3/V3.1 preflight, including real TTS key recomputation."""
import json
import re
import wave
from openpyxl import load_workbook
from build import OUT, SRC, PROFILES, tts, transcript

def check():
    book=load_workbook(OUT/'EP004_V3_1.xlsx',read_only=True)
    original=re.findall(r'^\*\*บทพูด\*\*　(.+)$',SRC.read_text(encoding='utf8'),re.M)
    plans=[]
    for sheet,stem in [(4,'EP004_V3'),(3,'EP004_V3_1')]:
        d=json.loads((OUT/(stem+'.json')).read_text(encoding='utf8'))
        plans.append(d)
        shots,takes=d['shots'],d['takes']
        assert d['gate']=='HOLD' and not d['tts']['enabled']
        assert [s['sourceLine'] for s in shots]==original
        assert len(shots)==44 and sum(bool(s['spokenText']) for s in shots)==32
        assert len(set(t['id'] for t in takes))==len(takes)
        for track in (shots,takes,d['beats']):
            assert [f for s in track for f in range(s['f0'],s['f1']+1)]==list(range(3192))
        for s,row in zip(shots,list(book.worksheets[sheet].values)[1:],strict=True):
            assert s['id']==row[0] and (s['spokenText'] or '—')==row[5]
            assert s['sfx']==row[14] and s['acting']==row[12] and not s['renderReady']
            assert s['frames']==s['f1']-s['f0']+1
            assert [t['id'] for t in takes if s['id'] in t['shotIds']]==s['takeIds']
            assert all(s['f0']<=f<=s['f1'] for f,_ in s['syncEvents'])
            if sheet==4:
                assert s['sourceLine'].partition('　')[2]==s['spokenText']
            if s['spokenText']:
                lo,hi=s['voiceWindow']
                assert s['f0']<=lo<=hi<=s['f1'] and hi-lo+1==s['voiceBudgetFrames']
                assert s['segments'][0]['text']==s['spokenText']
            else:
                assert not s['segments'] and not s['voiceBudgetFrames'] and not s['voiceWindow']
        assert [f for s in shots for f,name in s['syncEvents'] if name=='knockAbove']==[3,13,1588,1598,1608]
        assert [f for s in shots for f,name in s['syncEvents'] if name=='knockBelow']==[43,53,1634,1644,1654]
        assert shots[32]['voiceWindow'][0]==2316 and shots[32]['spokenText']=='กระเป๋าหนู'
        assert shots[43]['frames']==48 and not shots[43]['spokenText']
        assert all(not shots[n-1]['spokenText'] for n in (1,2,24,41))
        assert [s['id'] for s in shots if not s['voice'] and s['spokenText']]==d['tts']['unresolved']
        assert len(d['tts']['unresolved'])==24
        assert {t['castRole'] for t in takes if t.get('castRole')}=={'RUN','BAG','FIX','LAUN'}
        assert all('speech' not in t for t in takes if not t.get('voice'))
        assert sum(bool(t['spokenText']) for t in takes)==31
        assert [t['shotIds'] for t in takes if len(t['shotIds'])>1]==[['S05','S06']]
        for t in takes:
            assert t['spokenText']==' '.join(s['spokenText'] for s in shots if s['id'] in t['shotIds'])
            assert t['voiceBudgetFrames']+t['delay']<=t['frames']
        cs=tts.extract_cues(OUT/d['version'],d,d['series'],takes,PROFILES)
        assert len(cs)==7
        assert sum(t['voiceBudgetFrames'] for t in takes)==sum(s['voiceBudgetFrames'] for s in shots)
        for c,t in zip(cs,[t for t in takes if t.get('speech')],strict=True):
            assert c['id']==t['id'] and c['cache_key']==t['cacheKey'] and c['voice']=='Charon'
            assert c['speech_text']==t['spokenText']==t['normalizedPreview']
            assert c['shot_start']==t['f0'] and c['delay']==t['delay']
            wav,meta=tts._cache_paths(tts.default_cache_dir(),c['cache_key'])
            if wav.exists() or meta.exists():
                print(c['id'],wav,'metadata exists',meta.exists())
                if wav.exists():
                    with wave.open(str(wav)) as w:
                        print('duration',w.getnframes()/w.getframerate(),'budget',t['voiceBudgetFrames']/24)
        print(stem,'PASS • 3192f • 44 shots • 31 spoken takes • 7 Charon')
    base,new=plans
    assert base['beats']==new['beats']
    for a,b in zip(base['shots'],new['shots'],strict=True):
        for k in ('visual','cast','acting','camera','sfx','roles','syncEvents','environment','tc'):
            assert a[k]==b[k]
    assert transcript(new)==(OUT/'EP004_V3_1.txt').read_text(encoding='utf8')
    assert (OUT/'EP004_V3_1.html').read_text(encoding='utf8').count('<details>')==44
    assert [r[5] for r in list(book.worksheets[5].values)[1:]]==[t['spokenText'] for t in new['takes'] if t['spokenText']]
    book.close()
    print('Changed',sum(a['spokenText']!=b['spokenText'] for a,b in zip(base['shots'],new['shots'])))
    print('Cache',tts.default_cache_dir())

if __name__=='__main__':
    check()
