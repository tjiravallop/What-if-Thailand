"""Read-only readiness checks. No downloads, synthesis or rendering."""
import sys
import argparse, hashlib, os, shutil, subprocess
from pathlib import Path
from importlib.util import find_spec

repo = Path(__file__).resolve().parents[3]
boards = repo / 'episodes/EP001/onescene_v1/boards'
cli = argparse.ArgumentParser()
cli.add_argument('--ep001', action='store_true', help='check WORK and pinned V5.1 inputs')
args = cli.parse_args()
errors = []

def check(ok, label):
    if not ok:
        errors.append(str(label))

def git(*args):
    return subprocess.run(['git', *args], cwd=repo, capture_output=True, text=True).stdout.strip()

print('Checkout', git('branch','--show-current'), git('rev-parse','--short','HEAD'))
for name in ['wit-production','wit-motion-continuity','wit-handoff','wit-reel-direction','ffmpeg-skill']:
    path = repo / '.agents/skills' / name / 'SKILL.md'
    meta = path.read_text().split('---',2) if path.is_file() else []
    check(len(meta)==3 and f'name: {name}' in meta[1].splitlines() and 'description:' in meta[1], path)
for path in ['AGENTS.md','NEXT_CHAT.md','.agents/skills/wit-motion-continuity/check.py',
             '.agents/skills/wit-production/scripts/tts.py','.agents/skills/wit-production/scripts/check_delivery.py',
             'creative/pose_rig/p9/motion/test_fit.js','creative/pose_rig/p9/motion/test.cjs']:
    check((repo/path).is_file(), path)
for path, token in [('.agents/skills/wit-production/scripts/angle.js','function fit('),
                    ('creative/pose_rig/p9/motion/motion.js','P9.fit(')]:
    check((repo/path).is_file() and token in (repo/path).read_text(), path)
for file in ['lab.py','stills.py','motion.py','assemble.py','test_lab.py']:
    check((boards/file).is_file(), file)
if args.ep001:
    work = Path(os.environ.get('WORK',repo.parent)).resolve()
    print('WORK',work)
    for binary in ['node','ffmpeg','ffprobe',os.getenv('CHROME') or 'chromium']:
        check(shutil.which(binary), binary)
    for module in ['numpy','playwright','PIL']:
        check(find_spec(module),module)
    base = work/'scratch/f'
    sys.path.insert(0, str(boards))
    from rig_guard import scripts
    try:
        scripts(base/'creative/pose_rig')
    except (OSError, ValueError) as exc:
        check(False, exc)
    check(git('-C',str(base),'rev-parse','HEAD')=='34454611e939697471028319316fea24394e624b',base)
    for file in ['creative/pose_rig/output/f3-rig.js','creative/pose_rig/output/f3-wardrobe.js',
                 'creative/pose_rig/p9/hands/hands.js','.agents/skills/wit-stage-onescene/engine/glb_loader.js']:
        check((base/file).is_file(),base/file)
    for rev,folder in [('9f4f617','episodes/EP001/art_production'),
                       ('51a818e','episodes/EP001/onescene_v1/production/motion'),
                       ('8cd2269','creative/library/motion'),('3ee4ab8','creative/library/expression')]:
        files=git('ls-tree','-r',rev,'--',folder)
        check(files, 'fetch '+rev+' '+folder)
        for line in files.splitlines():
            meta,name=line.split('\t',1)
            path=work/'input'/name
            check(path.is_file() and git('hash-object',str(path))==meta.split()[2],name)
    check(git('rev-parse','--verify','ba19f6cd8a1ffb466824b275fde8d96dbcafd986:creative/library/terrain/terrain_adapter.js'),'fetch terrain ba19f6c')
    video=work/'input/orig.mp4'
    if video.is_file():
        with video.open('rb') as f:
            check(hashlib.file_digest(f,'sha256').hexdigest()=='24a709a19e9381a387ac1c929535c142107bb4890a1ffcb6f5956b3109c73c9a',video)
    else:
        errors.append(str(video))
    script=boards.parent/'production/EP001_V5_1.json'
    check(script.is_file() and git('hash-object',str(script))=='dda433b829fb984e92919e28b43223a800ed8afc',script)
if errors:
    print('Missing or changed',len(errors),*errors[:15],sep='\n')
    raise SystemExit(1)
print('PASS', 'skill routes + EP001 inputs' if args.ep001 else 'skill routes only')
