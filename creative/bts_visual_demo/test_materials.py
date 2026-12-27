"""Check manifest, pilot lock and shot-level dependencies without a browser."""
import copy
import hashlib
import json
from pathlib import Path
import shutil
import sys
import tempfile
import unittest
from unittest.mock import patch

from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / '.agents/skills/wit-production/scripts'))
import stage_25d as stage
from validate_stage_25d import validate_episode

ep = json.loads((HERE/'episode.json').read_text())


class Materials(unittest.TestCase):
    def test_pilot_lock(self):
        self.assertEqual(validate_episode(ep), 4)
        base = copy.deepcopy(ep)
        for q in base['shots']:
            self.assertEqual(q['stage'].pop('materials'), 'P3-C.1')
            self.assertNotIn('maps', stage.visual(q))
        self.assertEqual(base, json.loads((HERE.parent/'bts_25d_demo/episode.json').read_text()))
        base['shots'][0]['stage']['materials'] = 'unknown'
        with self.assertRaises(ValueError):
            validate_episode(base)

    def test_atlas(self):
        for q in ep['shots']:
            bundle = stage.art_bundle(q)
            extra = int(q['id'] in ('SH03', 'SH04'))
            self.assertEqual(len(bundle['pages']), 12+extra)
            self.assertEqual(len(bundle['records']), 18+extra)
            for a in bundle['records'].values():
                if a['atlasRect']:
                    x,y,u,v = a['atlasRect']
                    w,h = a['dimensions']
                    self.assertEqual(a['wrap'], 'CC')
                    self.assertEqual(a['uvOffset'], [x/w, 1-v/h])
                    self.assertEqual(a['uvScale'], [(u-x)/w, (v-y)/h])

    def test_selective_cache(self):
        def keys():
            return {q['id']:stage.visual(q) for q in ep['shots']}
        with tempfile.TemporaryDirectory() as root:
            root = Path(root)
            for folder in ('atlas', 'textures'):
                shutil.copytree(stage.BTS_ART/folder, root/folder)
            path = root/'MATERIAL_MANIFEST.json'
            shutil.copy(stage.BTS_ART/path.name, path)
            with patch.object(stage, 'BTS_ART', root):
                original = keys()
                data = json.loads(path.read_text())
                row = next(a for a in data['assets'] if a['assetId']=='spill_mask')
                png = root/row['path']
                with Image.open(png) as src:
                    changed = src.copy()
                changed.putpixel((128,128), (44,99,255,230))
                changed.save(png)
                with self.assertRaisesRegex(ValueError,'SHA-256'):
                    stage.art_bundle(ep['shots'][2], True)
                row['sha256'] = hashlib.sha256(png.read_bytes()).hexdigest()
                path.write_text(json.dumps(data))
                after = keys()
                self.assertEqual([k for k in after if after[k]!=original[k]], ['SH03','SH04'])
                png.unlink()
                self.assertEqual(stage.visual(ep['shots'][0]), original['SH01'])
                with self.assertRaises(FileNotFoundError):
                    stage.visual(ep['shots'][3])


if __name__ == '__main__':
    unittest.main()
