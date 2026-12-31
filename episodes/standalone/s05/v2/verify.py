"""Verify the five offline plans. Optional argument checks the review exports."""
import hashlib
import json
from html import escape
from pathlib import Path
import sys
import zipfile

base = Path(__file__).resolve().parent
out = Path(sys.argv[1]) if len(sys.argv) > 1 else None
if out:
    import fitz
    import openpyxl

def tc(frame):
    return f'{frame//1440:02}:{frame//24%60:02}+{frame%24:02}'

for episode, (count, seconds, cues) in enumerate([
        (45,115,30), (45,118,29), (41,109,28), (44,124,35), (44,118,29)],1):
    d = base / f'{episode:02}'
    name = f'S05_{episode:02}_V2'
    p = json.loads((d / (name+'.json')).read_text())
    assert p['version']=='V2' and p['fps']==24 and p['gate']=='HOLD' and not p['tts']['enabled']
    source = (d/'shots.psv').read_bytes()
    assert hashlib.sha256(source).hexdigest()==p['sourceSHA256']
    rows = [line.split('|') for line in source.decode().splitlines() if not line.startswith('#')]
    assert len(p['shots'])==len(p['takes'])==len(rows)==len(p['beats'])==count
    frame = 0
    words, windows = [], []
    for i,(row,s,t,beat) in enumerate(zip(rows,p['shots'],p['takes'],p['beats']),1):
        end = frame+int(float(row[0])*24)
        assert s['tc']==tc(frame)+'–'+tc(end)
        assert s['id']==beat['id']==f'S{i:02}' and s['takeId']==t['id']==name+'_'+s['id']
        assert all((item['f0'],item['f1'])==(frame,end-1) for item in (s,t,beat))
        assert s['syncEvents']==t['syncEvents'] and all(frame<=k<end for k,_ in t['syncEvents'])
        assert not s['renderReady'] and row[1:5]==[s[k] for k in ('visual','camera','acting','sfx')]
        assert row[7]==s['spokenText']==t['spokenText'] and row[8]==t['direction']==s['direction']
        if row[7]:
            assert s['voice']==t['voice']=='Charon' and t['normalizedPreview']==row[7]
            lo,hi = s['voiceWindow']
            assert (lo,hi)==(frame+s['lead'],end-1-s['tail'])
            assert hi-lo+1==s['voiceBudgetFrames']==t['voiceBudgetFrames']>0
            assert all(hi<k for k,event in s['syncEvents'] if event=='cutBlack')
            words.append(row[7])
            windows.append([lo,hi])
        else:
            assert s['voiceWindow'] is None and not s['voiceBudgetFrames']
        frame = end
    assert frame==p['totalFrames']==seconds*24
    assert p['mixWindows']==windows and len(words)==cues
    assert words==(d/'voice.txt').read_text().splitlines()
    if out:
        html = (out/(name+'.html')).read_text()
        book = openpyxl.load_workbook(out/(name+'.xlsx'))
        assert book['Shots'].max_row==count+1
        assert words==[r[2].value for r in list(book['Charon'].rows)[1:]]
        with fitz.open(out/(name+'.pdf')) as pdf:
            assert len(pdf)==8
            pages=[page.get_text() for page in pdf]
            for j,s in enumerate(p['shots'],2):
                r=book['Shots'][j]
                assert [r[k].value for k in (1,2,5,6,8,13)]==[s['id'],s['tc'],s['visual'],s['spokenText'] or '—',s['direction'],s['sfx']]
                assert s['id'] in pages[int(s['scene'][0])-1] and escape(s['visual']) in html
        with zipfile.ZipFile(out/(name+'.zip')) as z:
            assert z.testzip() is None
            for file in [*d.glob('*.*'),*(out/(name+ext) for ext in ['.pdf','.xlsx','.html'])]:
                assert z.read(file.name)==file.read_bytes()
    print(name,'PASS',count,frame,cues)
