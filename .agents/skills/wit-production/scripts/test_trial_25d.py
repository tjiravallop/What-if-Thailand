"""Small synthetic tests. No source media, browser or TTS required."""
import tempfile
import unittest
from pathlib import Path

import numpy as np
import trial_25d as trial


class Rehearsal(unittest.TestCase):
    def test_reveal(self):
        shots = trial.board()['shots']
        self.assertEqual(np.cumsum([q['frames'] for q in shots]).tolist(), [96,132,192,288])
        self.assertEqual([q.get('mode','f3') for q in shots], ['f3','stage_25d','f3','f3'])
        self.assertNotIn('สองชั่วโมง',str(shots[:2]))
        self.assertEqual(shots[2]['captions'][0][:2], [0,29])
        self.assertTrue(shots[2]['captions'][0][2].startswith('สองชั่วโมง'))
        self.assertEqual(shots[3]['captions'][1][0] + 192,226)

    def test_splice(self):
        base = np.full((576000,2),100,dtype=np.int16)
        base[192000:324000] = 1000
        take = np.full((115200,2),2000,dtype=np.int16)
        result,_ = trial.splice(base,take)
        np.testing.assert_array_equal(result[:192000],base[:192000])
        np.testing.assert_array_equal(result[324000:],base[324000:])
        self.assertEqual(result[199999,0],100)
        self.assertEqual(result[200100,0],1100)
        with self.assertRaises(ValueError):
            trial.splice(base,take[:-1])

    def test_wrong_version_before_writing(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)
            take = path/'wrong.wav'
            take.write_bytes(b'wrong')
            out = path/'edit'
            with self.assertRaisesRegex(ValueError,'Wrong version'):
                trial.replace(path,take,out)
            self.assertFalse(out.exists())


if __name__ == '__main__':
    unittest.main()
