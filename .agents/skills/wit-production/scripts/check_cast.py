"""Check transparency, layer bounds and pivot metadata for a P9 export."""
from pathlib import Path
import json,sys
from PIL import Image

def check(root):
    catalog=json.loads((root/'catalog.json').read_text())
    assert len(catalog['pairs'])==290
    assert len({x.split('/')[1] for x in catalog['first']})==120
    total=0
    for pair in catalog['first']:
        stem=pair.replace('/','-')
        item=json.loads((root/(stem+'.json')).read_text())
        assert item['pair']==pair and set(item['views'])==set(map(str,range(0,360,45)))
        with Image.open(root/(stem+'.png')) as im:
            alpha=im.getchannel('A')
        size=item['cell']
        assert alpha.size==(8*size,15*size)
        for angle,layers in item['views'].items():
            assert len(layers)==len({x['id'] for x in layers})==15
            contact={}
            for i,layer in enumerate(layers):
                x,y=layer['x'],layer['y']
                assert x==int(angle)//45*size and y==i*size
                assert all(0<=k<640 for k in layer['pivot'])
                assert all(0<=k<size for k in layer['anchor'])
                box=alpha.crop((x,y,x+size,y+size)).getbbox()
                assert box and min(box)>0 and max(box)<size,(pair,angle,layer['id'],box)
                if layer['id'] in ('head','neck'):
                    # Register occupied pixels in the shared pose before comparing.
                    dx,dy=(p-a for p,a in zip(layer['pivot'],layer['anchor']))
                    l,t,r,b=box
                    pixels=alpha.load()
                    contact[layer['id']]={(dx+u,dy+v) for u in range(l,r) for v in range(t,b)
                                          if pixels[x+u,y+v]>100}
                total+=1
            assert contact['head'] & contact['neck'],(pair,angle,'floating head')
    print(total,'layers checked')

if __name__=='__main__':
    check(Path(sys.argv[1]))
