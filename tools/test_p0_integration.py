"""Offline acceptance checks for the Director's Cut and the hospital pilot."""
from copy import deepcopy
import csv
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import Mock, patch

ROOT = Path(__file__).resolve().parents[1]
S = ROOT / '.agents/skills/wit-production/scripts'
DC = ROOT / 'episodes/S01-story/directors-cut-v2'
V2 = ROOT / 'production/audio/narrative_v2'
PILOT = ROOT / 'production/pilots/hospital_queue'
sys.path.insert(0, str(S))
import tts
from validate_stage_25d import validate_episode


def read(path):
    return json.loads(path.read_text(encoding='utf8'))


class Integration(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        temp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(temp.cleanup)
        env = patch.dict(os.environ, WIT_VOICE_PROFILES='', PYTHONDONTWRITEBYTECODE='1')
        env.start()
        cls.addClassCleanup(env.stop)
        cls.out = Path(temp.name)
        cls.d = cls.out / 'EP002'
        cls.hq = cls.out / 'pilot'
        for args in [(DC/'build.py', '--out', cls.out),
                     (S/'studio.py', 'plan', cls.d),
                     (PILOT/'build.py', '--out', cls.hq)]:
            subprocess.run([sys.executable, '-B', *args], cwd=ROOT, check=True)
        cls.ep = read(cls.d/'episode.json')
        cls.profiles = tts.load_profiles(episode_dir=cls.d)
        cls.stage = read(cls.hq/'HQ02/episode.json')

    def cues(self, ep, profiles=None):
        return tts.extract_cues(self.d, ep, ep['series'], ep['shots'], profiles or self.profiles)

    def test_srt_round_trip(self):
        srt = (self.out/'EP002.srt').read_bytes()
        self.assertEqual(srt, (self.d/'captions.srt').read_bytes())
        self.assertEqual(srt, (self.d/'output/540/captions.srt').read_bytes())
        shots = self.ep['shots']
        self.assertEqual((len(shots), sum(s['frames'] for s in shots),
                          sum(len(s['captions']) for s in shots)), (39,3360,41))
        self.assertEqual(shots[7]['captions'], [[2,28,'พี่คะ ลาดพร้าวค่ะ!'],[33,58,'ส่งรถครับ']])
        self.assertEqual(sum(s['frames'] for s in shots[:7])+33, 585)

    def test_cast_and_specials(self):
        cues = {c['id']:c['voice'] for c in self.cues(self.ep)}
        self.assertEqual(len(cues),36)
        self.assertEqual([cues['R03_SC05_SH'+suffix] for suffix in ('26','27_ZOMBIE','28')],
                         ['Fenrir','Algenib','Fenrir'])
        self.assertEqual(sum(s['frames'] for s in self.ep['shots'][:26])+
                         self.ep['shots'][26]['lines'][0]['delay'],2246)
        self.assertFalse(any(t.get('fx')=='beep' and 2280<=t['at']<2376 for t in self.ep['tracks']))
        specials = {c['id'] for c in read(self.d/'sfx_plan.json')['special_cues']}
        self.assertNotIn('CENSOR_BEEP_SH28', specials)
        self.assertIn('CARD_READER_SH36', specials)

    def test_wrong_profile_or_take(self):
        with self.assertRaisesRegex(tts.TTSError,'missing voice'):
            self.cues(self.ep,tts.load_profiles(V2/'voice_profile_v2.json'))
        for field, value in [('voice','Charon'),('speech','เปลี่ยนคำอ่าน')]:
            changed = deepcopy(self.ep)
            changed['shots'][0][field] = value
            with self.assertRaisesRegex(tts.TTSError,'locked'):
                self.cues(changed)

    def test_empty_cache_cannot_generate_approved_takes(self):
        transport = Mock(side_effect=AssertionError('unexpected transport call'))
        def run(**kw):
            return tts.run_tts(self.d,self.ep,self.ep['series'],self.ep['shots'],self.profiles,
                               cache_dir=self.out/'empty',transport=transport,api_key='offline',**kw)
        result, code = run(dry_run=True)
        self.assertEqual(code,0)
        self.assertEqual(len(result['run']['blocked_api_cues']),34)
        self.assertEqual(result['run']['pending_api_calls'],2)
        self.assertEqual([r['id'] for r in result['plan'] if r['action']=='generate'],
                         ['R03_SC01_SH01','R03_SC01_SH04'])
        with self.assertRaisesRegex(tts.TTSError,'Locked takes'):
            run(execute=True)
        with self.assertRaisesRegex(tts.TTSError,'Locked takes'):
            run(execute=True,force=True,only_cues={'R03_SC01_SH02'})
        transport.assert_not_called()

    def test_pilot(self):
        with (self.hq/'board.csv').open(encoding='utf-8-sig') as src:
            rows = list(csv.DictReader(src))
        self.assertEqual([int(r['start']) for r in rows],[0,72,144,240,300,384,504])
        self.assertEqual([int(r['end']) for r in rows], [72,144,240,300,384,504,576])
        self.assertEqual(rows[5]['voice_end'],'492')
        self.assertEqual(rows[6]['voice_end'],'570')
        self.assertEqual([r['id'] for r in rows if r['route']=='stage_25d'],['HQ02'])
        self.assertEqual(self.stage['tts_lock']['allow_generate'],[])
        self.assertEqual(validate_episode(self.stage),1)
        self.assertEqual(validate_episode(self.ep),0)

    def test_runtime_support(self):
        ep = deepcopy(self.stage)
        a = ep['shots'][0]['actors'][0]
        for motion in ('flee','zWalkLurch'):
            a['motion'] = motion
            with self.assertRaisesRegex(ValueError,'unsupported on Stage'):
                validate_episode(ep)
        a.update(motion='walk', at=[0,0,-3], waypoints=[dict(f=64, at=[0,0,1])])
        self.assertEqual(validate_episode(ep),1)
        a['pair'] = '02/Z02'
        with self.assertRaisesRegex(ValueError,'human P9'):
            validate_episode(ep)

    def test_chair_crossing_and_bounds(self):
        ep = deepcopy(self.stage)
        a = ep['shots'][0]['actors'][0]
        a.update(motion='walk', at=[-2.43,0,-3], waypoints=[dict(f=64, at=[-2.43,0,1])])
        with self.assertRaisesRegex(ValueError,'waiting chairs'):
            validate_episode(ep)
        a['at'] = [0,0,-3]
        for end in ([2.8,0,1],[0,0,-21],[0,0,8]):
            a['waypoints'][0]['at'] = end
            with self.assertRaisesRegex(ValueError,'walkable floor'):
                validate_episode(ep)


if __name__=='__main__':
    unittest.main(verbosity=2)
