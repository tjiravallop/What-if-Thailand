"""Create the offline scene engine and HTML review from one compiled plan."""
import base64
from pathlib import Path
import io
import json
import sys
from PIL import Image
from production.producers.f3_rig import _F3_HARNESS_HTML
from production.lib.manifest import load_and_validate_manifest
from production.lib.utils import THAI_FONT_PATH
from .director import HERE, ROOT, OUT, RIG, PILOT, LAYERS, read, save, registry, compile_plan, sha256_json, sha256_file


def encode(data):
    return base64.b64encode(data).decode('ascii')


def js(value):
    return json.dumps(value,ensure_ascii=False).replace('<',r'\u003c')


def runtime():
    draw=(PILOT/'draw.js').read_text()
    player=(PILOT/'player.js').read_text().split('// Static pan uses')[0]
    # Keep the pilot's paint context isolated from P6 and the original P7 renderer.
    rig=(RIG/'output/f3-rig.js').read_text()
    wardrobe=(RIG/'output/f3-wardrobe.js').read_text()
    base=_F3_HARNESS_HTML.rsplit('<script>',1)[1].split('</script>')[0]
    return '\n;\n'.join([
        rig,wardrobe,base,
        'const CONFIG='+js(read(PILOT/'motion.json'))+',SCENES='+js(read(RIG/'p6_scenes.json')),
        (RIG/'p6.js').read_text(),
        'const paintScene=(()=>{'+draw+'\n'+(RIG/'p6-stage.js').read_text()+
        '\nreturn (id,f,t)=>{begin(stageCanvas);frame(id,f,t,false,false)}})()',
        'const paintRun=(()=>{'+draw+'\n'+(PILOT/'rear.js').read_text()+'\n'+(PILOT/'train.js').read_text()+
        '\n'+player+'\nreturn (idx,i)=>render(idx,i,undefined,stageCanvas)})()',
        (HERE/'stage.js').read_text()
    ])


def package(plan):
    OUT.mkdir(exist_ok=True)
    reg=registry()
    manifest,board=compile_plan(plan,reg)
    font=encode(THAI_FONT_PATH.read_bytes())
    style='<style>@font-face{font-family:F3;src:url(data:font/ttf;base64,'+font+');font-weight:100 900}</style>'
    license='<!--'+(THAI_FONT_PATH.parent/'Noto_font_license.txt').read_text()+'-->'
    engine=runtime()
    script='<script>'+engine+'</script>'
    canvas='<canvas id="stage" width="1080" height="1920"></canvas>'
    (OUT/'stage.html').write_text('<!doctype html><meta charset="utf-8">'+style+canvas+script+license)
    save(OUT/'manifest.json',manifest)
    check=load_and_validate_manifest(OUT/'manifest.json')
    if not check.ok:
        raise ValueError(check.errors)
    release=load_and_validate_manifest(OUT/'manifest.json',mode_override='release')
    if release.ok:
        raise ValueError('draft must never pass release')
    save(OUT/'assets.json',reg)
    pool={}
    stage_hash=sha256_file(OUT/'stage.html')
    for s,b in zip(manifest['shots'],board):
        params=s['params']
        files=[params['scene'][k] for k in LAYERS if k in params.get('scene',{})]+params.get('assets',[])
        for file in files:
            if file in pool:continue
            with Image.open(ROOT/file) as img:
                buf=io.BytesIO()
                img.save(buf,format='WEBP',quality=93,method=2)
                pool[file]='data:image/webp;base64,'+encode(buf.getvalue())
        b['revision']=plan['revision']+'-'+sha256_json([stage_hash,b,s,[sha256_file(ROOT/f) for f in files]])[:12]
    save(OUT/'board.json',board)
    save(OUT/'checks.json',dict(draft=check.ok,release=release.ok,frames=check.total_frames,
        warnings=check.warnings,blocked=release.errors,continuity='PASS',missing=[b['warnings'] for b in board if b['warnings']]))
    write_review(OUT/'P8_Review.html',dict(manifest=manifest,board=board,files=pool,revision=plan['revision']))
    print(check.total_frames,'frames,',len(pool),'review assets; release blocked',flush=True)


def write_review(target,project):
    stage=(OUT/'stage.html').read_text()
    style='<style>'+stage.split('<style>',1)[1].split('</style>',1)[0]+'</style>'
    canvas='<canvas id="stage" width="1080" height="1920"></canvas>'
    script,license=stage.split('</canvas>',1)[1].rsplit('</script>',1)
    script+='</script>'
    body=(HERE/'review.html').read_text().replace('<!--FONT-->',style).replace('<!--STAGE-->',canvas)
    payload=js(project)
    body=body.replace('<script src="review.js"></script>', '<script>'+(HERE/'review.js').read_text()+'</script>')
    body=body.replace('<!--ENGINE-->',script+'<script>const project='+payload+'</script>')
    body=body.replace('P8 FULL　 ·　 01','P8 FULL　 ·　 '+project['revision'][1:])
    target.write_text(body+license)


if __name__=='__main__':
    package(read(HERE/'plan.json' if len(sys.argv)==1 else Path(sys.argv[1])))
