"""Original stereo music and Foley. Run after render.py test."""
from pathlib import Path
import numpy as np
from scipy import signal
from scipy.io import wavfile
import sys,json
sys.path.insert(0,'../phase_05/motion_15')
import sound

out=Path('output')
sr,dry=wavfile.read(out/'narration.wav')
R=48000
voice=signal.resample_poly(dry.astype(float)/32768,R,sr)
assert len(voice)==R*135
bed=np.zeros((len(voice),2))
rng=np.random.default_rng(612)
tau=np.pi*2
def clock(d):
    return np.arange(round(R*d))/R
def place(at,a,pan=0):
    start=round(R*at)
    block=bed[start:start+len(a)]
    block+=a[:len(block),None]*np.sqrt([1-pan,1+pan])
def filtered(u,l,h):
    a=signal.sosfilt(signal.butter(2,[l,h],fs=R,btype='bandpass',output='sos'),rng.normal(size=len(u)))
    return a/np.std(a)
def hush(at,d,l,h,gain,pan=0):
    u=clock(d)
    place(at,gain*filtered(u,l,h)*np.hanning(len(u)),pan)
def ring(at,f,d,g,pan=0,metal=False):
    u=clock(d)
    ratios=(1,2.33,4.72) if metal else (1,2,3,4)
    wave=sum(np.sin(tau*u*f*m+.15*np.sin(24*u))/(1+i)**1.7 for i,m in enumerate(ratios))
    place(at,g*wave*np.exp(-5*u/d)*(1-np.exp(-490*u)),pan)
def hit(at,g,f):
    u=clock(.85)
    place(at,g*np.sin(tau*(u*f+1.85*(1-np.exp(-85*u))))*np.exp(-9.7*u))
    place(at,.32*g*filtered(u,123,2300)*np.exp(-28*u))
# A slowly beating string pad, interrupted by the reveal.
for at,d,f in [(0,9,73.42),(7,11,55),(16,12,73.42),(26,10,65.4),(34,10,58.27),
 (41,9,55),(48,9,58.27),(55,13,73.42),(66,12,69.3),(76,9,55),
 (83,14,73.42),(95,11,58.27),(106,4,55),(112,11,73.42),(122,10,58.27),(130,5,55)]:
    u=clock(d)
    for j,m in enumerate([1,1.498,2.002,3.001,4.76]):
        for sign in [-1,1]:
            tone=np.sin(tau*(u*(f*m+sign*.17)+.044*np.sin(u*7+j)))
            place(at,.014*tone*np.sin(np.pi*u/d)**.65/(1+j*.47),sign*.66)
for a,z,step in [(0,17,.55),(17,34,.42),(34,41,.48),(44,55,.49),(56,80,.322),(84,101,.47),(112,122,.56)]:
    for j,at in enumerate(np.arange(a,z,step)):
        if j%4 in [0,2]: ring(at,73.42 if j%4==0 else 110,.64,.073)
        if j%8 in [0,3,6]:ring(at, [293.66,440,349.23,329.63,293.66,220,277.18,220][j%8],1.3,.031,.45*np.sin(j))
        if j%4==1:hush(at,.111,3200,6300,.011,.37)
for at in [2.43,5,14.55,27,34.4,42.5,47,55.35,57,65,68,76,81.25,95,109.9,120.6,125.6,130.3,134.52]:
    hit(at,.20,59)
    hush(at-.53,.64,100,1160,.052)
for side in [-.8,.8]:
    for at in range(0,135,9):
        hush(at,15,1200,8400,.007,side)
        hush(at,14,85,315,.011,side)
# Street and train.
for a in (11.2,17.3,23.5,127.5):
    u=clock(4)
    place(a,.046*(np.sin(tau*(64*u+4*u*u))+.32*filtered(u,121,850))*np.hanning(len(u)),.44)
for at in [13.92,19.38,19.68,24.75,26.56,129.92]:
    u=clock(.24)
    place(at,.055*sum(np.sin(tau*f*u) for f in (367,462))*np.hanning(len(u))**.42,-.44)
for at in (21.3,22.5,23.68,24.82):
    ring(at,700-(at-21)*75,.18,.068)
hush(26.4,5,79,1500,.06)
u=clock(4)
place(26.6,.021*np.sin(tau*(1700*u-136*u*u))*np.hanning(len(u)))
for j in range(13):hit(26.7+.11*j+.012*j*j,.075,97)
for at in [37.28,37.97,38.67,40.08,40.76,41.46]:
    hit(at,.19,144);ring(at,371,.32,.094,.1,True)
for at in (41.44,109.58):
    ring(at,659,.76,.12);ring(at+.29,494,.69,.122)
hush(41.94,1.6,410,5300,.045)
hit(43.53,.11,80)
for at in [49.31,49.55,49.82]:
    hit(at,.16,122);ring(at,648,.61,.112,-.27,True)
for at in (3,45,55.31,77.6):
    u=clock(1.36)
    place(at,.059*filtered(u,94,449)*(.7+.3*np.sin(139*u))*np.hanning(len(u)),.36)
# Follow the sample's stride timing exactly through the chase.
sound.mix(out/'foot.wav',json.loads((out/'contacts.json').read_text()))
_,a=wavfile.read(out/'foot.wav')
for at,t0,d,rate in [(31,1.1,3,.73),(44,5,3,.965),(57,7.98,8,.872),(76,5,4,.708)]:
    n=round(d*R)
    bed[at*R:at*R+n]+=.43*a[np.floor(t0*R+np.arange(n)*rate).astype(int)]/32768
for at in np.arange(65,83.4,.142):
    at+=rng.uniform(0,.048)
    hit(at,rng.uniform(.04,.095),rng.uniform(85,179))
    hush(at,.19,390,2740,.018,rng.uniform(-.8,.8))
for at in (55.54,65.3,67.4,72.4,80.55):
    for j in range(6):
        u=clock(1.45)
        pitch=rng.uniform(350,520)*(1+.3*np.sin(4*u)+.012*np.sin(43*u))
        wave=np.sin(tau*np.cumsum(pitch)/R)
        place(at+.06*j,.012*wave*np.hanning(len(u)),.54*np.cos(j))
for at in (84.18,86.5,87.63,90.25,91.5,92.64,93.08,94.24):
    ring(at,831,.54,.07,-.3);ring(at+.092,1109,.47,.06,.23)
for at in (95,98.19,101.54,105.91):
    hush(at,.34,460,4400,.047)
    ring(at,1397,.12,.038)
for j,at in enumerate([116.05,116.79,117.42,118.89,119.35,120.66]):
    ring(at,[293,330,349,440,466,554][j],1.35,.125,j*.17-.45,True)
# Duck against a smoothed voice envelope with 100 ms lookahead.
activity=(np.max(abs(voice.reshape(-1,480)),axis=1)>.028).astype(float)
activity=signal.convolve(activity,np.hanning(35)/17,mode='same')
bed*=np.repeat(1-.47*activity,480)[:,None]
bed[:4800]*=np.linspace(0,1,4800)[:,None]
bed[-9600:]*=np.linspace(1,0,9600)[:,None]
stereo=voice[:,None]+bed
peak=np.max(abs(stereo))
print('peak',peak,'speech and bed RMS',np.std(voice),np.std(bed))
wavfile.write(out/'mix.wav',R,(stereo*(30900/max(peak,.88))).astype('int16'))
