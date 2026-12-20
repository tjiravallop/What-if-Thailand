"""Build a portable skill from a trusted What-if-Thailand checkout."""
import json,subprocess as sp,sys,zipfile
from pathlib import Path
S=Path(__file__).resolve().parents[1]
root=S.parent.parent.parent
rig=root/'creative/pose_rig'
g4=root/'episodes/EP001/v1.4/g4/shots'
scenes={'street':'SC01_SH01/far','office':'SC03_SH01/office','train':'SC05_SH01/far','station':'SC10_SH03/far','home':'SC11_SH02/home','city':'SC11_SH01/city'}
def catalog():
    cmd="""const w=require('./output/f3-wardrobe.js'),r=require('./output/f3-rig.js');
    console.log(JSON.stringify({pairs:w.pairs.concat(w.undead).map(p=>p.outfit+'/'+p.head),
      faces:w.expressions,motions:{...r.actions,...r.zombieActions}},null,2))"""
    return sp.check_output(['node','-e',cmd],cwd=rig)
if __name__=='__main__':
    if len(sys.argv)!=2:sys.exit('bundle.py OUTPUT.zip')
    sp.run(['node','build.mjs'],cwd=rig,check=True)
    with zipfile.ZipFile(sys.argv[1],'x',zipfile.ZIP_DEFLATED) as z:
        for f in sorted(S.rglob('*')):
            if f.is_file() and f.suffix in {'.py','.js','.md','.json','.txt','.html'} and 'assets' not in f.relative_to(S).parts:
                z.write(f,S.name+'/'+str(f.relative_to(S)))
        for name in ['f3-rig.js','f3-wardrobe.js']:
            z.write(rig/'output'/name,S.name+'/assets/'+name)
        for name,path in scenes.items():
            z.write(g4/(path+'.webp'),S.name+'/assets/'+name+'.webp')
        z.writestr(S.name+'/assets/catalog.json',catalog())
        z.write(root/'requirements.txt',S.name+'/assets/requirements.txt')
        z.writestr(S.name+'/assets/source.txt',sp.check_output(['git','rev-parse','HEAD'],cwd=root))
