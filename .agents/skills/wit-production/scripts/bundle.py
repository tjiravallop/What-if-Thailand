"""Build a portable skill and resolve on-demand repo assets (T14-T48 & props)."""
import json, subprocess as sp, sys, zipfile
from pathlib import Path

S = Path(__file__).resolve().parents[1]
root = S.parent.parent.parent
rig = root / 'creative/pose_rig'
g4 = root / 'episodes/EP001/v1.4/g4/shots'
env_handoff = root / 'creative/environments/handoff'
props_dir = env_handoff / 'props_library'
scenes = {
    'street': 'SC01_SH01/far',
    'office': 'SC03_SH01/office',
    'train': 'SC05_SH01/far',
    'station': 'SC10_SH03/far',
    'home': 'SC11_SH02/home',
    'city': 'SC11_SH01/city',
}


def resolve_env(scene_id):
    """Return parsed scene.json and resolved layer file paths for T14-T48 on demand."""
    scene_dir = env_handoff / scene_id
    meta_file = scene_dir / 'scene.json'
    if not meta_file.is_file():
        return None
    meta = json.loads(meta_file.read_text(encoding='utf-8-sig'))
    layers = []
    for layer in meta.get('layers', []):
        p = scene_dir / layer['path']
        if p.is_file():
            layers.append({**layer, 'abs_path': p})
    return {'meta': meta, 'meta_file': meta_file, 'layers': layers}


def resolve_prop(prop_ref):
    """Resolve an Asset Factory prop path from props_library/ on demand."""
    rel = prop_ref.removeprefix('prop:').removeprefix('props_library/')
    p = (props_dir / rel).resolve()
    if p.is_relative_to(props_dir.resolve()) and p.is_file():
        return p
    return None


def catalog():
    cmd = """const w=require('./output/f3-wardrobe.js'),r=require('./output/f3-rig.js');
    const fs=require('fs'),vm=require('vm');
    const ctx={globalThis:{},console,Math,Object,Array,Map,Set,Promise,Number,String,Error,JSON,parseInt,F3Rig:r,F3Wardrobe:w};
    ctx.globalThis=ctx;
    vm.runInNewContext(fs.readFileSync('./output/f3-scenes.js','utf8'),ctx);
    console.log(JSON.stringify({
      pairs:w.pairs.concat(w.undead).map(p=>p.outfit+'/'+p.head),
      faces:w.expressions,
      motions:{...r.actions,...r.zombieActions},
      sceneShots:ctx.F3Scenes.shots.map(s=>s.id),
      motionAliases:ctx.F3Scenes.motionAliases,
      colorPresets:Object.keys(ctx.F3Scenes.colorPresets),
      colorPresetAliases:Object.keys(ctx.F3Scenes.colorPresetAliases||{})
    },null,2))"""
    return sp.check_output(['node', '-e', cmd], cwd=rig)


if __name__ == '__main__':
    if len(sys.argv) != 2:
        sys.exit('bundle.py OUTPUT.zip')
    sp.run(['node', 'build.mjs'], cwd=rig, check=True)
    with zipfile.ZipFile(sys.argv[1], 'x', zipfile.ZIP_DEFLATED) as z:
        for f in sorted(S.rglob('*')):
            if f.is_file() and f.suffix in {'.py', '.js', '.md', '.json', '.txt', '.html'} and 'assets' not in f.relative_to(S).parts:
                z.write(f, S.name + '/' + str(f.relative_to(S)))
        for name in ['f3-rig.js', 'f3-wardrobe.js', 'f3-scenes.js']:
            z.write(rig / 'output' / name, S.name + '/assets/' + name)
        for name, path in scenes.items():
            z.write(g4 / (path + '.webp'), S.name + '/assets/' + name + '.webp')
        z.writestr(S.name + '/assets/catalog.json', catalog())
        z.write(root / 'requirements.txt', S.name + '/assets/requirements.txt')
        z.writestr(S.name + '/assets/source.txt', sp.check_output(['git', 'rev-parse', 'HEAD'], cwd=root))
