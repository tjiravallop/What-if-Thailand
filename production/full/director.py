"""Compile a Codex-authored shot list into P8's existing, versioned draft inputs."""
import copy
import json
import subprocess
from pathlib import Path
from production.lib.utils import REPO_ROOT as ROOT, POSE_RIG_DIR as RIG, sha256_file, sha256_json

HERE = Path(__file__).resolve().parent
OUT = HERE/'output'
ENV = ROOT/'creative/environments'
PILOT = ENV/'handoff/pilots'
CAMERAS = ['static','pan','tilt','push_in','pull_out','tracking','rear_follow','reveal','whip','handheld','occlusion_cut']
PROPS = ['phone_right','phone_left','radio','umbrella','boat','bag','bike','traffic','facade']
LAYERS = ('far','mid','near','image','extra','pole')


def read(path):
    return json.loads(path.read_text(encoding='utf8'))


def save(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2)+'\n',encoding='utf8')


def rel(path):
    return path.relative_to(ROOT).as_posix()


def registry():
    # Query the real P5 binding table, including native and adapted body types.
    js = """
    const W=require('./output/f3-wardrobe.js'), R=require('./output/f3-rig.js')
    console.log(JSON.stringify({cast:[...W.pairs,...W.undead].map(a=>a.outfit+'/'+a.head),
      outfits:W.outfits,heads:W.heads,expressions:W.expressions,human:Object.keys(R.actions),zombie:Object.keys(R.zombieActions)}))
    """
    data=json.loads(subprocess.check_output(['node','-e',js],cwd=RIG))
    data['cast'].append('F3/hero')
    bg={}
    transit=json.loads((ENV/'transit/catalog.js').read_text().split('=',1)[1].strip().rstrip(';'))
    for item in transit:
        path=ENV/'transit/art'/(item['id']+'.png')
        bg[item['code']]=dict(version=1,title=item['title'],files={'image':rel(path)},
            travel=item['travel'],marks=item['marks'] if item['code']!='T08' else [],status='DRAFT_ONLY')
    for i in range(9,25):
        code=f'T{i:02}'
        base=('b01/revision3/output/F3_B01_R3' if i<=13 else
              'pilots/output/F3_Pilots' if i in (15,17) else 'library/output')
        folder=ENV/'handoff'/base/'work'/code
        if not (folder/'scene.json').exists():
            bg[code]=dict(status='MISSING',files={})
            continue
        scene=read(folder/'scene.json')
        files={k:rel(folder/(k+'.png')) for k in LAYERS[:3]}
        if i==9:
            files.update(pole=rel(folder/'pole_layer.png'),near=rel(folder/'rail_layer.png'))
        if i in (11,12,13):
            files['extra']=rel(folder/{11:'boat_optional.png',12:'traffic_mixed.png',13:'facade.png'}[i])
        bg[code]=dict(version=scene['version'],travel=scene['travel'],marks=scene['marks'],
                      title=scene['direction'],status='DRAFT_ONLY',files=files,
                      poleBase=scene.get('depthQA',{}).get('poleBaseY'),source=rel(folder/'scene.json'),route=scene.get('route',{}))
    for key,item in bg.items():
        item['code']=key
        item['hashes']={k:sha256_file(ROOT/f) for k,f in item['files'].items() if (ROOT/f).is_file()}
        if item['hashes'].keys()!=item['files'].keys():
            item['status']='MISSING'
    scenes=read(RIG/'p6_scenes.json')
    for key,s in scenes.items():
        bg['P6-'+key]=dict(title=s['title'],status='DRAFT_ONLY',files={},version=2)
    media=ROOT/'approved_media/registry.json'
    data.update(backgrounds=bg,props=PROPS,cameras=CAMERAS,p6=scenes,motions=read(RIG/'p6_catalog.json'),
                media=read(media)['artifacts'] if media.exists() else [],
                audio={'guide':'pending CP2','music':'pending CP2','fx':'pending CP2'})
    data['availability']={
        'cast':{pair:('ADAPT' if pair.startswith('W') else 'READY') for pair in data['cast']},
        'backgrounds':{k:v['status'] for k,v in bg.items()},
        'audio':dict.fromkeys(data['audio'],'MISSING'),
        'cameras':dict.fromkeys(CAMERAS,'READY'),
        'props':{k:('READY' if k in ('phone_right','phone_left','radio','umbrella') else 'ADAPT') for k in PROPS},
    }
    data['engines']={f:sha256_file(RIG/f) for f in ('output/f3-rig.js','output/f3-wardrobe.js','p6.js')}
    return data


def propose(text,seconds=6):
    """One narration beat per nonempty line. Codex fills staging after editorial review."""
    lines=[line.strip() for line in text.splitlines() if line.strip()]
    if not lines or not isinstance(seconds,int) or seconds<1:
        raise ValueError('Missing script or invalid beat duration')
    return [{'id':f'S{i:02}','line':line,'frames':seconds*24,'start':(i-1)*seconds*24}
            for i,line in enumerate(lines,1)]


