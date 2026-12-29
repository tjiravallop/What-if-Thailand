"""Isolated offline OneScene runtime test. Only writes to the requested proof folder."""
import base64
import json
import os
from pathlib import Path
import sys
from playwright.sync_api import sync_playwright

here = Path(__file__).resolve().parent
repo = here.parents[2]
sys.path.insert(0, str(repo / ".agents/skills/wit-stage-onescene/scripts"))
import onescene

out = Path(sys.argv[1])
out.mkdir(exist_ok=True)
scene = json.loads((onescene.SKILL_DIR / "templates/scene.json").read_text())
scene.update(pack="prop_turntable", nightMode=False, fx={}, subtitles=[], actors=[dict(
    id="probe", type="p9", pair="W05/T05", height=1.68,
    motionTrack=dict(at=[-.08, 0, -2.5], yaw=90,
                     clips=[dict(id="freeze"), dict(id="flinch", blend=8), dict(id="cover", blend=8)]))])
scene["beats"][0]["params"] = dict(eye0=[0,1,2.2], eye1=[0,1,2.2],
                                  tgt0=[0,.85,-2.5], tgt1=[0,.85,-2.5], fov0=42, fov1=42)
frames = [18, 51, 106]
if "--phase21" in sys.argv:
    # Use the same timings as preview.cjs and only sample the five remaining clips.
    ranges = json.loads((here / "phase2-qa.json").read_text())[:8]
    scene["totalFrames"] = ranges[-1]["end"]
    actor = scene["actors"][0]
    actor["height"] = 1.70
    actor["motionTrack"].update(at=[-7.0 if "--stop-only" in sys.argv else -5.55, 0, -2.5], clips=[
        dict(id=r["id"], blend=r["action"]-r["first"]) for r in ranges])
    frames = [241] if "--stop-only" in sys.argv else [95, 160, 201, 517]
with sync_playwright() as pw:
    browser, page = onescene._open_page(pw)
    if not page.evaluate("typeof F3Scenes !== 'undefined'"):
        for name in ("rig", "wardrobe", "scenes"):
            page.add_script_tag(path=os.path.join(os.environ["F3"], f"f3-{name}.js"))
    page.add_script_tag(path=str(here / "adapter.js"))
    page.evaluate("""async p=>{
        const saved=OneSceneCore
        if(p.totalFrames===534){
            const track=WitMotion.compile(p.scene.actors[0])
            p.scene.beats=track.waypoints.map(({frame,at:[x]})=>{
                const eye=[x,1,2.2],tgt=[x,.85,-2.5]
                return {id:'test'+frame,f0:frame,f1:frame,cam:'push',
                        params:{eye0:eye,eye1:eye,tgt0:tgt,tgt1:tgt,fov0:40,fov1:40}}
            })
        }
        await WitMotion.init(p)
        if(saved!==OneSceneCore)throw Error("core changed")
    }""", dict(scene=scene,width=270,totalFrames=scene["totalFrames"],fps=24))
    for f in frames:
        result = page.evaluate("f=>frameAt(f).png", f)
        (out / f"probe-{f}.png").write_bytes(base64.b64decode(result))
    browser.close()
