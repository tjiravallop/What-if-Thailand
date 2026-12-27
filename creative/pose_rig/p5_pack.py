"""Pack exported F3 sprite layers at their original ear anchors. See P5.md."""
from pathlib import Path
import json
import shutil
import sys
from base64 import b64decode, b64encode
from playwright.sync_api import sync_playwright

here = Path(__file__).resolve().parent
cast = here.parent / 'phase_05/cast_f3'
expr = cast / 'expressions'
emotions = 'shock fear anger worry cry smirk happy laugh strain'.split()
heads = [f'{i:02}{v}' for i in range(1,31) for v in 'AB']
heads += [f'C{i:02}' for i in range(1,11)] + [f'T{i:02}' for i in range(1,21)]


def url(file):
    return 'data:image/png;base64,' + b64encode(file.read_bytes()).decode()


def pack(page):
    page.evaluate("""()=>{
      window.sheet=document.createElement('canvas')
      sheet.width=9*176
      sheet.height=15*176
      window.g=sheet.getContext('2d')
      g.imageSmoothingQuality='high'
    }""")
    for i,head in enumerate(heads):
        base = {'C':'extras','T':'tourists'}.get(head[0],'')
        files = [expr/(base if j<5 else 'plus')/'output/Heads'/f'F3_{head}_{emotion}_head.png'
                 for j,emotion in enumerate(emotions)]
        page.evaluate("""async ([row,files])=>{
          if(!row)g.clearRect(0,0,sheet.width,sheet.height)
          await Promise.all(files.map(async (url,col)=>{
            const im=new Image();im.src=url;await im.decode()
            if(im.width!==400||im.height!==400)throw Error('Unexpected head size')
            g.drawImage(im,col*176,row*176,176,176)
          }))
        }""",[i%15,list(map(url,files))])
        if i%15==14:
            data = page.evaluate("sheet.toDataURL('image/webp',.91).split(',')[1]")
            (here/f'p5-{i//15}.webp').write_bytes(b64decode(data))


# Ear sockets and lower hair/jaw outlines in half-scale local source coordinates.
# Z01–05 already use the original Zombie Pack. Remaining heads stay independent.
cuts = [
 (63,94,'0 110 52 110 62 101 75 114 92 134 125 133'),
 (61,93,'0 104 49 104 60 101 69 110 85 131 125 131'),
 (80,108,'0 112 63 112 79 113 86 127 121 143 125 141'),
 (60,95,'0 104 49 105 64 103 80 131 125 130'),
 (74,99,'0 107 61 108 72 106 93 132 125 135'),
 (60,95,'0 106 51 106 61 103 72 117 98 132 125 130'),
 (67,97,'0 114 47 114 64 121 72 111 110 132 125 131'),
 (59,97,'0 103 50 103 61 105 70 121 90 131 125 130'),
 (76,108,'0 115 62 117 76 115 98 141 125 139'),
 (66,97,'0 95 40 95 51 116 64 110 73 121 96 135 125 130'),
 (61,100,'0 111 51 110 61 109 72 125 99 137 125 134'),
 (70,101,'0 116 45 116 67 111 83 129 104 137 125 133'),
 (59,96,'0 103 47 105 60 108 73 130 97 138 125 133'),
 (70,101,'0 116 42 118 65 114 78 126 104 135 125 131'),
 (64,99,'0 102 52 104 64 108 85 133 125 137'),
 (62,93,'0 104 54 104 63 105 71 120 95 134 125 132'),
 (58,92,'0 101 50 101 60 102 76 126 100 136 125 136'),
 (68,100,'0 102 52 100 65 110 78 126 94 130 125 130'),
 (58,93,'0 96 48 98 60 102 75 125 105 135 125 133'),
 (81,111,'0 128 61 128 78 119 91 136 113 146 125 142'),
 (59,94,'0 103 48 104 61 105 74 127 100 136 125 134'),
 (69,112,'0 112 53 113 69 123 85 135 115 145 125 140'),
 (65,109,'0 111 51 112 65 119 85 128 108 131 125 130'),
 (70,107,'0 110 49 109 67 116 85 132 115 140 125 140'),
 (64,97,'0 104 53 102 65 108 78 129 105 133 125 130')
]


def zombies(page):
    bounds = json.loads((cast/'infected.js').read_text().split('const infectedBounds=')[1].split('const seams')[0].strip())
    page.evaluate("""()=>{
      window.z=document.createElement('canvas')
      z.width=1250;z.height=500
      window.ctx=z.getContext('2d')
      window.za=document.createElement('canvas')
      za.width=za.height=960
    }""")
    for i,(left,right,sole,fx,fy,span) in enumerate(bounds):
        scale = min(1,374/(right-left+1))
        x = 200+(fx-(left+right)/2)*scale
        y = 1032+(fy-sole)*scale
        page.evaluate("""async ([url,i,x,y,cut])=>{
          const im=new Image();im.src=url;await im.decode()
          const dx=i%10*125,dy=Math.floor(i/10)*166
          ctx.drawImage(im,x-145,y-180,250,332,dx,dy,125,166)
          ctx.fillStyle='#ff2070';ctx.fillRect(dx+71,dy+89,3,3)
          if(cut){
            const [ex,ey,points]=cut,c=za.getContext('2d')
            const tx=(i-5)%5*192,ty=Math.floor((i-5)/5)*192
            c.save();c.beginPath();c.rect(tx,ty,192,192);c.clip()
            c.translate(tx+94,ty+128);c.scale(1.25,1.25);c.translate(-ex,-ey)
            c.clip(new Path2D('M0 0 L'+points+' L125 0Z'))
            c.drawImage(im,x-145,y-180,250,332,0,0,125,166);c.restore()
          }
        }""",[url(cast/'output'/f'F3_{i+1:02}Z.png'),i,x,y,cuts[i-5] if i>=5 else None])
    (here/'p5-z.webp').write_bytes(b64decode(page.evaluate("za.toDataURL('image/webp',.93).split(',')[1]")))
    (here/'output/p5-crops.png').write_bytes(b64decode(page.evaluate("z.toDataURL().split(',')[1]")))


if __name__ == '__main__':
    (here/'output').mkdir(exist_ok=True)
    with sync_playwright() as api:
        browser=api.chromium.launch(executable_path=shutil.which('chromium'),args=['--no-sandbox'])
        page=browser.new_page()
        zombies(page)
        if '--z-only' not in sys.argv:
            pack(page)
        browser.close()