def check_roles(shot,cast,reg):
    sid=shot['id']
    if len(set(shot.get('roles',[])))!=len(shot.get('roles',[])):
        raise ValueError(f'{sid}: duplicate role')
    for name,edit in shot.get('change',{}).items():
        if not edit.get('reason'):
            raise ValueError(f'{sid}: unexplained change for {name}')
        cast[name].update({k:v for k,v in edit.items() if k!='reason'})
    names=shot.get('roles',[])+[a['who'] for a in shot.get('actors',[])]
    if len(set(names))!=len(names):
        raise ValueError(f'{sid}: duplicate identity')
    for name in names:
        role=cast[name]
        if role['pair'] not in reg['cast']:
            raise ValueError(f'{sid}: invalid pair for {name}')
        if ('/Z' in role['pair'])!=(role['infection']=='zombie'):
            raise ValueError(f'{sid}: infection mismatch {name}')
    template=shot.get('template','')
    if template and shot.get('actors') or not template and shot.get('roles'):
        raise ValueError(f'{sid}: use roles for templates and actors for staged shots')
    if template and any(cast[n].get('injury','none')!='none' for n in names):
        raise ValueError(f'{sid}: template does not support injury overlays')
    if template.startswith('P6.'):
        spec=reg['p6'][template[3:]]
        if [cast[n]['pair'] for n in names]!=[a['pair'] for a in spec['actors']]:
            raise ValueError(f'{sid}: P6 cast mismatch')
        for n,actor_spec in zip(names,spec['actors']):
            phone=any(e.get('item')=='phone' for e in actor_spec.get('timeline',[]))
            if cast[n].get('hand','empty')!=('phone_right' if phone else 'empty'):
                raise ValueError(f'{sid}: P6 hand mismatch')
        if shot.get('offset',0)<0 or shot.get('offset',0)+shot.get('frames',144)/24>spec['duration']:
            raise ValueError(f'{sid}: P6 time outside source')
    if template in ('REAR','TRACK') and [cast[n]['pair'] for n in names]!=['F3/hero']:
        raise ValueError(f'{sid}: no matching pilot costume')
    if template=='PHONE' and (len(names)!=1 or cast[names[0]].get('hand')!='phone_right'):
        raise ValueError(f'{sid}: phone must be in the right hand')
    if template in ('REAR','TRACK') and cast[names[0]].get('hand','empty')!='empty':
        raise ValueError(f'{sid}: pilot hands must be free')
    return {n:copy.deepcopy(cast[n]) for n in names}


def actor(a,states,bg,reg):
    a=a.copy()
    role=states[a.pop('who')]
    outfit,head=role['pair'].split('/')
    for k in ('outfit','head','injury','infection','hand','pair'):
        actual={'outfit':outfit,'head':head}.get(k,role.get(k))
        if k in a and a.pop(k)!=actual:
            raise ValueError('continuity mismatch: '+k)
    for prop in a.get('props',[]):
        if prop not in reg['props'] or (prop.startswith('phone') and prop!=role.get('hand')):
            raise ValueError('prop or hand mismatch: '+prop)
    if role.get('hand','').startswith('phone') and role['hand'] not in a.get('props',[]):
        raise ValueError('missing phone')
    if 'phoneArm' in a or 'sequence' in a:
        raise ValueError('use a supported action or template')
    if role.get('hand','').startswith('phone'):
        # P4/P6 use arm 0 as the phone anchor facing right.
        a['phoneArm']=int((role['hand']=='phone_left')!=bool(a.get('flip')))
    if role['infection']=='zombie' and (a.get('action','').startswith('zRun') or a.get('speed',1)>1):
        raise ValueError('Season 01 requires slow zombies')
    if a.get('injury_dressing','none')!=role.get('injury','none'):
        raise ValueError('injury mismatch')
    if 'mark' in a:
        index=a.pop('mark')
        if not 0<=index<len(bg['marks']):
            raise ValueError('missing floor mark')
        y,x,h,*limits=bg['marks'][index]
        a.update(y=y,scale=h/500)
        a.setdefault('x',x)
        if a.pop('crossing',False):
            if bg.get('code')!='T16' or not a.get('lockStride'):
                raise ValueError('unsupported crossing')
        elif limits and (any(not limits[0]<=v<=limits[1] for v in (a['x'],a.get('x_to',x))) or
                         a.get('vx') or a.get('lockStride') or 'y_to' in a):
            raise ValueError('path outside validated lane')
    elif not all(k in a for k in ('x','y','scale')):
        raise ValueError('provide a mark or explicit blocking')
    if a.get('action') not in reg[role['infection']] or a.get('expression','worry') not in reg['expressions']:
        raise ValueError('unsupported action/expression')
    if a.get('lockStride') and (a['action'] not in ('walk','run') or 'vx' in a or 'x_to' in a):
        raise ValueError('ambiguous stride')
    return dict(a,outfit=outfit,head=head,zombie=role['infection']=='zombie')


