import numpy as np
from scipy import signal as s
R=48000
y=np.zeros(2*R)
rng=np.random.default_rng(34)
def put(t,d,amp,f=0,b=None,decay=0,attack=.008,tail=.05):
 a=round(t*R);n=round(d*R);x=np.arange(n)/R
 if b:
  u=s.sosfilt(s.butter(3,b,fs=R,btype='bandpass',output='sos'),rng.normal(size=n));u/=np.std(u)
 else:
  w=f(x) if callable(f) else np.full(n,f)
  u=np.sin(np.cumsum(w)*(2*np.pi/R))
 env=np.clip(np.minimum(x/attack,(d-x)/tail),0,1)
 y[a:a+n]+=amp*u*env*np.exp(-decay*x)
def tap(t,g=1):
 put(t,.2,.066*g,lambda x:78+94*np.exp(-x*45),decay=22,attack=.002)
 put(t,.12,.034*g,b=[430,3100],decay=38,attack=.001)
def ping(t,g=1):
 for o,f in [(0,749),(.098,1122)]:
  put(t+o,.55,.058*g,f,decay=8)
  put(t+o,.45,.017*g,2*f,decay=12)

def effect(name):
 y.fill(0)
 if name=='ping':
  ping(0)
  d=.66
 elif name=='step':
  tap(0)
  d=.21
 elif name=='impact':
  put(0,.45,.12,64,decay=7)
  put(.05,.31,.033,b=[260,1100],decay=14)
  d=.46
 elif name=='rush':
  put(0,.89,.036,b=[900,5700],attack=.18,tail=.6)
  d=.9
 elif name=='pulse':
  put(0,.44,.132,lambda x:58+20*np.exp(-x*21),decay=9)
  put(.17,.24,.07,77,decay=15)
  d=.45
 elif name=='siren':
  put(0,1.35,.014,lambda x:1260+230*np.sin(x*2),attack=.43,tail=.56)
  d=1.36
 else:
  raise ValueError(name)
 return y[:round(R*d),None].copy()
