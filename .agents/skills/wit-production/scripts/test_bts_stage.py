"""Offline schema, cache, view/scale and seek checks for the P3-B pilot."""
import copy
import json
import os
import shutil
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import stage_25d as stage
from validate_stage_25d import validate_episode, validate_shot

ROOT = Path(__file__).resolve().parents[4]
DEMO = ROOT / 'creative/bts_25d_demo'
PIXELS = '--pixels' in sys.argv


class BtsTest(unittest.TestCase):
    def setUp(self):
        self.ep = json.loads((DEMO / 'episode.json').read_text())
        self.shots = self.ep['shots']

    def test_validation(self):
        self.assertEqual(validate_episode(self.ep), 4)
        for k in ('open', 'f'):
            for value in (-1, True, 100, None):
                q = copy.deepcopy(self.shots[2])
                q['stage']['doors']['barrierR'][1][k] = value
                with self.assertRaises(ValueError):
                    validate_shot(q)
        for motion in ('sit', 'grip'):
            q = copy.deepcopy(self.shots[0])
            q['actors'][0]['motion'] = motion
            with self.assertRaisesRegex(ValueError, 'unsupported'):
                validate_episode({'shots': [q]})
        for k in ('luggage', 'radius'):
            q = copy.deepcopy(self.shots[1])
            q['actors'][0][k] = -1
            with self.assertRaises(ValueError):
                validate_shot(q)
        q = copy.deepcopy(self.shots[2])
        q['stage']['preset'] = 'corridor_v1'
        with self.assertRaises(ValueError):
            validate_shot(q)

    def test_cache(self):
        with tempfile.TemporaryDirectory() as folder, patch.object(stage, 'runtime_key', return_value=[]):
            library, geometry = [Path(folder)/name for name in ('material', 'geometry')]
            with patch.object(stage, 'BTS_LIBRARY', library), patch.object(stage, 'BTS_LIBS', (geometry,)):
                def key():
                    return stage.visual(self.shots[0])
                library.write_bytes(b'A')
                geometry.write_bytes(b'B')
                original = key()
                library.write_bytes(b'C')
                self.assertNotEqual(original, key())
                second = key()
                geometry.write_bytes(b'D')
                self.assertNotEqual(second, key())
                self.assertNotIn('bts', stage.visual(dict(mode='stage_25d',stage=dict(preset='corridor_v1'))))

    @unittest.skipUnless(PIXELS, 'add --pixels for SwiftShader')
    def test_pixels(self):
        from playwright.sync_api import sync_playwright
        with sync_playwright() as pw:
            browser = pw.chromium.launch(args=stage.FLAGS, executable_path=os.getenv('CHROME') or shutil.which('chromium'))
            page = browser.new_page()
            page.route('**/*', lambda r: r.abort())
            for lib in (stage.THREE, *stage.PLANNERS):
                page.add_script_tag(path=str(lib))
            stage.load_bts(page)
            for name in ('rig', 'wardrobe', 'scenes'):
                page.add_script_tag(path=str(ROOT / f'creative/pose_rig/output/f3-{name}.js'))
            page.evaluate('''() => {
              window.scales = {A:[],B:[]}
              window.inspectStage = ({head,scale})=>scales[head.actor].push(scale)
            }''')
            for preset in ('orbit', 'ots', 'fps', '3ps', 'closeup', 'tracking', 'dolly', 'door', 'reverse'):
                if preset in ('door','reverse'):
                    q = self.shots[2 if preset == 'door' else 3]
                elif preset in ('tracking','dolly'):
                    q = self.shots[1 if preset == 'tracking' else 0]
                else:
                    q = copy.deepcopy(self.shots[0])
                    q['actors'][0].update(at=[0,0,-1.5], yaw=180 if preset in ('fps','3ps') else 0)
                    q['actors'][1].update(at=[0,0,.1], yaw=180)
                    if preset != 'ots':
                        q['actors'].pop()
                    c = dict(preset=preset,target='A')
                    if preset == 'ots':
                        c.update(shoulder='B',side='right')
                    if preset == 'orbit':
                        c.update(arc=12)
                    q['stage']['camera'] = c
                page.evaluate(stage.SCRIPT.read_text(), dict(shot=q, series=self.ep['series'], width=270))
                first = page.evaluate('frameAt(0)')
                page.evaluate('frameAt('+str(q['frames']-1)+')')
                self.assertEqual(first, page.evaluate('frameAt(0)'), preset)
                self.assertEqual(len(first['qa']['heads']), len(q['actors']) - int(preset=='fps'))
                page.evaluate("window.dispatchEvent(new Event('pagehide'))")
                print('seek OK',preset,flush=True)
            for name, scales in page.evaluate('scales').items():
                self.assertLess(max(scales)/min(scales)-1, .02)
                print(name,'metres per unit', min(scales), max(scales))
            browser.close()


if __name__ == '__main__':
    unittest.main(argv=[sys.argv[0]])
