"""Use only the approved, full-frame S14 PNG sequence. No rendering or transforms."""
import hashlib
import sys
from pathlib import Path
from PIL import Image

def source(f):
    if not 3024 <= f < 3072:
        raise ValueError(f)
    return 736 + f - 3024 if f < 3034 else 742

if __name__ == '__main__':
    folder, target = map(Path,sys.argv[1:])
    originals = {i: folder/f'F{i}.png' for i in range(736,746)}
    sizes = set()
    for path in originals.values():
        with Image.open(path) as image:
            assert image.format == 'PNG'
            sizes.add(image.size)
            image.verify()
    assert len(sizes)==1
    target.mkdir(exist_ok=False)
    for f in range(3024,3072):
        data=originals[source(f)].read_bytes()
        with (target/f'F{f}.png').open('xb') as out:
            out.write(data)
        print(f,source(f),hashlib.sha256(data).hexdigest())
