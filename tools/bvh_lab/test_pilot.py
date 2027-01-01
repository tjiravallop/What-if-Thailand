import tempfile
import unittest
from pathlib import Path
import numpy as np
from pilot import read_bvh


class BvhTest(unittest.TestCase):
    def test_parent_and_channel_order(self):
        with tempfile.TemporaryDirectory() as folder:
            src = Path(folder)/'axes.bvh'
            src.write_text("""HIERARCHY
ROOT Hips
{
 OFFSET 0 0 0
 CHANNELS 6 Xposition Yposition Zposition Zrotation Yrotation Xrotation
 JOINT Knee
 {
  OFFSET 0 -1 0
  CHANNELS 3 Xrotation Yrotation Zrotation
  JOINT Foot
  {
   OFFSET 0 -1 0
   CHANNELS 3 Xrotation Yrotation Zrotation
   End Site
   {
    OFFSET 0 0 1
   }
  }
 }
}
MOTION
Frames: 2
Frame Time: 0.01
1 2 3 90 0 0 90 0 0 0 0 0
0 0 0 90 0 90 0 0 0 0 0 0
""")
            dt, positions = read_bvh(src)
            self.assertEqual(dt, .01)
            np.testing.assert_allclose(positions['Foot'],[[2,2,2],[0,0,-2]],atol=1e-8)
            src.write_text(src.read_text().replace('Frames: 2','Frames: 3'))
            with self.assertRaises(ValueError):
                read_bvh(src)
