"""Emit G6 cue boundaries and per-shot cast IDs without drawing frames."""
import json
from render import A, cuts, timing, plan

def timeline():
    staged={i:s for i,s,_ in plan()}
    for i,(row,cue) in enumerate(zip(cuts,timing,strict=True),1):
        stack=staged.get(i) or json.loads((A/row['stack']).read_text())
        actors=stack['actors']
        yield dict(**cue, shot_number=i, stack='../g4/'+row['stack'],
                   source='p0' if row['p0'] else 'full.js',
                   action=row['action'], cast={id:actor.get('pair') for id,actor in actors.items()},
                   poses=sorted({actor['pose'] for actor in actors.values() if 'pose' in actor}))

if __name__=='__main__':
    print(json.dumps(list(timeline()),ensure_ascii=False,indent=2))
