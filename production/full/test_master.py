"""Tests for the full pilot using the compiled CP1 and CP2 manifests."""
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
from production.lib.cache import cache_artifact_paths, check_cache_hit
from production.lib.manifest import load_and_validate_manifest
from production.lib.overlay import write_srt
from .audit import caption_test
from .director import OUT, save, sha256_file
from .master import MANIFEST
from .revision import delta


class MasterTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.before=load_and_validate_manifest(OUT/'manifest.json').normalized_manifest
        cls.after=load_and_validate_manifest(MANIFEST).normalized_manifest

    def test_sound_edit(self):
        change=delta(self.before,self.after)
        self.assertEqual(len(change['reuse']),8)
        self.assertEqual(change['render'],[])
        self.assertEqual(change['changed'],['audio','subtitles','overlays'])

    def test_move_and_camera(self):
        alt=deepcopy(self.after)
        alt['shots'][0]['start_frame']=144
        alt['shots'][1]['params']['camera']['pan_to']=.1
        change=delta(self.after,alt)
        self.assertEqual(change['render'],['S02'])
        self.assertEqual(change['moved'],['S01'])

    def test_timing(self):
        with TemporaryDirectory() as tmp:
            srt=write_srt(self.after,Path(tmp)/'demo.srt')
            cues=[dict(stem='narration',start_frame=c['resolved_start_frame'],
                       end_frame_exact=c['resolved_start_frame']+24,id=c['id'])
                  for c in self.after['audio']['cues'] if c['stem']=='narration']
            report={'audio':{'cues':cues},'outputs':{'srt':str(srt)}}
            self.assertEqual(len(caption_test(report,self.after)),8)
            cues[-1]['end_frame_exact']=1152
            with self.assertRaises(ValueError):
                caption_test(report,self.after)

    def test_broken_cache(self):
        with TemporaryDirectory() as tmp:
            root=Path(tmp)
            s=self.after['shots'][0]
            media,meta=cache_artifact_paths(s['shot_id'],'test','ffv1',root)
            media.write_bytes(b'frame data')
            save(meta,dict(cache_key='test',shot_id=s['shot_id'],codec='ffv1',size_bytes=10,
                           sha256=sha256_file(media),decoded_frames=144))
            video=dict(codec_type='video',width=1080,height=1920,avg_frame_rate='24/1',r_frame_rate='24/1')
            with patch('production.lib.cache.ffprobe_media',return_value={'streams':[video]}):
                def hit():
                    return check_cache_hit(s,'test','ffv1',24,[1080,1920],root)[0]
                self.assertTrue(hit())
                video['avg_frame_rate']='25/1'
                self.assertFalse(hit())
                video['avg_frame_rate']='24/1'
                media.write_bytes(b'wrong data')
                self.assertFalse(hit())
                meta.write_text('broken')
                self.assertFalse(hit())

    def test_draft(self):
        self.assertTrue(load_and_validate_manifest(MANIFEST).ok)
        self.assertFalse(load_and_validate_manifest(MANIFEST,mode_override='release').ok)
