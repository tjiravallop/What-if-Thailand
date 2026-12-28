"""BTS-only P3-E.1. Allow one reviewed mesh, never a general-purpose scene import."""
import base64
import hashlib
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
LOADER = HERE.parents[1] / 'wit-stage-onescene/engine/glb_loader.js'
KETTLE = 'creative/stage_onescene_demo/tea_room_demo/assets/thai_kettle.glb'
PIN = '9bddd9fa5e0db2db8e29b9ac31fba99a1a9d1ddddf35657baa49514d82aa86b8'
LOADER_PIN = 'acc667bdfdb2cc49aa42a393e81f191bcedf5d2f6ea2cd66fc5fbd70fe4f7351'


def checked(path, digest):
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError(f'P3-E.1 SHA-256 mismatch: {path.name}')
    return data


def bundle(options, pixels=False):
    if not isinstance(options, dict) or options.get('version') != 'P3-E.1':
        raise ValueError('BTS visual.version must be P3-E.1')
    flags = {'cutout', 'footShadow', 'doorLight', 'post', 'extendSky'}
    if options.keys() - flags - {'version', 'glb'} or any(
            type(options[k]) is not bool for k in flags & options.keys()):
        raise ValueError('Invalid BTS visual option')
    result = {}
    if 'glb' in options:
        prop = options['glb']
        if not isinstance(prop, dict) or set(prop) != {'path', 'sha256', 'at', 'yaw'}:
            raise ValueError('Expected glb path, sha256, at and yaw')
        if prop['path'] != KETTLE or prop['sha256'] != PIN:
            raise ValueError('Only pinned local triangle kettle supported')
        if not isinstance(prop['at'], list) or len(prop['at']) != 3 or not all(
                type(v) in (int, float) and math.isfinite(v) and abs(v) <= 360
                for v in [*prop['at'], prop['yaw']]):
            raise ValueError('Invalid GLB transform')
        path = ROOT / KETTLE
        if path.resolve() != path:
            raise ValueError('GLB symlinks unsupported')
        data = checked(path, PIN)
        source = checked(LOADER, LOADER_PIN)
        result.update(loader=LOADER_PIN, asset=PIN)
        if pixels:
            result.update(data=base64.b64encode(data).decode(), source=source.decode())
    return result
