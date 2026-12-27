from pathlib import Path
import base64,csv,shutil,sys
from playwright.sync_api import sync_playwright
from PIL import Image
D=Path(__file__).resolve().parent
ROOT=D.parents[3]
sys.path.insert(0,str(ROOT))
from production.full.director import registry,RIG
from production.lib.utils import THAI_FONT_PATH
O=D/'output'
O.mkdir(exist_ok=True)
rows=list(csv.DictReader((D.parent/'EP001_shot_plan_v1.4.csv').open(encoding='utf-8-sig')))
def render():
 bg={k:{a:(ROOT/b).as_uri() for a,b in v['files'].items()} for k,v in registry()['backgrounds'].items()}
 html=O/'stage.html'
 html.write_text('<meta charset=utf-8><style>@font-face{font-family:F3;src:url('+THAI_FONT_PATH.as_uri()+')}</style><canvas width=1080 height=1920></canvas>'+''.join('<script src="'+p.as_uri()+'"></script>' for p in [RIG/'output/f3-rig.js',RIG/'output/f3-wardrobe.js',D/'art.js']))
 with sync_playwright() as pw:
  b=pw.chromium.launch(executable_path=shutil.which('chromium'))
  p=b.new_page()
  p.route("http://localhost/**",lambda route:route.fulfill(path=str(ROOT/route.request.url.split("localhost/")[1])))
  def url(u):return u.replace(ROOT.as_uri(),"http://localhost")
  bg={k:{a:url(v) for a,v in parts.items()} for k,parts in bg.items()}
  html.write_text(url(html.read_text()))
  p.goto(url(html.as_uri()))
  p.evaluate("Promise.all([F3Wardrobe.ready,F3Rig.ready,document.fonts.load('bold 48px F3')])")
  for i,r in enumerate(rows):
   if len(sys.argv)>1 and str(i) not in sys.argv:continue
   for k in range(2):
    x=p.evaluate('async a=>{await frame(...a);return document.querySelector("canvas").toDataURL("image/jpeg",.94).split(",")[1]}',[i,k,r,bg,url((O/'15-0.jpg').as_uri())])
    (O/f'{i}-{k}.jpg').write_bytes(base64.b64decode(x))
  b.close()
 sheet=Image.new('RGB',(1080,8*192))
 for i in range(38):
  for k in range(2):
   j=i*2+k
   sheet.paste(Image.open(O/f'{i}-{k}.jpg').resize((108,192)),(108*(j%10),192*(j//10)))
 sheet.save(O/'keys.jpg',quality=91)
if __name__=='__main__':render()
