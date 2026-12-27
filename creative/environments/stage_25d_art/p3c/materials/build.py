"""Offline F3 surface masters. Pass an empty output directory. Pillow 13, NumPy 2.3."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageColor, PngImagePlugin
import argparse, hashlib, json, random
import numpy as np

parser = argparse.ArgumentParser()
parser.add_argument("out",type=Path)
out = parser.parse_args().out
base = Path(__file__).resolve().parents[2]/"p3"
library = json.loads((base/"MATERIAL_LIBRARY.json").read_text())["materials"]
kits = {v["id"]:v for v in json.loads((base/"ASSET_AUDIT.json").read_text())["kits"]}
for folder in ["atlas","textures"]:
    (out/folder).mkdir(parents=True,exist_ok=True)
records=[]
ink="#0B1C29"
rng=random.Random(3107)
def new(w,h,c):
    return Image.new("RGB",(w,h),c)

def wear(im,n,amount=9):
    """Short tapered brush marks, not full-frame grain."""
    w,h=im.size
    d=ImageDraw.Draw(im)
    for _ in range(n):
        x,y=rng.randrange(4,w-23),rng.randrange(5,h-7)
        step=rng.choice([-amount,amount])
        col=tuple(max(0,min(255,v+step)) for v in im.getpixel((x,y)))
        length=rng.randint(3,20)
        d.polygon([(x,y),(x+length,y-1),(x+length//3,y+1)],col)
    return im

def save(im,path):
    info=PngImagePlugin.PngInfo()
    info.add(b"sRGB",b"\0")
    im.save(out/path,pnginfo=info,compress_level=9)

def bind(mid,id,path,kit,meters,wrap="CC",rect=None,opacity=1):
    f=out/path
    im=Image.open(f)
    w,h=im.size
    x,y,r,b=rect or [0,0,w,h]
    alpha={"blend":"straight","mask":"mask"}.get(library[mid]["mode"],"opaque")
    records.append(dict(materialId=mid,assetId=id,path=path,sha256=hashlib.sha256(f.read_bytes()).hexdigest(),
      dimensions=[w,h],colorSpace="sRGB",alphaMode=alpha,opacity=opacity,wrap=wrap,
      uvScale=[(r-x)/w,(b-y)/h],uvOffset=[x/w,1-b/h],physicalTileM=meters,atlasRect=rect,
      decodedBytesRGBA8=w*h*4,compatibleKitIds=kit.split(),licenseStatus="ORIGINAL_PENDING_REVIEW",
      provenance="materials/build.py#"+mid,fallbackColor=library[mid]["stops"][1]))

def texture(mid,id,im,kit,size,wrap="CC",opacity=1):
    path="textures/"+id+".png"
    save(im,path)
    bind(mid,id,path,kit,size,wrap,opacity=opacity)

def atlas(mid,size,entries):
    page=new(size,size,ink)
    path="atlas/"+mid+".png"
    rects=[]
    for i,(name,im,kit,span) in enumerate(entries):
        x,y=(i%2)*size//2,(i//2)*size//2
        n=size//2
        assert im.size==(n-16,n-16)
        page.paste(Image.fromarray(np.pad(np.array(im),((8,8),(8,8),(0,0)),mode="edge")),(x,y))
        rects.append((name,kit,span,[x+8,y+8,x+n-8,y+n-8]))
    save(page,path)
    for name,kit,span,rect in rects:
        bind(mid,name,path,kit,span,rect=rect)

def fastener(d,x,y,r=4):
    d.ellipse((x-r,y-r,x+r,y+r),"#B4B9B7","#445462",1)
    d.line((x-r+2,y+1,x+r-2,y-1),"#546271",1)

# panel
def fascia(kind):
    a=new(240,240,"#E1DFD2")
    d=ImageDraw.Draw(a)
    d.rectangle((0,0,239,239),outline="#677784",width=3)
    d.rectangle((6,6,233,233),outline="#B4BCB9",width=2)
    if kind=="vent":
        d.rounded_rectangle((17,31,222,208),9,"#98A5AD","#46586A",3)
        for y in range(42,202,13):
            for x in (26,123):
                d.rounded_rectangle((x,y,x+90,y+7),2,"#364957")
                d.line((x+3,y+8,x+88,y+8),"#C3CAC8",1)
    if kind=="service":
        d.rounded_rectangle((20,30,219,209),10,"#D7D8CD","#667581",2)
        d.rounded_rectangle((28,38,211,201),5,outline="#A8B2B0",width=2)
        d.rounded_rectangle((97,167,142,182),4,"#586775",ink,2)
        d.line((102,174,136,174),"#BBC3C0",4)
        for x in (52,158):
            d.rectangle((x,26,x+28,35),"#90A1A7","#49586A")
    if kind=="livery":
        for y,b,c in [(0,131,"#CDD2D1"),(132,157,"#B4483D"),(158,162,"#E6DCC4"),(163,197,"#394D67"),(198,239,"#A5B1B4")]:
            d.rectangle((0,y,239,b),c)
        d.line((0,222,239,222),"#788C99",2)
    else:
        for x in (13,226):
            for y in (13,226):fastener(d,x,y,3)
    return wear(a,64,5)
atlas("panel",512,[
 ("ivory",fascia("plain"),"shell slider gangway ceiling",[.6,.6]),
 ("vent",fascia("vent"),"ceiling shell canopy",[.48,.32]),
 ("hatch",fascia("service"),"shell ceiling gangway",[.48,.48]),
 ("body",fascia("livery"),"slider shell",[.75,2.05])])

# metal: use cap colours on ends, strips clamped along their long axis
def strip(colors):
    a=new(112,112,ink)
    d=ImageDraw.Draw(a)
    for x,c in colors:d.rectangle((x,0,111,111),c)
    return a
tube=strip([(3,"#364957"),(18,"#87959D"),(40,"#D9DBD1"),(57,"#87959D"),(92,"#364957")])
seal=strip([(4,"#263845"),(16,"#485963"),(24,"#263845"),(72,ink),(83,"#314151"),(105,ink)])
post=strip([(3,"#364957"),(15,"#87959D"),(25,"#B7C2BD"),(91,"#87959D"),(102,"#364957")])
lip=new(112,112,"#87959D")
d=ImageDraw.Draw(lip)
for y in range(0,112,14):
    d.rectangle((0,y,111,y+3),"#364957")
    d.line((0,y+6,111,y+6),"#D9DBD1",2)
atlas("metal",256,[("tube",tube,"rail grip canopy barrier",[.126,2.32]),
 ("seal",seal,"gangway window slider barrier",[.04,1.0]),
 ("sill_ribs",wear(lip,35),"sill stairs",[1.5,.12]),
 ("post",post,"canopy rail barrier slider",[.42,3.6])])

# floor
floor=new(1024,1024,"#738995")
d=ImageDraw.Draw(floor)
for _ in range(9400):
    x,y=rng.randint(4,1015),rng.randint(4,1015)
    s=rng.randint(1,4)
    d.polygon([(x,y),(x+s,y-1),(x+s+1,y+1),(x,y+s)],rng.choice(["#647D8B","#899CA6","#6D8590","#80939B"]))
texture("floor","rubber",wear(floor,2050,7),"rubber",[1,1],"RR")
# concrete
def paving(n):
    a=new(n,n,"#697680")
    d=ImageDraw.Draw(a)
    k=n//2
    for i,c in enumerate(["#AAB1AE","#A7AEAC","#A8AFAD","#ACB2AF"]):
        x=i%2*k;y=i//2*k
        d.rectangle((x+2,y+2,x+k-3,y+k-3),"#C1C6BC")
        d.rectangle((x+5,y+5,x+k-6,y+k-6),c)
        for _ in range(10):
            px=x+rng.randrange(11,k-54);py=y+rng.randrange(10,k-18)
            d.polygon([(px,py),(px+39,py-2),(px+25,py+4),(px+6,py+4)],"#A3ABA8")
    return wear(a,n*2,6)
texture("concrete","paving",paving(512),"deck stairs",[1.2,1.2],"RR")
# warning
for name in ["stud","guide"]:
    a=new(512,512,"#936030");d=ImageDraw.Draw(a)
    d.rectangle((3,3,508,508),"#FFD569")
    d.rectangle((8,8,503,503),"#E9AF35")
    for x in range(56,500,100):
        for y in range(56,500,100):
            if name=="guide" and y>56:continue
            for r,c in [(27,"#A36F27"),(23,"#F9C44A"),(17,"#FFDA61")]:
                d.rounded_rectangle((x-r,y-r,x+r,(456 if name=="guide" else y)+r),r,c)
    texture("warning",name,wear(a,450,9),"tactile",[.30,.30],"RR")

# seat: moulded insert with piping, not a baked perspective view
a=new(512,512,"#884128");d=ImageDraw.Draw(a)
for pad,col in [(5,"#B95623"),(13,"#ED862C"),(24,"#FFB75E"),(32,"#F59B3F")]:
    d.rounded_rectangle((pad,pad,511-pad,511-pad),38,col)
for x in (53,437):
    d.rounded_rectangle((x,73,x+20,432),10,"#ED862C")
    d.rounded_rectangle((x+5,84,x+15,420),5,"#DD7126")
d.rounded_rectangle((92,370,419,393),10,"#E87B28")
d.rounded_rectangle((109,377,402,385),4,"#FFB75E")
texture("seat","cushion",wear(a,501,6),"bench",[.46,.44])
# grip
a=new(128,128,"#E69F31");d=ImageDraw.Draw(a)
for x in [0,120]:d.rectangle((x,0,x+7,127),"#8C532D")
for y in range(0,128,16):d.rounded_rectangle((28,y+3,99,y+11),4,"#FFD175")
texture("grip","grip_ribs",a,"grip",[.035,.10],"CR")
# light
a=new(256,64,"#364957");d=ImageDraw.Draw(a)
for pad,c in [(3,"#867561"),(6,"#EED39C"),(9,"#FFF6DA")]:
    d.rounded_rectangle((pad,pad,255-pad,63-pad),4,c)
for x in range(17,241,8):d.line((x,10,x,53),"#F7ECC9",1)
texture("light","diffuser",a,"light",[1.02,.22])
# sign
a=Image.new("RGBA",(1024,256),ink+"00");d=ImageDraw.Draw(a)
for pad,col in [(9,ink),(14,"#7D9196"),(21,"#19364A")]:
    d.rounded_rectangle((pad,pad,1023-pad,255-pad),26-pad//2,col)
d.rounded_rectangle((43,44,59,211),6,"#FFB75E")
for x in (32,991):
    for y in (32,223):fastener(d,x,y)
texture("sign","blank",a,"wayfinding route",[1.9,.46])
# glass and fx: RGB remains valid across the transparent border
a=Image.new("RGBA",(256,256),(189,209,206,216))
d=ImageDraw.Draw(a)
for inset,alpha in [(0,255),(3,236)]:
    d.rectangle((inset,inset,255-inset,255-inset),outline=(189,209,206,alpha),width=3)
texture("glass","pane",a,"window slider barrier",[1.72,.86],"CC",.14)
a=Image.new("RGBA",(256,256),"#FFE6B800")
v=np.clip((1-np.abs(np.linspace(-1,1,256)))*6,0,1)
a.putalpha(Image.fromarray(np.uint8(255*np.outer(v,v))))
texture("fx","spill_mask",a,"spill",[1.5,1.2],"CC",.10)
# city: one original, level elevation. Neutral sky is a single replaceable colour.
sky="#CCD4D6"
city=new(2048,1024,sky)
d=ImageDraw.Draw(city)
for depth,(basecolor,shade,trim,glaze) in enumerate([
 ("#B2BCC4","#A7B4BF","#B9C3C9","#ACB7C0"),
 ("#909FB0","#7E91A3","#AAB5BD","#8495A8"),
 ("#6D8196","#556A80","#A7ACAF","#5C748B"),
 ("#465D73","#344C62","#788DA0","#3C506A")]):
    x=-32
    while x<2048:
        w=rng.randrange(48,106)+depth*16
        y=[rng.randrange(320,621),rng.randrange(450,722),rng.randrange(594,847),rng.randrange(793,950)][depth]
        if depth==1 and rng.random()<.39:y-=243
        if depth==2 and 1250<x<1450:y-=298
        if depth==0 and x%7<2:y-=190
        kind=rng.randrange(4)
        if kind==1:
            d.rectangle((x+11,y-27,x+w-13,y),basecolor)
            d.rectangle((x+15,y-25,x+w-18,y-21),trim)
            d.line((x+21,y-55,x+21,y),shade,3)
        if kind==2:
            for j in range(2):
                bx=x+12+25*j
                d.rectangle((bx,y-22,bx+19,y),shade)
                d.ellipse((bx,y-25,bx+19,y-19),basecolor)
                d.line((bx+3,y-10,bx+16,y-10),basecolor,2)
        if kind==3:
            for j in range(4):
                d.rectangle((x+8*j,y-j*10,x+w-4*j,y+8),basecolor)
        d.rectangle((x,y,x+w,1024),basecolor)
        d.rectangle((x+w-10,y,x+w,1024),shade)
        d.rectangle((x,y,x+w,y+4),trim)
        if depth:
            pitch=11+depth*5
            for fy in range(y+14,1024,pitch):
                if kind==1:
                    d.rectangle((x+2,fy-4,x+w-7,fy+pitch-7),shade)
                    d.rectangle((x-3,fy+pitch-9,x+w,fy+pitch-5),trim)
                for fx in range(x+6,x+w-17,14+depth*2):
                    d.rectangle((fx,fy,fx+8+depth,fy+pitch-10),rng.choice([shade,glaze,glaze,basecolor,trim]))
            if kind==0:
                for fx in range(x+2,x+w-2,36):
                    d.rectangle((fx,y+6,fx+3,1024),basecolor)
        x+=w+rng.randint(-6,22)
# Rooftop poles, antennas and insulated overhead cables.
for x,y in [(115,733),(904,759),(1760,704)]:
    d.rectangle((x-7,y,x+7,1024),"#344C62")
    for dy in (34,57):
        d.rectangle((x-40,y+dy,x+40,y+dy+6),"#344C62")
        for dx in (-34,-22,21,33):
            d.rectangle((x+dx,y+dy-10,x+dx+5,y+dy),"#344C62")
for (x,y),(u,vv) in zip([(-300,815),(115,733),(904,759),(1760,704)],[(115,733),(904,759),(1760,704),(2240,708)]):
    for i in (0,1,2,4):
        d.line([(x+(u-x)*t,y+(vv-y)*t+28+12*i+(171+22*i)*t*(1-t)) for t in np.linspace(0,1,85)],"#344C62",2)
texture("city","sukhumvit",city,"city",[24,12])
manifest=dict(version="P3-C.1",base="dff77ea953b33833a04e53ef440bd4271ec1c8ee",
    paths="relative to MATERIAL_MANIFEST.json",projection="unlit sRGB, metres; +Y up, train -Z",
    convention="wrap U,V: R repeat, C clamp. UV origin bottom-left, flipY=true. atlasRect top-left pixels xyxy exclusive. UV = offset + localUV * scale. physicalTileM = nominal span U,V before repeat.",
    atlas="8px extruded RGB. Linear min, linear mag, no mipmaps on atlas pages. No repeating atlas regions.",
    options=dict(ink=ink,maskCutoff=.45,skyKey=sky,defaultTint="#FFFFFF"),
    assets=records)
(out/"MATERIAL_MANIFEST.json").write_text(json.dumps(manifest,indent=2)+"\n")
