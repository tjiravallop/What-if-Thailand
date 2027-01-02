"""Pack a local, self-contained review page plus mobile MP4."""
import argparse
import base64
import hashlib
import json
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
APPROVED = 'a5d646891027d35acb394e95dd1f07f719ed4bbe614fdb141f9ce95831e4001b'


def encode(data):
    return base64.b64encode(data).decode('ascii')


def pack(src, anchor, out):
    if hashlib.sha256(anchor.read_bytes()).hexdigest()!=APPROVED:
        raise ValueError('Expected approved 02_01 R3')
    items = json.loads((HERE/'batch01.json').read_text())
    cmd = ['ffmpeg','-v','error','-y']
    out.mkdir(exist_ok=True,parents=True)
    with TemporaryDirectory() as temp:
        reference = Path(temp)/'02_01.mp4'
        subprocess.run(cmd+['-i',anchor,'-pix_fmt','yuv420p','-crf','16','-c:v','libx264',reference],check=True)
        rows = []
        for clip in items+[dict(id='02_01')]:
            path = src/(clip['id']+'.mp4') if clip in items else reference
            video = path.read_bytes()
            thumb = subprocess.check_output(cmd+['-ss','0.45','-i',path,'-frames:v','1',
                '-vf','crop=344:510:368:72,scale=96:142','-f','mjpeg','-'])
            rows.append(dict(clip,sha256=hashlib.sha256(video).hexdigest(),video=encode(video),thumb=encode(thumb)))
    page = (HERE/'review.html').read_text().replace('__ITEMS__',json.dumps(rows))
    stem = 'RigF_01'
    if src.name=='hybrid-c':
        stem = 'RigF_01_C'
        page = (page.replace('ชุด 01','ชุด 01 · C').replace('Motion Library 01','Motion Library 01 · C')
                .replace('RigF_01_review.json','RigF_01_C_review.json')
                .replace('จังหวะแยกจาก BVH','จังหวะแยกจาก C ซึ่งใช้ขา BVH และแขน F3'))
    (out/(stem+'.html')).write_text(page)
    playlist = src/'review.txt'
    playlist.write_text(''.join("file '%s.mp4'\n"%item['id'] for item in items))
    subprocess.run(cmd+['-f','concat','-i',playlist,'-c','copy','-movflags','+faststart',out/(stem+'.mp4')],check=True)
    (out/(stem+'.json')).write_text(json.dumps([{k:v for k,v in row.items() if k not in ('video','thumb')}
                                               for row in rows[:-1]],indent=2))


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('src','anchor','out'):
        parser.add_argument(name,type=Path)
    args = parser.parse_args()
    pack(args.src,args.anchor,args.out)
