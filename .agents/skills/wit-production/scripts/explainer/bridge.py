"""Pinned optional Explainer Video toolchain for WIT. No audio, publish or master writes."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess as sp
import tempfile

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[4]
WORK = Path(os.environ.get('WORK', REPO.parent)).resolve() / 'production_lab'
REV = '204b6bec0b8b6e8050a1fccdfd36e2de9a115537'
DIGEST = '1e035a2a2cc735b6e3676e0863f7fc0db31dacb4ba0a4bf453d48af7c1d775a2'
ENGINE = WORK / 'tools' / ('explainer-' + REV[:12])
PARTS = ['core','styles','skills','LICENSE','package.json','package-lock.json']
PLAN = REPO / 'episodes/EP001/onescene_v1/production/EP001_V5_1.json'


def verify_source(root):
    h = hashlib.sha256()
    files = []
    for name in PARTS:
        p = root / name
        if p.is_dir():
            files.extend(f for f in p.rglob('*') if f.is_file())
        else:
            files.append(p)
    for p in sorted(files, key=lambda f:f.as_posix()):
        h.update(p.relative_to(root).as_posix().encode()+b'\0'+hashlib.sha256(p.read_bytes()).digest())
    if h.hexdigest() != DIGEST:
        raise SystemExit('Wrong or modified Explainer Video source. Expected '+REV)


def verify(root):
    verify_source(root)
    for name, version in [('three','0.170.0'),('playwright-core','1.65.2')]:
        meta = root/'node_modules'/name/'package.json'
        if not meta.exists() or json.loads(meta.read_text())['version'] != version:
            raise SystemExit('Missing locked dependency: '+name)


def install(source):
    if ENGINE.exists():
        verify(ENGINE)
        return
    ENGINE.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=ENGINE.parent) as folder:
        path = Path(folder)
        if source is None:
            source = path/'source'
            sp.run(['git','init','-q',source],check=True)
            git = ['git','-C',source,'-c','core.autocrlf=false']
            sp.run(git+['remote','add','origin','https://github.com/doorlessai/explainer-video.git'],check=True)
            sp.run(git+['fetch','--depth=1','--filter=blob:none','origin',REV],check=True)
            sp.run(git+['checkout',REV,'--',*PARTS],check=True)
        out = path/'runtime'
        out.mkdir()
        for part in PARTS:
            src = source/part
            (shutil.copytree if src.is_dir() else shutil.copyfile)(src,out/part)
        verify_source(out)
        sp.run(['npm','ci','--ignore-scripts','--no-audit','--no-fund'],cwd=out,check=True)
        verify(out)
        out.rename(ENGINE)


def styles():
    result = {}
    for p in (ENGINE/'styles').glob('*/style.json'):
        item = json.loads(p.read_text(encoding='utf-8'))
        if item['id'] != p.parent.name or not (p.parent/'demo/index.html').is_file():
            raise ValueError(p)
        result[item['id']] = item
    if len(result)!=133:
        raise ValueError('Incomplete style catalog')
    return result


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=['install','doctor','list','spec','check','preview','mcp'])
    parser.add_argument('target',nargs='?',help='style ID, local scene HTML, or wit-route')
    parser.add_argument('--source',type=Path,help='verified local upstream tree for install')
    parser.add_argument('--shot',type=int,help='EP001 shot number for a clock-matched preview')
    parser.add_argument('--aspect',choices=['9:16','16:9'],default='9:16')
    parser.add_argument('--full',action='store_true',help='use 1080 instead of 540 short edge')
    args = parser.parse_args(argv)
    if args.action == 'install':
        install(args.source)
    if not ENGINE.is_dir():
        parser.error('run explainer install first')
    verify(ENGINE)
    library = styles()
    if args.action in ('install','doctor'):
        for tool in ('node','ffmpeg','ffprobe'):
            if not shutil.which(tool):
                parser.error('missing '+tool)
        print('Explainer Video 4.0.0', REV, len(library),'styles',ENGINE)
        return
    if args.action == 'mcp':
        return sp.run(['node',ENGINE/'core/mcp/server.mjs'],check=True)
    target = args.target or ''
    if args.action == 'list':
        for item in sorted(library.values(),key=lambda x:x['order']):
            line = ' | '.join(item[k] for k in ('station','id','titleEn'))
            if target.casefold() in line.casefold():
                print(line)
        return
    if args.action == 'spec':
        if target not in library:
            parser.error('choose an ID from list')
        print((ENGINE/'styles'/target/'STYLE.md').read_text(encoding='utf-8'))
        return
    plan = json.loads(PLAN.read_text(encoding='utf-8'))
    shot = next((s for s in plan['shots'] if s['id']==f'S{args.shot:02}'),None) if args.shot is not None else None
    if args.shot is not None and not shot:
        parser.error('unknown shot')
    if target == 'wit-route':
        if args.shot not in (None,36):
            parser.error('wit-route is an S36 study')
        shot = plan['shots'][35]
        target = str(HERE/'route.html')
    elif target not in library:
        scene = Path(target)
        if not scene.is_file() or scene.suffix!='.html':
            parser.error('select a style, wit-route or a trusted local HTML scene')
        target = str(scene.resolve())
    out = WORK/'explainer'
    out.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=out) as temp:
        job = dict(target=target,aspect=args.aspect,fps=plan['fps'],shot=shot and shot['id'],
                   start=shot and shot['f0'],frames=shot and shot['frames'],revision=REV,
                   action=args.action,scale=1 if args.full else .5)
        if args.target=='wit-route':
            motion = WORK.parent/'input/episodes/EP001/onescene_v1/production/motion'
            manifest = json.loads((motion/'motion-manifest.json').read_text(encoding='utf-8'))
            cue = manifest['shots'][35]
            if (cue['id'],cue['start'],cue['end']) != (shot['id'],shot['f0'],shot['f1']+1):
                raise ValueError('S36 timing mismatch')
            job['cue'] = dict(start=cue['start'],frames=shot['frames'],keys=cue['channels']['fingerStop'])
        sp.run(['node',HERE/'run.mjs',ENGINE,temp,json.dumps(job)],check=True)
        folder = Path(temp)
        if args.action=='preview':
            clip = folder/'video.mp4'
            streams = json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-of','json',clip]))['streams']
            dimensions = [1080,1920] if args.aspect=='9:16' else [1920,1080]
            v = streams[0]
            if (len(streams)!=1 or v['codec_name']!='h264' or v['avg_frame_rate']!='24/1'
                    or [v['width'],v['height']] != [x*job['scale'] for x in dimensions]
                    or (shot and int(v['nb_frames'])!=shot['frames'])):
                raise ValueError('Unexpected preview stream')
            job.update(sha256=hashlib.sha256(clip.read_bytes()).hexdigest(),frames=int(v['nb_frames']))
        job.update(internalOnly=True,approved=False,source=args.target)
        (folder/'job.json').write_text(json.dumps(job,indent=2))
        dest = out / ('review-'+Path(temp).name)
        folder.rename(dest)
        print(dest)


if __name__=='__main__':
    main()
