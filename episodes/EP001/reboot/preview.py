"""EP001 G1 shot tests. Offline, deliberately separate from Studio delivery jobs."""
import argparse, base64, csv, io, os, shutil, sys
from pathlib import Path
from PIL import Image
from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
RIG = ROOT/'creative/pose_rig/output'
sys.path.insert(0, str(ROOT/'.agents/skills/wit-production/scripts'))
import stage_25d as stage

# IDs carry over to the hospital. Height is in metres, shared across lenses.
CAST = dict(G01=('26/26A',1.76), Z01=('02/Z02',1.72), TON=('02/02A',1.74),
            G02=('W08/T08',1.78), G03=('W16/T16',1.63), JIM=('10/10A',1.59),
            WIN=('07/07A',1.71), FAH=('09/09A',1.65), ST01=('05/05A',1.75))

def person(who,x,z,yaw=0,motion='idle',face='worry'):
    pair,h=CAST[who]
    return dict(id=who,pair=pair,rig='p9',height=h,at=[x,0,z],yaw=yaw,
                motion=motion,face='infected' if '/Z' in pair else face)

def shot(n,frames):
    name='train'
    actors=[]
    shake='steady'
    def cam(x,y,z,tx=0,ty=1.14,tz=0,fov=43):
        return dict(eye=[x,y,z],target=[tx,ty,tz],fovY=fov,ease='smooth')
    a=b=cam(0,1.44,3)
    if n in (1,17,18):
        actors=[person('G01',-.04,0,45,'trip','shock'),person('Z01',.49,.09,270,'lunge'),
                person('TON',-.23,-1.7,0,'look','shock'),person('G02',.39,-1.35,315)]
        actors[0].update(phase0=.08,cycles=.36)
        actors[1].update(phase0=.26,cycles=.44)
        a=cam(-.18,1.33,2.68,0,1.23)
        b=cam(.23,1.52,1.94,-.02,1.3)
        shake='3ps'
    elif n in (2,3,4,6,7):
        name='road'
        a=cam(-1.55,1.05,5.2,0,1.9,-5,50)
        b=cam(.65,1.3,4.25,0,1.85,-6,50)
        if n==3:
            actors=[person('Z01',-.84,-1,90,'walk')]
            actors[0].update(strideM=.84,waypoints=[dict(f=frames-1,at=[.77,0,-1])])
            a,b=cam(.36,.65,3.4,-.7,1,-1),cam(-.24,.93,5.2,.45,1.21,-1)
        if n in (4,6):
            a=b=cam(0,2.3,6.3,0,1.25,-4,51)
        if n==7:
            actors=[person('WIN',-.38,1.35,0,'look')]
            actors[0]['scooter']=True
            a=b=cam(-.38,1.18,4.42,-.38,1.0,1.35)
    elif n in (24,25):
        a=b=cam(0,1.34,2.92,0,1.02,-1,45)
        actors=[person('TON',0,0,180,'run','fear')]
        if n==24:
            actors[0].update(at=[0,0,-7.6],yaw=0,waypoints=[dict(f=frames-1,at=[0,0,-.12])])
        else:
            actors[0]['waypoints']=[dict(f=frames-1,at=[0,0,-7.6])]
    elif n in (5,8,9,10,34,35,36,37):
        name='home' if n in (5,36,37) else 'office'
        if n in (5,36,37):
            actors=[person('JIM',.08,0,0,'look','worry')]
            a=b=cam(.06,1.38,1.83,.09,1.32) if n!=37 else cam(-.57,1.7,3.9)
        if n==8:
            actors=[person('TON',.33,0,45,'walk')]
            a=b=cam(.22,1.42,3.54,.11,1.08)
        if n==9:
            a=b=cam(-.6,1.42,2.74,-.55,1.22,.25)
        if n==10:
            actors=[person('TON',.29,-.28,315,'look','shock')]
            a=b=cam(.39,1.16,1.71,.27,1.36)
        if n>=34:
            x=-.01 if n<36 else -.25
            a=b=cam(.06,1.27,2.57,x,1.22) if n<36 else a
    elif n in (11,27,28,29,30,31,32,33):
        name='platform'
        a=b=cam(.05,1.45,4.55,0,1.32)
        if n==11:
            a=cam(6.5,2.1,7.4,0,1.17,-15.7,44)
            b=cam(5.08,1.37,7.4,0,.94,-1.57,49)
        elif n in (27,28,29):
            inside=[person('TON',-.405,-3.38,0,'look','shock'),
                    person('G02',.405,-3.59,0,'idle','shock')]
            waiting=[person('WIN',.68,-.35,180),person('FAH',-.69,-.08,180)]
            actors=inside+waiting
            if n==27:
                a=cam(.35,1.51,4.69,0,1.5,-2.22,50)
                b=cam(.09,1.49,3.99,0,1.36,-2.22,50)
            if n==28:
                actors=inside
                a=cam(0,1.45,.06,0,1.31,-3.3,44)
                b=cam(0,1.45,-.56,0,1.27,-3.3,44)
            if n==29:
                a=cam(.15,1.83,3.49,0,1.24,-2.42,51)
                b=cam(.25,1.97,3.98,0,1.15,-1.8,51)
                for i,actor in enumerate(inside):
                    x,_,z=actor['at']
                    actor.update(motion='walk',waypoints=[dict(f=22+5*i,at=[x,0,z]),
                                                         dict(f=frames-1,at=[x,0,-.98-.25*i])])
        elif n in (30,31):
            actors=[person('ST01',.03,0,315,'look','shock'),person('TON',-.49,-1.4,0),
                    person('WIN',.58,-1.22,315)]
            if n==30:
                a=b=cam(-.03,1.46,1.59,.03,1.44)
        else:
            actors=[person('G01',-.14,.24),person('G02',-.8,-.36,45),person('G03',.62,-.08)]
            if n==33:
                a=b=cam(.08,1.61,2.17,-.15,1.33)
    elif n in (38,39):
        name='taxi'
        a=b=cam(-.22,1.04,1.84,-.22,1.04,.24) if n==38 else cam(0,1.03,6.22,0,1.04)
    elif n in (12,13,14,15,16,19,20,21,22,23,26):
        actors=[person('G01',-.36,-.56,45),person('G02',.46,-1.56,315),
                person('TON',0,0,0,'look','shock'),person('G03',.5,-.31),
                person('WIN',-.57,-2.04,90),person('Z01',.06,-2.65,315,'stagger')]
        if n==12:
            a=b=cam(-.03,2.12,2.4,0,1.3,-1,56)
            actors+=[person('FAH',-.52,.55,135),person('ST01',.52,.49,225)]
        if n==13:
            a=b=cam(.05,1.44,1.53,0,1.43)
        if n in (14,15,16,19):
            actors=[person('Z01',.13,-.21,315,'stagger'),person('G01',-.44,.16,135,'walk'),
                    person('G02',.37,-1.51),person('G03',-.38,-1.29)]
            a=b={14:cam(0,1.88,4.14,0,1),15:cam(.57,1.36,1.76,.07,1.26),
                 16:cam(-.77,1.45,2.44,-.12,1.28),19:cam(.1,1.37,1.83,-.16,1.19)}[n]
        if n in (20,21):
            actors=[person('Z01',-.6,.08,90,'lunge'),
                    person('G02' if n==20 else 'G03',.24,0,0,'trip','shock')]
            actors[1].update(phase0=.04,cycles=.23)
            a=b=cam(-.05,1.18,2.14,.02,1.12) if n==20 else cam(.3,1.59,2.63,.01,1.25)
        if n==22:
            a=b=cam(0,2.36,1.96,0,.49,-.99,62)
        if n==23:
            actors[2].update(yaw=180)
            a=b=cam(.16,1.71,4.08,.16,1.09,-1)
        if n==26:
            actors=actors[:2]
            a=b=cam(0,1.55,.1,0,2,-3.95,43)
    else:
        raise ValueError(n)
    if n==22:
        actors=[]
        a=b=cam(0,1.31,3.55,0,1.16)
    if n==17:
        a=b=cam(.42,1.27,1.86,-.07,1.18)
    if n==18:
        actors[2]=person('G02',.34,-.84,315,'look','shock')
        actors.pop()
        a=b=cam(.48,1.66,2.54,.19,1.32,-.8)
    if n==32:
        a=b=cam(0,1.45,5.07,0,1.28)
    if n in (32,33):
        for actor in actors:
            actor['bandage']=True
    keys=[dict(a,f=0),dict(b,f=frames-1)]
    return dict(id=f'Q{n:02}',number=n,location=name,frames=frames,actors=actors,
                stage=dict(camera=keys,shake=shake,colorPreset='clean_neutral',
                           style=dict(ink='#172435',material='unlit'),
                           fog=dict(near=11 if n==11 else 4,far=51 if n==11 else 24,
                                    color='#ffd29f' if name=='road' or n==11 else '#93afb7')))

