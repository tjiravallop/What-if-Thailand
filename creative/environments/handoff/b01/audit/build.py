"""Rebuild the offline B01 review from the archived drafts. Standard library only."""
from base64 import b64encode
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
WORK = HERE.parent / 'work'


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def image(path):
    kind = 'jpeg' if path.suffix == '.jpg' else 'png'
    return f'data:image/{kind};base64,' + b64encode(path.read_bytes()).decode('ascii')


def scene(note):
    folder = WORK / note['id']
    source = read(folder / 'scene.json')
    if (source['id'], source['version']) != (note['id'], note['version']):
        raise ValueError(f"Version mismatch for {folder}. Keep the audited snapshot unchanged.")
    item = dict(note, marks=source['marks'], travel=source['travel'],
                layers=[image(folder / f'{layer}.png') for layer in ('far', 'mid', 'near')],
                options=[], extra=[],
                sources=[{k: ref[k] for k in ('page', 'author', 'photoDate', 'license')}
                         for ref in source['references']])
    if 'optionalBoat' in source:
        item.update(options=['เรือจอด'], extra=[image(folder / source['optionalBoat']['file'])])
    if 'trafficPresets' in source:
        presets = read(folder / 'props/manifest.json')['trafficPresets']
        item.update(options=list(presets),
                    extra=[image(folder / p['file']) for p in presets.values()],
                    boxes=[[[v[k] for k in ('x', 'y', 'width', 'height')]
                            for v in p['instances'].values() if v['view'].startswith('front-left')]
                           for p in presets.values()])
    return item


if __name__ == '__main__':
    data = dict(scenes=[scene(n) for n in read(HERE / 'notes.json')],
                hero=image(HERE.parents[2] / 'bangkok/cast.png'), cars=image(HERE / 'cars.jpg'))
    payload = json.dumps(data, ensure_ascii=False, separators=(',', ':')).replace('<', r'\u003c')
    target = HERE.parent / 'output/F3_Audit.html'
    target.parent.mkdir(exist_ok=True)
    target.write_text((HERE / 'viewer.html').read_text(encoding='utf-8').replace('/*JSON*/', payload),
                      encoding='utf-8')
    print(target)
