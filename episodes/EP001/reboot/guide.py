"""Assemble an offline speech-only timing guide from the approved R2 VO stem and B."""
import csv,re,sys,hashlib
from pathlib import Path
import numpy as np
from scipy.io import wavfile
here=Path(__file__).resolve().parent
base=here.parents[2]/'episodes/EP001/v1.4/g6/r2'
def sample(t):
    h,m,s=map(float,t.replace(',','.').split(':'))
    return round((h*3600+m*60+s)*48000)
def clean(t):
    return re.sub('[.?!… /,“”]','',t)
def build(script,out,signature,takes=None):
    out.mkdir(exist_ok=True,parents=True)
    sr,old=wavfile.read(next(base.glob('*-Voice.wav')))
    assert sr==48000 and old.shape==(145*sr,)
    assert hashlib.sha256(signature.read_bytes()).hexdigest()=='abd8317f44c258a4b8101fe50711b761c5fa824a5a7cfe4ae2c9bc6e7194030c'
    sr,sig=wavfile.read(signature)
    assert sr==48000 and sig.shape==(54000,2)
    refs={}
    for block in next(base.glob('*.srt')).read_text().strip().split('\n\n'):
        k,ts,*words=block.splitlines()
        a,b=map(sample,ts.split(' --> '))
        refs[k]=(a,b,''.join(words))
    # Splice at the consonant of ซอมบี้. Keep the whole initial phrase.
    x=np.zeros(144000)
    x[:54000]=sig.mean(axis=1)
    tail=old[13680:100080].astype(float)
    tail[:150]*=np.linspace(0,1,150)
    tail[-720:]*=np.linspace(1,0,720)
    x[56800:56800+len(tail)]=tail
    wavfile.write(out/'EP001-Q02-B.wav',sr,x.astype('int16'))
    guide=np.zeros(3552*2000,dtype='int16')
    report=[]
    for q in csv.DictReader((script/'EP001-voice.csv').open(encoding='utf-8-sig')):
        cid=q['cue']
        start,end=int(q['in_frame'])*2000,int(q['out_exclusive'])*2000
        key=q['source_srt']
        if cid=='Q02':
            data=x
            key='Signature B + G6 1'
        elif key=='ใหม่':
            if not takes:
                report.append((cid,'VM',start,end,0))
                continue
            rate,y=wavfile.read(takes/(cid+'.wav'))
            if rate!=sr or y.ndim!=2 or y.dtype!=np.int16 or not len(y):
                raise ValueError(cid+' format')
            data=y.mean(axis=1)
        else:
            ids=key.split('-')
            first,last=ids[0],ids[-1]
            text=''.join(refs[str(i)][2] for i in range(int(first),int(last)+1))
            assert clean(text)==clean(q['speech_before']+('[ติ๊ด!]' if q['censor']=='True' else '')+q['speech_after']),cid
            data=old[refs[first][0]:refs[last][1]].astype(float)
            # Match at most half a frame of SRT rounding at 24 fps.
            if len(data)>end-start:
                if len(data)-(end-start)>1000: raise ValueError(cid+' rounding')
                data=np.interp(np.linspace(0,len(data)-1,end-start),np.arange(len(data)),data)
            ramp=np.linspace(0,1,96)
            data[:96]*=ramp
            data[-96:]*=ramp[::-1]
        if len(data)>end-start: raise ValueError(cid+' overflow, keep full take for review')
        guide[start:start+len(data)]=np.rint(data)
        report.append((cid,key,start,end,len(data)))
    assert len(report)==37
    wavfile.write(out/'voice.wav',sr,guide)
    with (out/'voice-audit.csv').open('w',encoding='utf-8-sig') as f:
        w=csv.writer(f)
        w.writerow(['cue','source','start_sample','end_exclusive','guide_samples'])
        w.writerows(report)
if __name__=='__main__':build(*map(Path,sys.argv[1:]))
