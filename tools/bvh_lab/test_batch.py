import json
import unittest
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory

from batch import HERE, prepare


class TestBatch(unittest.TestCase):
    def test_inventory(self):
        items = json.loads((HERE/'batch01.json').read_text())
        self.assertEqual(Counter(i['group'] for i in items),dict(walk=8,run=8,brake=6,turn=8))
        for key in ('blob','id'):
            self.assertEqual(len({i[key] for i in items}),30)
        self.assertFalse({'02_01','09_10'} & {i['id'] for i in items})

    def test_reject_wrong_source_before_parse(self):
        item = json.loads((HERE/'batch01.json').read_text())[0]
        with TemporaryDirectory() as tmp:
            (Path(tmp)/(item['id']+'.bvh')).write_bytes(b'not the expected capture')
            with self.assertRaisesRegex(ValueError,'Unexpected source'):
                prepare(Path(tmp),item)
