"""Package only verified exports. Run after python plus/export.py."""
from pathlib import Path
from struct import unpack
from zipfile import ZipFile, ZIP_STORED, ZIP_DEFLATED
from export import pages, root, out

src = root / 'plus'
font = root.parents[1] / 'f3_v3/art'
titles = [
    ('01–05', 'ชานชาลา', '01A 02B 03A 05B'),
    ('06–10', 'เมือง', '06B 07A 08A 10B'),
    ('11–15', 'วัยเรียน', '11A 13B 14A 15B'),
    ('16–20', 'เจ้าหน้าที่ฉุกเฉิน', '16B 17A 19A 20B'),
    ('21–25', 'อาชีพในเมือง', '21B 22A 23B 25A'),
    ('26–30', 'ครอบครัว', '26B 27A 28A 30B'),
    ('C01–C10', 'ตัวประกอบ', 'C01 C05 C06 C09'),
    ('T01–T20', 'นักท่องเที่ยว', 'T02 T07 T16 T20'),
]
emotions = ['smirk', 'happy', 'laugh', 'strain']


def editor_files():
    menu, files = [], []
    for (base, name), (codes, title, ids) in zip(pages.values(), titles, strict=True):
        files.append((base / 'output' / name, name))
        menu.append(f'<a href="{name}"><div>')
        for who, key in zip(ids.split(), emotions, strict=True):
            filename = f'F3_{who}_{key}_head.png'
            files.append((out / 'Heads' / filename, 'Menu/' + filename))
            menu.append(f'<img src="Menu/{filename}" alt="{who}">')
        menu.append(f'</div><span>{codes}</span><h2>{title} →</h2></a>')
    template = (src / 'start.html').read_text(encoding='utf-8')
    (out / 'Start.html').write_text(template.replace('<!-- LIBRARIES -->', '\n'.join(menu)), encoding='utf-8')
    files.append((out / 'Start.html', 'Start.html'))
    for name in ['Thai.ttf', 'Noto_font_license.txt']:
        files.append((font / name, name))
    return files


def pngs(folder, count, size):
    files = sorted((out / folder).rglob('*.png'))
    assert len(files) == count, (folder, len(files))
    for path in files:
        with path.open('rb') as stream:
            h = stream.read(26)
        assert unpack('>II', h[16:24]) == size, path
        if folder != 'Sheets':
            assert h[25] == 6, path
        if folder == 'Layers':
            assert (out / 'Bodies' / f'F3_{path.parent.name}_base.png').is_file()
    return [(f, f.relative_to(out)) for f in files]


def pack(name, entries):
    destination = out / ('F3_' + name + '.zip')
    with ZipFile(destination, 'w') as z:
        z.write(src / 'README.md', 'README.md', compress_type=ZIP_DEFLATED)
        for src_path, target in entries:
            z.write(src_path, target, compress_type=ZIP_STORED if src_path.suffix == '.png' else ZIP_DEFLATED)
    with ZipFile(destination) as z:
        assert z.testzip() is None
    print(destination.name, round(destination.stat().st_size/1e6, 1), 'MB')


if __name__ == '__main__':
    pack('Heads_360', pngs('Heads', 360, (400,400)) + pngs('Sheets', 18, (1600,1930)))
    pack('Layers_1040', pngs('Layers', 1040, (400,1080)) + pngs('Bodies', 50, (400,1080)))
    pack('Editors_9', editor_files())
