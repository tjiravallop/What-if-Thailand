import hashlib
import json
from pathlib import Path
import tempfile
import unittest

import numpy as np
from scipy.io.wavfile import write
import unified_audio as u


class Unified(unittest.TestCase):
    def setUp(self):
        self.ep = dict(shots=[dict(id='a', frames=12),dict(id='b',frames=84)],
                       foley=dict(cues=[]))

    def test_types(self):
        for kind in sorted(u.KINDS):
            with self.subTest(kind=kind):
                pos = dict(f0=12,f1=42) if kind in u.RANGES else (
                    dict(f0=12) if kind=='whoosh' else dict(frame=12))
                self.ep['foley']['cues'] = [dict(type=kind,**pos)]
                a,b = u.raw(self.ep,[],96)
                x = a+b
                first = np.flatnonzero(x.any(axis=1))[0]
                print(kind, first-24000)
                self.assertGreaterEqual(first,24000)
                self.assertFalse((b if kind in u.BEDS else a).any())
                self.assertLessEqual(first,24001)
                self.ep['foley']['gains'] = {kind:.5}
                c,d = u.raw(self.ep,[],96)
                np.testing.assert_array_equal(c+d,x*.5)
                self.ep['foley'].pop('gains')

    def test_contacts(self):
        contact = dict(frame=24,localFrame=12,shot='b')
        self.ep['foley']['cues'] = [dict(type='footsteps_run',scope='local',
                                         shot='b',f0=12,f1=22,step_frames=9)]
        events = list(u.events(self.ep,[contact,contact],96))
        self.assertEqual([e['f0'] for e in events],[24,33])
        self.assertEqual(list(u.events(self.ep,[dict(frame=24)],96)),events)
        self.assertEqual(len(list(u.events(self.ep,[dict(contact,actor='a')],96))),2)
        with self.assertRaises(ValueError):
            list(u.events(self.ep,[dict(contact,frame=25)],96))
        _,a = u.raw(self.ep,[contact],96)
        _,b = u.raw(self.ep,[contact,contact],96)
        np.testing.assert_array_equal(a,b)
        self.assertEqual(np.flatnonzero(a.any(axis=1))[0],48000)

    def test_invalid(self):
        for cue in [dict(type='cloth',frame=1),dict(type='ice_clink',frame=-1),
                    dict(type='rain',f0=1,f1=97),dict(type='wind',f0=1,f1=1),
                    dict(type='whoosh',f0=90),dict(type='glass_crack',frame=96),dict(type='glass_crack',frame=95),
                    dict(type='thunder',frame=0,gain=-1)]:
            self.ep['foley']['cues'] = [cue]
            with self.assertRaises(ValueError):
                u.raw(self.ep,[],96)

    def test_locks_and_censor(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            dest = root/'good'
            dest.mkdir()
            good = dest/'master.wav'
            good.write_bytes(b'keep')
            q = self.ep['shots'][1]
            q.update(manual_audio='take.wav',sha256='broken',delay=3)
            with self.assertRaises(FileNotFoundError):
                u.render(root,self.ep,dest)
            take = root/'take.wav'
            write(take,48000,np.full((2000,2),.1,'f'))
            with self.assertRaisesRegex(ValueError,'SHA256'):
                u.render(root,self.ep,dest)
            self.assertEqual(good.read_bytes(),b'keep')
            q['sha256'] = hashlib.sha256(take.read_bytes()).hexdigest()
            self.ep['tracks'] = [dict(at=6,beep=3)]
            self.ep['foley'].update(cues=[dict(type='rain',f0=0,f1=96)],silence=[[40,48]])
            contacts = root/'contacts.json'
            contacts.write_text(json.dumps([dict(frame=24,shot='b',localFrame=12)]))
            d = root/'review'
            u.render(root,self.ep,d,contacts,review=True)
            v = u.sound.decode(d/'voice.wav')
            self.assertTrue(v[12000:18000].any())
            np.testing.assert_array_equal(v[30000:32000],u.sound.decode(take))
            self.assertFalse(u.sound.decode(d/'ambience.wav')[80000:96000].any())
            self.assertFalse(u.sound.decode(d/'master.wav')[81000:95000].any())
            self.ep['foley']['silence'] = [[6,8]]
            with self.assertRaisesRegex(ValueError,'silence'):
                u.render(root,self.ep,root/'bad')


if __name__ == '__main__':
    unittest.main()
