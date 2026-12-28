import json
import sys
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase, main
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]/'.agents/skills/wit-production/scripts'))
import bts_visual as visual
import stage_25d as stage
import studio
from validate_stage_25d import validate_shot


class Contract(TestCase):
    def test_dispatch(self):
        manifest = dict(mode='onescene_hd2d',id='test',frames=24)
        with TemporaryDirectory() as d:
            folder = Path(d)
            (folder/'wit_shot_manifest.json').write_text(json.dumps(manifest))
            with self.assertRaisesRegex(ValueError,'OneScene'):
                studio.load_episode(folder)
            for data in [manifest,dict(shots=[manifest]),dict(shots=[dict(template='t')],templates={'t':manifest})]:
                (folder/'episode.json').write_text(json.dumps(data))
                with self.assertRaisesRegex(ValueError,'OneScene'):
                    studio.load_episode(folder)
            with self.assertRaisesRegex(ValueError,'Unsupported'):
                studio.check_dispatch(dict(mode='stage_25x'))

    def test_pin(self):
        off = studio.load_episode(HERE.parent/'bts_visual_demo')[2][0]
        on = deepcopy(off)
        opts = on['stage']['visual'] = dict(version='P3-E.1',glb=dict(
            path=visual.KETTLE,sha256=visual.PIN,at=[0,0,0],yaw=0))
        validate_shot(on)
        baseline = stage.visual(off)
        self.assertNotEqual(baseline,stage.visual(on))
        with TemporaryDirectory() as d, patch.object(visual,'ROOT',Path(d)):
            asset = Path(d)/visual.KETTLE
            asset.parent.mkdir(parents=True)
            asset.write_bytes(b'changed')
            self.assertEqual(baseline,stage.visual(off))
            with self.assertRaisesRegex(ValueError,'SHA-256'):
                stage.visual(on)
        for key,value in [('version','v2'),('post',1),('cutout','yes')]:
            with self.assertRaises(ValueError):
                visual.bundle({**opts,key:value})
        for key,value in [('path','../bad.glb'),('sha256','0'*64),('yaw',float('nan'))]:
            with self.assertRaises(ValueError):
                visual.bundle(dict(opts,glb={**opts['glb'],key:value}))


if __name__=='__main__':
    main()
