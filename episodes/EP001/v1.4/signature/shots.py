"""Rebuild only opening plates and the rear-view escape. Keep R3 outputs separate."""
import sys,base64
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'g5'))
import render as r

def draw(page,i,s,assets,nums):
    page.evaluate('async p=>{window.paint=await prepare(p)}',
        dict(i=i,s=s,signature=True,assets={k:r.data(v) for k,v in assets.items()}))
    for n in nums:
        yield base64.b64decode(page.evaluate('f=>paint(f,false)',n))

if __name__=='__main__':
    folder=Path(sys.argv[1])
    folder.mkdir(parents=True,exist_ok=True)
    with r.sync_playwright() as pw:
        browser,page=r.launch(pw)
        page.add_script_tag(path=str(r.R/'f3-scenes.js'))
        for i,s,a in r.plan():
            if i not in ((24,) if '--run-only' in sys.argv else (1,2,24)):continue
            start,end=s['start'],s['endExclusive']
            nums=range(start,end)
            if '--sample' in sys.argv:
                for f,b in zip(list(nums[::12])+[nums[-1]],draw(page,i,s,a,list(nums[::12])+[nums[-1]])):
                    (folder/f'{f:04}.png').write_bytes(b)
            else:
                path=folder/f'{i}.mp4'
                r.encode(path,draw(page,i,s,a,nums))
                r.check(path,end-start)
        browser.close()
