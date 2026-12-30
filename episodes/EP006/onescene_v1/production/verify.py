"""Read-only V3/V3.1 preflight, including real TTS key recomputation."""
import json
import re
import wave
from openpyxl import load_workbook
from build import OUT, SRC, tts, transcript

def check():
    book=load_workbook(OUT/'EP006_V3_1.xlsx',read_only=True)
    original=re.findall(r'^\*\*บทพูด\*\*　(.+)$',SRC.read_text(encoding='utf8'),re.M)
    plans=[]
    for sheet,stem in [(4,'EP006_V3'),(3,'EP006_V3_1')]:
        d=json.loads((OUT/(stem+'.json')).read_text(encoding='utf8'))
        plans.append(d)
        shots,takes=d['shots'],d['takes']
        assert d['gate']=='HOLD' and not d['tts']['enabled']
        assert [s['sourceLine'] for s in shots]==original
        assert len(shots)==51 and sum(bool(s['spokenText']) for s in shots)==35
        assert len(set(t['id'] for t in takes))==len(takes)
        for track in (shots,takes,d['beats']):
            assert [f for s in track for f in range(s['f0'],s['f1']+1)]==list(range(3576))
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
        events=[(f,name) for s in shots for f,name in s['syncEvents']]
        assert [f for f,name in events if name=='spoon']==[2276,2288,2468]
        assert [f for f,name in events if name in ('glass','glassSoft')]==[3212,3332,3344]
        assert [f for f,name in events if name=='skipSecondTap']==[2480,3224]
        assert shots[49]['voiceWindow']==[3428,3519]
        assert shots[49]['internalPauseFrames']==10 and shots[49]['speechOnlyFrames']==82
        assert shots[49]['spokenText'].startswith('แล้วคุณล่ะครับ…')
        assert [f for f,name in events if name in ('pause','resume')]==[3456,3466]
        assert shots[50]['frames']==48 and not shots[50]['spokenText']
        assert d['mixWindows']==[dict(mode='noMusic',f0=1520,f1=2087),dict(mode='noMusic',f0=2580,f1=3575),
                                 dict(mode='silence',f0=3528,f1=3575)]
        assert [s['id'] for s in shots if s['voice']=='Charon']==['S03','S04','S05','S06','S07','S32','S50']
        assert [s['id'] for s in shots if s['voice']=='Fenrir']==['S40','S41','S44','S45','S46','S48']
        assert [s['id'] for s in shots if not s['voice'] and s['spokenText']]==d['tts']['unresolved']
        assert len(d['tts']['unresolved'])==22
        assert [t['id'] for t in takes if t.get('reuseOnly')]==d['tts']['reuseOnly']
        assert [t['shotIds'][0] for t in takes if t.get('reuseOnly')]==['S43','S44']
        assert all('speech' not in t for t in takes if t.get('reuseOnly'))
        assert takes[42]['spokenText']=='พี่… ไปโรงพยาบาลหน่อยครับ'
        assert takes[43]['cacheKey']==('496f336cfacc74b7a9e12ecfff04f2bce0853cc0c773dd7c5abdec27bb8570bd' if sheet==4
                                      else 'c35ba67e6397f8c9df1ddafa62ee05681fab3d18bdc3445e7e8b81eb7c80b068')
        assert takes[2]['cacheKey']=='d067b09e68370f90c88b4cb0d4192587b3981ea83ce1c5fdb2152c1c20cfdfca'
        assert {t['castRole'] for t in takes if t.get('castRole')}=={'RID','CARE','LAUN','G02'}
        assert [sum(s['role']==role for s in shots) for role in ('RID','LAUN','CARE')]==[9,5,7]
        assert shots[0]['cast']['CARE']=='10/10B' and shots[42]['cast']['G02']=='W08/T08'
        assert all(s['cast']['TAX']=='24/24A' for s in shots if s['role']=='TAX')
        assert all('speech' not in t for t in takes if not t.get('voice'))
        assert sum(bool(t['spokenText']) for t in takes)==35
        assert [t['shotIds'] for t in takes if len(t['shotIds'])>1]==[]
        for t in takes:
            assert t['spokenText']==' '.join(s['spokenText'] for s in shots if s['id'] in t['shotIds'])
            assert t['voiceBudgetFrames']+t['delay']<=t['frames']
        profiles=tts.load_profiles()
        profiles['characters'].update(d['tts']['profileOverrides']['characters'])
        cs=tts.extract_cues(OUT/d['version'],d,d['series'],takes,profiles)
        assert len(cs)==12
        assert sum(t['voiceBudgetFrames'] for t in takes)==sum(s['voiceBudgetFrames'] for s in shots)
        for c,t in zip(cs,[t for t in takes if t.get('speech')],strict=True):
            assert c['id']==t['id'] and c['cache_key']==t['cacheKey'] and c['voice']==t['voice']
            assert c['speech_text']==t['spokenText']==t['normalizedPreview']
            assert c['shot_start']==t['f0'] and c['delay']==t['delay']
            wav,meta=tts._cache_paths(tts.default_cache_dir(),c['cache_key'])
            if wav.exists() or meta.exists():
                print(c['id'],wav,'metadata exists',meta.exists())
                if wav.exists():
                    with wave.open(str(wav)) as w:
                        print('duration',w.getnframes()/w.getframerate(),'budget',t['voiceBudgetFrames']/24)
        print(stem,'PASS • 3576f • 51 shots • 35 lines • 7 Charon / 5 Fenrir / 2 reuse / 21 pending')
    base,new=plans
    assert base['beats']==new['beats']
    assert len(book.worksheets)==7
    for row,a,b in zip(list(book.worksheets[2].values)[1:],base['shots'],new['shots'],strict=True):
        assert (row[0],row[3],row[4])==(a['id'],a['sourceLine'],b['spokenText'] or '—')
    html=(OUT/'EP006_V3_1.html').read_text(encoding='utf8')
    assert html.count('<section id=')==7 and all(s['spokenText'] in html for s in new['shots'])
    for a,b in zip(base['shots'],new['shots'],strict=True):
        for k in ('visual','cast','acting','camera','sfx','roles','syncEvents','environment','tc'):
            assert a[k]==b[k]
    assert transcript(new)==(OUT/'EP006_V3_1.txt').read_text(encoding='utf8')
    assert (OUT/'EP006_V3_1.html').read_text(encoding='utf8').count('<details>')==51
    assert [r[5] for r in list(book.worksheets[5].values)[1:]]==[t['spokenText'] for t in new['takes'] if t['spokenText']]
    book.close()
    print('Changed',sum(a['spokenText']!=b['spokenText'] for a,b in zip(base['shots'],new['shots'])))
    print('Cache',tts.default_cache_dir())

if __name__=='__main__':
    check()
