import unittest
import numpy as np

from compare import TAKES, track


class TestComparison(unittest.TestCase):
    def test_stride_and_settle(self):
        for name,(peaks,start) in TAKES.items():
            gap = np.zeros(peaks[-1]+18)
            for i,t in enumerate(peaks):
                gap[t] = (-1)**(i+int(start*2))
            poses = [{'RightLeg':[0,0,v],'LeftLeg':[0,0,0]} for v in gap]
            result = list(track(name,poses))
            for i,t in enumerate(peaks):
                self.assertEqual(result[t]['phase'],start+i/2)
            weights = [r['weight'] for r in result]
            self.assertTrue((np.diff(weights)<=0).all())
            self.assertEqual(weights[-1],0 if name=='16_33' else 1)

    def test_auto_stride(self):
        from strides import sync
        item = {'id':'16_08','title':'run/jog, sudden stop','group':'brake'}
        def poses(values):
            return [{'RightLeg':[0,0,v],'LeftLeg':[0,0,0]} for v in values]
        values = np.zeros(48)
        values[[5,11,22]] = [5,-3,4]
        rows = sync(item,poses(values))
        self.assertEqual([rows[i]['phase'] for i in (5,11,22)],[0,.5,1])
        self.assertEqual(rows[-1]['weight'],0)
        self.assertEqual(rows[0]['key'],'run')
        with self.assertRaises(ValueError):
            sync(item,poses(abs(values)))
