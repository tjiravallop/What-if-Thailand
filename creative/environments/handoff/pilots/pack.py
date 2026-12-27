"""Package generated assets plus the minimal runtime inputs for offline rebuilds."""
from build import out, movies, art, rig
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
from hashlib import sha256
import json

def pack():
    report=json.loads((out/'QA/report.json').read_text())
    assert len(report['media'])==len(movies)
    for row in report['media']:
        assert sha256((out/row['file']).read_bytes()).hexdigest()==row['sha256']
    path=out.with_suffix('.zip')
    with ZipFile(path,'w',ZIP_DEFLATED,compresslevel=5) as z:
        for f in sorted(out.rglob('*')):
            if f.is_file():
                z.write(f,str(f.relative_to(out)))
        z.write('README.md')
        for ext in ('py','js','html','json','md'):
            for f in sorted(Path('.').glob('*.'+ext)):
                z.write(f,'source/'+f.name)
        for f in [rig,art/'Thai.ttf',art/'Noto_font_license.txt']:
            z.write(f,'source/shared/'+f.name)
        base=Path('shared' if Path('shared').is_dir() else '../b01/work')
        for ref in ['T09','T12']:
            z.write(base/ref/'REFERENCES.json',f'source/shared/{ref}/REFERENCES.json')
    with ZipFile(path) as z:
        assert z.testzip() is None
        print(path,len(z.namelist()),path.stat().st_size)
if __name__=='__main__':
    pack()
