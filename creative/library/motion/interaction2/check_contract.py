"""Run with the evidence directory and an optional read-only 04 selector directory."""
import json
import sys
from pathlib import Path
import jsonschema
base=Path(sys.argv[1])
schema=json.loads(Path(__file__).with_name('contract.schema.json').read_text())
v=jsonschema.Draft202012Validator(schema)
if len(sys.argv)>2:
    sys.path.insert(0,sys.argv[2])
    from motion_audio_selector import resolve_timeline
for name in ['anchors','Avoidance_events','Crowd_events']:
    data=json.loads((base/(name+'.json')).read_text())
    for event in data['events']:
        v.validate(event)
    if name=='anchors':
        assert all(q['max']<0.001 and q['travel']<0.1 for q in data['qa'])
        rows=data['events']
        assert [e['owner'] for e in rows if e['shot']==0]==['A']*50+['B']*46
        assert [e['owner'] for e in rows if e['shot']==2]==['world']*20+['A']*48+['world']*28
    elif len(sys.argv)>2:
        result=resolve_timeline(data['events'],[])
        assert result['accepted_count']==len(data['events'])
    print(name,len(data['events']))