def compile_plan(plan,reg):
    cast=copy.deepcopy(plan['cast'])
    timeline,subs,board=[],[],[]
    cursor=0
    if len(set(s['id'] for s in plan['shots']))!=len(plan['shots']) or not plan['shots']:
        raise ValueError('empty or duplicate shot list')
    for i,s in enumerate(plan['shots']):
        sid=s['id']
        frames=s.get('frames',144)
        if type(frames)!=int or frames<9 or not s['line'].strip():
            raise ValueError(f'{sid}: invalid duration or empty line')
        template=s.get('template')
        states=check_roles(s,cast,reg)
        warn=[]
        key=s['bg']
        bg=reg['backgrounds'].get(key)
        if not bg or bg['status']=='MISSING':
            replacement=s.get('fallback')
            bg=reg['backgrounds'].get(replacement)
            if not bg or bg['status']=='MISSING' or not bg['files']:
                raise ValueError(f'{sid}: missing {key}, no reviewed draft replacement')
            warn.append(f'ใช้ {replacement} แทน {key}')
            key=replacement
        cam=s['camera']
        if cam['kind'] not in CAMERAS:
            raise ValueError(f'{sid}: unsupported camera')
        if cam['kind']=='whip' and not {'pan_from','pan_to'}<=cam.keys():
            raise ValueError('whip requires pan bounds')
        if cam['kind']=='tracking' and not template and not {'x','vx'}<=cam.get('target',{}).keys():
            raise ValueError('tracking requires a target')
        if cam['kind']=='occlusion_cut' and 'near' not in bg['files']:
            raise ValueError('occlusion requires a foreground')
        if 'keys' in cam:
            times=[k['at'] for k in cam['keys']]
            if len(times)<2 or times!=sorted(set(times)) or times[0]!=0 or times[-1]!=1:
                raise ValueError(f'{sid}: invalid keyframes')
        props=s.get('props',[])
        if set(props)-set(reg['props']):
            raise ValueError(f'{sid}: unregistered prop')
        prov={'status':'DRAFT_PLACEHOLDER' if warn else 'DRAFT_ONLY','source':f"{key} v{bg['version']}"}
        params=dict(camera=cam)
        producer='f3_rig'
        if template:
            if template not in ('P6.A','P6.C','REAR','TRACK','PHONE'):
                raise ValueError(f'{sid}: unsupported template')
            expected={'P6.A':'T15','P6.C':'P6-C','REAR':'T17','TRACK':'T15','PHONE':'T16'}
            kinds={'P6.A':'static','P6.C':'static','TRACK':'tracking','REAR':'rear_follow','PHONE':'push_in'}
            if cam['kind']!=kinds[template] or cam.get('direction',1) not in (1,-1):
                raise ValueError('camera incompatible with template')
            if expected[template]!=key:
                raise ValueError(f'{sid}: incompatible scene and template')
            if template in ('TRACK','REAR') and frames!=144:
                raise ValueError('pilot duration is fixed')
            producer='custom_html'
            params.update(html='stage.html',template=template,offset=s.get('offset',0),roles=states)
            if template=='PHONE':
                params.update(plate=bg['files']['far'],assets=[bg['files']['far']])
        else:
            if not bg['files'] or cam['kind']=='rear_follow':
                raise ValueError(f'{sid}: unavailable plate or view')
            scene=dict(bg['files'],library={k:bg.get(k) for k in ('travel','poleBase')},provenance=prov)
            actors=[actor(a,states,bg,reg) for a in s.get('actors',[])]
            crowd=s.get('crowd',{})
            count=crowd.get('count',0)
            if count<0 or ('slots' in crowd and len(crowd['slots'])!=count):
                raise ValueError('invalid crowd slots')
            if (actors or count) and not bg['marks'] or len(actors)+count>21:
                raise ValueError(f'{sid}: invalid staging or crowd above 21')
            params.update(scene=scene,actors=actors,crowd=crowd)
        shot=dict(shot_id=sid,duration_frames=frames,producer=producer,params=params,
                  seed=s.get('seed',plan['seed']+i),provenance=prov,canon_tags=s.get('canon_tags',[]))
        timeline.append(shot)
        subs.append(dict(shot_id=sid,offset_frames=4,duration_frames=frames-8,text=s['line']))
        board.append(dict(s,start=cursor,end=cursor+frames,states=states,warnings=warn,
                          resolved=key,status=prov['status'],version=bg['version']))
        cursor+=frames
    manifest=dict(episode_id=plan['project'],build_mode='draft',fps=24,resolution=[1080,1920],
                  shots=timeline,subtitles=subs,overlays={'draft_banner':'P8  /  TEST'},audio={'cues':[]})
    return manifest,board
