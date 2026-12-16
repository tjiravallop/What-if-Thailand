"""Pack the offline viewer, test camera limits and optionally render PNGs and MP4."""
import argparse
import base64
import json
import os
from pathlib import Path
import shutil
import subprocess
import threading
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent
OUT = ROOT/'output'
FPS = 24
FRAMES = FPS*4


def data(path, mime):
    return f'data:{mime};base64,' + base64.b64encode(path.read_bytes()).decode()


def bundle(city=False, transit=False):
    OUT.mkdir(exist_ok=True)
    base = ROOT/'transit' if transit else ROOT/'bangkok' if city else ROOT
    page = (base/'index.html').read_text()
    font = ('../' if city or transit else '') + '../phase_05/f3_v3/art/Thai.ttf'
    page = page.replace(font, data(base/font, 'font/ttf'))
    images = {p.stem: data(p, 'image/png') for p in sorted((base/'art').glob('*.png'))}
    if city or transit:
        images['cast'] = data(ROOT/'bangkok'/'cast.png', 'image/png')
    if transit:
        images['stride'] = data(base/'stride.png', 'image/png')
    page = page.replace('const packed=null', 'const packed='+json.dumps(images))
    sources = ('catalog.js','../engine.js','props.js') if city or transit else ('scenes.js','engine.js','fixtures.js')
    if transit:
        sources += ('scale.js',)
    for src in sources:
        page = page.replace(f'<script src="{src}"></script>', '<script>'+(base/src).read_text()+'</script>')
    dest = OUT/('F3_Transit.html' if transit else 'F3_Bangkok.html' if city else 'F3_Asok.html')
    dest.write_text(page)
    return dest


def encoded(page, expr):
    return base64.b64decode(page.evaluate(expr).split(',', 1)[1])


def check(page, i, scene):
    page.evaluate('i=>choose(i)', i)
    assert page.locator('h1').inner_text() == scene['title']
    for x in [-1, 0, 1]:
        assert page.evaluate('''x=>{
            render(ctx,current,x,0,{near:false,mid:false,rain:false})
            return [0,1079].every(col=>{
                const p=ctx.getImageData(col,0,1,1920).data
                for(let j=3;j<p.length;j+=4)if(p[j]!==255)return false
                return true
            })
        }''', x), scene['id']
        page.evaluate('x=>{position=x;paint()}', x)
        (OUT/f"{scene['id']}_{x}.jpg").write_bytes(encoded(page, "ctx.canvas.toDataURL('image/jpeg',.92)"))
    print(scene['id'], 'ok', flush=True)


def export_layers(page, scene):
    folder = OUT/'layers'/scene['id']
    folder.mkdir(parents=True, exist_ok=True)
    for j, label in enumerate(['far','mid','near']):
        path = folder/f'{j}_{label}.png'
        path.write_bytes(encoded(page, f'current.layers[{j}].toDataURL()'))
    (folder/'scene.json').write_text(json.dumps(scene, ensure_ascii=False, indent=2))


def movie(page, scenes, destination):
    command = ['ffmpeg','-loglevel','error','-y','-f','image2pipe','-framerate',str(FPS),
               '-vcodec','mjpeg','-i','-','-an','-c:v','libx264','-crf','16','-preset','veryfast',
               '-threads','4','-pix_fmt','yuv420p','-movflags','+faststart',str(destination)]
    with subprocess.Popen(command, stdin=subprocess.PIPE) as proc:
        for i, scene in enumerate(scenes):
            page.evaluate('i=>choose(i)', i)
            for n in range(FRAMES):
                frame = page.evaluate('''([u,t,d])=>{
                    render(ctx,current,-d*Math.cos(Math.PI*u),t,{rain:document.getElementById('rain').checked})
                    return ctx.canvas.toDataURL("image/jpeg",.96).split(",")[1]
                }''', [n/(FRAMES-1),n/FPS,(-1)**i])
                proc.stdin.write(base64.b64decode(frame))
            print('Shot', scene['id'], flush=True)
        proc.stdin.close()
        if proc.wait():
            raise RuntimeError('FFmpeg failed')


def main():
    global OUT
    parser = argparse.ArgumentParser()
    group = parser.add_mutually_exclusive_group()
    group.add_argument('--transit',action='store_true',help='Render the EP001–003 transit collection')
    group.add_argument('--bangkok', action='store_true', help='Render the 2026 Bangkok collection')
    parser.add_argument('--movie', action='store_true')
    parser.add_argument('--layers', action='store_true')
    args = parser.parse_args()
    if args.bangkok:
        OUT = ROOT/'bangkok'/'output'
    if args.transit:
        OUT = ROOT/'transit'/'output'
    file = bundle(args.bangkok, args.transit)
    handler = partial(SimpleHTTPRequestHandler, directory=str(OUT))
    with ThreadingHTTPServer(('127.0.0.1', 0), handler) as server, sync_playwright() as pw:
        threading.Thread(target=server.serve_forever, daemon=True).start()
        url = f'http://127.0.0.1:{server.server_port}/{file.name}'
        browser = pw.chromium.launch(executable_path=os.getenv('CHROME') or shutil.which('chromium'))
        page = browser.new_page()
        errors = []
        page.on('pageerror', lambda e:errors.append(str(e)))
        page.goto(url+'?render')
        page.evaluate('loaded')
        scenes = page.evaluate('locations')
        for i, scene in enumerate(scenes):
            check(page, i, scene)
            if args.layers:
                export_layers(page, scene)
        assert not errors, errors
        if args.movie:
            movie(page, scenes, file.with_suffix('.mp4'))
        browser.close()


if __name__ == '__main__':
    main()
