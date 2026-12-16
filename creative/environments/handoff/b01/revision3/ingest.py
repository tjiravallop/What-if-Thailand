"""Store only the changed scene sources of the five audited Drive drafts."""
from pathlib import Path
from zipfile import ZipFile
import sys, json, hashlib
root = Path(__file__).resolve().parent
for r in json.loads((root.parent/'audit/F3_B01_R2.json').read_text()):
    t = r['id']
    z = Path(sys.argv[1]) / r['zip']
    if hashlib.sha256(z.read_bytes()).hexdigest() != r['sha256']:
        raise ValueError(f'Unexpected source for {t}')
    with ZipFile(z) as src:
        for name in src.namelist():
            path = Path(name)
            if path.parts[0] != t or 'QA' in path.parts or name.endswith('/'):
                continue
            dest = root/'r2'/path
            prev = root.parent/'work'/path
            content = src.read(name)
            if prev.is_file() and prev.read_bytes()==content:
                continue
            dest.parent.mkdir(exist_ok=True, parents=True)
            dest.write_bytes(content)
