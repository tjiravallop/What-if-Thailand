"""Rebuild the pinned metadata snapshot. Never render, rewrite or copy originals."""
from collections import defaultdict, Counter
from pathlib import Path
import ast
import csv
import json
import re
import struct
import subprocess

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
BASE = 'c7f4723b386882e18ddc7b3d8f88ebb9d271d8da'
SK = '.agents/skills/wit-stage-onescene/'
RIG = 'creative/pose_rig/'
ENV = 'creative/environments/'
H = ENV+'handoff/'
S = ENV+'stage_25d_art/'
G = 'creative/p3g/art/'
DEMO = 'creative/stage_onescene_demo/'


def git(*args):
    return subprocess.check_output(['git', *args], cwd=ROOT)


tree = {}
for line in git('ls-tree', '-rz', BASE).decode().split('\0')[:-1]:
    meta, path = line.split('\t', 1)
    tree[path] = meta.split()[2]


def blob(path):
    return git('cat-file', 'blob', tree[path])


def read(path):
    return json.loads(blob(path).decode('utf-8-sig'))


images = {p for p in tree if Path(p).suffix.lower() in
          {'.png','.jpg','.jpeg','.webp','.svg','.gif','.glb'}}
rows = {}
covered = set()


def add(key, name, path, use, mode, status='ADAPT', preview=None, size=None,
        anchor=None, rights='VERIFY_BEFORE_RELEASE', **extra):
    assert key not in rows, key
    if path:
        assert path in tree, path
        covered.add(path)
        if path in images:
            preview = preview or path
    assert not preview or preview in images, preview
    rows[key] = dict(id=key, name=name, status=status, path=path, preview=preview,
                     size=size, anchor=anchor, use=use, oneScene=mode, rights=rights, **extra)


