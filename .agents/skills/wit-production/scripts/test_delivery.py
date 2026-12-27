"""Exercise the reviewer against real encoded frames and audio, offline."""
import json
from pathlib import Path
import subprocess
import tempfile
import unittest

from check_delivery import check


class DeliveryTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.out = Path(temp.name)
        self.episode = {'series': {'fps': 24}, 'shots': [{'frames': 6}, {'frames': 6}]}

    def movie(self, name, flash):
        path = self.out / name
        # f6 is a deliberate single-frame insert bracketed by cuts at 6 and 7.
        video = ("color=black:s=180x320:r=24:d=0.5,"
                 "drawbox=x=20:y=20:w=60:h=60:color=white:t=fill:"
                 f"enable='eq(n,{flash})+eq(n,6)'")
        subprocess.run(['ffmpeg', '-v', 'error', '-f', 'lavfi', '-i', video,
                        '-f', 'lavfi', '-i', 'anullsrc=r=48000:cl=stereo:d=0.5',
                        '-c:v', 'libx264', '-crf', '0', '-c:a', 'aac', path], check=True)
        return path

    def report(self):
        return json.loads((self.out / 'delivery.json').read_text())

    def test_cuts_and_picture_change(self):
        src = self.movie('a.mp4', 2)
        changed = self.movie('b.mp4', -1)
        self.assertEqual(check(src, self.episode, self.out, [7], [(2, 4)]), 0)
        self.assertEqual(self.report()['inspect_flash'], [2])
        self.assertTrue((self.out / 'joins.jpg').is_file())
        self.assertEqual(check(changed, self.episode, self.out, [7], reference=src), 1)
        self.assertEqual(self.report()['reference']['changed_frames'], [2])
        shifted = self.movie('shifted.mp4', 3)
        self.assertEqual(check(shifted, self.episode, self.out, [7], reference=src), 1)
        self.assertEqual(self.report()['reference']['changed_frames'], [2, 3])

    def test_audio_only(self):
        src = self.movie('a.mp4', 2)
        edited = self.out / 'b.mp4'
        subprocess.run(['ffmpeg', '-v', 'error', '-i', src, '-f', 'lavfi',
                        '-i', 'sine=f=440:d=0.5:r=48000', '-map', '0:v', '-map', '1:a',
                        '-c:v', 'copy', '-c:a', 'aac', edited], check=True)
        self.assertEqual(check(edited, self.episode, self.out, [7], [(2, 4)], src), 1)
        self.assertEqual(self.report()['quiet'][0]['bad_frames'], [2, 3])
        self.assertEqual(self.report()['errors'], ['audio in [2,4)'])
        self.assertEqual(self.report()['reference'], {'same_format': True, 'changed_frames': []})


if __name__ == '__main__':
    unittest.main()
