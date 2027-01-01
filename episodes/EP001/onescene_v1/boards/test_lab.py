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

# Review inserts must match duration, provenance and the actual file. Locked
# references must remain excluded even with an otherwise valid job.
import json
with tempfile.TemporaryDirectory() as folder:
 d=Path(folder)
 shot=lab.rows[35]
 (d/'video.mp4').write_bytes(b'test only')
 job=dict(shot='S36',action='preview',aspect='9:16',fps=24,start=shot['f0'],
          frames=shot['frames'],sha256=lab.hashof(d/'video.mp4'),target='route')
 qa=dict(passed=True,aspects={'9:16':{'passed':True}},target='route')
 (d/'readcheck.json').write_text(json.dumps(qa))
 def check(changes,ids,valid=False):
  (d/'job.json').write_text(json.dumps({**job,**changes}))
  try:
   result=lab.check_insert(d,ids)
  except ValueError:
   if valid:raise
  else:
   assert valid and result==(36,d/'video.mp4')
 with patch('assemble.probe',return_value=[dict(codec_name='h264',width=540,height=960,avg_frame_rate='24/1',nb_read_frames='84')]):
  check({},[36],True)
  check(dict(sha256='wrong'),[36])
  check(dict(shot='S06',start=216,frames=72),[6])
  check(dict(frames=85),[36])
  check(dict(aspect='16:9'),[36])
  check(dict(target='another'),[36])
  check(dict(source='wit-route',cue={'keys':[]}),[36])
  check({},[35])
  qa['passed']=False
  (d/'readcheck.json').write_text(json.dumps(qa))
  check({},[36])
print('PASS isolated insert gates')

# A matching filename, clip digest or visual key alone cannot prove the rig.
from rig_guard import require_clip, stamp, verify, STAMP, ORIGINAL
with tempfile.TemporaryDirectory() as folder:
 clip=Path(folder)/'S06.mp4'
 clip.write_bytes(b'review')
 digest=lab.hashof(clip)
 verify(clip,digest)
 try:
  verify(clip,'0'*64)
 except ValueError:pass
 else:raise AssertionError('modified rig accepted')
 for n,origin,valid in [(6,{},False),(6,{'rigF':'old'},False),
                        (6,stamp(19),False),(19,stamp(6),False),
                        (19,{'lockedOriginal':ORIGINAL},True),(6,{'rigF':STAMP},True)]:
  clip.with_suffix('.json').write_text(json.dumps(dict(origin,sha256=digest,key='same')))
  try:require_clip(clip,n)
  except ValueError:assert not valid
  else:assert valid
 clip.write_bytes(b'changed')
 try:require_clip(clip,6)
 except ValueError:pass
 else:raise AssertionError('modified clip accepted')
print('PASS Rig F input and clip guards')
