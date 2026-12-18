import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from production.lib.safety import exclusive, staged
from production.lib.shots import produce


class SafetyTests(unittest.TestCase):
    def test_single_writer_and_abort(self):
        with tempfile.TemporaryDirectory() as folder:
            target = Path(folder) / 'master.mp4'
            target.write_bytes(b'prior')
            with exclusive(target):
                with self.assertRaises(RuntimeError), exclusive(target, wait=False):
                    self.fail('lock ignored')
                with self.assertRaises(OSError), staged(target) as temp:
                    temp.write_bytes(b'incomplete')
                    raise OSError('encoder failed')
            self.assertEqual(target.read_bytes(), b'prior')

    def test_worker_exception_preserves_prior_pair(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder) / 'shots'
            root.mkdir()
            media, info = root / 'a.mkv', root / 'a.meta.json'
            for path in (media, info):
                path.write_bytes(b'prior')
            item = dict(shot=dict(producer='media_asset'), cache_key='abc',
                        media_path=media, meta_path=info)

            def fail(shot, manifest, target, codec):
                target.write_bytes(b'partial')
                raise RuntimeError('encoder failed')

            with patch('production.lib.shots.check_cache_hit', return_value=(False,)), \
                    patch('production.lib.shots.render_media_asset_shot', fail), \
                    self.assertRaisesRegex(RuntimeError, 'encoder failed'):
                produce(item, dict(fps=24, resolution=[1080, 1920]), 'ffv1', None, None)
            for path in (media, info):
                self.assertEqual(path.read_bytes(), b'prior')
            self.assertFalse(list(root.glob('.worker-*')))
