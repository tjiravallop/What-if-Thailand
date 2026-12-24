// Scene camera and artwork. The same sampler drives MP4, PNG and the scrubber.
;(function(S){
 const {line,box,oval,poly}=S.art,ink='#112d32',gold='#ffcb70',cream='#fff3d8',mint='#95e1cf'
 const {sin,cos,PI,min,max,abs}=Math
 const sets=[
 // sky, distance, shadow, concrete, light, trim
 ['#ffd088','#db996d','#6c6771','#f8dfbc','#fff2cd','#276369'],
 ['#bedad4','#84b2b5','#3a646e','#cdc9ad','#f3ebce','#164858'],
 ['#fbdb9a','#e8b57d','#947366','#ebd6ac','#fff1cf','#116a66'],
 ['#ec8862','#ad5353','#482e48','#ca897a','#ffd09a','#482c41'],
 ['#c3e6df','#8abfbc','#4c7a82','#e5d8b0','#ffefca','#275968'],
 ['#e7c89c','#b18367','#573d4d','#ddac83','#ffdfad','#693649'],
 ['#8dcdd7','#64a5af','#405c70','#dacdb6','#ffebce','#295366'],
 ['#fbb884','#dc8974','#6f5366','#f2cca2','#ffe8be','#463651']
 ]
 function label(g,string,x,y,size,color=ink,align='left'){
  g.fillStyle=color;g.font='bold '+size+'px system-ui,sans-serif';g.textAlign=align;g.fillText(string,x,y)
 }
 const mod=(x,w)=>(x%w+w)%w
 function city(g,group,w,h,horizon,pan,zoom,angle,id){
  const [sky,far,shade,floor,light,trim]=sets[group===17?5:group===18?3:group-9]
  const unit=h/800,tilt=angle*PI/180
  const z=pan*zoom*.5,scroll=z*sin(tilt)
  const grad=g.createLinearGradient(0,0,0,horizon)
  grad.addColorStop(0,sky);grad.addColorStop(1,light)
  g.fillStyle=grad;g.fillRect(0,0,w,h)
  g.save();g.translate(w*.5,horizon);g.scale(unit,unit)
  const half=w/unit*.5
  oval(g,half*.61-6*sin(tilt),-467,104,104,light)
  for(let i=-2;i<=2;i++){
   const x=276*i-130-mod(scroll*.025/unit,78),y=-520+i*54
   poly(g,light,0,[x,y],[x+48,y-6],[x+109,y-7],[x+133,y-15],[x+198,y-15],[x+229,y-6],[x+317,y],[x+114,y+4])
  }
  // Repeat buildings in world space so the skyline doesn't pop at a wrap.
  for(let row=0;row<2;row++){
   const dx=scroll*(row?.15:.06)/unit
   const step=row?116:93
   for(let i=Math.floor((dx-half)/step)-1;i<=(dx+half)/step+1;i++){
    const x=i*step-dx,y=-(row?106:204)-mod(129*i+row*69,193)
    const base=row?shade:far
    g.globalAlpha=row?.62:.76
    box(g,x,y,step-4,-y,0,base)
    box(g,x+step*.61,y,step*.34,-y,0,shade)
    box(g,x+17,y-21,step*.47,22,0,base)
    if(!row)line(g,base,3,[x+25,y-54],[x+25,y])
    g.globalAlpha=.37
    for(let j=y+15;j<0;j+=28)for(let col=0;col<3;col++)
     box(g,x+7+col*16,j,10,12,0,light)
   }
  }
  g.globalAlpha=1
  if(group===10||group===12){
   box(g,-half,-680,w/unit,125,0,shade)
   box(g,-half,-571,w/unit,14,0,trim)
   for(let i=-1;i<=1;i++){
    const x=i*645-294-mod(scroll*.3/unit,645)
    poly(g,shade,0,[x-91,-555],[x+145,-555],[x+62,-475],[x+57,1],[x-10,1],[x-20,-476])
   }
  }
  if(group===11||group===15&&id==='rail'){
   const inside=id==='rail'
   box(g,-half,-707,w/unit,166,0,trim)
   box(g,-half,-558,w/unit,12,0,light)
   for(let i=-2;i<3;i++){
    const x=i*393-196
    box(g,x,-543,14,544,0,trim)
    if(inside)box(g,x+14,-110,379,111,0,trim)
   }
  }
  if(group===14){
   box(g,-half,-199,2*half,199,0,shade)
   for(let j=0;j<3;j++){
    line(g,j===0?trim:light,9,[-half,-254+j*57],[half,-254+j*57])
    line(g,shade,2,[-half,-249+j*57],[half,-249+j*57])
   }
  }else{
   const step=210
   for(let i=-4;i<=4;i++){
    const x=i*step-mod(scroll*.42/unit,step)
    box(g,x,-102,7,101,0,trim)
   }
   box(g,-half,-103,2*half,7,0,trim)
   box(g,-half,-50,2*half,4,0,trim)
  }
  if(group===12||group===13){
   box(g,-half,-76,half*2,23,0,gold)
   for(let x=-half-24;x<half;x+=36)
    poly(g,trim,0,[x,-76],[x+18,-76],[x+34,-53],[x+16,-53])
  }
  g.restore()
  g.save();g.globalAlpha=group===12?.14:.24;g.fillStyle=cream;g.fillRect(0,0,w,horizon);g.restore()
  g.fillStyle=floor;g.fillRect(0,horizon,w,h-horizon)
  g.save()
  g.beginPath();g.rect(0,horizon,w,h-horizon);g.clip()
  g.globalAlpha=.32
  const step=100*zoom
  for(let x=-mod(scroll,step);x<w+step;x+=step)
   line(g,shade,1.2,[x,horizon],[x,h])
  for(let y=horizon-mod(cos(tilt)*z*.15,step*.32);y<h;y+=step*.32)
   line(g,shade,1.2,[0,y],[w,y])
  if(group===15&&id!=='rail'){
   for(let x=-mod(scroll,step*2);x<w;x+=step*2)
    box(g,x,horizon+15*unit,step*1.2,10*unit,0,cream)
  }
  g.restore()
 }
 const camera=new Map()
 function bounds(id,pair,view){
  const key=[id,pair,view].join('/')
  if(camera.has(key))return camera.get(key)
  let x0=1e4,x1=-1e4,y0=1e4,y1=0
  function include(x,y,r=0){x0=min(x0,x-r);x1=max(x1,x+r);y0=min(y0,y-r);y1=max(y1,y+r)}
  const count=id==='escape'?54:14
  for(let j=0;j<=count;j++){
   const scene=S.project(S.sample(id,j/count,pair),view)
   for(const {p,origin:[x,y]} of scene.list){
    include(x+p.face[0],y+p.face[1],40)
    include(x+p.hip[0],y+p.hip[1],30)
    for(const l of p.legs){include(l.knee[0]+x,l.knee[1]+y,14);include(l.foot[0]+x,l.foot[1]+y,23)}
    for(const l of p.arms){include(l.elbow[0]+x,l.elbow[1]+y,14);include(l.hand[0]+x,l.hand[1]+y,30)}
    if(p.tool||p.m.props.bat||p.m.props.weapon||p.m.props.pole){
     const q=p.m.props.weapon||p.m.props.pole||p.m.props.bat
     const length=q.head||q.length||(p.m.props.bat?190:80)
     const tip=scene.world(q.grip.x+length*sin(q.angle),q.grip.y-length*cos(q.angle))
     include(tip[0],tip[1],36)
    }
    if(id==='bat'){
     const {grip,angle}=p.m.props.bat
     include(...(p.bat?.end||scene.world(grip.x+190*sin(angle),grip.y-190*cos(angle))).slice(0,2),16)
    }
   }
  }
  if(id==='ride'||id==='pillion'){const s=sin(view*PI/180);include(35*s,-75,52+115*abs(s));y1=26}
  if(id==='drive'){const s=sin(view*PI/180);include(33*s,-142,113+116*abs(s));y0=-296;y1=17}
  if(id==='rail')y0=-315
  if(id==='board'||id==='exit')y0=min(y0,-411)
  const bounds={x0,x1,y0,y1}
  if(camera.size>2048)camera.clear()
  camera.set(key,bounds);return bounds
 }
 function panel(g,frame,view,x,y,w,h,mode='scene'){
  const {shot,cast,pan}=frame,id=shot.id,{x0,x1,y0,y1}=bounds(id,cast[id==='pillion'?1:0].pair,view)
  const zoom=min(w*.88/max(152,x1-x0),h*.86/max(223,y1-y0))
  const floor=h*.53-(y1+y0)*.5*zoom
  g.save();g.translate(x,y);g.beginPath();g.rect(0,0,w,h);g.clip()
  if(mode==='scene')city(g,shot.group,w,h,min(h*.74,floor-47*zoom),pan,zoom,view,id)
  else if(mode==='plain'){
   g.fillStyle='#fff4db';g.fillRect(0,0,w,h)
   g.fillStyle='#18343414';g.fillRect(0,floor,w,h-floor)
  }
  g.save();g.translate(w/2-(x0+x1)*.5*zoom,floor);g.scale(zoom,zoom)
  S.action(g,frame,view)
  g.restore()
  if(mode!=='alpha'){
   const size=max(17,min(w*.055,h*.057,32))
   box(g,11,11,size*3.45,size*1.55,6,'#102e33ed')
   label(g,view+'°',11+size*1.72,11+size*1.1,size,mint,'center')
  }
  g.restore()
 }
 function page(g,frame,angle=frame.shot.angle){
  const {shot,u}=frame,{number,group}=shot
  const [title,,rows]=S.groups[group-9]
  g.fillStyle=ink;g.fillRect(0,0,900,1600)
  label(g,'F3    /    R'+group,32,55,32,gold)
  label(g,title,866,55,31,mint,'right')
  label(g,shot.label,30,132,53,cream)
  label(g,('0'+number).slice(-2)+'   /   0'+rows.length,868,127,32,gold,'right')
  panel(g,frame,angle,14,162,872,897)
  const alt=angle===180?[90,45]:angle===90?[45,180]:angle===0?[90,315]:[90,0]
  panel(g,frame,alt[0],14,1071,430,435,'plain')
  panel(g,frame,alt[1],456,1071,430,435,'plain')
  box(g,16,1523,868,5,2,'#355055')
  box(g,16,1523,868*u,5,2,gold)
  label(g,shot.pair+'    •    '+shot.site,30,1575,26,mint)
  label(g,'P9    /    24 FPS',868,1575,25,cream,'right')
 }
 const silhouettePalettes={
  dusk:{far:'#c89b82',mid:'#7a5e63',zombie:'#524957',eye:'#f4f0cf',fog:'rgba(255,235,200,0.22)'},
  day:{far:'#8fa8ac',mid:'#4b626d',zombie:'#384b52',eye:'#eef7e8',fog:'rgba(235,245,242,0.24)'},
  night:{far:'#7d5b6e',mid:'#3c2e45',zombie:'#2a2033',eye:'#f2f7c8',fog:'rgba(90,65,95,0.22)'}
 }
 let silCanvas=null
 // Draw any P9 frame as a flat faceless silhouette (no new assets required).
 // opts.eyes=false (default): pure flat silhouette for humans & zombies.
 // opts.eyes=true: adds subtle pale eyes on zombie actors facing the camera.
 function silhouette(g,frame,view,opts={}){
  const {color='#5a5666',alpha=.85,eyes=false,eyeColor='#f4f0cf',blur=0,x=0,y=0,scale=1}=opts
  const size=max(1,Math.ceil(opts.canvasSize||720))
  if(!silCanvas)silCanvas=document.createElement('canvas')
  if(silCanvas.width!==size||silCanvas.height!==size){silCanvas.width=silCanvas.height=size}
  const og=silCanvas.getContext('2d')
  const cx=size*.5,cy=size*.78
  og.save()
  og.setTransform(1,0,0,1,0,0)
  og.clearRect(0,0,size,size)
  og.translate(cx,cy)
  og.scale(scale,scale)
  S.action(og,frame,view)
  og.setTransform(1,0,0,1,0,0)
  og.globalCompositeOperation='source-in'
  og.fillStyle=color
  og.fillRect(0,0,size,size)
  og.globalCompositeOperation='source-over'
  if(eyes){
   const proj=S.project(frame,view)
   for(const v of proj.list){
    if(!v.p.z)continue
    const ang=((v.angle%360)+360)%360
    // Skip rear-facing views where eyes would not be visible.
    if(ang>120&&ang<240)continue
    const w=v.p.limbWidth||1
    const side=sin(ang*PI/180)
    const front=cos(ang*PI/180)
    const fx=v.origin[0]+v.p.face[0]
    const fy=v.origin[1]+v.p.face[1]-4*w
    const ex=fx+side*6.5*w
    const ey=fy+1.5*w
    const spread=max(1.2,abs(front)*4.8*w)
    const r=max(1.4,2.2*w)
    og.save()
    og.translate(cx,cy)
    og.scale(scale,scale)
    og.fillStyle=eyeColor
    if(abs(front)<.35){
     og.beginPath();og.ellipse(ex,ey,r*1.15,r*.78,0,0,2*PI);og.fill()
    }else{
     og.beginPath();og.ellipse(ex-spread,ey,r,r*.72,0,0,2*PI);og.fill()
     og.beginPath();og.ellipse(ex+spread,ey,r,r*.72,0,0,2*PI);og.fill()
    }
    og.restore()
   }
  }
  og.restore()
  g.save()
  g.globalAlpha=alpha
  if(blur>0)g.filter='blur('+blur+'px)'
  g.drawImage(silCanvas,x-cx,y-cy)
  g.restore()
 }
 const colorPresets={
  street_d7_chaos:{label:'D7 Chaos Dusk',tint:'rgba(18,40,48,0.14)',rimStrength:0.75,rimColor:'#14b5b2',palette:'dusk'},
  street_rush_hour:{label:'Rush Hour Warm',tint:'rgba(255,214,150,0.08)',rimStrength:1.0,rimColor:'#14b5b2',palette:'dusk'},
  office_d1:{label:'Office Interior',tint:'rgba(22,38,54,0.10)',rimStrength:0.55,rimColor:'#3bdaca',palette:'day'},
  bts_platform_asok:{label:'Asok Twilight',tint:'rgba(25,58,76,0.16)',rimStrength:1.0,rimColor:'#14b5b2',palette:'day'},
  bts_interior:{label:'BTS Cabin Cool',tint:'rgba(14,48,58,0.14)',rimStrength:0.85,rimColor:'#14c2c4',palette:'night'},
  clean_neutral:{label:'Clean Neutral (No Rim)',tint:null,rimStrength:0.0,rimColor:'#14b5b2',palette:'day'}
 }
 const colorPresetAliases={
  NATURAL:'clean_neutral',
  WARM:'street_rush_hour',
  VIBRANT:{label:'Asset Factory Vibrant',tint:'rgba(255,224,160,0.06)',rimStrength:0.85,rimColor:'#14b5b2',palette:'day'},
  DRAMA:'street_d7_chaos',
  NIGHT:'bts_interior',
  THRILLER:'bts_platform_asok'
 }
 function resolveColorPreset(preset){
  if(!preset)return null
  if(typeof preset!=='string')return preset
  if(colorPresets[preset])return colorPresets[preset]
  const up=preset.toUpperCase()
  const mapped=colorPresetAliases[preset]||colorPresetAliases[up]
  if(!mapped)return null
  return typeof mapped==='string'?(colorPresets[mapped]||null):mapped
 }
 function applyColorPreset(g,preset,w,h){
  const spec=resolveColorPreset(preset)
  if(!spec||!spec.tint)return
  g.save()
  g.fillStyle=spec.tint
  g.fillRect(0,0,w,h)
  g.restore()
 }
 // G5 & P9-R8 -> P9 F3Scenes compatibility adapter (zero duplicate motions).
 const motionAliases={
  idle:'freeze',look:'whip',run:'flee',sprint:'flee',turn:'whip',
  lookBack:'glance',trip:'dodge',fall:'kneel',rise:'riseFront',stagger:'lurch',lunge:'bite',
  idleBreath:'freeze',runPanic:'flee',hurtStagger:'flinch',waveCall:'wave',
  pushForce:'push',zIdleHunch:'drag',zWalkDrag:'drag',zWalkLurch:'lurch',zIdleTwitch:'twitch',
  zAlertTurn:'alert',zWalkReach:'chase',zBiteLunge:'bite',zRunChase:'chase',zRunStagger:'lurch',
  zCrowdPush:'chase',zDeathForward:'kneel',zCrawlDrag:'zCrawl',zRiseUnnatural:'riseFront',
  bellyCrawl:'crawl',getUp:'riseFront',koCollapse:'kneel',brake:'stop'
 }
 function resolveMotion(name){
  if(S.index[name])return name
  if(Object.hasOwn(S.master,name))return S.master[name]
  if(motionAliases[name]&&S.index[motionAliases[name]])return motionAliases[name]
  return null
 }
 Object.assign(S,{panel,page,bounds,silhouette,silhouettePalettes,colorPresets,colorPresetAliases,resolveColorPreset,applyColorPreset,motionAliases,resolveMotion})
})(F3Scenes)
