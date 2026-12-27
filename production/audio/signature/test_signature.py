"""Synthetic PCM fixtures only. No recorded speech, synthesis API or project WAVs."""
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import numpy as np
from scipy.io import wavfile

import signature as s
import sound


class Library(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.src = self.root/'source.wav'
        self.lib = self.root/'library'
        self.ep = self.root/'episode.json'
        self.a = self.root/'voice/Test.wav'
        self.a.parent.mkdir()
        self.out = self.root/'comparison'
        self.data = np.zeros((96000,2), dtype=np.int16)
        self.data[1000:48000] = 1700
        self.data[59000:90000] = -800
        wavfile.write(self.src,48000,self.data)
        self.data[1000:48000] = -900
        wavfile.write(self.a,48000,self.data)
        s.save(self.ep, dict(series={'fps':24},shots=[dict(id='NEW',frames=60,lines=[
            dict(id='Test',character='NARRATOR',voice='Charon',delay=2,
                 speech='ถ้าเกิดว่า <short pause> ไฟดับทั้งเมือง')])]))
        fixture = self.root/'fixture.wav'
        wavfile.write(fixture,48000,s.pcm(self.src)[:s.N])
        self.spec = patch.dict(s.SPEC, source_sha256=s.digest(self.src),
                               phrase_sha256=s.digest(fixture))
        self.spec.start()
        self.addCleanup(self.spec.stop)
        self.key = s.register(self.src,self.lib,'fixture only')

    def compare(self):
        return s.compare(self.lib,self.key,self.ep,'Test',self.a,self.out)

    def test_round_trip(self):
        before = [s.digest(p) for p in (self.a,self.ep)]
        with patch('urllib.request.urlopen',side_effect=AssertionError('network')):
            self.assertEqual(self.compare(),'AB_REVIEW_ONLY')
        self.assertEqual(before,[s.digest(p) for p in (self.a,self.ep)])
        report = json.loads((self.out/'review.json').read_text())
        self.assertEqual(report['default'], 'A')  # No automatic B on other cues.
        self.assertEqual(s.digest(self.out/'A.wav'), before[0])
        for tag in 'BA':
            q = json.loads((self.out/f'review-{tag}.json').read_text())['shots'][0]
            path = sound._resolve_audio_path(self.out,lambda x:self.out/x,'Test',q['lines'][0])
            x = s.pcm(path)
            self.assertEqual(q['lines'][0]['delay'],2)
            np.testing.assert_array_equal(x[s.N:],self.data[s.N:])
            self.assertAlmostEqual(s.rms(x[:s.N]),s.rms(self.data[:s.N]),delta=1)
            self.assertEqual(x[3000,0],900 if tag=='B' else -900)
        with self.assertRaisesRegex(ValueError,'fresh'):
            self.compare()

    def test_receipt(self):
        self.compare()
        s.decide(self.out,'A','fixture')
        with self.assertRaises(FileExistsError):
            s.decide(self.out,'B','fixture')
        self.assertEqual(json.loads((self.out/'decision.json').read_text())['choice'],'A')

    def test_changed_review(self):
        self.compare()
        (self.out/'B.wav').write_bytes(b'changed')
        with self.assertRaisesRegex(ValueError,'changed'):
            s.decide(self.out,'B','fixture')

    def test_no_pause(self):
        self.data[53000:55000,1] = 500
        wavfile.write(self.a,48000,self.data)
        self.assertTrue(self.compare().startswith('KEEP_A'))
        self.assertFalse((self.out/'B.wav').exists())

    def test_mismatch(self):
        self.key = 'wrong'
        with self.assertRaisesRegex(ValueError,'checksum'):
            self.compare()
        self.assertFalse(self.out.exists())

    def test_wrong_version(self):
        with patch.dict(s.SPEC,version=2), self.assertRaisesRegex(ValueError,'version'):
            self.compare()

    def test_wrong_source(self):
        with self.assertRaisesRegex(ValueError,'wrong R03'):
            s.register(self.a,self.out,'fixture')

    def test_rights(self):
        with self.assertRaisesRegex(ValueError,'evidence'):
            s.register(self.src,self.out,'')

    def test_bad_format(self):
        wavfile.write(self.a,44100,self.data)
        with self.assertRaisesRegex(ValueError,'48k'):
            self.compare()


if __name__=='__main__':
    unittest.main()
