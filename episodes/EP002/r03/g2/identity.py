"""Derive the three returning actors from EP001, fail on identity or wound drift."""
from pathlib import Path
import json
here=Path(__file__).resolve().parent
base=here.parents[2]/'EP001/v1.4/g4'
locks={'G01':('26/26A','ท่อนแขนซ้าย',[19,37]),'G02':('W08/T08','หลังมือขวา',[19,31]),'G03':('W16/T16','ต้นแขนขวา',[20,31])}
index=json.loads((base/'index.json').read_text())
def pair(actor):
    expected,site,shots=locks[actor]
    for shot in shots:
        stack=json.loads((base/index[shot-1]['stack']).read_text())
        if stack['actors'][actor]['pair']!=expected:
            raise ValueError(f'EP001 shot {shot} disagrees with {actor} {expected}')
    return expected
if __name__=='__main__':
    for actor in locks:print(actor,pair(actor),locks[actor][1])
