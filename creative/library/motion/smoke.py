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
with sync_playwright() as pw:
    browser, page = onescene._open_page(pw)
    if not page.evaluate("typeof F3Scenes !== 'undefined'"):
        for name in ("rig", "wardrobe", "scenes"):
            page.add_script_tag(path=os.path.join(os.environ["F3"], f"f3-{name}.js"))
    page.add_script_tag(path=str(here / "adapter.js"))
    page.evaluate("""async p=>{
        const saved=OneSceneCore
        await WitMotion.init(p)
        if(saved!==OneSceneCore)throw Error("core changed")
    }""", dict(scene=scene,width=270,totalFrames=240,fps=24))
    for f in [18, 51, 106]:
        result = page.evaluate("f=>frameAt(f).png", f)
        (out / f"probe-{f}.png").write_bytes(base64.b64decode(result))
    browser.close()
