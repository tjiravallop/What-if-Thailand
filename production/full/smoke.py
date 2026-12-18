"""Exercise the real P8 producer paths with a two-frame excerpt per shot."""
from production.lib.utils import find_chromium
import tempfile
from pathlib import Path
from playwright.sync_api import sync_playwright
from production.p8 import _LocalRepoServer, render_custom_html_shot, render_f3_rig_shot
from production.lib.manifest import load_and_validate_manifest
from production.lib.utils import ffprobe_media
from .director import OUT, ROOT


def smoke():
    check=load_and_validate_manifest(OUT/'manifest.json')
    assert check.ok,check.errors
    manifest=check.normalized_manifest
    with tempfile.TemporaryDirectory() as tmp, sync_playwright() as api, _LocalRepoServer(ROOT) as server:
        browser=api.chromium.launch(headless=True, executable_path=find_chromium(),args=['--disable-gpu'])
        for s in manifest['shots']:
            path=Path(tmp)/(s['shot_id']+'.mkv')
            producer=render_f3_rig_shot if s['producer']=='f3_rig' else render_custom_html_shot
            producer(dict(s,duration_frames=2),manifest,path,'ffv1',browser,server)
            probe=ffprobe_media(path)
            assert probe['streams'][0]['width']==1080 and probe['streams'][0]['height']==1920
            print(s['shot_id'],s['producer'],'OK',flush=True)
        browser.close()


if __name__=='__main__':
    smoke()
