"""EP001 Rig F inputs. Change pins only after reviewing a new approved build."""
import hashlib
import json
from pathlib import Path

REPO = Path(__file__).resolve().parents[4]
# Build 3445461, P9 fit from approved-f and reviewed layeredArms from the review branch.
PINS = {
    'output/f3-rig.js': '7e4582b95bdc5bca61f969c0ec992793a78d43ed7e4597ae3543ee565c890007',
    'output/f3-wardrobe.js': 'dfe396ec1b78fbbf24e72ed95a73b436bcd7279d6b666b1af9d9f718473fc7ae',
    '.agents/skills/wit-production/scripts/angle.js': '0f58fe3ecd8963566b0017aaeebdd7782985f09ae2d7db201aa40e9f53b8404b',
    'p9/hands/hands.js': 'f60fa491abc4eb073a31700de05896cd042983ca39550fcdc53a708ad8e93a27',
    'creative/pose_rig/p9/motion/motion.js': '682c8596da82b329bd0d7e10493a1704be963ab553dbca32a97cee3124c358d9',
}
STAMP = hashlib.sha256(json.dumps(PINS, sort_keys=True).encode()).hexdigest()
ORIGINAL = '24a709a19e9381a387ac1c929535c142107bb4890a1ffcb6f5956b3109c73c9a'
LOCKED = {19, 21, 45, 46, 48, 49}


def verify(path, expected):
    with path.open('rb') as stream:
        if hashlib.file_digest(stream, 'sha256').hexdigest() != expected:
            raise ValueError(f'EP001 Rig F input changed: {path}')


def scripts(rig):
    paths = []
    for name, expected in PINS.items():
        path = (rig if name.startswith(('output/', 'p9/')) else REPO) / name
        verify(path, expected)
        paths.append(path)
    return paths


def stamp(n):
    return {'lockedOriginal': ORIGINAL} if n in LOCKED else {'rigF': STAMP}


def require_clip(path, n):
    meta = json.loads(path.with_suffix('.json').read_text())
    if not stamp(n).items() <= meta.items():
        raise ValueError(f'S{n:02} lacks current Rig F provenance. Rebuild in isolated WORK.')
    verify(path, meta['sha256'])
