"""Expose approved in-place references through the upstream Motion Library finder."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent


def extend(base):
    extra = json.loads((HERE/'motion_c.json').read_text())['motions']
    ids = {row['id'] for row in base['motions']}
    base['controls']['motionC'] = {'scope':'02/02A in place only, Terrain QA required',
                                  'guide':'tools/bvh_lab/README.md'}
    for row in extra:
        if row['id'] in ids:
            raise ValueError('Motion ID already registered: '+row['id'])
        if row['review']!='approved-in-place' or row['status']!='ADAPT' or not row['internalOnly']:
            raise ValueError('Unknown approval scope')
        ids.add(row['id'])
        base['motions'].append(row)
        base['count']['ADAPT'] += 1
    return base


if __name__=='__main__':
    src = Path(os.environ['WORK'])/'input/creative/library/motion'
    with TemporaryDirectory() as tmp:
        path = Path(tmp)
        data = extend(json.loads((src/'motions.json').read_text()))
        (path/'motions.json').write_text(json.dumps(data,ensure_ascii=False))
        finder = shutil.copyfile(src/'find.py',path/'find.py')
        raise SystemExit(subprocess.call([sys.executable,finder,*sys.argv[1:]]))
