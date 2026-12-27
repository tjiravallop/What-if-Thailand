from plates import r
from pathlib import Path
from playwright.sync_api import sync_playwright
import base64,shutil,sys
here=Path(__file__).resolve().parent
out=here/'frames'
out.mkdir(exist_ok=True)
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path=shutil.which('chromium'),args=['--disable-gpu'])
    p=b.new_page()
    server,port=r.start_repo_server()
    p.goto(f'http://127.0.0.1:{port}/episodes/EP002/r03/g2/frames.js')
    p.add_script_tag(path=str(here.parents[3]/'.agents/skills/wit-production/scripts/camera_scale.js'))
    p.evaluate((here/'frames.js').read_text()+'\nwindow.paint=frame;void 0')
    for i in (list(map(int,sys.argv[1:])) or range(1,40)):
        (out/f'{i:02}.jpg').write_bytes(base64.b64decode(p.evaluate('n=>paint(n)',i)))
    b.close(); server.shutdown(); server.server_close()