def worker():
    src=stage.SCRIPT.read_text()
    # Fail closed if the upstream worker changes its extension points.
    for key,patch in [('\n  corridor()\n','\n  const updateSet=epSet({T,world,block,material,shot,ink})\n'),
                      ('renderer.render(world,camera)','updateSet(f); renderer.render(world,camera)')]:
        assert src.count(key)==1, key
        src=src.replace(key,patch)
    return src

def load(page):
    page.route('**/*',lambda route: route.abort())
    for path in (stage.THREE,*stage.PLANNERS,RIG/'f3-rig.js'):
        page.add_script_tag(path=str(path))
    page.add_script_tag(path=str(RIG/'f3-wardrobe.js'))
    # The P9 front portrait renders its own accessories, separate from wardrobe.
    # Bind the variants only in this isolated episode page. Never mutate the rig.
    src=(RIG/'f3-scenes.js').read_text()
    for key,patch in [
        # The scooter and wrists share one local coordinate system. Composite
        # between torso and forearms to keep fingers in front of both grips.
        ("const res={yaw,head:yaw+glance", """if(a.scooter){
    for(const leg of legs){
      leg.knee[0]=leg.s*33
      for(const pt of [leg.foot,leg.toe,leg.heel])pt[0]=leg.s*38
    }
    for(const arm of arms){
      arm.elbow[0]=arm.s*44
      arm.elbow[1]=arm.sh[1]+40
      arm.hand[0]=arm.s*40
      arm.hand[1]=-139
      m.arm[arm.s<0?0:1].fist=true
    }
   }
   const res={yaw,head:yaw+glance"""),
        ("part('torso',hip,torso)", """part('torso',hip,torso)
   if(a.scooter)c.drawImage(window.fleet.scooter.image,-62,-183,124,186)"""),
        ("part('head',face,portrait)", """if(a.scooter){
     const image=window.fleet.scooter.image
     for(const x of [0,126]){
       c.drawImage(image,x,0,55,56,-62+124*x/181,-183,124*55/181,186*56/271)
     }
   }
   part('head',face,portrait)"""),
        ("const is=(...ids)=>ids.includes(id)", """const is=(...ids)=>ids.includes(id)
  const episodeShirt=({26:'#ed751c',W08:'#737986',W16:'#318aca'})[id]||o.shirt"""),
        ("?paper:o.shirt","?paper:episodeShirt"),
        ("?'#ff711f':o.shirt","?'#ff711f':episodeShirt"),
        ("'W15','W16','W18','W19'", "'W15','W18','W19'"),
        ("if(is('01','09','W16')&&front){", """if(is('W16')&&front){
    mark('M-12 4L0 40L11 4',gold,3.2)
    path('M-8 39H8V58H-8Z',paper,1)
    path('M-8 39H8V45H-8Z',gold,1)
    path('M-5 47H0V54H-5Z','#146799')
   }
   if(is('02')&&!z){
    mark('M16 4L-19 65','#912123',4)
    path('M-25 55L-4 58L-5 75L-27 72Z','#c33231',1.4)
    mark('M-24 61L-6 64',gold,1)
   }
   if(is('01','09')&&front){"""),
        ("if(tank)return", """if(a.bandage&&is('W16')&&s===-1){
      path('M-9 18L9 20L8 36L-9 34Z',paper,1)
      mark('M-8 30L8 23','#ac9d90',1)
    }
    if(tank)return"""),
        ("part('hand'+s,hand,()=>{", """if(a.bandage&&is('26')&&s===1){
    segment('wrap',elbow,hand,w,()=>{
      path('M-8 10L8 12L7 36L-7 34Z',paper,1)
      mark('M-7 20L7 14M-7 27L7 21M-7 33L7 27','#ac9d90',1)
    })
   }
   part('hand'+s,hand,()=>{"""),
        (";handShape(s)", """;handShape(s)
    if(a.bandage&&is('W08')&&s===-1){
     path('M-6 -2L6 -1L6 11L-6 10Z',paper,1)
     mark('M-5 8L5 1','#ac9d90',1)
    }""")]:
        assert src.count(key)==1, key
        src=src.replace(key,patch)
    page.add_script_tag(content=src)
    page.add_script_tag(path=str(HERE/'rail.js'))
    page.add_script_tag(path=str(HERE/'sets.js'))


