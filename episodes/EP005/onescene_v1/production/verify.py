"""Read-only V3/V3.1 preflight, including real TTS key recomputation."""
import json
import re
import wave
from openpyxl import load_workbook
from build import OUT, SRC, PROFILES, tts, transcript

def check():
    book=load_workbook(OUT/'EP005_V3_1.xlsx',read_only=True)
    original=re.findall(r'^\*\*บทพูด\*\*　(.+)$',SRC.read_text(encoding='utf8'),re.M)
    plans=[]
    for sheet,stem in [(4,'EP005_V3'),(3,'EP005_V3_1')]:
        d=json.loads((OUT/(stem+'.json')).read_text(encoding='utf8'))
        plans.append(d)
        shots,takes=d['shots'],d['takes']
        assert d['gate']=='HOLD' and not d['tts']['enabled']
        assert [s['sourceLine'] for s in shots]==original
        assert len(shots)==45 and sum(bool(s['spokenText']) for s in shots)==22
        assert len(set(t['id'] for t in takes))==len(takes)
        for track in (shots,takes,d['beats']):
            assert [f for s in track for f in range(s['f0'],s['f1']+1)]==list(range(3240))
        for s,row in zip(shots,list(book.worksheets[sheet].values)[1:],strict=True):
            assert s['id']==row[0] and (s['spokenText'] or '—')==row[5]
            assert s['sfx']==row[14] and s['acting']==row[12] and not s['renderReady']
            assert s['tc']==row[1] and s['camera']==row[13] and s['assetNeeds']==row[15]
            assert row[18]==s['takeId'] and row[19]==s['status']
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
        events={name:f for s in shots for f,name in s['syncEvents']}
        assert events['ding3']==0 and events['titleIn']==72 and events['titleLastFrame']==239
        assert events['pullUp']-events['ding4']==6
        assert [n for n,s in enumerate(shots,1) if any(e.startswith('ding') for _,e in s['syncEvents'])]==[1,16,26,35,39]
        assert events['ding6']==2448 and shots[33]['frames']+shots[34]['frames']==168
        assert d['mixWindows']==[dict(mode='noMusic',f0=1992,f1=2591),dict(mode='silence',f0=2424,f1=2447),
                                 dict(mode='silence',f0=3192,f1=3239)]
        assert all(not s['voice'] for s in shots[13:40])
        assert all('noMusic' in s['mixNotes'] for s in shots[28:36])
        assert shots[44]['frames']==48 and not shots[44]['spokenText']
        assert all(not shots[n-1]['spokenText'] for n in (1,2,14,15,16,26,34,35,36,42))
        assert [s['id'] for s in shots if s['voice']]==['S03','S04','S12','S41']
        assert shots[42]['role']=='RID' and shots[43]['role']=='CARE'
        assert shots[43]['cast']['CARE']=='10/10B' and shots[43]['spokenText'].endswith('แล้ว')
        assert {s['role'] for s in shots}=={'—','RID','LAUN','B','C','D','CARE'}
        assert [sum(s['role']==role for s in shots) for role in ('RID','LAUN','CARE')]==[12,5,1]
        assert [s['id'] for s in shots if not s['voice'] and s['spokenText']]==d['tts']['unresolved']
        assert len(d['tts']['unresolved'])==18
        assert {t['castRole'] for t in takes if t.get('castRole')}=={'RID','CARE','LAUN'}
        assert all('speech' not in t for t in takes if not t.get('voice'))
        assert sum(bool(t['spokenText']) for t in takes)==22
        assert [t['shotIds'] for t in takes if len(t['shotIds'])>1]==[]
        for t in takes:
            assert t['spokenText']==' '.join(s['spokenText'] for s in shots if s['id'] in t['shotIds'])
            assert t['voiceBudgetFrames']+t['delay']<=t['frames']
        cs=tts.extract_cues(OUT/d['version'],d,d['series'],takes,PROFILES)
        assert len(cs)==4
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
        print(stem,'PASS • 3240f • 45 shots • 22 spoken takes • 4 Charon')
    base,new=plans
    assert base['beats']==new['beats']
    assert len(book.worksheets)==7
    for row,a,b in zip(list(book.worksheets[2].values)[1:],base['shots'],new['shots'],strict=True):
        assert (row[0],row[3],row[4])==(a['id'],a['sourceLine'],b['spokenText'] or '—')
    html=(OUT/'EP005_V3_1.html').read_text(encoding='utf8')
    assert html.count('<section id=')==7 and all(s['spokenText'] in html for s in new['shots'])
    for a,b in zip(base['shots'],new['shots'],strict=True):
        for k in ('visual','cast','acting','camera','sfx','roles','syncEvents','environment','tc'):
            assert a[k]==b[k]
    assert transcript(new)==(OUT/'EP005_V3_1.txt').read_text(encoding='utf8')
    assert (OUT/'EP005_V3_1.html').read_text(encoding='utf8').count('<details>')==45
    assert [r[5] for r in list(book.worksheets[5].values)[1:]]==[t['spokenText'] for t in new['takes'] if t['spokenText']]
    book.close()
    print('Changed',sum(a['spokenText']!=b['spokenText'] for a,b in zip(base['shots'],new['shots'])))
    print('Cache',tts.default_cache_dir())

if __name__=='__main__':
    check()
