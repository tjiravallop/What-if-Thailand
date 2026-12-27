from build import *
from PIL import Image
import io

def write(path,data):
    path.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
def export(page):
    studies=[]
    page.add_script_tag(content=Path('still.js').read_text())
    for i,id in enumerate(['T15','T17']):
        folder=out/'work'/id
        folder.mkdir(exist_ok=True,parents=True)
        for layer in ['far','mid','near']:
            pic=folder/(layer+'.png')
            pic.write_bytes(base64.b64decode(page.evaluate('([i,l])=>still(i,l)',[i,layer])))
            im=Image.open(pic).convert('RGBA')
            assert im.size==(1600,1920)
            alpha=im.getchannel('A')
            assert alpha.getextrema()==((255,255) if layer=='far' else (0,255))
            assert alpha.crop((260,0,1340,1920)).getbbox()
            if layer=='far':full=im
            else:full.alpha_composite(im)
        full.convert('RGB').save(folder/'preview.jpg',quality=94)
        ref=['T12','T09'][i]
        source=Path('shared' if Path('shared').is_dir() else '../b01/work')
        refs=json.loads((source/ref/'REFERENCES.json').read_text())[:1]
        for r in refs:
            r['notes']='Historical metadata from '+ref+' only. No photo traced or embedded. Does not validate this layout.'
            r['visualInspected']=False
        scene=dict(id=id,camera='STREET',version=1,style='STYLE_01.png',status='DRAFT_ONLY_REFERENCE_PENDING',
            references=refs,travel=[[35,44,121],[18,22,31]][i],
            marks=[[[1180,850,476,790,921],[1440,651,816,518,940],[1630,514,1066,365,888]],
                   [[1060,540,371,487,593],[1250,540,643,437,643],[1500,540,1000,390,690]]][i],
            direction=['Along Asok E4 platform toward stairs. Separate perpendicular tracking angle in motion.json.',
                       'From the aisle toward the next carriage. Side exit on camera right.'][i],
            anchor=['Illustrative 815 px horizon. Assume 1.7 m standing at 1.3 m eye level.','Illustrative 800 px horizon. 500 figure units, 350 eye height.'][i],
            changes='Original F3 motion study. Station, train model, seats, bay spacing and lighting are illustrative. Verify 2026 layout, photo date and rights separately.',
            motion='motion.json',source='../../review.html',runs=['T15 right and left in tracking angle only','T17 center aisle only'][i])
        write(folder/'scene.json',scene)
        write(folder/'REFERENCES.json',refs)
        shutil.copy('motion.json',folder/'motion.json')
        pics={}
        for name in ['far','mid','near']:
            b=io.BytesIO()
            Image.open(folder/(name+'.png')).save(b,format='WEBP',quality=93)
            pics[name]='data:image/webp;base64,'+base64.b64encode(b.getvalue()).decode()
        studies.append(dict(marks=scene['marks'],travel=scene['travel'],images=pics))
    bundle(studies)
if __name__=='__main__':
    with sync_playwright() as p:
        export(open_page(p))
