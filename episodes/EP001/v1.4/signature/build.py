"""Add the 72-frame cold open and signature to silent G5 R3 at either review or master size."""
import argparse, json, re, subprocess as sp
from pathlib import Path

p = argparse.ArgumentParser()
p.add_argument('video', type=Path, help='Clean EP001 G5 R3, 3480 frames, no burned captions')
p.add_argument('out', type=Path)
p.add_argument('shots', type=Path)
args = p.parse_args()
source = args.video.resolve()
out = args.out.resolve()
out.mkdir(parents=True, exist_ok=True)
r2 = Path(__file__).resolve().parents[1] / 'g6/r2'
stem = 'EP001-G6-R2-'

def probe(path):
    return json.loads(sp.check_output(['ffprobe','-v','error','-select_streams','v:0',
        '-show_entries','stream=width,height,nb_frames,r_frame_rate','-of','json',str(path)]))['streams'][0]

v = probe(source)
if (v['width'], v['height']) not in [(540,960),(1080,1920)] or v['nb_frames']!='3480' or v['r_frame_rate']!='24/1':
    raise SystemExit('Expected 145s EP001 G5 at 24fps and 9:16')

def shifted(t, delta):
    h,m,s = re.split('[:]',t)
    n = round((int(h)*3600+int(m)*60+float(s.replace(',','.'))+delta)*1000)
    h,n = divmod(n,3600000)
    m,n = divmod(n,60000)
    if ',' in t:
        return f'{h:02}:{m:02}:{n//1000:02},{n%1000:03}'
    return f'{h}:{m:02}:{n//1000:02}.{n%1000//10:02}'

def move(line):
    delta = -57 if '0:00:57.14' in line or '0:00:58.28' in line else 3
    return re.sub(r'\d+:\d+:\d+\.\d+',lambda m: shifted(m[0],delta),line)

header, dialog = (r2/(stem+'TH.ass')).read_text().split('Dialogue:',1)
lines = ('Dialogue:'+dialog).splitlines()
hook = [move(l) for l in lines if l.startswith(('Dialogue: 0,0:00:57.14','Dialogue: 0,0:00:58.28'))]
assert len(hook)==2
main = [re.sub(r'\d+:\d+:\d+\.\d+',lambda m: shifted(m[0],3),l) for l in lines]
brand = r"""
Dialogue: 1,0:00:03.00,0:00:10.00,Main,,0,0,0,,{\an7\pos(0,0)\bord0\shad0\c&H24170E&\alpha&H0A&\p1}m 0 80 l 477 80 458 226 0 226
Dialogue: 2,0:00:03.00,0:00:10.00,Main,,0,0,0,,{\an7\pos(0,0)\bord0\shad0\c&H62D4FF&\p1}m 32 96 l 38 96 38 209 32 209
Dialogue: 3,0:00:03.00,0:00:10.00,Main,,0,0,0,,{\an7\pos(53,94)\fnDejaVu Sans\fs24\fsp1\bord0\shad0\c&H62D4FF&}WHAT IF THAILAND   /   01
Dialogue: 3,0:00:03.00,0:00:06.00,Main,,0,0,0,,{\an7\move(40,124,53,124,0,160)\fs37\bord0\shad0}ถ้าเกิดซอมบี้บุกประเทศไทย…
Dialogue: 3,0:00:06.00,0:00:10.00,Main,,0,0,0,,{\an7\pos(53,124)\fs39\bord0\shad0\fad(90,90)}คนไทยจะรอดไหม?
Dialogue: 3,0:00:03.00,0:00:06.00,Main,,0,0,0,,{\an7\pos(53,175)\fs29\bord0\shad0\c&HB8EBD3&}เรื่องสมมติ  •  ขบวนที่พาเชื้อไปด้วย
Dialogue: 3,0:00:06.00,0:00:10.00,Main,,0,0,0,,{\an7\pos(53,175)\fs29\bord0\shad0\c&HB8EBD3&}วันที่ 7   /   กรุงเทพมหานคร
"""
(out/'Signature.ass').write_text(header+'\n'.join(hook+main)+brand)
blocks=(r2/(stem+'TH.srt')).read_text().strip().split('\n\n')
subs=[]
for delta in [-57,3]:
    for block in blocks:
        _,timing,body=block.split('\n',2)
        if delta<0 and not timing.startswith(('00:00:57,140','00:00:58,280')):
            continue
        timing=' --> '.join(shifted(t,delta) for t in timing.split(' --> '))
        subs.append(f'{len(subs)+1}\n{timing}\n{body}')
assert len(subs)==len(blocks)+2
(out/'Signature.srt').write_text('\n\n'.join(subs)+'\n')
w=v['width']
h=v['height']
plates=[]
for i,n in [(1,72),(2,96),(24,55)]:
    plate=args.shots/f'{i}.mp4'
    assert int(probe(plate)['nb_frames'])==n
    plates.extend(['-i',str(plate.resolve())])
video=out/f"EP001-Signature-{v['width']}p.mp4"
sp.run(['ffmpeg','-v','error','-n','-ss','57','-t','3','-i',str(source),'-i',str(source),
    '-i',str(r2/(stem+'Mix.wav')),*plates,'-filter_complex',
    '[1:v]split[m][t];[m]trim=start_frame=168:end_frame=2124,setpts=PTS-STARTPTS,setsar=1[mid];'
    '[t]trim=start_frame=2179,setpts=PTS-STARTPTS,setsar=1[tail];'
    + ''.join(f'[{i}:v]scale={w}:{h},setsar=1[p{i}];' for i in (3,4,5)) +
    '[0:v]setsar=1[hook];'
    '[hook][p3][p4][mid][p5][tail]concat=n=6:v=1:a=0,ass=Signature.ass[v];'
    '[2:a]asplit[first][body];[first]atrim=start=57:end=60,asetpts=PTS-STARTPTS,'
    'afade=in:d=0.01,afade=out:st=2.96:d=0.04[cut];[cut][body]concat=n=2:v=0:a=1[a]',
    '-r','24','-map','[v]','-map','[a]','-c:v','libx264','-preset','veryfast','-crf','16','-pix_fmt','yuv420p',
    '-c:a','aac','-b:a','224k','-movflags','+faststart',str(video)],cwd=out,check=True)
assert probe(video)['nb_frames']=='3552'
