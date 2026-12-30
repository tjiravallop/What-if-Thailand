"""Read-only V3/V3.1 preflight, including real TTS key recomputation."""
import json
import re
import wave
from openpyxl import load_workbook
from build import OUT, SRC, PROFILES, tts, transcript

def check():
    book=load_workbook(OUT/'EP003_V3_1.xlsx',read_only=True)
    original=re.findall(r'^\*\*บทพูด\*\*  (.+)$',SRC.read_text(encoding='utf8'),re.M)
    plans=[]
    for sheet,stem in [(4,'EP003_V3'),(3,'EP003_V3_1')]:
        d=json.loads((OUT/(stem+'.json')).read_text(encoding='utf8'))
        plans.append(d)
        shots,takes=d['shots'],d['takes']
        assert d['gate']=='HOLD' and not d['tts']['enabled']
        assert [s['sourceLine'] for s in shots]==original
        assert len(shots)==47 and sum(bool(s['spokenText']) for s in shots)==32
        assert len(set(t['id'] for t in takes))==len(takes)
        for track in (shots,takes,d['beats']):
            assert [f for s in track for f in range(s['f0'],s['f1']+1)]==list(range(3576))
        for s,row in zip(shots,list(book.worksheets[sheet].values)[1:],strict=True):
            assert s['id']==row[0] and (s['spokenText'] or '—')==row[5]
            assert s['sfx']==row[14] and s['acting']==row[12] and not s['renderReady']
            assert s['frames']==s['f1']-s['f0']+1
            assert [t['id'] for t in takes if s['id'] in t['shotIds']]==s['takeIds']
            assert all(s['f0']<=f<=s['f1'] for f,_ in s['syncEvents'])
            if sheet==4:
                raw=re.sub(r'\([^)]*\) *','',s['sourceLine'])
                spoken=' '.join(p.partition(' ')[2] for p in raw.split(' / '))
                assert spoken==s['spokenText'],(s['id'],spoken)
        assert d['countdownFrames']==list(range(2376,2593,24))
        assert shots[23]['voiceBudgetFrames']==55 and shots[14]['voiceWindow'] is None
        assert shots[36]['frames']==240 and shots[46]['frames']==48 and not shots[46]['spokenText']
        assert [s['id'] for s in shots if not s['voice'] and s['spokenText']]==d['tts']['unresolved']
        assert len(d['tts']['unresolved'])==8
        assert all('speech' not in t for t in takes if t.get('castRole'))
        assert sum(bool(t['spokenText']) for t in takes)==30
        cs=tts.extract_cues(OUT/d['version'],d,d['series'],takes,PROFILES)
        assert len(cs)==22
        assert [c['shot_start']+c['delay'] for c in cs if '_S37_' in c['id']]==[2784,2880]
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
        print(stem,'PASS • 3576f • 47 shots • 30 spoken takes • 22 Charon')
    base,new=plans
    assert base['beats']==new['beats']
    for a,b in zip(base['shots'],new['shots'],strict=True):
        for k in ('visual','cast','acting','camera','sfx','roles','syncEvents','environment','tc'):
            assert a[k]==b[k]
    assert transcript(new)==(OUT/'EP003_V3_1.txt').read_text(encoding='utf8')
    assert (OUT/'EP003_V3_1.html').read_text(encoding='utf8').count('<details>')==47
    assert [r[5] for r in list(book.worksheets[5].values)[1:]]==[t['spokenText'] for t in new['takes'] if t['spokenText']]
    book.close()
    print('Changed',sum(a['spokenText']!=b['spokenText'] for a,b in zip(base['shots'],new['shots'])))
    print('Cache',tts.default_cache_dir())

if __name__=='__main__':
    check()
