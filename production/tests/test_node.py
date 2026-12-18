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


class NodeIntegrationTests(unittest.TestCase):
    def test_benchmark(self):
        from production.full.benchmark import fixture, save, load_and_validate_manifest
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / 'manifest.json'
            save(path, fixture(30))
            plan = load_and_validate_manifest(path)
            self.assertTrue(plan.ok, plan.errors)
            self.assertEqual(plan.total_frames, 240)
            m = plan.normalized_manifest
            self.assertEqual((len(m['shots']), m['fps'], m['resolution']), (8, 24, [1080, 1920]))

    def test_post_boundaries(self):
        from production.post_qc import frame_events
        shots = [dict(shot_id='a', start_frame=0, end_frame=15),
                 dict(shot_id='b', start_frame=15, end_frame=30)]
        with patch('production.post_qc.subprocess.run') as run:
            run.return_value.returncode = 0
            run.return_value.stdout = '{"frames":30,"spikes":[],"pairs":[]}'
            events = frame_events('master.mp4', dict(flash_frames=list(range(1, 29))),
                                  shots, dict(nb_frames=30, fps=24))
        self.assertEqual(len(events), 28)
        self.assertEqual((events[14]['shot_id'], events[14]['local_frame']), ('b', 0))

    def test_full_post_gate(self):
        from production.full import master
        from contextlib import redirect_stdout
        from io import StringIO
        for passed, enabled, expected in [(True, True, 1), (True, False, 0), (False, True, 0)]:
            flags = ['master'] + (['--post-qc'] if enabled else [])
            with tempfile.TemporaryDirectory() as folder, patch.object(master, 'OUT', Path(folder)), \
                    patch('sys.argv', flags), patch.object(master, 'prepare'), \
                    patch.object(master, 'build_episode') as build, patch.object(master, 'review') as review, \
                    redirect_stdout(StringIO()):
                build.return_value = dict(report_path='p', cache={}, timings={}, shots=[],
                                          outputs=dict(master_mp4='m'), total_frames=24, fps=24,
                                          qc=dict(passed=passed, defects=[]))
                review.return_value = dict(status='review', warnings=['flashes'], failures=[], mismatches={})
                self.assertEqual(master.main(), 0 if passed else 1)
                self.assertEqual(review.call_count, expected)
                if expected:
                    self.assertTrue(review.call_args.kwargs['content'])
