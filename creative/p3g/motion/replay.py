"""Use only the approved, full-frame S14 PNG sequence. No rendering or transforms."""
import hashlib
import argparse
from pathlib import Path
from PIL import Image

def source(f, version='v3'):
    if version not in ('v3','v4'):
        raise ValueError(version)
    if not 3024 <= f < 3072:
        raise ValueError(f)
    return 736 + f - 3024 if f < (3031 if version == "v4" else 3034) else 742

if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('folder',type=Path)
    cli.add_argument('target',type=Path)
    cli.add_argument('--version',type=str.lower,choices=('v3','v4'),default='v3')
    args = cli.parse_args()
    folder, target = args.folder, args.target
    originals = {i: folder/f'F{i}.png' for i in range(736,743 if args.version == "v4" else 746)}
    sizes = set()
    for path in originals.values():
        with Image.open(path) as image:
            assert image.format == 'PNG'
            sizes.add(image.size)
            image.verify()
    assert len(sizes)==1
    target.mkdir(exist_ok=False)
    for f in range(3024,3072):
        data=originals[source(f,args.version)].read_bytes()
        with (target/f'F{f}.png').open('xb') as out:
            out.write(data)
        print(f,source(f,args.version),hashlib.sha256(data).hexdigest())
