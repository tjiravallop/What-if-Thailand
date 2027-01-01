"""Paired F060 smoke test. No film or production output."""
from render import start_server, capture_still, sync_playwright, os, shutil, Image
from pathlib import Path
from tempfile import TemporaryDirectory
from PIL import ImageChops, ImageStat


def main():
    server, port = start_server()
    url = f'http://127.0.0.1:{port}/creative/cutaway_ibl_demo/index.html?hud=0&ibl=1'
    try:
        with TemporaryDirectory() as d, sync_playwright() as p:
            browser = p.chromium.launch(executable_path=os.getenv('CHROME') or shutil.which('chromium'),
                                        args=['--use-angle=swiftshader','--enable-unsafe-swiftshader'])
            page = browser.new_page(viewport={'width':540,'height':960})
            page.on('pageerror',lambda err:print(err,flush=True))
            paths = [Path(d)/f'{i}.png' for i in range(2)]
            off,on = [capture_still(page,url+f'&reflection={i}',60,path) for i,path in enumerate(paths)]
            assert on['ibl'] and not off['ibl']
            assert off['pair']==on['pair']=='02/02A' and off['charPos']==on['charPos']
            assert off['screenBounds']==on['screenBounds'] and on['screenBounds']
            with Image.open(paths[0]) as a, Image.open(paths[1]) as b:
                delta = ImageStat.Stat(ImageChops.difference(a.convert('RGB'),b.convert('RGB'))).mean
                assert max(delta)>0
                print('F060',on,'RGB mean absolute change',delta)
            browser.close()
    finally:
        server.shutdown()
        server.server_close()


if __name__=='__main__':
    main()
