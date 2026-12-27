from pathlib import Path
import csv,numpy as np,parselmouth as pm
from pythaitts.pretrained.makham.paradee_tts import MakHamTTSParadee
d=Path(__file__).resolve().parent
out=d/'output'
out.mkdir(exist_ok=True)
m=MakHamTTSParadee(intra_op_threads=3,speed=.91)
for i,r in enumerate(csv.DictReader((d.parent/'EP001_shot_plan_v1.4.csv').open(encoding='utf-8-sig'))):
 for j,key in enumerate(['vo_before','vo_after']):
  line=r[key].replace('กรุงเทพฯ','กรุงเทพ').replace('อโศก','อะโสก').replace('พร้อมพงษ์','พร้อมพง').replace('…',' ').replace(' ๆ','ๆ')
  if not line:continue
  p=out/f'{i}-{j}.wav'
  if p.exists():continue
  a=m.generate(line)
  a=a/np.max(abs(a))*.8
  s=pm.Sound(a,m.sample_rate)
  pitch={'B':134,'C':117,'ต้น':161,'ชายเสื้อส้ม':127,'ผู้โดยสาร':149}.get(r['speaker'])
  if pitch:s=pm.praat.call(s,'Change gender',125,495,.81,pitch,1.04,1)
  s.resample(48000).save(str(p),'WAV')
  print(i,j,round(s.duration,2),flush=True)
