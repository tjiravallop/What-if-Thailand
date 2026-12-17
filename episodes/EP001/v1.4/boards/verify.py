from render import O,rows
from production.post_qc import review
import json,subprocess
times=json.loads((O/'timing.json').read_text())
assert len(times)==len(rows)==38 and times[0]['start']==0 and times[-1]['end']==3480
assert times[15]['start']==1320 and times[-1]['start']==3432
assert all(a['end']==b['start'] for a,b in zip(times,times[1:]))
assert [t['bleep_samples'] for t in times if 'bleep_start' in t]==[18000,12000,20000,14000]
assert sum('voice_end' in t for t in times)==35
for t in times:
 if 'voice_end' in t:assert t['start']*2000<=t['voice_start']<t['voice_end']<=t['end']*2000 and t['tempo']==1
srt=(O/'EP001.srt').read_text()
assert srt.count('-->')==35 and srt.count('[ติ๊ด!]')==4
assert all(''.join(r['cc_draft'].split()) in ''.join(srt.split()) for r in rows)
rep=review(O/'EP001.mp4',3480,24)
print(rep['status'],rep.get('errors'),rep.get('sheet'),rep.get('mismatches'))
for c in json.load(open(rep['report_path']))['checks']:
 if c['status']!='PASS':print(c)
