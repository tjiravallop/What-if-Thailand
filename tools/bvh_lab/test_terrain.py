import json
import unittest

from compare import APPROVED, HERE


class TerrainCatalog(unittest.TestCase):
    def test_approved_only(self):
        sources = {i['id']:i['blob'] for i in json.loads((HERE/'batch01.json').read_text())}
        self.assertEqual(set(APPROVED),{'02_02','07_04','09_01','16_33'})
        for name,item in APPROVED.items():
            self.assertEqual(sources[name],item['cmuBlob'])
            self.assertEqual(item['review'],'approved-in-place')
            self.assertEqual(item['status'],'ADAPT')
            self.assertTrue(item['internalOnly'])
            self.assertEqual(item['pair'],'02/02A')
            self.assertEqual(item['views'],[65,0])
            self.assertEqual(item['fps'],24)
            self.assertEqual(len(item['liftM']),64)
            limit = .065 if name=='09_01' else .024
            self.assertTrue(all(0<=v<=limit for v in item['liftM']))
            self.assertAlmostEqual(max(item['liftM']),limit)