# Native RGBA plates. No mirroring (Thai plates and the taxi roof sign).
VEHICLES = ROOT/'creative/environments/handoff/b01/vehicles_v02'
FLEET = {
    'scooter': ROOT/'creative/environments/handoff/props_library/T19_HighAngle_Front/t19_front_scooter_red.png',
    'taxi': 'B02_taxi/props/taxi_green_yellow_altis.png',
    'red': 'B01_premium_sedan/props/mazda_3.png',
    'silver': 'B01_premium_sedan/props/honda_civic.png',
    'blue': 'B01_premium_sedan/props/bmw_3_series.png',
    'white': 'B03_chinese_ev/props/neta_x.png',
    'pink': 'B02_taxi/props/taxi_pink_vios.png',
    'lime': 'B03_chinese_ev/props/deepal_s07.png',
}

def load_vehicles(page):
    images = {}
    for key, name in FLEET.items():
        path = VEHICLES/name
        with Image.open(path) as image:
            alpha = image.getchannel('A')
            # Use the opaque silhouette to size the car, excluding soft shadow padding.
            x0, y0, x1, y1 = alpha.point(lambda a: 255 if a>190 else 0).getbbox()
            images[key] = dict(bounds=[x0,y0,x1,y1],
                               png=base64.b64encode(path.read_bytes()).decode('ascii'))
    page.evaluate("""async images => {
        window.fleet = {}
        await Promise.all(Object.entries(images).map(async ([key, {png,bounds}]) => {
            const image = new Image()
            image.src = 'data:image/png;base64,' + png
            await image.decode()
            window.fleet[key] = {image,bounds}
        }))
    }""", images)

