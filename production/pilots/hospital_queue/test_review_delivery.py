"""Offline P2-G checks. The fixtures contain only color frames and synthetic tones."""
import hashlib
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest
from unittest.mock import patch

import numpy as np
from scipy.io import wavfile

from compose import apply_sync, overlays, p
import review_delivery as qa
from production.audio.signature import signature


class PilotSignature(unittest.TestCase):
    def test_h02_registry(self):
        spec = signature.SPEC
        self.assertEqual((spec['baseline'], spec['owner_choice']), ('A', 'B'))
        self.assertEqual(spec['source_sha256'], qa.sig.R03)
        self.assertEqual(spec['sample_rate'], qa.sig.RATE)
        self.assertEqual(spec['samples'], qa.sig.WINDOW)
        self.assertEqual(spec['fade_samples'], qa.sig.RATE // 50)
        shot = qa.plan()['shots'][1]
        self.assertEqual((shot['id'],shot['lines'][0]['id']), ('HQ02','H02'))
        self.assertEqual(shot['captions'][0][2], spec['phrase']+'…')
        self.assertEqual(qa.sig.START,p.CUTS[1]*p.SPF)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


class PilotDelivery(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        base = self.root/'A'
        self.base = base
        ep, report = p.build(base)
        shutil.copyfile(base/'pilot.srt',base/'pilot-plan.srt')
        config = qa.read(qa.HERE/'charon_sync.json')
        (base/'voice').mkdir()
        (base/'bed').mkdir()
        for tr in ep['tracks']:
            wavfile.write(base/tr['file'],48000,np.ones((100,2),dtype=np.int16))
        for cue, data in config['takes'].items():
            wav = base/'voice'/(cue+'.wav')
            wavfile.write(wav,48000,np.ones((100,2),dtype=np.int16))
            data['sha256'] = digest(wav)
            report['voice'][cue]['samples'] = 100
        # Substitute only the fixture take digests. Use the checked-in cue timings.
        original = qa.read
        fixture = patch.object(qa,'read',side_effect=lambda f:
                               config if f.name=='charon_sync.json' else original(f))
        fixture.start()
        self.addCleanup(fixture.stop)
        apply_sync(ep,report,base,config)
        (base/'pilot.ass').write_text(overlays(ep),encoding='utf8')
        self.ep = ep

    def test_subtitle_sources_and_mutations(self):
        base, errors = self.base, []
        path = base/'pilot-sync.srt'
        sync = path.read_text()
        for old,new,reason in [(p.studio.stamp(541),p.studio.stamp(542),'[542,'),
                               ('ถ้าเกิดว่า','ผิดคำ','cue 3'), ('\n14\n','\n13\n','cue 14')]:
            path.write_text(sync.replace(old,new))
            errors.clear()
            qa.subtitles(base,self.root,self.ep,errors)
            self.assertIn(reason,errors[0])
        path.unlink()
        (base/'pilot-plan.srt').unlink()
        errors.clear()
        result = qa.subtitles(base,self.root,self.ep,errors)
        self.assertTrue(result['plan_from_board'])
        self.assertFalse(errors)
        for version,f in [('plan',531),('sync',541)]:
            self.assertIn(p.studio.stamp(f)+' -->',(self.root/f'pilot-{version}.srt').read_text())
        self.ep['shots'][-1]['captions'][1][0] += 1
        qa.subtitles(base,self.root,self.ep,errors)
        self.assertIn('episode.json H07',errors[0])

    def test_layers(self):
        errors = []
        step, = [t for t in self.ep['tracks'] if t['at']==137]
        self.ep['tracks'].append(step)
        qa.layers(self.base,self.ep,errors)
        self.assertIn('tracks=[137, 137]',errors[0])
        for pos in (984000,1007999):
            errors.clear()
            qa.silence('PCM',np.ones((1,2)),pos,errors)
            self.assertIn(f'sample {pos} (f{pos//2000})',errors[0])

    def test_review_copy(self):
        base, alt = self.base, self.root/'B'
        alt.mkdir()
        movie = base/'Hospital-VO-review.mp4'
        edited = alt/'Hospital-P1D-R03.mp4'
        a, b = base/'mix.wav', alt/'Hospital-P1D-R03.wav'
        samples = np.zeros((1152000,2),dtype=np.int16)
        for hz,path in [(440,a),(660,b)]:
            x = np.arange(54000)/48000
            samples[144000:198000] = (6000*np.sin(2*np.pi*hz*x))[:,None]
            wavfile.write(path,48000,samples)
        ff = ['ffmpeg','-v','error']
        audio = ['-af','volume=-0.4dB','-c:a','aac','-b:a','192k']
        subprocess.run([*ff,'-f','lavfi','-i','color=s=540x960:r=24:d=24','-i',a,
                        '-c:v','libx264','-preset','ultrafast','-threads','2',*audio,movie],check=True)
        subprocess.run([*ff,'-i',movie,'-i',b,'-map','0:v','-map','1:a',
                        '-c:v','copy',*audio,edited],check=True)
        out = self.root/'review'
        with patch.multiple(qa.sig,MOVIE=digest(movie),BASE=digest(a)):
            self.assertEqual(qa.review(base,alt,out),0)
        report = qa.read(out/'delivery.json')
        self.assertEqual(report['cuts'],[72,144,240,300,384,504,531])
        self.assertEqual(report['frames'],576)
        self.assertEqual(report['reference']['changed_frames'],[])
        self.assertEqual(report['step_frames'],[137])
        self.assertTrue(all((out/name).is_file() for name in ['joins.jpg','poses.jpg']))
        errors = []
        qa.sound(base,alt,movie,errors)
        self.assertIn('does not match B',errors[0])
        samples[137*2000:138*2000] = 1000
        wavfile.write(b,48000,samples)
        errors.clear()
        qa.sound(base,alt,edited,errors)
        self.assertIn('only within H02',errors[0])
        self.assertIn('frames [137]', errors[-1])


if __name__ == '__main__':
    unittest.main()
