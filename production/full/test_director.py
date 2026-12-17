import tempfile
import unittest
from pathlib import Path
from production.lib.manifest import load_and_validate_manifest
from .director import HERE, read, save, registry, propose, compile_plan


class DraftTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.reg=registry()

    def setUp(self):
        self.plan=read(HERE/'plan.json')
        self.shots=self.plan['shots']

    def compile(self):
        return compile_plan(self.plan,self.reg)

    def test_timeline(self):
        manifest,board=self.compile()
        self.assertEqual(board[-1]['end'],1152)
        self.assertEqual([b['start'] for b in board],list(range(0,1152,144)))
        self.assertEqual(self.compile()[0],manifest)
        self.assertEqual(propose('เรือ\n\nรถไฟ')[1]['start'],144)
        self.assertEqual(board[6]['states']['commuter']['hand'],'empty')
        self.assertEqual(board[7]['states']['commuter']['hand'],'phone_right')

    def test_continuity(self):
        a=self.shots[1]['actors'][0]
        for k,v in [('head','02B'),('outfit','01'),('hand','phone_left'),
                    ('injury','INF-001'),('infection','zombie'),('props',['blood_hint'])]:
            with self.subTest(k=k),self.assertRaises(ValueError):
                a[k]=v
                self.compile()
            del a[k]

    def test_phone(self):
        self.shots[7]['change']['commuter']['hand']='phone_left'
        with self.assertRaisesRegex(ValueError,'right hand'):
            self.compile()

    def test_p6_mismatch(self):
        self.shots[3]['roles'].reverse()
        with self.assertRaisesRegex(ValueError,'cast mismatch'):
            self.compile()

    def test_zombie(self):
        self.shots[2]['actors'][2]['action']='zRunChase'
        with self.assertRaisesRegex(ValueError,'slow zombies'):
            self.compile()

    def test_blocking(self):
        self.shots[1]['actors'][0].pop('crossing')
        with self.assertRaisesRegex(ValueError,'lane'):
            self.compile()

    def test_crowd(self):
        self.shots[2]['crowd'].update(count=19,slots=[[100,1200,1]]*19)
        with self.assertRaisesRegex(ValueError,'above 21'):
            self.compile()

    def test_fallback(self):
        self.shots[0]['bg']='T25'
        with self.assertRaisesRegex(ValueError,'missing'):
            self.compile()
        self.shots[0]['fallback']='T14'
        manifest,board=self.compile()
        self.assertEqual(manifest['shots'][0]['provenance']['status'],'DRAFT_PLACEHOLDER')
        self.assertTrue(board[0]['warnings'])

    def test_camera(self):
        for cam in [{'kind':'rear_follow'},{'kind':'typo'},{'kind':'pan','keys':[{'at':0},{'at':0}]}]:
            self.shots[0]['camera']=cam
            with self.assertRaises(ValueError):
                self.compile()

    def test_release(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/'manifest.json'
            save(p,self.compile()[0])
            result=load_and_validate_manifest(p,mode_override='release')
            self.assertFalse(result.ok)
            self.assertTrue(any('RELEASE-PREFLIGHT' in e for e in result.errors))

    def test_assets(self):
        self.assertEqual(len(self.reg['outfits']),50)
        self.assertEqual(len(self.reg['heads']),90)
        self.assertEqual(len(self.reg['cast']),291)
        self.assertEqual(sum(key.startswith('T') for key in self.reg['backgrounds']),24)
