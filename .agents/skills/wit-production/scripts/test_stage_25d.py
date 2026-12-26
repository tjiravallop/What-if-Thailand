"""Offline regression checks. Run from scripts or via python path/to/test_stage_25d.py."""
import copy
import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import stage_25d as stage
import studio
from validate_stage_25d import self_test, validate_episode


class StageTest(unittest.TestCase):
    def setUp(self):
        fixture = Path(__file__).resolve().parents[4] / "creative/stage_25d_demo/episode.json"
        self.ep = json.loads(fixture.read_text())
        self.q = self.ep['shots'][0]

    def test_schema(self):
        self_test()
        self.assertEqual(validate_episode(self.ep), 1)
        self.assertEqual(hashlib.sha256(stage.THREE.read_bytes()).hexdigest(), stage.SHA)

    def test_fail_closed(self):
        cat = {'pairs': [a['pair'] for a in self.q['actors']]}
        stage.validate(self.ep, self.ep['series'], [self.q], cat)
        for field, value in [('rig', 'scenes'), ('motion', 'fly'), ('face', 'infected')]:
            q = copy.deepcopy(self.q)
            q['actors'][0][field] = value
            with self.assertRaises(ValueError):
                stage.validate(self.ep, self.ep['series'], [q], cat)

    def test_cache(self):
        legacy = dict(id='other', frames=24)
        key = hashlib.sha256()
        def movie(q):
            return studio.movie_name(key, {}, [legacy, q], Path('.'), None)
        with patch.object(stage, 'runtime_key', return_value=['stub']):
            original = movie(self.q)
            self.q['text'] = 'caption change'
            self.assertEqual(original, movie(self.q))
            self.q['stage']['camera'][1]['eye'][0] += .2
            self.assertNotEqual(original, movie(self.q))
        with patch.object(stage, 'runtime_key', side_effect=AssertionError):
            studio.movie_name(key, {}, [legacy], Path('.'), None)

    def test_mixed_safe_area(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d)
            srt = path/'captions.srt'
            text = ('1\n00:00:00,000 --> 00:00:01,000\nlegacy\n\n'
                    '2\n00:00:01,000 --> 00:00:02,000\nได้ยินเสียงไหม\n')
            srt.write_text(text)
            (path/'qa.json').write_text('[]')
            def filters():
                return stage.subtitle_filter(path, path, [{'frames':24}, self.q],
                                             'Noto Sans Thai', 'subtitles=captions.srt', 540)
            self.assertEqual(filters(), 'subtitles=legacy.srt,subtitles=stage.ass')
            self.assertEqual(text, srt.read_text())
            self.assertNotIn('legacy', (path/'stage.ass').read_text())
            srt.write_text(text.replace('ได้ยินเสียงไหม', 'W'*60))
            with self.assertRaisesRegex(ValueError, 'outside safe box'):
                filters()


if __name__ == '__main__':
    unittest.main()
