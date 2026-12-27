"""Assemble review media from rendered stills, motion frames and an offline speech stem."""
from cuts import LIVE, REELS, spans
import csv,sys,subprocess as sp
from pathlib import Path
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter,sosfilt
script,folder,motion=map(lambda x:Path(x).resolve(),sys.argv[1:])
shots=list(csv.DictReader((script/'EP001-shots.csv').open(encoding='utf-8-sig')))
live={f'Q{n:02}' for n in LIVE}
def clock(seconds):
    val=round(seconds*100)
    return f'0:{val//6000:02}:{val//100%60:02}.{val%100:02}'
def seconds(t):
    h,m,s=t.replace(',','.').split(':')
    return int(h)*3600+int(m)*60+float(s)
ass="""[Script Info]
ScriptType: v4.00+
PlayResX: 540
PlayResY: 960
[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Main,Noto Sans Thai,37,&H00FFFFFF,&H00FFFFFF,&H00100C09,&H65000000,-1,0,0,0,100,100,0,0,1,2.5,1,2,30,30,159,1
Style: Note,Noto Sans Thai,22,&H00C8EBFC,&H00FFFFFF,&H00100C09,&H65000000,-1,0,0,0,100,100,0,0,3,4,0,8,12,12,12,1
[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
def line(a,b,style,text):
    return f'Dialogue: 0,{clock(a)},{clock(b)},{style},,0,0,0,,{text}\n'
for cue in (script/'EP001.srt').read_text().strip().split('\n\n'):
    k,t,*words=cue.splitlines()
    a,b=map(seconds,t.split(' --> '))
    txt=r'\N'.join(words).replace('เย็นวันนั้น… ต้นลุก',r'เย็นวันนั้น…\Nต้นลุก')
    ass+=line(a,b,'Main',txt)
gaps={r['cue'] for r in csv.DictReader((folder/'voice-audit.csv').open(encoding='utf-8-sig')) if r['source']=='VM'}
for q in shots[:-1]:
    k=q['cue']
    pending=k in gaps
    note='รอเสียงพูด' if pending else 'ทดสอบโมชั่น' if k in live else 'ภาพบอร์ด'
    start,end=int(q['start'])/24,int(q['end'])/24
    ass+=line(start,end,'Note',f'{k}    •    เหตุการณ์สมมติ    /    {note}')
    if k in ['Q02','Q03','Q06','Q08','Q11','Q27','Q38']:
        label=dict(Q02='WHAT IF THAILAND',Q03='วันที่ 7  •  อโศก',Q06='วันแรก  /  เช้าวันศุกร์',
                   Q08='เย็นวันเดียวกัน',Q11='17:45   •   อโศก',Q27='พร้อมพงษ์',Q38='18:01')[k]
        ass+=line(start,end,'Note',r'{\an8\pos(270,101)\fs33\c&H58CAFF&}'+label)
ass+=line(0,3,'Note',r'{\an7\pos(34,97)\fs26}ก่อนถึงพร้อมพงษ์')
(folder/'review.ass').write_text(ass)

# Temporary Foley cues only. The four censor beeps are part of the speech takes.
rate,vo=wavfile.read(folder/'voice.wav')
assert rate==48000 and vo.shape==(3552*2000,)
fx=np.zeros(len(vo))
rng=np.random.default_rng(17)
def effect(t,duration,level,band):
    i=round(t*rate)
    t=np.arange(round(duration*rate))/rate
    if isinstance(band,tuple):
        noise=rng.normal(size=len(t))
        x=sosfilt(butter(3,band,fs=rate,btype='bandpass',output='sos'),noise)
    else:
        x=np.sin(2*np.pi*t*band)
    env=np.clip(np.minimum(t,duration-t)/min(.03,duration/4),0,1)
    fx[i:i+len(t)] += x*env*level/np.std(x)
for start,end in [(0,2.96),(39,95)]:
    effect(start,end-start,.018,(67,262))
    for t in np.arange(start+.15,end-.3,.64):
        effect(t,.09,.023,(90,480))
        effect(t+.13,.053,.013,(130,550))
for t,d in [(3,14),(17,6),(35,4),(95,26),(139,8)]:
    effect(t,d,.011,(181,910))
for t in [6.15,7.15,11.1,12.1,12.95]:
    effect(t,.089,.026,1220)
for t in [16.82,21.33,22.14]:
    for f in [402,498]:effect(t,.29,.022,f)
for t in [27.39,27.72,28.56,121.1,125.1,130.02,134.2,135.6,136.3]:
    effect(t,.11,.028,940)
    effect(t+.08,.14,.023,1480)
for t in [2.7,58,60.2,79,101.89,146.48]:
    effect(t,.23,.071,(61,186))
    effect(t,.078,.028,(210,2780))
for t in np.arange(85,92.4,.295):
    effect(t,.129,.047,(82,390))
for t in [94.7,139.58]:
    effect(t,.46,.03,(1510,4310))
for t in [106.27,106.75]:
    effect(t,.31,.048,(2440,2590))
# Train approaching E4 and pneumatic opening over Q29 local frames 4–22.
effect(35,4,.017,(60,241))
for t in [35.45,35.92,36.49,37.18,38.04]:
    effect(t,.12,.026,(96,438))
effect(37.98,.84,.009,(1255,1323))
effect((2472+4)/24,18/24,.025,(690,3310))
effect((2472+22)/24,.12,.045,(78,360))
mix=vo.astype(float)/32768+fx
wavfile.write(folder/'scratch.wav',rate,(mix*(30200/max(1,np.abs(mix).max()))).astype('int16'))
dest='EP001-Reboot-G1.mp4'
with sp.Popen(['ffmpeg','-y','-v','error','-f','image2pipe','-framerate','24','-vcodec','mjpeg',
               '-i','-','-i','scratch.wav','-vf','scale=540:960:flags=lanczos,ass=review.ass,format=yuv420p',
               '-c:v','libx264','-threads','4','-preset','veryfast','-crf','18','-af','volume=6.3dB,aresample=192000,alimiter=limit=0.70:attack=5:release=70:level=0:latency=1,aresample=48000','-c:a','aac','-b:a','144k',
               '-movflags','+faststart',dest],cwd=folder,stdin=sp.PIPE) as proc:
    for row in shots:
        k=row['cue']
        image=(folder/(k+'.jpg')).read_bytes()
        for i in range(int(row['end'])-int(row['start'])):
            proc.stdin.write((motion/f'{k}-{i:03}.jpg').read_bytes() if k in live else image)
    proc.stdin.close()
    if proc.wait():raise RuntimeError('review encode failed')

# Keep both audio and video cuts on the original 24 fps boundaries.
for name in REELS:
    sections=spans(shots,name)
    filters=[]
    pairs=[]
    for i,(start,end) in enumerate(sections):
        filters.append(f'[0:v]trim=start_frame={start}:end_frame={end},setpts=PTS-STARTPTS[v{i}]')
        filters.append(f'[0:a]atrim=start_sample={start*2000}:end_sample={end*2000},asetpts=PTS-STARTPTS[a{i}]')
        pairs.append(f'[v{i}][a{i}]')
    filters.append(''.join(pairs)+f'concat=n={len(pairs)}:v=1:a=1[v][a]')
    sp.run(['ffmpeg','-v','error','-y','-i',dest,'-filter_complex',';'.join(filters),
            '-map','[v]','-map','[a]','-c:v','libx264','-threads','4','-crf','16','-preset','veryfast',
            '-c:a','aac','-b:a','144k','-movflags','+faststart',f'EP001-Reboot-{name}.mp4'],cwd=folder,check=True)
