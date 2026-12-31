"""Run with python .agents/skills/wit-motion-continuity/test_plan.py."""
import hashlib
import unittest

import plan


class PlanTests(unittest.TestCase):
    def test_voice_drift(self):
        digest = hashlib.sha256('แม่'.encode()).hexdigest()
        with self.assertRaisesRegex(ValueError, 'source drift'):
            plan.verify('แม่!'.encode(), digest, 'voice.txt')

    def test_timing(self):
        a = dict(id='S40', f0=0, f1=9, frames=10)
        b = dict(id='S42', f0=10, f1=19, frames=10, syncEvents=[[20,'cutBlack']])
        plan.validate('example',[a,b],20)
        for change in [dict(f0=9),dict(f0=11),dict(id='S40'),dict(syncEvents=[[20,'tap']])]:
            with self.assertRaises(ValueError):
                plan.validate('example',[a,{**b,**change}],20)

    def test_second_tap_must_stay_silent(self):
        shot = dict(id='S47',f0=0,f1=47,frames=48,
                    syncEvents=[[8,'glass'],[20,'skipSecondTap']])
        plan.validate('EP006',[shot],48)
        shot['syncEvents'][1][1] = 'glass'
        with self.assertRaisesRegex(ValueError,'contact'):
            plan.validate('EP006',[shot],48)

    def test_lag(self):
        for n in (167,168,169):
            shots = [dict(id='S36',f0=0,f1=n-1,frames=n),dict(id='S40',f0=n,f1=n,frames=1)]
            if n==168:
                plan.validate('S05_01',shots,n+1)
            else:
                with self.assertRaisesRegex(ValueError,'lag'):
                    plan.validate('S05_01',shots,n+1)

    def test_catalogue(self):
        s = dict(id='S01',cast=['คน 05/05A'],motion='walk',motionByActor={'B':'unknown'})
        with self.assertRaisesRegex(ValueError,'unknown pair'):
            plan.catalogue(s,[],{'05/Z05'},{})
        cast, motion = plan.catalogue(s,[],{'05/05A'},{'f3.walk':'READY'})
        self.assertEqual((cast,motion),('05/05A','unknown=UNLISTED f3.walk=READY'))

    def test_locked_set(self):
        rows, notes, summary = plan.scan()
        self.assertEqual(plan.output(rows),(plan.DATA/'index.csv').read_text())
        self.assertEqual([len(summary),len(rows),sum(x[3] or 0 for x in summary.values())],
                         [30,1186,719])
        self.assertEqual(sum(r[5]=='BLOCK' for r in rows),32)
        self.assertEqual(sum(r[5].startswith(('fold','reach','faceOverlap')) for r in rows),14)
        self.assertFalse(any('UNLISTED' in r[7] for r in rows))
        self.assertEqual({k for k in summary if k.startswith('EP')},
                         {f'EP00{i}' for i in range(1,7)})
        self.assertEqual(set(notes),{n for r in rows for n in r[4].split()})


if __name__=='__main__':
    unittest.main()
