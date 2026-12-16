"""Pack art per batch, leaving prior scene and reference records unchanged."""
from common import *
from assemble import source
from zipfile import ZipFile, ZIP_DEFLATED

def package(batch,ids):
    path=out/f'F3_{batch}_DRAFT.zip'
    with ZipFile(path,'w',ZIP_DEFLATED,compresslevel=4) as z:
        z.write('README.md')
        for name in ['F3_BG_Library.html','index.json','work/PROGRESS.md']:
            z.write(out/name,name)
        for f in sorted((out/'QA').glob('*')):
            z.write(f,f.relative_to(out))
        for ext in ('js','html','json','py'):
            for f in sorted(Path('.').glob('*.'+ext)):
                z.write(f,'source/library/'+f.name)
        z.write('README.md','source/library/README.md')
        for i in ids:
            root=source(i)
            for f in sorted(root.rglob('*')):
                rel=f.relative_to(root)
                if f.is_file() and rel.parts[0]!='QA' and f.suffix!='.mp4':
                    z.write(f,f'work/{tag(i)}/{rel}')
    with ZipFile(path) as z:
        assert z.testzip() is None
        assert not any(name.endswith('.mp4') for name in z.namelist())
        for i in ids:
            for k in layers+['scene','REFERENCES']:
                name=k+('.png' if k in layers else '.json')
                assert z.read(f'work/{tag(i)}/{name}')==(source(i)/name).read_bytes()
    print(path,path.stat().st_size,flush=True)

if __name__=='__main__':
    stats=read(out/'QA/results.json')
    assert len(stats)==16
    total=sum(s['ui']['count'] for s in stats)
    pending=[s['id']+' · '+s['referenceGate'] for s in stats]
    (out/'work/PROGRESS.md').write_text(f"""# F3 BG Library · DRAFT_ONLY

ตรวจไฟล์ PNG สามชั้นครบทั้ง 16 มุม แพนซ้าย กลาง ขวา รวมภาพเปล่าและตัวเทียบสเกล {total} รูปแบบ ทดสอบ Chromium ที่ 375 และ 1366 px ปุ่มบันทึกภาพ PNG และการเปิดปิดชั้นภาพ ผลแสดงใน QA/results.json

เจ้าของรับภาพ T09–T13, T15, T17 แล้ว เจ้าของให้ผ่านแบบมีคอมเมนต์สำหรับ T16, T14 และ T18–T24 แล้ว ทุกมุมยังค้างหลักฐาน

""" + '\n'.join('- '+line for line in pending)+'\n')
    package('B01',range(9,17))
    package('B02',range(17,25))
