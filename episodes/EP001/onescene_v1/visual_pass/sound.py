"""Internal preview foley only. Keep picture and voice cues at 2,000 samples per frame."""
from render import *
import numpy as np
from scipy.signal import butter,sosfilt
from scipy.io.wavfile import write
rate=48000
mix=np.zeros((135*rate,2))
rng=np.random.default_rng(47)
def add(frame,seconds,level,freq=0,end=None,band=None,decay=4,pan=0):
 a=round(frame*2000)
 t=np.arange(round(seconds*rate))/rate
 if band:
  x=sosfilt(butter(3,band,fs=rate,btype='bandpass',output='sos'),rng.normal(size=len(t)))
  x=x/(x.std()*3)
 else:
  x=np.sin(2*np.pi*t*(freq+.5*((end or freq)-freq)*t/seconds))
 x*=level*np.minimum(t*800,1)*np.exp(-t/seconds*decay)*np.minimum((seconds-t)*80,1)
 mix[a:a+len(x)]+=x[:,None]*np.sqrt([1-pan,1+pan])
for s in shots:
 for cue in s['audioEvents']:
  i=cue['frame'];e=cue['event']
  if e=='rail_ring':
   for hz in (487,932,1602):add(i,.69,.042,hz)
  if e in ('case_hit','body_bump','radio_hit','taxi_thud','bus_fold','shoe_land','arm_grab','latch','belt_brush','ptt_click','unlock') or e.startswith('knock'):
   add(i,.184,.14,159,46)
   add(i,.16,.28,band=[450,4900])
   if e=='radio_hit':add(i+3,.12,.18,band=[1500,6200])
  if e in ('door_slide','brake_air','radio_scrape','radio_static','cloth_twitch','brake'):
   add(i,.50 if i!=1723 else .18,.15,band=[800,6200],decay=2)
  if e in ('notification','gate_beep','plan_chime'):
   add(i,.195,.064,1260,decay=1.9)
  if e=='engine_left':add(i,1.62,.085,97,243,decay=1.8,pan=-.3)
  if e=='horn_boundary':
   for hz in (365,447):add(i,.35,.034,hz,decay=1.2)
for i in range(1,36,6):add(i,.121,.088,band=[80,850],pan=.34)
base=np.frombuffer(sp.check_output(['ffmpeg','-loglevel','error','-i',str(src/'orig.mp4'),'-vn','-f','f32le','-ar','48000','-ac','2','-']),dtype='<f4').reshape(-1,2)
mix+=base[:len(mix)]*.88
voice=src/'EP001_V5_1_Voice_Full.wav'
if voice.exists() and os.environ.get('USE_V51')=='1':
 v=np.frombuffer(sp.check_output(['ffmpeg','-loglevel','error','-i',str(voice),'-f','f32le','-ar','48000','-ac','2','-']),dtype='<f4').reshape(-1,2)
 assert len(v)==len(mix)
 mix=mix*.49+v
mix*=min(1,.83/abs(mix).max())
mix[-2500:-2000]*=np.linspace(1,0,500)[:,None];mix[-2000:]=0
write(out/'internal.wav',rate,(mix*32767).astype('int16'))
