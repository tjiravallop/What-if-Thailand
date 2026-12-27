"""Validate only the LoRA manifest. Outputs metadata only, never training inputs."""
import csv
import hashlib
from collections import Counter
from pathlib import Path

from PIL import Image

D = Path(__file__).resolve().parent
root = D.parents[2]


def read(name):
    with (D / name).open(encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f, strict=True))


rows = read('lora.csv')
assert len(rows) == len({r['caption'] for r in rows}) == len({r['sha256'] for r in rows}) == 30
assert Counter(r['group'] for r in rows) == dict(street=6, interior=6, station=5, prop=5, vehicle=4, character=4)
assert Counter(r['split'] for r in rows) == dict(candidate=24, holdout=6)
hold = [r for r in rows if r['split'] == 'holdout']
assert len({r['group'] for r in hold}) == 6
assert not {r['sha256'] for r in hold} & {r['sha256'] for r in read('references.csv')}
assert not {r['path'] for r in hold} & {r['reference'] for name in ('assets.csv','smoke.csv') for r in read(name)}

report = []
pixels = set()
for r in rows:
    path = root / r['path']
    assert path.resolve().is_relative_to(root) and (root / r['provenance']).is_file()
    assert hashlib.sha256(path.read_bytes()).hexdigest() == r['sha256'], path
    caption = r['caption']
    assert caption.startswith('f3signal, ') and caption.count('f3signal') == 1 and caption.isascii()
    assert r['train_allowed'] == 'NO' and r['training_rights'] == 'PENDING_TRAINING_PERMISSION'
    with Image.open(path) as im:
        rgba = im.convert('RGBA')
        alpha = rgba.getchannel('A')
        assert alpha.getbbox() and any(a != b for a,b in rgba.getextrema()[:3]), path
        digest = hashlib.sha256(rgba.tobytes()).hexdigest()
        assert digest not in pixels, path
        pixels.add(digest)
        flags = []
        if alpha.getextrema()[0] < 255:
            flags.append('alpha')
        if min(im.size) < 512:
            flags.append('short_edge_lt_512')
        if max(im.size) > 3 * min(im.size):
            flags.append('extreme_aspect')
        report.append([r['split'], r['path'], *im.size, im.mode, '|'.join(flags) or 'none', r['train_allowed']])
with (D / 'lora_readiness.csv').open('w',encoding='utf-8',newline='') as f:
    writer = csv.writer(f,lineterminator='\n')
    writer.writerow('split path width height mode review_flags train_allowed'.split())
    writer.writerows(report)
for split in ['candidate','holdout']:
    print(split, Counter(flag for row in report if row[0]==split for flag in row[-2].split('|')))
print('30 decoded, unique, captioned. Training permission pending for all 30.')
