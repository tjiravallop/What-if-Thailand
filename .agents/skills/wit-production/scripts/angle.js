// F3 P9. Local axes: anatomical left, down, forward. Origin at ground.
globalThis.P9=(()=>{
 const heads={nok:['#ecaa76','#202131',0],fon:['#edb88c','#502538',1],chai:['#b47250','#161e29',2]}
 const outfits={win:['#f35b30','#253040','#ffd466'],crew:['#1b9196','#202137','#efe0bb'],office:['#f7e2bb','#55334a','#bf3846']}
 // Rows in each atlas, in source order. A head ID owns its silhouette across outfits.
 const designs=[
  'bob bun spike crop-moustache silver-glasses-senior bald-senior fringe fringe-glasses police police-moustache short bun-glasses crop wave-goatee pony-red',
  'wave-streak short blond-spike-glasses silver-lowbun-senior silver-wave-senior crop swept-glasses bob pony fringe curly-glasses short-glasses fringe curly-band blond-spike',
  'police police-moustache beret-lowbun camo spike beard nurse-lowbun nurse-glasses fire-yellow-moustache fire-red slick curly-glasses hard-yellow hard-white-stubble helmet',
  'helmet-visor bald-moustache slick-glasses-silver pony-red pony-goggles wave-goatee short-glasses bun wave-streak fringe cap-back bun fringe-glasses-star silver-glasses-senior bald-senior',
  'bob-clip lowbun-glasses rust-spike wave-streak pony short-glasses buzz-beard rust-wave silver-glasses curly-fade blond-bob rust-beard silver-wave-glasses fringe bun-clip',
  'bald-silver-glasses-senior visor-bob short rough pony curly-goggles wave-moustache curly-fade scarf-glasses cap-back braid-dark fade-dark-glasses bun-dark-flower curly-dark scarf-red-dark',
  'bob spike silver-glasses-senior fringe police short crop pony-red short silver-lowbun-senior crop bob short bun curly-band',
  'police beret-lowbun spike nurse-lowbun fire-yellow slick hard-yellow helmet bald pony-red wave bun cap bun silver-senior'
 ].flatMap(row=>{const ids=row.split(" ");if(ids.length!==15)throw Error(row);return ids})
 function identity(id){
  const i=id.startsWith('Z')?89+Number(id.slice(1)):F3Wardrobe.heads.indexOf(id)
  const tags=designs[i].split('-'),has=t=>tags.includes(t)


  return {has,i}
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
  const width=m.profileSpec.torsoWidth
  // Neutral presentation stance. Vanishes in exact profile, never used for a run.
  const stand=a.motion==='idle'&&!z?Math.abs(cos(yaw)):0
  const legs=m.leg.map((l,i)=>{
   const s=i?1:-1,x=s*10*width
   const track=running?x*.86:x+s*width*stand*9
   return {s,h:project(l.hip,x),knee:project(l.knee,x+stand*s*width*4,.45),foot:project(l.ankle,track,0),
           toe:project(l.toe,track,0),heel:project(l.heel,track,0)}
  })
  if(stand>0)for(const leg of legs){
   const dz=-leg.s*sin(yaw)*stand*8
   leg.foot[1]+=dz-4*stand*Math.abs(sin(yaw))*2
   leg.knee[1]+=dz*.45
  }
  const arms=m.arm.map((l,i)=>{
   const s=i?1:-1,x=s*(21+stand*3)*width
   // Elbow opens on recovery, fist comes inward on the forward swing.
   const reach=running?Math.tanh((l.wrist.x-m.neck.x)/80):0
   const sh=project(l.shoulder,x,.48)
   const elbow=project(l.elbow,x+s*(running?10-3*reach:5),.4)
   const hand=project(l.wrist,x-s*reach*10+s*stand*width*5,.25)
   if(stand&&s*sin(yaw)>0){
    const clear=s*sin(2*yaw)*width*11
    hand[0]+=clear
    elbow[0]+=clear*.6
   }
   return {s,sh,elbow,hand}
  })
  return {yaw,head:yaw+glance*rad,z,arms,legs,hip:project(m.hip),neck:project(m.neck,0,.48),face:project(m.ear,0,.25),running,shift:0,m,rig,key,phase}
 }
 function draw(c,a,t,u,emit){
  const p=pose(a,t,u),{yaw,z,legs,arms,hip,neck,face}=p
  if(!emit && !(u>0 && u<1 && (a.turn || a.motion==="turn")) && Math.abs(cos(yaw))<1e-8){
   p.rig.draw(c,p.m,z?'infected':a.face||'worry',{x:0,y:0,scale:.5,flip:sin(yaw)<0,shadow:false})
   return
  }
  const ref=identity(p.rig.head),{has}=ref
  const o=F3Wardrobe.outfits.find(x=>x.id===p.rig.outfit),id=o.id
  const is=(...ids)=>ids.includes(id)
  const female=o.profile==='R02', kid=o.profile==='R04', senior=o.profile==='R05'
  const skin=z?'#c2aa65':has('dark')?'#ae6032':has('senior')?'#edaf6c':female?'#ffb461':'#fca04b'
  const sea='#00b4bd',paper='#fff0ce',gold='#ffbd37',shade='#100e2566',fold='#161320a8',light='#fff6d671'
  const sleeve=is('09')?'#ffe3c2':is('05')?paper:o.shirt
  const shirt=is('07')?'#ff581c':is('05')?'#262637':is('22')?'#ff711f':o.shirt
  const pants=is('06')?'#18494b':is('29')?'#63437c':o.pants
  const skirt=is('08','10','12','14','19','W01','W05','W14','W18','W20')
  const shorts=is('04','11','28','W02','W06','W07','W09','W13')
  const bare=shorts||skirt, boot=is('05','15','16','17','18','20','21','22','23','25','28','W13','W19')
  const front=cos(yaw)>=0,side=sin(yaw),oblique=Math.abs(side),dir=side<0?-1:1
  const w=p.m.profileSpec.limbWidth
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
  function textile(color,r=12){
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
    }else path('M-9 1L6 0L-5 8L-3 28Z','#81353170')
    if(is('17'))pattern('camo')
    if(boot||is('04','11','12','W07'))path('M-12 27L11 29L11 55L-12 55Z',boot?(is('28')?gold:'#292633'):paper,1.1)
    if(foot[0]<hip[0])mark('M-8 4L-9 18L-8 39',sea,1.3)
    if(is('18','20'))mark('M-10 19H10',is('20')?'#fbec49':paper,4)
    c.restore()
   })
   part('shoe'+s,foot,()=>{
    c.translate(foot[0],foot[1])
    const dx=toe[0]-heel[0],dy=toe[1]-heel[1]
    c.scale(dir,1)
    c.rotate(Math.atan2(dy,Math.max(17,Math.abs(dx))))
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
  function arm({s,sh,elbow,hand}){
   const long=o.sleeve===2&&!is('06','08','18','30','W03','W19'),tank=!o.sleeve
   const cloth=is('09')?'#ffe6bb':sleeve
   segment('sleeve'+s,sh,elbow,w,()=>{
    path('M-7 1Q-1 -9 7 -3L8 11L6 48L4 53L-5 53L-7 48L-9 16Z',textile(skin),1.1)
    if(tank)return
    c.save()
    if(!long)c.scale(1,is('01','06','18')?.95:.68)
    const cut=path('M-9 2Q-5 -11 5 -7L10 -1L10 24L8 30L10 37L8 41L10 47L6 51L-10 49L-9 42L-11 38L-8 30Z',textile(cloth),1.45)
    if(sh[0]<hip[0])mark('M-9 3L-10 22L-9 30L-11 37',sea,1.4)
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
   segment('forearm'+s,elbow,hand,w,()=>{
    const fabric=long?cloth:skin
    path(long?'M-8 -2L8 -3L10 4L7 11L9 20L6 41L6 48L-5 50L-7 44L-6 39L-10 17L-8 9L-10 5Z':'M-6 -2L6 -2Q9 7 6 19L4 49L-4 49L-8 12Z',textile(fabric),1.15)
    path('M-7 -1L6 -1L-5 6L-2 29L-6 19Z',shade)
    path('M6 2L4 23L2 18Z',light)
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
    c.translate(hand[0],hand[1]);c.rotate(Math.atan2(elbow[0]-hand[0],hand[1]-elbow[1]))
    c.scale(w*s*(front?1:-1),w);handShape(s)
   })
  }
  function torso(){
   c.translate(...hip.slice(0,2));c.rotate(Math.atan2(neck[0]-hip[0],hip[1]-neck[1]))
   const height=Math.hypot(neck[0]-hip[0],neck[1]-hip[1])
   c.scale(p.m.profileSpec.torsoWidth*(1-.22*oblique),height/80);c.translate(0,-80)
   const waist=senior?25:female?18:20
   const hem=is('06')?112:is('29','W20')?97:79
   const coat=is('06','07','09','15','22','29','W03','W04','W08','W10','W17','W20')
   const strap=is('01','04','09','11','13','14','W04','W10','W13','W15','W16','W18','W19')
   const pack=is('04','11','23','W13','W19')
   // Clothing falls from the waist. A longer hem widens as the knees separate.
   if(skirt){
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
   const shape=path('M-8 1L-22 8Q-27 10 -27 19L-24 38L-'+waist+' 57L-'+(waist+3)+' '+hem+'Q0 '+(hem+4)+' '+(waist+3)+' '+hem+'L'+waist+' 56L25 35L27 17Q27 10 21 8L8 1Z',textile(shirt,27),1.45)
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
  // Frontal and rear keys use the same jaw, hair mass and accessories.
  function portrait(){
   const x=sin(p.head),f=cos(p.head),back=f<0,three=Math.abs(x)>.37
   const short=has('crop')||has('buzz')||has('fade')
   const woman=has('bun')||has('bob')||has('pony')||has('braid')||has('nurse')||has('scarf')||has('beret')||has('visor')||has('lowbun')||['10B','27B','C04','T03','T10'].includes(p.rig.head)
   const gray=has('silver')||has('senior')
   const hairTone=gray?'#f1d7aa':has('blond')?'#ffdd8b':has('rust')?'#b94921':'#23212b'
   const glint=gray?'#fff5ce':has('blond')?'#fff6c1':'#ffe2ac'
   const under=gray?'#696e77':has('blond')?'#b86b36':has('rust')?'#57252a':'#11101a'
   const locks=has('curly')||has('wave')||has('rough')
   const fringe=has('fringe')||has('bob')
   const cap=has('police')||has('beret')||has('camo')||has('fire')||has('hard')||has('helmet')||has('cap')||has('visor')
   const tiny=kid?1.02:1
   c.translate(face[0],face[1]-4)
   const k=(p.m.headScale||1)*tiny*(kid?1:woman?.99:1.03)
   c.rotate(p.m.tilt||0);c.scale(k*(x<0?-1:1),k)
   if(!back&&three&&(Math.abs(x)>.9||a.sheetFace)){
    const zoom=z?1.19:1
    c.scale(zoom,zoom)
    c.translate(2,-.5)
    F3Wardrobe.sheetHead(c,p.rig.head,z?'infected':a.face||'worry')
    return
   }
   const scarf=has('red')?'#983458':'#087f83'
   const quarter=!back&&three
   // Per-portrait fit, independent of the selected garment.
   const code=p.rig.head
   const broad=['02B','05B','07B','15A','16B','20A','24A','30B','T01','T06','T12','T17'].includes(code)
   const slim=['01A','06A','07A','12B','13A','14A','16A','18A','19A','T04','T03','T11'].includes(code)
   c.scale(broad?1.08:slim?.93:1,broad?.97:slim?1.04:1)
   const offset=back&&three?-5:quarter?2:0
   const tail=()=>{
    path('M-12 -16Q-30 -25 -30 -6L-28 -10L-32 2L-28 0Q-29 8 -21 14L-22 8L-16 12Q-22 0 -15 -6Z',hairTone,1.3)
    path('M-29 3L-25 -10L-24 2L-21 -4L-23 10Z',under)
    path('M-29 -9Q-27 -21 -16 -17L-23 -14L-20 -15Z',glint)
    mark('M-30 -6Q-31 -18 -19 -19',sea,1.3)
    mark('M-19 -18L-14 -9',has('red')?'#f34425':gold,2.5)
   }
   if(has('pony')||has('braid'))tail()
   if(has('bob')||has('scarf')){
    path('M-17 20Q-32 -2 -15 -19Q4 -33 19 -12Q26 10 18 19L7 22L-7 20Z',has('scarf')?scarf:hairTone,1.5)
    path('M-22 11L-18 -4L-11 18L7 8L19 11L12 20L-14 21Z',shade)
   }
   if(has('lowbun')){
    path('M-14 0Q-31 2 -21 13Q-14 20 -7 10Z',hairTone,1)
    mark('M-22 9Q-21 2 -13 4',glint,1)
   }
   if(has('bun')){
    path('M-20 -14C-29 -34 4 -34 0 -18L-12 -9Z',hairTone,1.45)
    path('M-19 -21Q-14 -31 -5 -26L-12 -25L-9 -25Z',glint)
    mark('M-21 -19Q-21 -28 -13 -29',sea,1.25)
   }
   path('M-16 2Q-22 -15 -10 -19Q6 -26 15 -13Q20 -4 15 9L10 14L-9 16Z',textile(hairTone,18),1.45)
   const earPath='M13 1C22 -6 20 9 13 10L11 6Z'
   if(!three)reflect(()=>{path(earPath,skin,1);mark('M15 4L17 2L15 7','#83402b',.95)})
   if(back&&three){
    path('M0 -14L14 -13L18 -6L17 1L20 6L17 7L15 14L11 15L6 11L0 20L-9 12Z',skin,1.25)
    path('M14 6L15 11L10 10L6 17L4 6Z','#98401f94')
    if(has('glasses'))mark('M7 0L18 -2L18 3',ink,1.6)
   }
   const age=gray||has('bald')
   if(!back){
    c.save()
    if(quarter){
     path('M-11 2L-4 -13L14 -11L17 0L20 6L17 7L16 13L11 18L4 18L-8 11Z',skin,1)
     c.translate(6,0);c.scale(.84,1)
    }
    const jaw=broad?13:woman||kid?9:age?11:12
    path('M-15 -7L-11 -14L9 -16L15 -10L14 5L'+jaw+' 12L4 18H-3L-'+jaw+' 12L-14 5Z',textile(skin,17),1.1)
    path('M-14 -8L-6 -10L-9 -4L-11 3L-5 6L-9 7L-6 13L0 17L-4 17L-12 10Z M13 -6L11 2L14 0L13 8L8 11L10 6L6 4Z',z?'#554437':'#a8442577')
    path('M-6 -7L11 -12L8 -8L3 -6L7 -8L-1 -7Z M4 6L10 4L8 6Z',light)
    const exp=a.face||'worry',alarm=['fear','shock'].includes(exp),smile=['smirk','happy','laugh'].includes(exp)
    const crease=exp==='anger'||exp==='strain'
    reflect(s=>{
     c.save();c.translate(0,kid?1:0)
     if(z)path('M1 -3L13 -6L11 3L6 5L3 2Z','#30242b')
     if(quarter)c.scale(s===1?.72:1.05,1)
     if(!kid&&!z)c.scale(broad?1.04:.96,short?.78:.94)
     const h=alarm?1.4:kid?1.2:woman?1:.81
     c.save();c.scale(1,h)
     path('M2 0Q6 -4 11 -2Q9 2 6 2L3 1Z',z?'#ffdf51':'#fff4ce',.7)
     oval(quarter?6+s*1.35:6,0,alarm?1.05:1.65,1.95,ink)
     oval(quarter?5.6+s*1.35:5.6,-.6,.49,.54,paper)
     path('M2 0Q4 -4 12 -3L10 -2Q5 -2 2 0Z',ink)
     c.restore()
     path(crease?'M1 -2L12 -8L10 -5L2 -1Z':exp==='worry'||alarm?'M1 -7L3 -7L12 -4L8 -4L3 -5L1 -4Z':'M1 -4L7 -7L12 -6L7 -5L2 -2Z',age?'#67503d':ink)
     if(age)mark('M4 4L9 3L12 4M8 7L10 11M11 1L13 2','#77482e',.6)
     if(has('glasses')){
      path('M1 -2Q7 -4 13 -2L12 3Q7 6 2 3Z','#9ce1ee55',1.1)
      mark('M0 -1H2M12 -1L16 -2',ink,1.2);mark('M8 -2L5 2',paper,.8)
     }
     c.restore()
    })
    path('M0 -1L-2 7L3 7L0 8L-4 7Z',z?'#39282a':'#9a4028')
    mark('M0 1L1 5',paper,.8)
    if(age){
     path('M-14 3L-8 6L-11 6L-9 12L-13 8ZM14 0L11 6L13 5L11 12L15 7Z',shade)
     path('M-9 11L-6 8L-7 13L-2 16L-6 15ZM7 8L11 12L7 11Z','#81452b88')
     if(has('glasses'))path('M-9 13Q-6 8 0 10Q7 8 9 13L3 12L0 13L-3 12Z',paper,.75)
    }
    if(age)mark('M-6 -9L3 -10M-5 -11L5 -12','#95613d',.6)
    if(woman&&!kid&&!age&&!z){
     path('M-12 -3L-7 -2L-10 -1Z M12 -3L7 -2L10 -1Z',ink)
     path('M-7 4L-12 4L-10 6ZM12 4L6 4L10 6Z','#d143303f')
     path('M-4 12L2 11L5 12L1 14Z','#b64236')
    }
    if(has('beard')||has('stubble'))path('M-14 2L-8 11L-4 9L4 9L8 11L14 2L12 13L6 19L1 21L-6 19L-12 13Z',has('beard')?hairTone:shade,.7)
    if(has('goatee'))path('M-8 13L-4 15L4 15L9 12L5 19L0 20L-6 18Z',ink)
    if(z||alarm||exp==='laugh'){
     path('M-6 10L-1 9L6 10L4 15L-3 15Z',ink,.6)
     path('M-5 10H5L3 11H-3Z',paper)
     if(z)mark('M-3 10V12M1 10V12M3 10V12',ink,.8)
    }else{
     mark(smile?'M-5 10Q0 15 6 10':'M-5 12L-1 11L5 12',has('beard')?paper:ink,1)
     mark('M-2 14H2','#9f472c',.75)
    }
    if(has('moustache')||has('goatee'))path('M-10 12L-6 9L-1 8L1 9L4 8L10 12L5 11L0 10L-6 11Z',hairTone,1)
    if(quarter)path('M7 -1L15 6L7 8L11 5Z','#bb522b')
    c.restore()
    if(quarter){
     path('M-10 -9L-6 -4L-7 3L-11 1L-14 4L-15 -6Z',hairTone)
     path('M-7 3C-15 -5 -15 8 -7 9Z',skin,1)
     mark('M-11 3L-9 6','#ab481e',1)
    }
    if(z){
     path('M-9 5L-4 5L-9 8L-7 12L-12 7ZM8 4L13 3L9 10L10 6ZM0 -5L2 -9L3 -4L2 1Z','#5f4934')
     mark('M-13 1L-15 -1L-16 1M9 -4L7 -8L10 -11','#49322d',.7)
    }
    if(z)path('M-12 -9L-9 -4L-10 -8L-6 -10L-8 -15ZM8 5L10 12L7 9Z',fold)
   }
   c.save();c.translate(offset,0)
   if(back){
    path('M-15 -10Q0 -26 16 -11L15 3L12 1L10 13L7 11L5 15L2 13L-6 15L-6 12L-12 12L-15 3Z',hairTone,.9)
    path('M-15 -1L-6 7L-7 2L0 9L8 3L3 12L10 8L8 13L-10 13Z',under)
    if(short){
     path('M-16 -6Q-1 -4 15 -6L11 9L8 13L-10 13Z','#614336')
     path('M-16 -6L13 -7L10 -4L6 -5L4 -3L-8 -3Z',under)
     mark('M-14 -3Q0 -6 13 -5',glint,1.05)
    }
    if(has('bob'))path('M-18 -6Q-22 8 -16 19L-11 16L-8 20L16 16L18 1L13 -13Z',hairTone)
    if(!short)for(let j=-12;j<=12;j+=6)path('M'+j+' -10q-5 12 0 20l-1 -10Z','#ffe4b234')
    if(!short&&!has('bob'))path('M-14 -8Q-2 5 14 -10Q8 -2 1 0L6 -1L-4 5L-11 1L-6 2Z',under)
   }
   if(has('bald')){
    path('M-14 -5Q-15 -23 1 -21Q17 -20 14 -5Q0 -10 -14 -5Z',skin)
    mark('M-9 -15Q-4 -19 2 -18',paper,1.1)
   }else if(!cap){
    const styles=[
     'M-17 1L-20 -11L-14 -10L-18 -20L-8 -16L-9 -24L-1 -21L7 -25L5 -21L17 -22L13 -17L20 -13L15 -12L16 -3L9 -12L2 -8L6 -12L-4 -9L-1 -14L-12 -8L-13 4Z',
     'M-16 1L-21 -9L-17 -9Q-19 -20 -5 -21L-8 -23L6 -22L12 -25L11 -21Q21 -19 15 -2L10 -13L7 -8L7 -13L-6 -7L-1 -13L-11 -7L-14 4Z',
     'M-15 3L-18 -7L-22 -3Q-20 -16 -8 -20L-14 -21L1 -22L11 -24L8 -21Q21 -20 15 -1L9 -13L1 -9L5 -14L-9 -6L-12 -1Z'
    ]
    if(short){
     path('M-17 -5L-18 -14Q-15 -23 4 -23L13 -22L11 -21L18 -17L16 -6L10 -12L-7 -12L-12 -9Z',hairTone,1)
     if(!back)path('M-13 -8L-11 -12L10 -13L14 -8L12 -5L9 -10L-8 -9Z',skin)
    }else if(gray){
     path('M-16 -1Q-26 -19 -9 -20Q0 -27 10 -21L15 -22L12 -19Q20 -17 15 -4L9 -14L-1 -9L-8 -11L-13 -2Z',hairTone,1.3)
     mark('M-13 -7Q-10 -17 1 -17L9 -20M-16 -10L-12 -15',under,1.15)
    }else path(styles[has('spike')||has('rough')?0:short?1:2],textile(hairTone,18),1)
    if(fringe)path('M-16 0L-16 -13L11 -18L15 -10L14 1L9 -8L7 -5L5 -10L4 -5L-3 -6L-1 -11L-7 -5L-8 -10Z',hairTone,.7)
    if(locks){
     for(let j=-2;j<3;j++){
      c.save();c.translate(7*j,-17+j*j*1.6)
      path('M-6 2Q-8 -6 1 -6L-1 -8Q9 -5 6 3L3 5L3 1L-4 6L-2 1Z',hairTone,.8)
      mark('M-4 -1Q-1 -5 2 -4',glint,.9);c.restore()
     }
    }else{
     path('M-18 -5L-9 -16L-12 -12L0 -18L-4 -13L7 -18L-3 -11L-2 -16Z',under)
     path('M-14 -13L-5 -19L4 -20L-3 -17L0 -17L-9 -13L-5 -17Z M7 -18L13 -17L17 -12Z',glint)
    }
    if(short){
     path('M-16 0L-18 -11L-8 -14L-12 -7L-12 4Z','#6a493b')
     path('M-18 -12L-10 -18L0 -19L-11 -15L-6 -16L-14 -10Z',under)
     mark('M-18 -8L-13 -10M-17 -6L-14 -7',ink,.65)
    }
    if(has('bob')&&!back)path('M-4 -17Q-16 -4 -13 11L-8 18L-16 15L-15 19Q-26 1 -16 -11Z',hairTone,1)
    mark('M-18 -4Q-18 -16 -6 -20',sea,1.5)
   }
   if(has('streak'))path('M-16 -14Q-12 -14 -8 -18Q-4 -25 4 -19L10 -20Q5 -14 -1 -17Q-6 -19 -7 -13L-12 -9L-10 -13Z','#c3b19e')
   if(has('clip'))mark('M-16 -9L-11 -12M-16 -6L-11 -9','#cf4341',1.6)
   if(has('flower'))for(let n=0;n<5;n++)oval(-16+sin(n*1.256)*3,cos(n*1.256)*3,2.6,2.6,'#ea6474',.6)
   if(has('scarf'))path('M-18 14Q-32 -25 6 -25L18 -13L7 -18Q-9 -14 -18 14Z',scarf,1.2)
   if(cap||has('nurse')){
    const brim=has('police'), hard=has('hard')||has('fire'),helmet=has('helmet')
    const color=has('nurse')?'#ffefd8':brim?(ref.i===8||ref.i===9||ref.i===94?'#242337':'#8c4631'):has('white')?'#ffe6cb':has('yellow')?'#ffbb23':has('red')||has('cap')?'#d33f20':has('camo')?'#676132':'#4e682d'
    const shape=has('nurse')?'M-14 -10L-17 -20L0 -24L17 -20L14 -10L0 -14Z':brim?'M-18 -8L-24 -17L-8 -23L2 -27L22 -19L16 -7Z':has('beret')?'M-16 -9Q-31 -14 -14 -21L6 -25Q22 -22 15 -8Z':'M-19 -7Q-19 -26 0 -25Q19 -25 19 -7Z'
    path(shape,textile(color,21),1.35)
    path('M-15 -13L-8 -21L3 -23L-7 -19L-9 -16Z',light)
    if(helmet){
     path('M-19 -9Q-21 -30 7 -25L18 -18L18 -7L14 -14Q3 -21 -18 -10Z','#7d9034',1.1)
     mark('M-17 -11Q-4 -23 16 -14','#f8ee98',2)
    }
    if(has('fire')){
     path('M-21 -10L-23 -6L-7 -6L-1 -9L19 -7L23 -8L13 -13Z',color,1.2)
     mark('M-14 -12Q-13 -23 0 -25L11 -22',ink,1.2)
    }
    if(has('visor'))path('M-17 -10Q-1 -17 20 -12L23 -7L16 0L9 -6Z','#d3dbdc87',1)
    if(has('camo'))path('M-13 -12L-10 -21L-5 -19L-6 -15L2 -11ZM3 -24L8 -19L10 -22L15 -13L10 -13Z',fold)
    if(helmet)reflect(()=>path('M14 -10L19 -10L18 6L12 7Z',color,1))
    if(!has('nurse'))path('M-19 -11Q-3 -14 18 -11L22 -8L18 -6Q0 -9 -20 -6Z',hard?color:ink,1)
    if(back&&has('back'))path('M-19 -10Q-2 -15 21 -9L24 -5Q-2 -8 -20 -4Z',color,1.2)
    if(!back){
     if(quarter)c.translate(4,0)
     if(brim||has('cap')&&!has('back')||has('visor'))path('M-17 -8Q-4 -13 17 -8L13 -5Q0 -8 -13 -5Z',hairTone,1)
     if(has('nurse'))mark('M0 -21V-16M-2 -18H2','#cc3c22',1.7)
     else if(brim||hard||has('beret'))path('M-4 -18L0 -20L4 -18L3 -14L0 -12L-3 -14Z',gold,1)
    }
    mark('M-17 -12Q-17 -19 -5 -23',sea,1.25)
   }
   if(has('nurse')&&three)mark('M-10 -12L-8 -18L-4 -20',sea,1)
   if(has('scarf')){
    const silk=has('red')?'#a44051':'#168995'
    path('M-16 -9Q-18 19 -3 18L12 14L9 22L-14 23L-21 16Z',silk,1)
    mark('M-17 -2Q-16 15 -5 18M-17 10Q-14 20 -9 21',light,1)
   }
   if(has('braid')){
    for(let j=0;j<6;j++)mark('M'+(-16+j*5)+' -12q-6 7 -4 14',under,1.4)
    for(let j=0;j<4;j++)oval(-17,3+j*4,3,3.5,hairTone,1)
    oval(-17,11,2,2,gold)
   }
   if(code==='07A'||code==='Z07'||has('fade')){
    path('M-17 -8L-19 -15L-16 -14L-17 -20L-11 -18L-13 -22L-6 -21L-3 -25L0 -22L10 -23L9 -21L16 -20L17 -13L8 -16L0 -15Z',hairTone,.9)
    mark('M-16 -10L-8 -14L1 -16',glint,1.3)
    if(!back)mark('M-14 -6L-10 -8',gold,1)
   }
   if(has('goggles'))reflect(()=>oval(6,-17,5,4,'#52666d',1.8))
   if(has('band'))reflect(()=>oval(17,1,5,8,'#f8dfb4',1.6))
   if(has('star'))path('M-15 -13L-13 -10L-10 -10L-13 -7L-12 -5L-15 -7L-18 -5L-17 -9Z','#ff3926')
   c.restore()
   if(back&&three){
    path('M6 2C12 -5 14 1 10 6L7 8Z',skin,.9)
    mark('M8 3L10 1L9 5','#864228',.8)
   }
  }
  const order=(a,b)=>(a.foot||a.elbow)[2]-(b.foot||b.elbow)[2]
  legs.sort(order);arms.sort(order);legs.forEach(leg)
  const behind=b=>p.running?(cos(yaw)<-.85||b.s*side>.35):(!front&&oblique<.38||b.s*side>.35)
  arms.filter(behind).forEach(arm)
  part('torso',hip,torso)
  part('neck',neck,()=>{
   c.translate(neck[0],neck[1])
   c.rotate(Math.atan2(face[0]-neck[0],neck[1]-face[1]))
   c.scale(w,front?1:.5)
   path('M-6 -18L5 -18L6 0L8 3L0 10L-8 3L-6 0Z',skin,1)
   path('M-6 -13L6 -9L-2 4L0 8L-6 1Z',shade)
  })
  arms.filter(b=>!behind(b)).forEach(arm)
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
 return {heads,outfits,motions,pose,draw,camera}
})()
