"""Instrument the existing Lab probe in a separate process. No MP4 or production edits."""
import json
import os
import runpy
import sys
from unittest.mock import patch
import lab
from motion import phone_feed, PHONE_FEEDS
from stills import rows, locked, here

TRACE = """() => {
 window.calls = {}
 window.recordUse = name => {calls[name]=(calls[name]||0)+1}
 for(const name of ['F3Hands','F3Wardrobe','F3Motion','WitMotion','WitTerrain',
                    'WitExpression','flow','WitActing','WitMotionContacts']){
   const api=window[name]
   if(!api)continue
   const copy={...api}
   for(const [key,fn] of Object.entries(api)){
     if(typeof fn!=='function')continue
     copy[key]=function(...args){
       recordUse(name+'.'+key+(name==='F3Hands'&&key==='draw'?':'+args[1]:''))
       return fn.apply(api,args)
     }
   }
   window[name]=copy
   if(window[name]!==copy)throw Error('Cannot instrument '+name)
 }
}"""


def inspect(page, refs):
    page.evaluate(TRACE)
    result = {}
    for i,row in enumerate(rows,1):
        if i in locked or i in (2,47):
            result[row['id']] = {'source':'original' if i in locked else 'replay'}
            continue
        if i in PHONE_FEEDS and not phone_feed(page,i,lab.clips,review=True):
            raise ValueError('Missing phone source for '+row['id'])
        end = 23 if i==1 else row['f1']
        samples = sorted({row['f0'],refs[i-1],end} | ({623,624} if i==12 else set()))
        calls = page.evaluate("""([i,ref,frames])=>{
          window.castSeen={};window.calls={}
          for(const f of frames)movie(i,f,ref)
          return calls
        }""",[i,refs[i-1],samples])
        result[row['id']] = dict(frames=samples,calls=calls)
    lab.save(lab.work/'resources.json',result)
    print('Resource samples',sum(len(x.get('frames',[])) for x in result.values()))


if __name__=='__main__':
    # Use probe to exercise real paints. Wrap local functions inside the scene closure.
    from playwright.sync_api import Page
    original=Page.evaluate
    def traced(page,expression,arg=None):
        if 'window.movie=Function' in expression:
            for name in ['reach','grip','handScreen','wetGrip','drawRigPart','setupHands']:
                signature='function '+name+'('
                if arg.count(signature)!=1:
                    raise ValueError('Update trace for '+name)
                pos=arg.index('{',arg.index(signature))+1
                arg=arg[:pos]+'recordUse("'+name+'");'+arg[pos:]
        return original(page,expression,arg)
    os.environ['WIT_LAB']=json.dumps(dict(probe=True))
    with patch.object(lab,'benchmark',inspect),patch.object(Page,'evaluate',traced),patch.object(sys,'argv',['stills.py','motion']):
        runpy.run_path(str(here/'stills.py'),run_name='__main__')
