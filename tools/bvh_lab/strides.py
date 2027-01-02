"""Frame landmarks are for the pinned Batch 01 CMU sources at 24 fps."""
import numpy as np
from scipy.signal import find_peaks
from compare import TAKES, track

# End of the last full swing through relaxed standing.
STOPS = {'16_08':(12,33),'16_34':(29,48),'16_57':(16,36),
         '104_09':(30,57),'104_10':(28,54)}
# Pivot steps have small, real extrema below the normal stride threshold.
PIVOTS = {'16_51':([1,6,18,25,31],.5),'16_54':([1,5,12,19,25],0)}


def sync(item,poses):
    name = item['id']
    if name in TAKES:
        return list(track(name,poses))
    key = 'run' if any(k in item['title'].lower() for k in ('run','jog')) else 'walk'
    if name in PIVOTS:
        landmarks = PIVOTS[name]
    else:
        gap = np.array([p['RightLeg'][2]-p['LeftLeg'][2] for p in poses])
        marks = sorted((int(t),sign) for sign in (-1,1)
                       for t in find_peaks(sign*gap,height=1.5,distance=10)[0])
        if len(marks)<3 or any(a==b for (_,a),(_,b) in zip(marks,marks[1:])):
            raise ValueError('Check knee landmarks '+name)
        landmarks = ([t for t,_ in marks],0 if marks[0][1]>0 else .5)
    settle = STOPS[name] if item['group']=='brake' else None
    rows = list(track(name,poses,landmarks,key,settle))
    if name in PIVOTS:
        # Short planted turn: lower swing until the stride opens up again.
        for i,row in enumerate(rows):
            row['weight'] = float(np.interp(i,landmarks[0],
                [.52,.42,.85,1,1] if name=='16_51' else [.65,.45,1,1,1]))
    return rows
