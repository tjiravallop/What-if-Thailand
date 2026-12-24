"""Sample approved project layouts for the G2 boards, never call the mixer."""
import sys, json
from pathlib import Path
from playwright.sync_api import sync_playwright
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[1]/'motion'))
import render_ep002 as r
cache=HERE/'cache'
cache.mkdir(exist_ok=True)
if __name__=='__main__':
    r.ensure_rig_bundles()
    ep=json.loads(r.EPISODE_JSON.read_text())
    server,port=r.start_repo_server()
    try:
        with sync_playwright() as pw:
            b=pw.chromium.launch(headless=True,args=['--disable-gpu'],executable_path=r.get_chrome_executable())
            p=b.new_page(viewport={'width':540,'height':960})
            for i,(sid,t,_) in enumerate(r.CONTACT_PANELS+ [('SC05_SH17',40,''),('SC05_SH16',15,''),('SC02_SH04',50,'')]):
                f=cache/f'{i:02}.jpg'
                if f.exists():continue
                p.goto(f'http://127.0.0.1:{port}/episodes/EP002/motion/ep002_stage.html')
                p.evaluate('sid=>EP002Stage.init(sid,.5)',sid)
                p.evaluate('([id,t,n])=>EP002Stage.renderFrame(id,t,n)',[sid,t,next(x['frames'] for x in ep['shots'] if x['id']==sid)])
                p.evaluate('()=>document.fonts.ready')
                p.evaluate('()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))')
                p.screenshot(path=str(f),quality=95)
            b.close()
    finally:server.shutdown()
