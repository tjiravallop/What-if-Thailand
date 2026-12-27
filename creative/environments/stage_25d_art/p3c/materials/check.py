"""Run from p3c with Python, NumPy and Pillow."""
import json,hashlib
from pathlib import Path
from PIL import Image
import numpy as np
def load(path):
    return json.loads(Path(path).read_text())
kits={k["id"]:k for k in load("../p3/ASSET_AUDIT.json")["kits"]}
assets=load("MATERIAL_MANIFEST.json")["assets"]
files={}
seen=set()
for a in assets:
    p=Path(a["path"])
    assert hashlib.sha256(p.read_bytes()).hexdigest()==a["sha256"]
    im=Image.open(p)
    assert list(im.size)==a["dimensions"] and im.info["srgb"]==0
    assert a["decodedBytesRGBA8"]==im.width*im.height*4
    files[p]=a["decodedBytesRGBA8"]
    z=np.asarray(im)
    for k in a["compatibleKitIds"]:
        assert max(im.size)<=kits[k]["maxMap"]
        if kits[k]["material"]==a["materialId"]:seen.add(k)
    if a["atlasRect"]:
        x,y,u,v=a["atlasRect"]
        assert np.array_equal(z[y-8:v+8,x-8:u+8],np.pad(z[y:v,x:u],((8,8),(8,8),(0,0)),mode="edge"))
    if a["wrap"][0]=="R":assert np.array_equal(z[:,0],z[:,-1])
    if a["wrap"][1]=="R":assert np.array_equal(z[0],z[-1])
    if a["alphaMode"]=="opaque":assert im.mode=="RGB"
    else:
        assert im.mode=="RGBA"
        if a["alphaMode"]=="mask":assert set(np.unique(z[:,:,3]))=={0,255}
        if np.any(z[:,:,3]==0):assert np.all(z[z[:,:,3]==0,:3].max(axis=1)>0)
assert seen==set(kits)
assert len(set(a["assetId"] for a in assets))==19
assert set(a["materialId"] for a in assets)==set(load("../p3/MATERIAL_LIBRARY.json")["materials"])
print(len(files),sum(files.values())/2**20,sum(n*(1 if 'atlas' in p.parts else 4/3) for p,n in files.items())/2**20)
