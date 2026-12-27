"""Run with python3 -B test_audio.py. All fixtures are temporary."""
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import numpy as np
from scipy.io import wavfile

import plan as p


class Pilot(unittest.TestCase):
    def test_plan_and_preview(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            dry, info = p.build(root/'dry')
            self.assertEqual(dry['tts_lock']['allow_generate'], [])
            self.assertEqual(len(info['missing_vo']), 7)
            self.assertFalse(list((root/'dry').rglob('*.wav')))
            out = root/'preview'
            ep, report = p.build(out, preview=True)
            self.assertEqual(ep, dry)
            self.assertEqual(len(report['missing']), 0)
            self.assertEqual([t['at'] for t in ep['tracks']], [0, 137, 188, 240, 425, 0, 286, 209, 300, 566])
            self.assertEqual(report['samples'], 1152000)
            self.assertEqual(report['voice']['H06']['end'], 492)
            self.assertEqual(report['voice']['H07']['end'], 570)
            for i, q in enumerate(ep['shots']):
                start, end = p.CUTS[i:i+2]
                self.assertEqual(q['frames'], end-start)
                self.assertEqual(q['lines'][0]['delay'], 0)
                self.assertEqual(len(q['captions']), 2)
                for a, b, _ in q['captions']:
                    self.assertTrue(0 <= a < b <= end-start)
            self.assertEqual(ep['shots'][1]['captions'][1][0], 34)
            self.assertEqual(ep['shots'][6]['captions'][1][0], 27)

            # Studio ignores near-duplicate contacts. Check both the trigger
            # count and the final PCM, including a contact on the exact frame.
            dup = root/'duplicate.wav'
            with patch.object(p.effects, 'effect', wraps=p.effects.effect) as trigger:
                p.sound.assemble(out, ep, lambda name: p.studio.local(out, name),
                                 dup, p.TOTAL, draft=True,
                                 contacts=[dict(frame=f, fx='step') for f in (136, 137, 138)])
                trigger.assert_not_called()
            rate, ref = wavfile.read(out/'bed_only.wav')
            self.assertTrue(np.array_equal(wavfile.read(dup)[1], ref))
            self.assertTrue(ref[137*2000:142*2000].any())
            self.assertEqual(sum(t['at']==137 for t in ep['tracks']), 1)
            for sample in (984000, 1007999):
                ref[sample, 0] = 1
                wavfile.write(dup, rate, ref)
                with self.assertRaisesRegex(ValueError, 'dramatic silence'):
                    p.inspect_pcm(dup, 1152000, master=True)
                ref[sample, 0] = 0

            # PCM fixtures are duration probes, never approved voice takes.
            folder = root/'fixtures'
            folder.mkdir()
            for cid in ('H06', 'H07'):
                limit = info['voice'][cid]['max_samples']
                probe = np.ones((limit+1, 2), dtype=np.int16)
                path = folder/(cid+'.wav')
                wavfile.write(path, rate, probe[:-1])
                self.assertEqual(p.inspect_pcm(path, limit), limit)
                wavfile.write(path, rate, probe)
                with self.assertRaisesRegex(ValueError, 'overflow'):
                    p.build(root/('over'+cid), takes=folder)
                path.unlink()
            wavfile.write(dup, 44100, ref)
            with self.assertRaisesRegex(ValueError, '48 kHz'):
                p.inspect_pcm(dup, 1152000)


if __name__ == '__main__':
    unittest.main()