def render(args):
    args.out.mkdir(exist_ok=True,parents=True)
    rows=list(csv.DictReader((args.script/'EP001-shots.csv').open(encoding='utf-8-sig')))
    assert [r['cue'] for r in rows]==[f'Q{i:02}' for i in range(1,41)]
    assert [r['start'] for r in rows]+['3552']==['0']+[r['end'] for r in rows]
    with sync_playwright() as pw:
        browser=pw.chromium.launch(args=['--disable-gpu',*stage.FLAGS],
                                   executable_path=os.getenv('CHROME') or shutil.which('chromium'))
        page=browser.new_page()
        load(page)
        if not args.cues or set(args.cues) & {2,3,4,6,7,39}:
            load_vehicles(page)
        for n in args.cues or range(1,41):
            row=rows[n-1]
            length=int(row['end'])-int(row['start'])
            print(row['cue'],length,flush=True)
            if n==40:
                Image.new('RGB',(args.width,args.width*16//9)).save(args.out/'Q40.jpg')
                continue
            q=shot(n,length)
            page.evaluate(worker(),dict(shot=q,series={},width=args.width))
            times=range(length) if args.motion else [length//2]
            def sample(f):
                return base64.b64decode(page.evaluate('f=>frameAt(f).png',f))
            for f in times:
                buf=sample(f)
                suffix=f'-{f:03}' if args.motion else ''
                Image.open(io.BytesIO(buf)).convert('RGB').save(args.out/(q['id']+suffix+'.jpg'),quality=95,subsampling=0)
            if not args.motion:
                sample(length-1)
                assert sample(times[0])==buf, q['id']
            page.evaluate("window.dispatchEvent(new Event('pagehide'))")
        browser.close()

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('script',type=Path)
    p.add_argument('out',type=Path)
    p.add_argument('cues',nargs='*',type=int,choices=None)
    p.add_argument('--width',type=int,default=360)
    p.add_argument('--motion',action='store_true')
    render(p.parse_args())
