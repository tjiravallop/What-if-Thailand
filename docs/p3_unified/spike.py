"""Internal audit only. Three PNGs, no Studio render, mux or voice calls."""
import base64
import json
import os
from pathlib import Path
import shutil
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SKILLS = ROOT/'.agents/skills'
OSK = SKILLS/'wit-stage-onescene'
sys.path[:0] = [str(OSK/'scripts'),str(SKILLS/'wit-production/scripts')]
import onescene as one
import stage_25d as stage
import studio

os.environ.setdefault('CHROME', shutil.which('chromium') or 'chromium')
tea = ROOT/'creative/stage_onescene_demo/tea_room_demo/scene.json'
template = OSK/'templates/scene.json'
bts = json.loads((ROOT/'creative/bts_visual_demo/episode.json').read_text())['shots'][2]
probe = """() => {
  const gl=document.createElement('canvas').getContext('webgl2')
  const ext=gl.getExtension('WEBGL_debug_renderer_info')
  return [gl.getParameter(ext.UNMASKED_RENDERER_WEBGL)]
}"""


def plan(folder):
    try:
        studio.validate(folder,*studio.load_episode(folder))
    except (ValueError,FileNotFoundError,KeyError) as err:
        return str(err).replace(str(folder),'<bundle>')
    return 'plan accepted, Stage dispatch '+str(stage.enabled(manifest))


def payload(path):
    s=json.loads(path.read_text())
    assert one.lint_scene(path,s)['ok']
    images,models=one.load_scene_assets(path,s)
    return dict(scene=s,width=360,totalFrames=s['totalFrames'],fps=24,textures=images,glbs=models)


def gates(m):
    return {k:m[k]['passed'] for k in ('enclosure','propAudit','physics','facadeAudit','subtitleAudit')}


def still(page,f,name):
    result=page.evaluate('f=>frameAt(f)',f)
    (HERE/(name+'.png')).write_bytes(base64.b64decode(result['png']))
    print(name, list(result), flush=True)


if __name__ == '__main__':
    # Probe only the exporter's file and plan contract. Never decode these empty sentinels.
    with TemporaryDirectory() as tmp:
        root=Path(tmp)
        video,audio=root/'test.mp4',root/'test.wav'
        video.touch()
        audio.touch()
        dest=root/'export'
        one.export_wit_shot(tea,json.loads(tea.read_text()),video,audio,dest)
        manifest=json.loads((dest/'wit_shot_manifest.json').read_text())
        print('raw',plan(dest))
        for doc in [manifest,dict(shots=[manifest])]:
            (dest/'episode.json').write_text(json.dumps(doc))
            print('episode',plan(dest))
    with one.sync_playwright() as pw:
        browser=pw.chromium.launch(args=stage.FLAGS,executable_path=os.environ['CHROME'])
        print('Stage',browser.version,browser.new_page().evaluate(probe))
        browser.close()
        browser,page=one._open_page(pw)
        print('OneScene',page.evaluate(probe),page.evaluate('''() => [THREE.REVISION,typeof P9.draw,
          typeof F3Wardrobe.bind,typeof P9.pose,typeof P9.drawPart]'''),flush=True)
        page.on('pageerror',lambda e:print('page error',e))
        page.on('console',lambda msg:print('error',msg.text) if msg.type=='error' else None)
        print('template',gates(page.evaluate('p=>initOneScene(p)',payload(template))),flush=True)
        m=page.evaluate('p=>initOneScene(p)',payload(tea))
        print('tea',gates(m),m['glbLoadedCount'],m['glbTris'],m['subtitleAudit'],flush=True)
        print('runner boundary',page.evaluate('''w=>[263,264,265].map(f=>
          OneSceneCore.evalActorPath(w,f,24).visible)''',json.loads(tea.read_text())['actors'][1]['waypoints']))
        still(page,30,'tea_030')
        still(page,286,'tea_286')
        # Isolated proof of fit. Insert one world builder in an in-memory copy
        # of the OneScene closure. Do not patch either checkout or the P9 global.
        stage.load_bts(page,bts)
        page.evaluate('q=>{window.sh=q}',bts)
        runtime=(OSK/'engine/stage_runtime.js').read_text()
        marker='// ---- Load Offline .glb Props ----'
        assert runtime.count(marker)==1
        runtime=runtime.replace(marker,'''
          skydome.mesh.visible=false
          skyline.group.visible=false
          world.fog=new T.Fog(sh.stage.fog.color,4,23)
          const material=(o,line)=>line?new T.LineBasicMaterial(o):new T.MeshBasicMaterial(o)
          const art=await btsMaps(T,world,material,btsBundle)
          const drive=buildBtsStage({T,world,material,stage:sh.stage,library:btsLibrary,art})
          root.testWorld=world
        ''').replace('renderer.render(world, camera)','drive(f); renderer.render(world, camera)')
        page.add_script_tag(content=runtime)
        camera=bts['stage']['camera'][0]
        params={k+str(i):camera[field] for i in (0,1) for k,field in
                [('eye','eye'),('tgt','target'),('fov','fovY')]}
        a=bts['actors'][0]
        point=dict(at=a['at'],yaw=a['yaw'],motion='idle')
        actor=dict(id='A',type='p9',height=a['height'],pair=a['pair'],
                   waypoints=[dict(frame=f,**point) for f in (0,95)])
        scene=dict(id='probe',enclosure='outdoor',totalFrames=96,actors=[actor],
                   beats=[dict(f0=0,f1=95,cam='push',params=params)])
        m=page.evaluate('scene=>initOneScene({scene,width:360,totalFrames:96})',scene)
        print('prototype (stock sky hidden)', gates(m))
        still(page,16,'bts_016')
        print(page.evaluate("""() => {
          const a=testWorld.children.find(x=>x.userData.role==='character_standee')
          return [btsAudit.assets,btsAudit.pages,btsAudit.slots.length,a.material.alphaTest,
            a.material.depthWrite,a.customDepthMaterial.alphaTest,a.material.map.image.width,
            F3BtsLayout.panels(sh.stage.doors,16).map(d=>d.open)]
        }"""))
        browser.close()
