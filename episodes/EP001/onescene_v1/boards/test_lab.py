import lab
from lab import timings, closure, partition, Path, np
import tempfile,wave
from unittest.mock import patch
with tempfile.TemporaryDirectory() as tmp, patch.object(lab,'work',Path(tmp)):
 d=Path(tmp)
 for k,length,gap in [('V51_S34',96,48),('V51_S48',120,60)]:
  y=np.zeros(1000*length,dtype='<i2')
  y[2000:(gap-12)*1000]=15000;y[gap*1000:-4000]=15000
  with wave.open(str(d/(k+'.wav')),'wb') as w:
   w.setparams((1,2,24000,0,'NONE',''));w.writeframes(y.tobytes())
 result=timings(d,{})
 for key in ('V51_S34','V51_S48'):
  print(key,result[key]['estimatedOffset'])
  assert result[key]['estimatedOffset']==0
 assert result['V51_S48']['pauseClear']
assert closure({13,14})=={13,14,1,2,47}
a,b=partition(range(1,50),2)
assert not a&b and a|b==set(range(1,50))
assert closure({13}) <= a or closure({13}) <= b
