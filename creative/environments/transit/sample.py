"""Sample the existing motion test into a transparent loop of 16 poses."""
from pathlib import Path
import base64
import os
import shutil
import threading
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from functools import partial
from playwright.sync_api import sync_playwright

root = Path(__file__).resolve().parent
with ThreadingHTTPServer(('127.0.0.1', 0), partial(SimpleHTTPRequestHandler, directory=str(root.parents[1]))) as server, sync_playwright() as pw:
    threading.Thread(target=server.serve_forever, daemon=True).start()
    browser = pw.chromium.launch(executable_path=os.getenv('CHROME') or shutil.which('chromium'))
    page = browser.new_page()
    page.goto(f'http://127.0.0.1:{server.server_port}/phase_05/motion_15/motion.html')
    page.evaluate('ready()')
    atlas = page.evaluate('''()=>{
      const out=document.createElement('canvas')
      out.width=480*4;out.height=550*4
      c=out.getContext('2d')
      for(let i=0;i<16;i++){
        const t=12.38+i*.58/16, m=pose(t,false)
        c.save()
        c.translate((i%4)*480+240,Math.floor(i/4)*550+520)
        c.translate(-m.x,-m.y)
        actor(m)
        c.restore()
      }
      return out.toDataURL()
    }''')
    (root/'stride.png').write_bytes(base64.b64decode(atlas.split(',')[1]))
    browser.close()
