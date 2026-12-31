// F3 P9. Local axes: anatomical left, down, forward. Origin at ground.
globalThis.P9=(()=>{
 const heads={nok:['#ecaa76','#202131',0],fon:['#edb88c','#502538',1],chai:['#b47250','#161e29',2]}
 const outfits={win:['#f35b30','#253040','#ffd466'],crew:['#1b9196','#202137','#efe0bb'],office:['#f7e2bb','#55334a','#bf3846']}
 // Rig F. Wardrobe front portrait midtones, with the four approved swatches.
 const tones={
  "01A":"#fba249","01B":"#f99d49","02A":"#faa149","02B":"#f99c47","03A":"#f9a049",
  "03B":"#f99a46","04A":"#f8a24c","04B":"#fba14a","05A":"#fba248","05B":"#f99b45",
  "06A":"#fb9e4a","06B":"#fa9d49","07A":"#fb9d49","07B":"#fa9c48","08A":"#fa9d4a",
  "08B":"#fa9d49","09A":"#fa9e4b","09B":"#fa9e4a","10A":"#f99c49","10B":"#f99c4a",
  "11A":"#f59b47","11B":"#f59c48","12A":"#f69c47","12B":"#f69c48","13A":"#f59b47",
  "13B":"#f59b47","14A":"#f69c48","14B":"#f69c49","15A":"#f69c48","15B":"#f69d49",
  "16A":"#f79c4b","16B":"#f69a4b","17A":"#f79d4c","17B":"#f79c4c","18A":"#f79c4c",
  "18B":"#f69b4b","19A":"#f79c4c","19B":"#f79b4c","20A":"#f69a4a","20B":"#f89b4a",
  "21A":"#fa9c43","21B":"#f99c45","22A":"#fa9b43","22B":"#f99c46","23A":"#fa9c44",
  "23B":"#fa9c46","24A":"#fa9c44","24B":"#fa9c45","25A":"#f99b45","25B":"#fa9c45",
  "26A":"#f89c35","26B":"#f89c33","27A":"#f99c36","27B":"#f89c33","28A":"#f99c35",
  "28B":"#f89c34","29A":"#f99b35","29B":"#f79b34","30A":"#f79a36","30B":"#f79b34",
  "C01":"#fba44d","C02":"#fba44d","C03":"#fba44d","C04":"#fba44c","C05":"#fba44d",
  "C06":"#fba54d","C07":"#fba34c","C08":"#fba44d","C09":"#fba34d","C10":"#fba34c",
  "T01":"#fbac5d","T02":"#fba95b","T03":"#faad63","T04":"#faab5d","T05":"#faad61",
  "T06":"#f8ac65","T07":"#fbae61","T08":"#fbab5d","T09":"#fbac5d","T10":"#fcb165",
  "T11":"#f29249","T12":"#eb8c48","T13":"#f29249","T14":"#f2934c","T15":"#f3934a",
  "T16":"#c8662d","T17":"#b85d2a","T18":"#d36c2e","T19":"#dc7635","T20":"#d77334",
  "Z01":"#b79c5a","Z02":"#b79c5a","Z03":"#bba365","Z04":"#b89c59","Z05":"#b79c5a",
  "Z06":"#b79c59","Z07":"#b89c5a","Z08":"#b89c5a","Z09":"#b79c59","Z10":"#b79c59",
  "Z11":"#c7a367","Z12":"#c8a368","Z13":"#c7a368","Z14":"#c7a369","Z15":"#c7a469",
  "Z16":"#c7a368","Z17":"#c8a469","Z18":"#c7a367","Z19":"#c9a469","Z20":"#c7a369",
  "Z21":"#c4a465","Z22":"#c5a466","Z23":"#c4a466","Z24":"#c4a466","Z25":"#c4a466",
  "Z26":"#c5a466","Z27":"#c4a567","Z28":"#c5a467","Z29":"#c4a466","Z30":"#c6a467"
 }
 // upper, forearm, torso, shoulder spread, drop. Outfit drives build even on R08.
 const builds={
  adult:[.88,.80,1,1,0], narrow:[.82,.73,.91,.78,3],
  child:[.80,.75,.97,.90,1], elder:[1,.84,1,1.02,3]
 }
 function fit(p,targets=false){
  const {rig,neck,arms,yaw}=p
  const {outfit:id,head}=rig
  const profile=F3Wardrobe.outfits.find(x=>x.id===id).profile
  const build=profile==='R04'?'child':profile==='R05'?'elder':
   profile==='R02'||id.startsWith('W')||['12','29'].includes(id)?'narrow':'adult'
  const [upper,lower,width,inset,drop]=builds[build]
  const front=cos(yaw),side=sin(yaw)
  p.z=!!(rig.zombie||p.z)
  p.skin=tones[head]??(p.z?'#b79c5a':'#faa149')
  p.upper=upper;p.lower=lower;p.bodyWidth=width
  p.noRim=build==='narrow'||build==='elder'
  p.relaxed=!targets&&!p.z&&p.key==='idleBreath'
  p.split=p.relaxed&&Math.abs(side)<.3
  if(p.cut)p.cut.width*=width
  if(Math.abs(side)<.3){
   const cap=build==='narrow'?['M-8 3C-8 -10 -6 -12 10 -20L9 3','M-9 3L-10 -20C6 -12 8 -10 8 3']:
    ['M-10 3C-10 -9 -6 -11 10 -20L9 3','M-9 3L-10 -20C6 -11 10 -9 10 3']
   p.cap=left=>cap[left?0:1]+'L9 26L8 32L10 40L8 44L9 49Q0 52 -9 49L-10 45L-8 39L-9 34Z'
  }
  for(const a of arms){
   if(targets)continue
   a.sh[0]+=(a.sh[0]-neck[0])*(inset-1)*front**2
   a.sh[1]+=drop
   if(!p.relaxed)continue
   if(build==='narrow')for(const pt of [a.elbow,a.hand])pt[0]-=(pt[0]-neck[0])*.11*front**2
   if(build==='elder'){
    a.elbow[0]+=a.s*front*2-2*side
    a.hand[0]+=-a.s*front*4+5*side
    a.hand[1]-=3
   }
  }
  return p
 }
 const motions=['idle','look','walk','run','sprint','turn','stop','lookBack','trip','fall','crawl','rise','stagger','chase','lunge']
 const ink='#151421',pi=Math.PI,rad=pi/180,{sin,cos}=Math
 // P9 units are half a master unit. T17 convention: forward motion becomes depth.
 const humans=['idleBreath','idleBreath','walk','run','runPanic','turn','brake','run','hurtStagger','koCollapse','bellyCrawl','getUp']
 const infected=['zIdleHunch','zIdleTwitch','zWalkDrag','zRunChase','zRunStagger','zAlertTurn','zIdleStop','zRunChase','zHurtRecoil','zDeathForward','zCrawlDrag','zRiseUnnatural','zWalkLurch','zRunChase','zBiteLunge']
 const cache=new Map()
 function pose(a,t,u){
  const index=motions.indexOf(a.motion)
  const z=!!a.zombie||a.pair?.includes('/Z')||index>=12
  const suit={win:'07',crew:'02',office:'01'}[a.outfit]
  const id=a.pair||suit+'/'+(z?'Z'+suit:suit==='07'?(a.head==='nok'?'07A':'07B'):{nok:'C01',fon:'C02',chai:'C03'}[a.head])
  if(!cache.has(id))cache.set(id,F3Wardrobe.bind(...id.split('/')))
  const rig=cache.get(id)
  if(rig.zombie!==z)throw Error('Wrong master type '+id)
  const key=(z?infected:humans)[index]
  const action=(z?F3Rig.zombieActions:F3Rig.actions)[key]
  const time=(a.phase||0)+(a.cycles!=null?u*a.cycles:action.loop?t/action.seconds:u)
  const phase=action.loop?time%1:Math.min(time,1)
  const m=rig.sample(key,phase)
  const yaw=(a.angle+(a.turn??(a.motion==='turn'?180:0))*u*u*(3-2*u))*rad
  const glance=a.motion==='look'?55*sin(2*pi*u):a.motion==='lookBack'?92*sin(pi*u):0
  // Keep the master gait. Transfer mass over the supporting leg in the frontal plane.
  const running=['run','runPanic','zRunChase','zRunStagger'].includes(key)
  const beat=2*pi*phase
  const sway=running?-3.2*cos(beat-1.02):0
  function project(j,x=0,weight=1){
   const lateral=x+sway*weight
   const depth=j.x*.5*cos(yaw)-lateral*sin(yaw)
   const k=running?1/(1-depth*Math.abs(cos(yaw))/1080):1
   return [(lateral*cos(yaw)+j.x*.5*sin(yaw))*k,(j.y*.5+134)*k-134,depth]
  }
  const zIdle=['zIdleHunch','zIdleTwitch','zIdleStop','zAlertTurn'].includes(key)
  const zDrag=key==='zWalkDrag'
  const zLurch=['zWalkLurch','zRunStagger'].includes(key)
  const zChase=key==='zRunChase'
  const zLunge=['zBiteLunge','zWalkReach'].includes(key)
  const zUp=!!(z&&(zIdle||zDrag||zLurch||zChase||zLunge))
  const across=cos(yaw),ax=zUp?across*across:0,zFront=across>=0
  const width=m.profileSpec.torsoWidth,w=m.profileSpec.limbWidth
  // Neutral presentation stance. Vanishes in exact profile, never used for a run.
  const stand=a.motion==='idle'&&!z?Math.abs(across):0
  const zLiftExtra=zLunge?1.45:zChase?1.18:1.0
  const zNeckLift=(zFront?13.5:15.5)*w*ax*zLiftExtra
  const zFaceLift=(zFront?11.5:10.5)*w*ax*zLiftExtra
  const legs=m.leg.map((l,i)=>{
   const s=i?1:-1,x=s*10*width
   const track=running?x*.86:x+s*width*stand*9
   const hPt=project(l.hip,x),kPt=project(l.knee,x+stand*s*width*4,.45)
   if(zUp&&ax>.001){hPt[1]-=5.5*w*ax*zLiftExtra;kPt[1]-=2.5*w*ax*zLiftExtra}
   return {s,h:hPt,knee:kPt,foot:project(l.ankle,track,0),
           toe:project(l.toe,track,0),heel:project(l.heel,track,0)}
  })
  if(stand>0)for(const leg of legs){
   const dz=-leg.s*sin(yaw)*stand*8
   leg.foot[1]+=dz-4*stand*Math.abs(sin(yaw))*2
   leg.knee[1]+=dz*.45
  }
  const hip=project(m.hip),neck=project(m.neck,0,.48),face=project(m.ear,0,.25)
  if(zUp&&ax>.001){hip[1]-=5.5*w*ax*zLiftExtra;neck[1]-=zNeckLift;face[1]-=zFaceLift}
  const arms=m.arm.map((l,i)=>{
   const s=i?1:-1,x=s*(21+stand*3)*width
   // Elbow opens on recovery, fist comes inward on the forward swing.
   const reach=running?Math.tanh((l.wrist.x-m.neck.x)/80):0
   const fwd=Math.max(0,Math.min(1,(l.wrist.x-m.neck.x)/90))
   const sh=project(l.shoulder,x,.48)
   const elbow=project(l.elbow,x+s*(running?10-3*reach:5),.4)
   const hand=project(l.wrist,x-s*reach*10+s*stand*width*5,.25)
   if(stand&&s*sin(yaw)>0){
    const clear=s*sin(2*yaw)*width*11
    hand[0]+=clear
    elbow[0]+=clear*.6
   }
   let handScale=1,forceBehind=false
   if(zUp&&ax>.001){
    sh[1]-=zNeckLift;elbow[1]-=zNeckLift*.78;hand[1]-=zNeckLift*.62
    if(zIdle&&zFront)elbow[0]+=s*3*w*ax
    else if(zLurch){
     if(zFront){elbow[0]+=s*(3+7*fwd)*w*ax;handScale=1+.20*fwd*ax}
     else{elbow[0]-=s*(4+10*fwd)*w*ax;hand[0]-=s*(8+15*fwd)*w*ax;if(fwd>.12)forceBehind=true}
    }else if(zChase){
     const capY=neck[1]+22*w;if(hand[1]<capY)hand[1]=capY+(hand[1]-capY)*.12
     if(zFront){elbow[0]+=s*(3+5*fwd)*w*ax;handScale=1+.24*fwd*ax}
     else{elbow[0]-=s*(4+9*fwd)*w*ax;hand[0]-=s*(8+14*fwd)*w*ax;if(fwd>.12)forceBehind=true}
    }else if(zLunge){
     if(zFront){
      const minH=neck[1]+(22+(1-fwd)*14)*w;if(hand[1]<minH)hand[1]=minH
      const minE=sh[1]+17*w;if(elbow[1]<minE)elbow[1]=minE
      elbow[0]+=s*(5+6*fwd)*w*ax;handScale=1+.26*fwd*ax
     }else{
      if(elbow[1]<sh[1]+15*w)elbow[1]=sh[1]+15*w
      if(hand[1]<sh[1]+20*w)hand[1]=sh[1]+20*w
      elbow[0]-=s*(5+10*fwd)*w*ax;hand[0]-=s*(10+16*fwd)*w*ax;forceBehind=true
     }
    }
   }
   return {s,sh,elbow,hand,handScale,forceBehind}
  })
  const res={yaw,head:yaw+glance*rad,z,arms,legs,hip,neck,face,running,shift:0,m,rig,key,phase}
  if(zUp&&ax>.001){
   const zNum=parseInt(String(rig.head||'').replace(/\D/g,''),10)||1
   const zSide=(zNum%2===1)?-1:1
   res.zHeadScale=zFront?1+(zLunge?.09:.085)*ax:1-.04*ax
   res.zShoulderBoost=1+(zFront?.065:.04)*ax
   res.zHeadRoll=Math.max(-.205,Math.min(.205,zSide*across*ax*((zDrag?.15:.135)+.03*sin(beat))))
  }
  return fit(res)
 }
 function draw(c,a,t,u,emit){
  const p=pose(a,t,u),{yaw,z}=p
  paint(c,a,p,emit)
 }
 // Standing templates reuse the production wardrobe, including accessories
 // and head routing. No sampling or motion overrides on this path.
 // Keep the vendor's sleeve roots behind the torso even at 315 degrees.
 // Let motion sort the forearms so hand and prop depth stay locked.
 function layeredArms(p,arm){
  if(p.rig.outfit!=='08'||!p.front)return arm
  const split=a=>a.grip&&!a.forceBehind&&a.layer>0
  for(const a of p.arms)if(split(a))arm(a,'upper')
  return a=>arm(a,split(a)?'lower':undefined)
 }
 function drawPart(c,a,p,layer){
  paint(c,a,p,null,layer)
 }
 function paint(c,a,p,emit,layer){
  const {yaw,z,legs,arms,hip,neck,face}=p
  const o=F3Wardrobe.outfits.find(x=>x.id===p.rig.outfit),id=o.id
  const is=(...ids)=>ids.includes(id)
  const female=o.profile==='R02', senior=o.profile==='R05'
  const skin=p.skin??tones[p.rig.head]??(z?'#b79c5a':'#faa149')
  const sea='#00b4bd',paper='#fff0ce',gold='#ffbd37',shade='#100e2566',fold='#161320a8',light='#fff6d671'
  const sleeve=is('09')?'#ffe3c2':is('05')?paper:o.shirt
  const shirt=is('07')?'#ff581c':is('05')?'#262637':is('22')?'#ff711f':o.shirt
  const pants=is('06')?'#18494b':is('29')?'#63437c':o.pants
  const skirt=is('08','10','12','14','19','W01','W05','W14','W18','W20')
  const shorts=is('04','11','28','W02','W06','W07','W09','W13')
  const bare=shorts||skirt, boot=is('05','15','16','17','18','20','21','22','23','25','28','W13','W19')
  const moving=layer==='motion'
  if(moving)p.skirtBehind=skirt&&!p.drawSkirt
  const front=moving?p.front:cos(yaw)>=(layer?-1e-8:0),side=sin(yaw),oblique=Math.abs(side),dir=side<0?-1:1
  const w=p.limbWidth??p.m.profileSpec.limbWidth
  const part=(name,j,fn)=>{c.save();fn();c.restore();if(emit)emit(name,j,p.shift)}
  c.save();c.lineJoin=c.lineCap='round'
  const path=(d,col,stroke=0,edge=ink)=>{
   const shape=new Path2D(d)
   if(col){c.fillStyle=col;c.fill(shape)}
   if(stroke){c.lineWidth=stroke;c.strokeStyle=edge;c.stroke(shape)}
   return shape
  }
  const mark=(d,color=ink,b=1)=>path(d,null,b,color)
  function oval(x,y,r,h,color,stroke=0){
   c.beginPath();c.ellipse(x,y,r,h,0,0,2*pi);c.fillStyle=color;c.fill()
   if(stroke){c.lineWidth=stroke;c.strokeStyle=ink;c.stroke()}
  }
  function textile(color,r=12){if(color===skin)return skin
   const g=c.createLinearGradient(-r,0,r,0)
   const tone=f=>'#'+color.slice(1).match(/../g).map(x=>Math.max(0,Math.min(255,Math.round(parseInt(x,16)*f))).toString(16).padStart(2,'0')).join('')
   for(const [x,f] of [[0,.68],[.19,.88],[.64,1.07],[1,.92]])g.addColorStop(x,tone(f))
   return g
  }
  const reflect=fn=>{for(const s of [-1,1]){c.save();c.scale(s,1);fn(s);c.restore()}}
  function pattern(style){
   if(style==='checks'){
    for(let j=-5;j<12;j++)mark('M'+j*8+' -12v140 M-40 '+j*8+'h80',light,.65)
   }else for(let i=0;i<8;i++)for(let j=-2;j<3;j++){
    c.save();c.translate(13*j+(i%2)*6,12*i);c.rotate(.9*i+j)
    if(style==='camo')path('M-10 -2L-5 -5L0 -3L8 -5L5 0L9 4L0 2L-4 5L-3 0Z',(i+j)%2?fold:'#ca9f547a')
    else{
     for(let a=0;a<5;a++){oval(0,2.2,1.1,2.3,paper);c.rotate(pi*.4)}
     oval(0,0,1.25,1.25,gold)
    }
    c.restore()
   }
  }
  function segment(key,j,k,wide,fn){
   part(key,j,()=>{
    c.translate(j[0],j[1]);c.rotate(Math.atan2(j[0]-k[0],k[1]-j[1]))
    const len=Math.max(3,Math.hypot(k[0]-j[0],k[1]-j[1]))
    c.scale(wide,len/50);fn(len)
   })
  }
  function leg({s,h,knee,foot,toe,heel}){
   segment('thigh'+s,h,knee,w,()=>{
    const shape=path('M-11 -4Q-7 -10 6 -8L12 -4L11 18L8 42L9 49L4 54L-7 53L-9 47L-9 34Z',textile(bare?skin:pants),1.35)
    if(!bare||shorts){
     const end=shorts?39:50
     if(shorts)path('M-11 -5L11 -7L12 37L7 40L-12 38Z',textile(pants),1.4)
     c.save();if(!shorts)c.clip(shape)
     path('M-11 0L7 1L-5 13L4 9L-7 25L-9 35Z M10 4L5 24L10 17Z',fold)
     path('M8 6L6 19L2 20Z M-9 9L-6 4L-8 18Z',light)
     if(boot||shorts)path('M-9 14L2 13L3 24L-8 26ZM-9 14L3 13L0 17L-9 18Z',pants,1)
     if(is('17'))pattern('camo')
     c.translate(0,end);path('M-9 -7L5 -13L-5 -4L6 -6L-8 0Z',shade)
     mark('M-8 -2L5 -3',light,.7)
     c.restore()
    }
   })
   segment('shin'+s,knee,foot,w,()=>{
    const shape=path(bare?'M-7 -3L6 -3Q10 9 6 20L4 50L-4 50L-8 14Z':'M-8 -3L6 -4L9 3L8 13L7 30L9 38L7 40L10 47L-9 48L-8 42L-10 41L-8 33L-10 6Z',textile(bare?skin:pants),1.25)
    c.save();c.clip(shape)
    if(!bare){
     path('M-12 1L6 -4L-5 7L4 5L-8 24L-5 17L-8 38L-11 40Z M-11 36L8 30L-2 36L10 42L-4 39L-9 49Z M8 9L4 24L7 22Z',fold)
     path('M-5 1L6 0L-4 4Z M-6 28L-8 13L-5 12Z M-6 43L4 42L-1 45Z',light)
    }else path('M-9 1L6 0L-5 8L-3 28Z','#81353118')
    if(is('17'))pattern('camo')
    if(boot||is('04','11','12','W07'))path('M-12 27L11 29L11 55L-12 55Z',boot?(is('28')?gold:'#292633'):paper,1.1)
    if(foot[0]<hip[0])mark('M-8 4L-9 18L-8 39',sea,1.3)
    if(is('18','20'))mark('M-10 19H10',is('20')?'#fbec49':paper,4)
    c.restore()
   })
   part('shoe'+s,foot,()=>{
    c.translate(foot[0],layer&&!moving?-10*w:foot[1])
    const dx=toe[0]-heel[0],dy=toe[1]-heel[1]
    c.scale(dir,1)
    c.rotate(moving?p.shoe(s):Math.atan2(dy,Math.max(17,Math.abs(dx))))
    c.scale(w,w)
    const extra=oblique*10
    c.translate(extra*.6+s*1.2,0);c.scale(1+extra*.085,1)
    const sneaker=is('07','02','09','14','15','W01','W04','W07','W10','W15','W16')
    const leather=sneaker?'#f7dfb9':is('28')?gold:is('03','11','26','W06','W13','W19')?'#784126':'#252330'
    path('M-7 7L-7 -2L-5 -5L4 -4L6 0Q11 4 9 8L5 10H-5Z',textile(leather),1.45)
    path('M-7 5Q-2 8 9 6L9 9L-6 10Z',sneaker?paper:'#332932',.8)
    mark('M-6 6Q0 8 8 7',front?paper:sea,.8)
    if(front)mark('M-3 -2L4 -1M-3 0L5 1M-2 2L5 3',sneaker?ink:light,.85)
    else path('M-4 -3H3L4 3H-4Z',shade,.7)
   })
  }
  function handShape(s){
   const fill=is('18','20','21','23')?'#343039':skin
   if(z){
    path('M-4 -2L4 -3L6 4L9 11L8 13L4 8L4 16L2 18L1 9L0 18L-2 19L-2 9L-4 16L-6 15L-5 7L-7 12L-8 11L-6 3Z',textile(fill),1)
   }else if(p.running||p.m.arm[s<0?0:1].fist){
    path('M-5 -2L3 -3L7 3L6 9L1 12L-5 10L-7 5Z',textile(fill),1.15)
    path('M-6 4L-3 1L4 4L3 6L-2 5L-2 9L-5 10Z',fill,.95)
    mark('M1 11L0 7M4 10L3 7',ink,.7)
   }else{
    path('M-4 -2L3 -2L5 3L4 14L2 16L-2 16L-4 13L-5 6L-7 9L-8 8L-7 3Z',textile(fill),1)
    mark('M-2 9L-1 15M1 9L2 15M-5 7L-3 4',ink,.6)
   }
   path('M-4 0L2 -1L-3 3Z',shade)
  }
  function arm({s,sh,elbow,hand},section){
   const long=o.sleeve===2&&!is('06','08','18','30','W03','W19'),tank=!o.sleeve
   const cloth=is('09')?'#ffe6bb':sleeve
   if(section!=='lower')segment('sleeve'+s,sh,elbow,w*(p.upper??1),()=>{
    path('M-7 1Q-1 -9 7 -3L8 11L6 48L4 53L-5 53L-7 48L-9 16Z',textile(skin),1.1)
    if(tank)return
    c.save()
    if(!long)c.scale(1,is('01','06','18')?.95:.68)
    const cut=path(moving?(p.cap?.(sh[0]<hip[0])??p.sleeve):'M-9 2Q-5 -11 5 -7L10 -1L10 24L8 30L10 37L8 41L10 47L6 51L-10 49L-9 42L-11 38L-8 30Z',textile(cloth),1.45)
    if(!p.noRim&&sh[0]<hip[0])mark('M-9 3L-10 22L-9 30L-11 37',sea,1.4)
    c.clip(cut)
    if(is('03','W04'))pattern('checks')
    if(is('08','27','W06','W09','W20'))pattern('flowers')
    if(is('17'))pattern('camo')
    path('M-10 -3L1 -8L-6 0L-7 19L-10 27Z M-10 30L9 22L-4 32L3 30L-10 41Z M-8 41L8 37L3 42L9 46Z',fold)
    path('M-6 0L0 -5L4 -4L-3 0L-6 11Z M9 6L6 23L8 20Z M-8 36L8 29L-5 37Z',light)
    mark('M-11 44L11 46',is('07','20','18')?gold:ink,1.4)
    if(is('05','07','16','17','18','20','21','22','23')){
     path('M-6 5L4 4L5 14L0 18L-5 14Z',ink,1)
     path('M-4 7L3 6L3 9L-4 10Z M-3 12L3 11L0 15Z',is('23')?'#99ed7b':gold)
    }
    c.restore()
   })
   if(section==='upper')return;segment('forearm'+s,elbow,hand,w*(p.lower??1),()=>{
    const fabric=long?cloth:skin
    path(long?'M-8 -2L8 -3L10 4L7 11L9 20L6 41L6 48L-5 50L-7 44L-6 39L-10 17L-8 9L-10 5Z':'M-7 1Q0 -6 7 1Q9 7 6 19L4 49L-4 49Q-9 14 -7 1Z',textile(fabric),1.15)
    path('M-7 -1L6 -1L-5 6L-2 29L-6 19Z',long?shade:'#81353114')
    path('M6 2L4 23L2 18Z',long?light:'#ffffff12')
    if(long){
     path('M-9 5L8 10L-8 8L-2 13L-10 16Z M-6 35L7 29L-3 36L5 39L-6 39Z',fold)
     path('M-6 40H6V49H-6Z',cloth,1)
     if(is('18','20','07','23','09'))mark('M-7 32L8 31',is('20')?gold:paper,3)
    }
    if(s===1&&is('01','02','07','09','13','W08','W13')){
     path('M-6 36L5 37V43L-6 42Z',ink)
     oval(0,40,3,3,paper,1)
    }
   })
   part('hand'+s,hand,()=>{
    if(moving)return p.palm(c,s,skin)
    const hs=arms[s>0?1:0].handScale||1
    c.translate(hand[0],hand[1]);c.rotate(Math.atan2(elbow[0]-hand[0],hand[1]-elbow[1]))
    c.scale(w*hs*s*(front?1:-1),w*hs);handShape(s)
   })
  }
  function torso(){
   if(skirt && p.drawSkirt){c.save();p.drawSkirt(c,p);c.restore()}
   c.translate(...hip.slice(0,2));c.rotate(Math.atan2(neck[0]-hip[0],hip[1]-neck[1]))
   const height=Math.hypot(neck[0]-hip[0],neck[1]-hip[1])
   c.scale((p.cut?.width??(p.bodyWidth??1)*p.m.profileSpec.torsoWidth*(1-.22*oblique))*(p.zShoulderBoost||1),height/80);c.translate(0,-80)
   const waist=senior?25:female?18:20
   const hem=is('06')?112:is('29','W20')?97:79
   const coat=is('06','07','09','15','22','29','W03','W04','W08','W10','W17','W20')
   const strap=is('01','04','09','11','13','14','W04','W10','W13','W15','W16','W18','W19')
   const pack=is('04','11','23','W13','W19')
   // Clothing falls from the waist. A longer hem widens as the knees separate.
   if(skirt && !p.drawSkirt){
    const spread=Math.min(19,Math.abs(legs[0].knee[0]-legs[1].knee[0])*.27)
    const end=is('10','W01','W14','W20')?174:is('08')?138:126
    c.save();c.translate(0,65);c.scale(1,(end-65)/60)
    const r=24+spread
    const shape=path('M-20 0H20L'+r+' 59 Q2 64 -'+r+' 59Z',textile(pants,23),1.4)
    c.save();c.clip(shape)
    for(let j=-3;j<4;j++){
     const x=j*5,offset=j*3
     path('M'+x+' 4l'+offset+' 56h-5Z',j%2?fold:shade)
    }
    if(is('10')){mark('M-40 45H40M-40 53H40','#ecaf55',2);for(let x=-34;x<36;x+=7)path('M'+x+' 46l3 3l-3 3l-3 -3Z','#ce583b')}
    if(is('W01'))for(let x=-30;x<30;x+=7)for(let y=12;y<58;y+=7)oval(x,y,.9,.9,paper)
    c.restore();c.restore()
   }else{
    path('M-20 65H20L22 84L4 93L0 89L-7 93L-22 84Z',textile(pants,22),1.3)
    path('M-20 73L-3 81L-15 80L-19 86ZM18 74L4 86L12 84Z',shade)
    mark(front?'M0 75V84L4 85M-17 75L-21 82M17 75L21 82':'M-18 78L-5 80M18 78L5 80',ink,1)
   }
   const shape=path(p.cut?.outline(hem)??'M-8 1L-22 8Q-27 10 -27 19L-24 38L-'+waist+' 57L-'+(waist+3)+' '+hem+'Q0 '+(hem+4)+' '+(waist+3)+' '+hem+'L'+waist+' 56L25 35L27 17Q27 10 21 8L8 1Z',textile(shirt,27),1.45)
   c.save();c.clip(shape)
   if(is('08','27','W06','W09','W20'))pattern('flowers')
   if(is('03','W04'))pattern('checks')
   if(is('17'))pattern('camo')
   if(is('05','18','20','22','23','07','21','W07')){
    const color=is('20')?'#f8ed47':is('18')?'#ff7e26':is('22','07')?'#ffdb48':paper
    if(is('18','23','W07'))path('M-28 0H28V21L0 25L-28 21Z',is('18')?'#ff7123':is('23')?'#52a740':'#398779')
    if(!is('W07'))mark('M-34 31Q0 35 34 31',color,is('05')?6:3)
    if(is('22','07'))mark('M-17 2L-12 32M17 2L12 32',color,4)
    if(is('07','20','05','18'))mark('M-30 52Q0 49 30 52',color,4.5)
   }
   path('M-27 12L-12 31L-19 25L-15 49L-3 41L-16 58L-9 57L-20 64L-9 79L-27 82Z M25 31L4 53L16 47L9 55L24 43Z M18 58L-2 70L22 65Z M-16 62L6 70L-10 69Z',shade)
   path('M-24 12L-6 2L-10 9Z M23 18L7 11L22 13Z M20 33L13 43L18 30Z M-18 52L-7 49L-19 55Z',light)
   if(front){
    c.translate(side*11,0);c.scale(1-.19*oblique,1)
    if(coat||is('03','W07')){
     path('M-10 0H11L5 26L3 73H-5L-6 31Z',is('07','22','W17')?'#212538':is('06')?'#15656b':paper,1.2)
     if(is('15'))path('M-32 26L24 23L6 31L12 31L-15 49H-27Z',paper)
     if(is('06','W08','W17'))path('M-7 1L-18 17L-13 18L-16 24L-3 52L-6 22L2 45L17 21L11 17L17 13L9 1L1 38Z',shirt,1.1)
     else mark('M0 24V82',ink,1.6)
    }else if(!is('25','W01','W02','W11','W15','W16')){
     mark('M0 9L1 68',ink,.85)
     for(let i=22;i<67;i+=11)oval(1,i,1,1,paper,.55)
    }
    if(is('W07','25'))path('M-21 3L-15 2L-11 25H11L14 2L20 3L15 27L22 79H-22L-15 26Z',pants,1.1)
    if(is('13','05','W08','09','12'))path('M-4 10H4L2 17L6 54L0 61L-4 55L-2 18Z',is('W08')?gold:'#222336',1.1)
    if(o.sleeve||is('W16')){
     const collar=is('12')?'#263052':is('05')?paper:shirt
     path('M-9 0L-14 11L-6 21L0 12L7 20L13 9L8 0L0 10Z',collar,1.2)
     path('M-13 11L-6 21L-4 18L-10 10Z',shade)
    }else mark('M-10 1Q-1 26 10 1',ink,2)
    if(is('01','05','07','16','17','18','21','22','24','02','06','19')){
     path('M6 25H19V38L13 41L6 38ZM6 25V29L13 31L19 29V25Z',shirt,.95)
     mark('M8 27H17',is('05','16','07','18')?gold:paper,1.7)
     if(is('16','18','05','24','21','07'))path('M-19 24H-6V31H-19Z',ink,.6)
     if(is('19','18'))mark('M-12 23V32M-16 27H-8',is('19')?'#df3127':paper,2.7)
    }
    if(is('06')){mark('M-9 3Q-19 26 -11 39Q1 43 -4 22M9 3Q21 12 12 37',ink,1.9);oval(12,37,3,3,sea,1.1)}
    if(is('07','15','29','23','22'))path('M-19 69L-8 58L-9 65Z M19 69L8 58L9 65Z',ink)
    if(strap)mark('M-19 2L19 68','#47312a',5)
   }else{
    path('M-25 12L-4 33L-12 22L14 24L22 18L2 32L-6 42Z',shade)
    mark('M-23 18Q0 23 23 18',ink,.65)
    if(is('07')||a.number){
     c.save();c.translate(-side*6,0);c.scale(1-.3*oblique,1)
     c.font='900 15px sans-serif';c.textAlign='center';c.fillStyle=ink;c.fillText(a.number||'17',0,47);c.restore()
    }
    if(is('15','29','W10','23'))path('M-16 3Q0 -7 16 3L18 18L1 30L-19 15Z',textile(shirt),1.5)
    if(strap&&!pack)mark('M18 3L-18 69','#51352c',5)
   }
   c.restore()
   if(!front&&strap&&!pack)mark('M18 6L-19 65','#947052',2)
   if(id==='03'&&front)path('M-7 6L6 6L11 72L-9 72Z',paper,1)
   if(pack){
    const bag=is('04')?'#ffbd21':is('11')?'#e44621':is('23')?'#1b8c53':'#334338'
    if(front&&oblique>.3){
     c.save();c.translate(-side*20,0)
     path('M-15 15L10 12L15 59L-13 62L-20 55Z',bag,1.6)
     path('M-20 30L-9 26L-8 54L-18 49Z',shade)
     mark('M-18 33L-8 31',paper,1.4);c.restore()
    }
    if(front)reflect(()=>mark('M15 6Q17 28 24 46',bag,4))
    else{
     c.save();c.translate(-side*10,0)
     path('M-20 26Q-16 6 16 14L21 25V60L16 65H-21Z',textile(bag,20),1.6)
     path('M-17 41L14 39L17 59L-14 61Z',bag,1.4)
     path('M-20 25L-12 24L-16 38L15 37L-9 41L-12 60H16L18 66H-21Z',shade)
     mark('M-16 23Q0 13 16 24M-13 46L10 44',paper,1.4)
     c.restore()
    }
   }
   if(!coat&&!is('08','W01','W14','19','03')){
    path('M-22 67Q0 71 22 67L22 74Q0 77 -22 74Z',is('30','27')?'#c03c1b':'#33232a',1)
    if(front)path('M-5 69H5V75H-5Z',gold,1)
   }
   if(is('02','03','11','13','16','17','18','22','24','26','W04','W08','W12')&&front){
    mark('M-16 25L-7 26M8 25L17 24',is('02','16','18')?gold:ink,.9)
   }
   if(is('07')&&!front)mark('M-18 63L-4 66L9 65L21 64',shade,1.2)
   if(is('01','09','W16')&&front){
    mark('M-7 5L0 43L10 6','#7d2e1d',1.6)
    if(is('01'))path('M-5 42H5V55H-5Z M-3 44V49H3V44Z',paper,1)
    else{path('M-11 40H10V54H-11Z',ink,1);oval(1,47,6,6,'#69655f',1);oval(1,47,4,4,'#133446')}
   }
   if(is('08')&&front)path('M-17 26H17L21 60H-22ZM-21 62H20L24 119H-24Z','#ffaf28',1.5)
   if(is('03'))path('M-21 69L21 72L22 78L-21 77Z',ink,.75)
   if(is('14','W18','W11')&&front){
    c.save();c.translate(side*7,0)
    mark('M-19 7Q-11 42 18 68','#482c22',4)
    path('M8 65L24 63L26 83L8 84ZM7 65L24 62L24 71L7 75Z',is('14')?gold:'#85442c',1.25)
    mark('M14 73L17 72',gold,2);c.restore()
   }
   if(is('10','30','27')){path('M-23 65Q0 72 22 62L23 72L-23 76Z','#9b3020',1.2);mark('M-21 73L20 67',gold,.95)}
   if(is('16','18','21','24','W13','W19')&&front){
    for(const x of [-16,14]){path('M'+x+' 66h7v12h-7Z',ink,.85);oval(x+3,69,1,1,gold)}
   }
   if(is('15','29')&&front)reflect(()=>{mark('M6 11L8 33',paper,1.5);oval(8,33,1,2,ink)})
   if(is('28')&&front){path('M-18 26H15L19 74H-20Z',pants,1);reflect(()=>mark('M14 5L10 44',pants,6));path('M-10 37H10V48L0 54L-10 48Z',pants,1)}
   if(is('W01','W11','W14','W15')&&front)mark('M-9 1Q0 39 9 1',paper,1)
   if(z)path('M-21 24L-6 35L-17 30L-3 50L-20 39Z M20 58L12 71L15 60L6 69Z',fold)
  }
  function portrait(){
   const id=p.rig.head, facing=cos(p.head), k=(p.m.headScale||1)*(p.zHeadScale||1)
   // Snap the drawing, never the joint. The ear follows the master even
   // while the head glances independently of the torso.
   c.translate(face[0],face[1])
   // Project the infected hunch onto the screen, reversing tilt on the left.
   const lateral=sin(p.head)
   c.rotate(!moving&&p.zHeadRoll!==undefined?p.zHeadRoll:(p.m.tilt||0)*(z ? lateral : 1))
   c.imageSmoothingQuality='high'
   const straight=Math.cos(22.5*rad)
   const useArt=!a.sheetFace&&(z||!a.face||a.face==='worry')
   // A centered face keeps its orientation even across 359° -> 0°.
   if(facing>=straight&&!z){
    c.scale(k,k)
    return F3Wardrobe.portrait(c,id,0,a.face||'worry')
   }
   const axial=facing<=-straight||(facing>=straight&&useArt)
   c.scale(!axial&&lateral<0?-k:k,k)
   if(facing<=-straight)return F3Wardrobe.portrait(c,id,180)
   if(facing< -Math.sin(22.5*rad))return F3Wardrobe.portrait(c,id,135)
   // Preserve R3 routing for oblique views, profiles and infected heads.
   if(useArt){
    if(facing>=straight)return F3Wardrobe.portrait(c,id,0)
    if(facing>Math.sin(22.5*rad))return F3Wardrobe.portrait(c,id,45)
   }
   if(z){
    c.rotate(-.28*(p.m.tilt||0)*Math.abs(lateral))
    return F3Wardrobe.infectedProfile(c,Number(id.slice(1)))
   }
   c.translate(2,-5.3)
   c.scale(60/54,60/54)
   F3Wardrobe.sheetHead(c,id,a.face||'worry')
  }
  if(layer){
   if(moving){
    const split=p.split&&arms.every(a=>a.layer==null&&!a.grip&&!a.forceBehind)
    if(split){
     const body=()=>p.paint(c,{arm:()=>{},leg,torso,portrait,skin})
     arms.forEach(a=>arm(a,'upper'))
     if(front)body()
     arms.forEach(a=>arm(a,'lower'))
     if(!front)body()
    }else p.paint(c,{arm:layeredArms(p,arm),leg,torso,portrait,skin})
   }
   else if(layer==='legs')legs.forEach(leg)
   else if(layer==='torso')torso()
   else if(layer==='head')portrait()
   else throw Error('Unknown wardrobe layer '+layer)
   c.restore()
   return
  }
  const order=(a,b)=>(a.foot||a.elbow)[2]-(b.foot||b.elbow)[2]
  legs.sort(order);arms.sort(order);legs.forEach(leg)
  const behind=b=>b.forceBehind||(p.running?(cos(yaw)<-.85||b.s*side>.35):(!front&&oblique<.38||b.s*side>.35))
  if(p.split&&front)arms.forEach(a=>arm(a,'upper'))
  else arms.filter(behind).forEach(arm)
  part('torso',hip,torso)
  part('neck',neck,()=>{
   c.translate(neck[0],neck[1])
   c.rotate(Math.atan2(face[0]-neck[0],neck[1]-face[1]))
   c.scale(w,front?1:.5)
   path('M-6 -18L5 -18L6 0L8 3L0 10L-8 3L-6 0Z',skin,1)
   path('M-6 -13L6 -9L-2 4L0 8L-6 1Z',shade)
  })
  if(p.split&&front)arms.forEach(a=>arm(a,'lower'))
  else arms.filter(b=>!behind(b)).forEach(arm)
  part('head',face,portrait)
  c.restore()
 }
 function camera(a,u){
  const k=a.camera||'fixed',r=1/(1+((a.depth||1)-1)*u)
  const track=['follow','front','side'].includes(k)
  if(k==='shoulder')return {x:a.x,y:a.y,scale:a.scale*1.8}
  const x=a.x+(a.dx||0)*u*(track?1-(a.lock??1):1)
  return {x:540+(x-540)*r,y:860+(a.y+(a.dy||0)*u-860)*r,scale:a.scale*r}
 }
 return {layeredArms,fit,heads,outfits,motions,pose,draw,camera,drawPart}
})()