# Preserve the pair allowlist and the front atlas addressing from wardrobe.js portrait().
pair_file = RIG+'p5_pairs.csv'
pairs = list(csv.DictReader(blob(pair_file).decode('utf-8-sig').splitlines()))
outfits = {o['id']:o for o in read(RIG+'outfits.json')}
heads = [k+s for k in list(outfits)[:30] for s in 'AB']
heads += [f'{prefix}{i+1:02}' for prefix,n in [('C',10),('T',20),('Z',30)] for i in range(n)]
for i,h in enumerate(heads):
    img = RIG+f'p9/heads-{i//10}.webp'
    add('head:'+h, 'ศีรษะและทรงผม '+h, img, f'F3Wardrobe.portrait(ctx,"{h}",0)',
        'P9 paired only', 'READY', anchor='portrait local (0,0) • wardrobe.js',
        crop=[i%2*672,i%10//2*224,224,224], hair='integrated',
        outfits=[r['outfit'] for r in pairs if r['head']==h])
for k,o in outfits.items():
    add('outfit:'+k, 'เสื้อผ้า '+o['label'], RIG+'outfits.json', 'F3Wardrobe.bind(outfit,head)',
        'P9 paired only', 'READY', RIG+'p9/cast/compare.jpg', anchor='P9 skeleton',
        swatch=[o['shirt'],o['pants']], spec=o, heads=[r['head'] for r in pairs if r['outfit']==k])
examples = {}
for p in tree:
    if p.startswith(DEMO) and p.endswith('.json'):
        for a in read(p).get('actors',[]):
            if a.get('pair'):
                examples.setdefault(a['pair'],dict(scene=p,heightM=a.get('height'),start=a.get('waypoints',[{}])[0]))
for r in pairs:
    k,h = r['outfit'],r['head']
    pair = k+'/'+h
    pic = rows['head:'+h]
    add('actor:'+pair, 'ตัวละคร '+outfits[k]['label']+' '+h, pair_file,
        dict(type='p9',pair=pair,zombie=h.startswith('Z')), 'scene.actors[] • P9', 'READY',
        pic['preview'], anchor='waypoints[].at [x,y,z] m • floor contact', crop=pic['crop'],
        profile=r['profile'], swatch=rows['outfit:'+k]['swatch'], example=examples.get(pair),
        sourceStatus=r['technical_status'], note=r['review_notes'])

# Catalog dimensions are metadata. Compute normalized geometry extents for every actual GLB.
catalog = read(SK+'assets/catalog.json')
card = 'prop_g03_card_yellow_tape'
cardfile = G+card+'/'+card+'.json'
g03 = read(cardfile)
for k,v in {**catalog['props'], **catalog['externalDemoProps'], card:g03['oneSceneImportSnippet']}.items():
    path = v['path'] if v['path'] in tree else SK+v['path']
    b = blob(path)
    magic,version,total,n,chunk = struct.unpack_from('<4sIIII',b)
    assert (magic,version,total,chunk)==(b'glTF',2,len(b),0x4e4f534a)
    gltf = json.loads(b[20:20+n])
    assert all(set(node)<=set(('name','mesh')) for node in gltf['nodes'])
    positions = [gltf['accessors'][p['attributes']['POSITION']] for m in gltf['meshes'] for p in m['primitives']]
    dims = [max(a['max'][i] for a in positions)-min(a['min'][i] for a in positions) for i in range(3)]
    height = v.get('heightM',v.get('defaultHeightM'))
    snippet = dict(id=k,path=v['path'],heightM=height,anchors=v['anchors'],position=[0,0,0])
    add('glb:'+k, v.get('label',g03['thaiName']), path, snippet, 'scene.glbProps[]',
        'ADAPT' if k==card else 'READY', size={'normalizedWHD_m':[round(x*height/dims[1],6) for x in dims]},
        anchor={'pivot':'bottom centre XZ','localM':v['anchors']},
        rights=g03['rights']['licenseStatus'] if k==card else 'VERIFY_BEFORE_RELEASE',
        source=cardfile if k==card else SK+'assets/catalog.json',
        example=g03['oneSceneImportSnippet'] if k==card else None,
        mount=g03['coordinateSeparation']['w05FrontButtonF2940'] if k==card else None)

for k,v in catalog['packs'].items():
    if k=='factory_props_kit':
        continue
    add('pack:'+k,k,SK+v['module'],dict(pack=k,enclosure=v['enclosure']),v['builder'],'READY',
        anchor='world metres Y up',refs=v['refs'])
for k in 'stainless_table roller_conveyor open_box badge_scanner emergency_stop safety_cage pendant_lamp'.split():
    add('module:'+k,k,SK+'packs/pack_factory_ep003.js',
        f'OneScenePackFactory.createFactoryPropsKit3D(T,toonGrad,"{k}",{{}})','JS builder only','READY',
        anchor='returned group local origin')
for file,ns in [('bkk_street','BkkStreet'),('thai_mart','ThaiMart'),('indoor_room','IndoorRoom')]:
    path = SK+'packs/pack_'+file+'.js'
    src = blob(path).decode()
    for fn in re.findall(r'function (create\w+3D)\(',src):
        dims = {'createMartCooler3D':[2.4,2.2,.78],'createMartShelfBay3D':[1.8,1.75,.56],
                'createShopLightbox3D':[1.56,.62,.18]}.get(fn)
        add('module:'+fn,fn,path,f'OneScenePack{ns}.{fn}(T,toonGrad,opts)','JS builder only','READY',
            size={'defaultWHD_m':dims} if dims else None,anchor='builder local • inspect opts',
            example={'z':-18.5} if fn=='createBTSViaduct3D' else None)
for mode,label in [('indoor','ห้องชา ตึกแถว'),('outdoor','ถนนกรุงเทพ ร้านค้า รถไฟฟ้า')]:
    add('pack:'+mode,label,SK+'engine/stage_runtime.js',dict(enclosure=mode),'scene.enclosure','READY',
        DEMO+'textures/'+('counter_wall' if mode=='indoor' else 'bangkok_street')+'.png',
        anchor='world metres Y up',previewKind='texture reference')

contract = read(S+'p3e/MATERIAL_CONTRACT.json')
for a in contract['assets']:
    k = a['assetId']
    rect = a['atlasRect']
    bindings = [r for r in contract['bindings'] if r['assetId']==k]
    add('map:'+k,a['materialId']+' '+k,S+'p3c/'+a['path'],'P3-C.1 assetId + kitId + part',
        'Stage map → bind UV on solid', size=dict(tileM=a['physicalTileM'],pagePx=a['dimensions']),
        anchor=dict(uvOffset=a['uvOffset'],uvScale=a['uvScale']),rights=a['licenseStatus'],
        crop=[rect[0],rect[1],rect[2]-rect[0],rect[3]-rect[1]] if rect else None,
        alpha=[a['alphaMode'],a['opacity']], wrap=a['wrap'],colorSpace=a['colorSpace'],bindings=bindings)
for k,v in read(S+'p3/MATERIAL_LIBRARY.json')['materials'].items():
    ids = [a['assetId'] for a in contract['assets'] if a['materialId']==k]
    add('material:'+k,k,S+'p3/MATERIAL_LIBRARY.json','choose map by assetId, kitId and part',
        'P3-A palette proposal',rows['map:'+ids[0]]['status'],rows['map:'+ids[0]]['preview'],
        maps=ids,swatch=v['stops'],rights='ORIGINAL_PENDING_REVIEW')
for kit in read(S+'p3/ASSET_AUDIT.json')['kits']:
    k = kit['id']
    add('kit:'+k,k+' BTS รถไฟ สถานี',S+'p3/ASSET_AUDIT.json','bts_stage.js • '+k,
        'Stage geometry → port to OneScene',preview=S+'p3c/preview/contact.jpg',
        size=dict(WHD_m=kit['whd_m']),anchor={x:kit[x] for x in ('origin','front','snap')},
        material=kit['material'],rights='ORIGINAL_PENDING_REVIEW')
block = G+'ASOK_BLOCKOUT_SPEC.json'
for kind in ('zones','signageAnchors'):
    for v in read(block)[kind]:
        add('asok:'+v['id'],v['label'],block,'ASOK_BLOCKOUT_SPEC • '+kind,'layout reference',
            preview=G+'refs/01_asok_blockout_plan.png',size=v.get('bounds_m',v.get('size_whd_m')),
            anchor=v.get('world_pos_m',read(block)['coordinateSystem']),spec=v)

# Join legacy metadata by exact repo path. Multiple framing records can share a plate.
inventory = read(S+'inventory.json')
frames = defaultdict(list)
for v in inventory['sources']:
    frames[v['path']].append({k:v[k] for k in ('id','whd_m','support','pivot_uv','occlusion','status')})
for v in inventory['corridor_v1']:
    add('corridor:'+v['id'],v['id'],v['path'],v['function'],'Stage corridor_v1 only',
        size={'WHD_m':v['whd_m']},anchor=v['pivot'],spec=v)
meta = {}
for v in read(H+'props_library/manifest.json')['props']:
    meta[H+'props_library/'+v['file']] = v
for v in read(H+'b01/vehicles_v02/manifest.json'):
    meta[H+'b01/vehicles_v02/'+v['file']] = v
for i in range(9,49):
    k = f'T{i:02}'
    folder = H+('b01/work/' if i<14 else '')+k+'/'
    info = read(folder+'scene.json')
    title = info.get('title',info.get('direction',k))
    if i<14:
        data = read(folder+'props/manifest.json')
        for prop in data.get('props',data).values():
            meta[folder+'props/'+prop['file']] = prop
    layers = [folder+x+'.png' for x in ('far','mid','near') if folder+x+'.png' in tree]
    add('scene:'+k,title,folder+'scene.json','compose layers in order','locked camera only',
        preview=layers[0],size={'platePx':info['plate_size']} if info.get('plate_size') else None,anchor=info.get('anchor'),
        marks=info.get('marks'),layers=layers,sourceStatus=info['status'],
        rights='RIGHTS_PENDING' if i<14 else 'VERIFY_BEFORE_RELEASE')
    for p in layers:
        meta[p] = {'title':title,'status':info['status']}

audit = {v['path']:v for v in read(S+'p3e/REGISTRY.json')['sources']}
for path in sorted(images-covered):
    stem = Path(path).stem
    item = meta.get(path,{})
    source = audit.get(path,{})
    rights = source.get('rightsFlag','VERIFY_BEFORE_RELEASE')
    if '/b01/' in path or path.startswith(G):
        rights = 'RIGHTS_PENDING'
    if path in audit:
        key = 'source:'+source['id']
    elif '/vehicles_v02/' in path and item:
        key = 'vehicle:'+item['id']
    elif path.startswith(DEMO) and path.endswith('.png'):
        key = 'texture:'+stem
    elif '/props/' in path and item:
        key = 'prop:'+path.split('/work/')[1].split('/')[0]+'.'+stem
    elif path in frames:
        key = 'frame:'+frames[path][0]['id']
    else:
        key = 'file:'+path
    crop = item.get('placement')
    point = {k:item[k] for k in ('foot','x','y','placement','layer') if k in item}
    size = source.get('px') or ([item['width'],item['height']] if 'width' in item else None)
    if crop:
        size = crop[2:]
    role = source.get('category','REFERENCE_ONLY')
    if key.startswith('texture:'):
        role = 'texture on solid • verify UV'
    elif item and '/props/' in path:
        role = 'locked view • adapt to solid'
    use = {'NEEDS_GLB':'model GLB first','NEEDS_GEOMETRY':'build depth before moving camera',
           'REBUILD':'rebuild after review','REUSE_AS_DECAL':'attach decal to solid',
           'REUSE_AS_TEXTURE':'check UV, scale and wrap'}.get(role,'reference only • inspect source')
    add(key,item.get('title',stem),path,use,role,size={'px':size} if size else None,
        anchor=point or None, rights=rights, nominalFrames=frames.get(path),
        sourceStatus=source.get('sourceStatus',item.get('status')),note=source.get('reason',item.get('notes')),
        view=item.get('view'))

# These two catalogs predate the T14–T48 handoff. Do not join old route IDs by name.
transit = ENV+'transit/catalog.js'
for v in json.loads(blob(transit).decode().split('=',1)[1]):
    p = ENV+'transit/art/'+v['id']+'.png'
    rows.pop('file:'+p,None)
    add('scene:'+v['code'],v['title'],p,'transit/catalog.js • '+v['id'],'locked view only',
        anchor=v['anchor'],marksPx=v['marks'],travelPx=v['travel'],
        actorRule='no actor placement' if v['code']=='T08' else 'marks: footY, laneX, heightPx at 1.70 m',
        photoCredit={k:v[k] for k in ('author','date','license','terms','reference')},
        source=transit,note=v['notes'])
bangkok = ENV+'bangkok/catalog.js'
locations = blob(bangkok).decode().split('const locations = ',1)[1].split('].map',1)[0]+']'
for loc in ast.literal_eval(locations):
    k,title,label,date,photo,author,lic,area,hook,notes,travel = loc
    p = ENV+'bangkok/art/'+k+'.png'
    rows.pop('file:'+p,None)
    add('bangkok:'+k,title+' '+label,p,'bangkok/catalog.js • '+k,'locked view only',
        anchor={'offsetXpx':-260,'framePx':[1080,1920]},travelPx=travel,source=bangkok,
        photoCredit=dict(author=author,date=date,file=photo,
                         license={'cc0':'CC0 1.0','pd':'Public domain','by':'CC BY 4.0','sa':'CC BY-SA 4.0'}[lic]),
        note=notes)
for k in range(9,14):
    row=rows[f'scene:T{k:02}']
    row['photoCredits']=[{key:ref.get(key) for key in ('page','author','license','licenseURL')}
                         for ref in read(row['path']).get('references',[]) if isinstance(ref,dict)]


f3 = ENV+'f3_reference/'
for k,spec in read(f3+'scenes.json').items():
    add('layout:'+k,k,f3+'scenes.json','layout guide • screen px','reference only',
        preview=f3+'layouts/'+k+'.svg',anchor=spec)
style = read(f3+'preset.json')
add('style:F3',style['name'],f3+'preset.json','legacy style guide','reference only',
    swatch=list(style['palette'].values()),note=style['style'])
add('style:P3','F3 BTS',S+'p3e/LIGHTING.md','ink #0B1C29 • 3–4 steps • protect P9',
    'lookdev proposal',preview=S+'p3c/preview/p9.jpg',swatch=['#0B1C29','#E1DFD2','#46586A'])
for k,v in read(f3+'color_presets.json')['presets'].items():
    add('palette:'+k,v['mood_th'],f3+'color_presets.json','presets.'+k,'legacy reference',
        swatch=list(v['palette'].values()),spec=v)
for section in ('presets','EP001'):
    for k,v in read(S+'p3c/materials/colors.json')[section].items():
        add('light:'+k,section+' '+k,S+'p3c/materials/colors.json',section+'.'+k,
            'art study • remap environment once',swatch=v[:3]+v[4:],mix=v[3],rights='ORIGINAL_PENDING_REVIEW')

ledger = G+'ASSET_REUSE_LEDGER.json'
for gap in read(ledger)['gapsToCreate']:
    k = gap['gapId']
    if k==card:
        continue
    add('gap:'+k,k,None,'review '+ledger,'no exact verified deliverable','MISSING',
        rights='UNRESOLVED',source=ledger,request=gap)
add('gap:hair_separate','ทรงผมแยกชิ้น',None,'choose existing head first','integrated P9 hair only',
    'MISSING',rights='UNRESOLVED')

# Reviewed tags describe visible hair or headwear, not detachable meshes.
tags = {}
for line in (HERE/'hair.txt').read_text(encoding='utf8').splitlines():
    if line.startswith('#'):
        continue
    start, values = line.split(' ',1)
    i = heads.index(start)
    tags.update(zip(heads[i:i+10],values.split('|'),strict=True))
assert len(tags)==120
for h,description in tags.items():
    rows['head:'+h]['visualTag'] = description
for r in pairs:
    pair = r['outfit']+'/'+r['head']
    a = rows['actor:'+pair]
    a['visualTag'] = tags[r['head']]
    a['anchor'] = dict(waypoint='at [x,y,z] m • floor contact',canvasPx=[256,455],canvasSizePx=[512,512])
    a['size'] = dict(binderDefaultHeightM=1.72,personalHeightM=None)
    a['previewKind'] = 'front portrait + outfit swatch'
    if pair=='W05/T05':
        a['size']['G03HeightM']=g03['coordinateSeparation']['actorBasis']['heightM']
        a['G03']='glb:'+card
        a['name']+=' เสื้อฟ้า G03'
for o in outfits:
    rows['outfit:'+o]['previewKind']='shared comparison + individual swatch'
rows['module:createShophouseRow3D'].update(size=dict(facadeHeightM=7.4,depthM=7.4),
    anchor=dict(zStart=6.5,zEnd=-20.5,xFront=3.72),inputs='facadeImg, side, bayCount',
    preview=DEMO+'soi_demo/textures/shophouse_right.png',previewKind='facade texture reference')
rows['module:stainless_table'].update(size=dict(defaultWHD_m=[1.32,.84,.72]),anchor=dict(posM=[.35,0,.75]))
rows['module:roller_conveyor'].update(size=dict(widthM=.66),anchor=dict(x0=-3.35,x1=1.35,y=.85,z=-1.4))
rows['pack:outdoor']['inputs']='shophouse_left + shophouse_right required for shop rows'
for k,radius,call in [('createSkydome360',68,'T,{radius:68}'),('createSkylineRing3D',34,'T,toonGrad,{radius:34,count:28,seed:901}')]:
    add('module:'+k,k+' เมืองรอบทิศ',SK+'engine/toon_3d_core.js','OneSceneCore.'+k+'('+call+')',
        'JS builder only','READY',size=dict(radiusM=radius),anchor='world centre')
for k in ('makeAwningTex','makeHazardTex','makeSkylineWinTex','createToonGradientMap'):
    add('procedural:'+k,k,SK+'engine/toon_3d_core.js','OneSceneCore.'+k+'(T)','JS texture generator','READY')
add('light:OneScene','แสงโลก OneScene',SK+'engine/stage_runtime.js','automatic in stage_runtime.js',
    'runtime defaults','READY',anchor=dict(keyWorldM=[6.5,13.5,4.5],targetM=[0,0,-10]),
    swatch=['#4d6280','#7894bd','#2d3538','#a8c8ff'],intensity=dict(ambient=.62,hemisphere=.56,key=1.15))
for k,prefix in [('factory_line','01'),('factory_gatehouse','02'),('night_shuttle','03')]:
    example=DEMO+'ep003_library_showcase/'+prefix+'_'+k+'.json'
    rows['pack:'+k]['example']=example
    assert read(example)['pack']==k
    rows['pack:'+k]['use']['enclosure']=read(example)['enclosure']
add('pack:prop_turntable','ตรวจโมเดล GLB',SK+'engine/stage_runtime.js',
    dict(pack='prop_turntable',enclosure='indoor'),'scene.pack','READY',
    example=DEMO+'ep003_library_showcase/04_glb_prop_gallery.json')
for k,words in {'T09':'BTS ภายในรถไฟ','T10':'ทางเท้า สถานีพร้อมพงษ์','T11':'ท่าเรือ','T12':'อโศก ถนน รถยนต์','T13':'เยาวราช ร้านค้า รถเข็น'}.items():
    rows['scene:'+k]['tags']=words
links = {'prop_guard_radio_pink_tape':['glb:walkie_talkie'],'prop_phone_feed_screen':['glb:phone_light'],
         'sign_route_strip_e4_e5':['kit:route','map:blank'],'sign_return_to_kheha_landing':['kit:wayfinding'],
         'sign_e5_phromphong':['kit:wayfinding','scene:T25'],'kit_stairs_asok_blockout_mesh':['kit:stairs','asok:zone_stairs_upper_asok'],
         'hair_separate':['head:01A','head:01B']}
for k,ids in links.items():
    assert all(i in rows for i in ids)
    rows['gap:'+k]['adaptFrom']=ids

# Reuse context images for procedural objects that have no standalone render.
refs = {
 'pack:factory_line':'scene:T47','pack:factory_gatehouse':'scene:T48',
 'pack:night_shuttle':'source:t19_side_bus_ev_blue','pack:prop_turntable':'glb:phone_light',
 'module:createBMATrashBins3D':'source:thai_bma_trash_bins',
 'module:createBTSViaduct3D':'texture:bts_skywalk','module:createMartCooler3D':'texture:cooler',
 'module:createMartShelfBay3D':'texture:snacks','module:createShopLightbox3D':'source:thai_shop_pharmacy',
 'module:createSkydome360':'source:Sky_BKK_RainyDusk_1751',
 'module:createSkylineRing3D':'source:Backdrop_BKK_CitySkyline_RainyDusk',
 'module:createThaiNoodleCart3D':'source:thai_noodle_food_cart',
 'module:createThaiSpiritShrine3D':'source:thai_spirit_house_shrine',
 'module:createThaiTeaRoom3D':'texture:counter_wall',
 'module:createUtilityPolesAndCables3D':'source:thai_cables_span_horizontal',
 'module:open_box':'glb:factory_cardboard_box','procedural:makeSkylineWinTex':'scene:T14'}
for k in ('roller_conveyor','safety_cage','stainless_table','emergency_stop','pendant_lamp'):
    refs['module:'+k]='scene:T47'
for k,target in refs.items():
    rows[k].update(preview=rows[target]['preview'],previewKind='context reference • '+target)
rows['module:badge_scanner'].update(preview='episodes/EP002/art/props/factory_badge_scanner.svg',
                                   previewKind='context reference • EP002')
for k,v in rows.items():
    if k.startswith('corridor:'):
        v.update(preview='creative/stage_25d_demo/keyframes.jpg',previewKind='context reference • Stage')
    if k.startswith('kit:'):
        v['previewKind']='context reference • BTS'
    if k.startswith('asok:'):
        v['previewKind']='zone plan'
    if k.startswith('material:'):
        v['previewKind']='sample page • see map crop'
    if k.startswith('scene:'):
        v['previewKind']='far layer'
    if k.startswith('glb:'):
        v['previewKind']='mesh projection'
    if k.startswith('file:') and '/props/vehicle_library/' in k:
        v['tags']='รถ vehicle library • locked camera'
    terms = (v['name']+' '+k).lower()
    if not k.startswith('file:'):
        words = [th for en,th in [('factory','โรงงาน'),('shuttle','รถรับส่ง'),('shop','ร้านค้า'),
                 ('mart','ร้านสะดวกซื้อ'),('house','อาคาร'),('bts','สถานี รถไฟฟ้า'),
                 ('train','รถไฟ'),('street','ถนน'),('hospital','โรงพยาบาล'),
                 ('taxi','แท็กซี่'),('bus','รถเมล์'),('phone','โทรศัพท์'),('stairs','บันได'),
                 ('skyline','เมือง'),('cart','รถเข็น'),('sign','ป้าย'),('door','ประตู')] if en in terms]
        if words:
            v['tags']=' '.join([v.get('tags','')]+words).strip()
for k,colors in [('makeAwningTex',['#c9382e','#f0ebe0']),('makeHazardTex',['#e5b822','#182026']),
                 ('createToonGradientMap',['#525252','#989898','#DADADA','#FFFFFF'])]:
    rows['procedural:'+k].update(swatch=colors,previewKind='swatch only')
for k in ('makeAwningTex','makeHazardTex'):
    rows['procedural:'+k]['size']=dict(px=[128,64])
rows['procedural:makeSkylineWinTex']['size']=dict(px=[512,1024])

# Read dimensions only. Reject a missing or edited checkout instead of indexing stale bytes.
from PIL import Image
from hashlib import sha1
from io import BytesIO
from xml.etree import ElementTree

dimensions = {}
for path in sorted(images):
    raw = (ROOT/path).read_bytes()
    oid = tree[path]
    assert sha1(f'blob {len(raw)}\0'.encode()+raw).hexdigest()==oid, path
    if path.endswith('.glb'):
        continue
    if path.endswith('.svg'):
        element = ElementTree.fromstring(raw)
        dimensions[oid] = {'svgViewBox':element.get('viewBox'),'width':element.get('width'),'height':element.get('height')}
    else:
        with Image.open(BytesIO(raw)) as image:
            dimensions[oid] = {'px':list(image.size)}

groups = defaultdict(list)
for path in sorted(images):
    groups[tree[path]].append(path)
duplicates = {oid:paths for oid,paths in sorted(groups.items()) if len(paths)>1}
for row in rows.values():
    if row['path'] in images:
        row['blob'] = tree[row['path']]
        if row['blob'] in duplicates:
            row['duplicateGroup'] = row['blob']
    if row['preview']:
        row['previewBlob'] = tree[row['preview']]
        page = dimensions.get(row['previewBlob'])
        if page and not row['size'] and row['path']==row['preview']:
            row['size'] = page
        if page and row.get('crop'):
            x,y,w,h=row['crop']
            assert x>=0 and y>=0 and w>0 and h>0 and x+w<=page['px'][0] and y+h<=page['px'][1]
            row['previewPagePx']=page['px']
        if row['id'].startswith('scene:') and not row['size']:
            row['size']={'platePx':page['px']}
    for field in list(row):
        if row[field] is None and field not in ('path','size','anchor','preview'):
            del row[field]
assert images <= covered and set(audit) <= covered and set(frames) <= covered
assert len(pairs)==290 and len(heads)==120 and len(outfits)==50
assert len([k for k in rows if k.startswith('glb:')])==11
assert not any(k.startswith('file:') and k.endswith('.glb') for k in rows)
summary = dict(base=BASE,internalOnly=True,files=len(images),uniqueBlobs=len(groups),
               duplicateGroups=len(duplicates),records=len(rows),
               statuses=Counter(r['status'] for r in rows.values()),
               kinds=Counter(k.split(':')[0] for k in rows))
print(summary)
for name,data in [('summary',summary),('duplicates',duplicates)]:
    (HERE/(name+'.json')).write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
with (HERE/'assets.jsonl').open('w',encoding='utf8') as out:
    for k in sorted(rows):
        print(json.dumps(rows[k],ensure_ascii=False,separators=(',',':')),file=out)
