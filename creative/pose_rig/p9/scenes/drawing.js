;(function(S){
 const {sin,cos,PI,abs,max,min,atan2,hypot}=Math,rad=PI/180,ink='#171626'
 const clamp=v=>min(1,max(0,v))
 const lifts=new Set(['riseFront','riseBack','crawl','escape'])
 const native=new Set(['squat','sit','vault','bat','punch','kick','guard','knee','dodge','ride','crawl','sneak','pant','flee','stop','zCrawl','drag','chase','bite','lurch','twitch','board','exit'])
 function line(g,color,w,...pts){
  g.strokeStyle=color;g.lineWidth=w;g.beginPath();g.moveTo(...pts[0].slice(0,2))
  for(const p of pts.slice(1))g.lineTo(p[0],p[1])
  g.stroke()
 }
 function poly(g,color,w,...pts){
  g.beginPath();g.moveTo(pts[0][0],pts[0][1])
  for(const p of pts.slice(1))g.lineTo(p[0],p[1])
  g.closePath();g.fillStyle=color;g.fill()
  if(w){g.strokeStyle=ink;g.lineWidth=w;g.stroke()}
 }
 function oval(g,x,y,r,h,color,w=0){
  g.beginPath();g.ellipse(x,y,r,h,0,0,2*PI);g.fillStyle=color;g.fill()
  if(w){g.strokeStyle=ink;g.lineWidth=w;g.stroke()}
 }
 function box(g,x,y,w,h,r,col,border=0){
  g.fillStyle=col;g.beginPath();g.roundRect(x,y,w,h,r);g.fill()
  if(border){g.strokeStyle=ink;g.lineWidth=border;g.stroke()}
 }
 // The original side keys collapse in an axial projection. Keep the plant
 // fixed, open the stance, then carry each strike out of the trunk silhouette.
 function rearFight(p,id,m){
  const w=p.limbWidth
  const [right,left]=p.legs
  function leg(l,knee,ankle){
   l.knee[0]+=knee*w
   for(const q of [l.foot,l.heel,l.toe])q[0]+=ankle*w
  }
  const raised=id==='kick'||id==='knee'
  const lift=raised?clamp((-m.leg[0].ankle.y-22)/210):0
  const strike=lift*lift*(3-2*lift)
  const high=id==='kick'
  leg(right,7+strike*(high?48:39),11+strike*(high?83:33))
  leg(left,-6,-10)
  if(raised){
   // Transfer weight to the planted leg. Compress the projected vertical
   // excursion of the knee as the leg opens to the side.
   for(const q of [p.hip,p.neck,p.face,...p.legs.map(l=>l.h)])q[0]-=17*w*strike
   for(const l of p.arms)for(const q of [l.sh,l.elbow,l.hand])q[0]-=17*w*strike
   right.knee[1]+=strike*(high?34:30)*w
   for(const q of [right.foot,right.heel,right.toe])q[1]+=strike*(high?21:9)*w
   p.shoe=s=>s===-1?-strike*(high?.83:.3):0
  }
  for(const [i,l] of p.arms.entries()){
   const advance=id==='punch'?clamp((m.arm[i].wrist.x-m.neck.x-79)/73):0
   const side=-l.s*w
   l.elbow[0]+=side*(8+advance*7+strike*6)
   l.hand[0]+=side*(2+advance*22+strike*5)
   l.hand[1]-=advance*9
   if(id==='elbow'&&!i){
    l.hand[0]=max(l.hand[0],p.face[0]+32*w)
    l.hand[1]=max(l.hand[1],p.face[1]+9*w)
   }
  }
 }
 // Direct the bat across the plane of the rear view. Both fists and the
 // camera use the same projected handle and barrel, even when it crosses.
 function rearBat(p,u,pin){
  const smooth=(start,end)=>{
   const t=clamp((u-start)/(end-start))
   return t*t*(3-2*t)
  }
  const load=smooth(.02,.28),swing=smooth(.29,.66),reset=smooth(.69,.99)
  const w=p.limbWidth
  const arc=.67+.43*load-2.38*swing+1.95*reset
  const dx=sin(arc),dy=-cos(arc)
  const x=p.neck[0]+w*(31+6*load-74*swing+68*reset)
  const y=p.neck[1]+w*(18-9*load+21*swing-12*reset)
  const at=d=>[x+dx*d*w,y+dy*d*w,p.neck[2]-30]
  for(let i=0;i<2;i++){
   const l=p.arms[i]
   const wrist=at(i?-6:6)
   wrist[0]-=dy*7.9*w;wrist[1]+=dx*7.9*w
   pin(i,wrist)
   l.elbow[0]=l.sh[0]-l.s*12*w+x*.26
   l.elbow[1]=p.neck[1]+w*39
  }
  return {start:at(-16),end:at(85),rotation:arc-PI/2}
 }
 function project(frame,view){
  const {shot:{id},cast,u}=frame
  const yaw=view*rad,s=sin(yaw),c=cos(yaw)
  const low=['riseFront','riseBack','crawl','zCrawl'].includes(id)
  const pitch=(low?.39:id==='escape'?.31:.15)*c*c
  const C=cos(pitch),D=sin(pitch)
  const world=(x,y=0,lane=0)=>[(x*s+lane*c)/2,(y*C+(x*c-lane*s)*D)/2,((x*c-lane*s)*C-y*D)/2]
  const profile=view===90||view===270
  const list=cast.map((a,j)=>{
   const {m,rig}=a,angle=(view+a.angle+720)%360
   const p=F3Motion.project(angle,a.key,u,rig,m,{elevation:pitch})
   p.z=rig.zombie
   p.head+=a.look*rad
   const origin=world(a.x,a.y,a.lane)
   const local=(x,y,z)=>world(x,y,z).map((q,i)=>q-origin[i])
   const size=p.limbWidth
   function pin(i,q,w=1){
    const {hand,elbow}=p.arms[i]
    for(let n=0;n<3;n++){
     const diff=(q[n]-hand[n])*w
     hand[n]+=diff;elbow[n]+=diff*.42
    }
   }
   a.targets.forEach(({x,y,lane,k},i)=>pin(i,local(x,y,lane),k))
   if(['head','sob','call'].includes(id)){
    const both=id==='head'||id==='cover'
    for(let i=0;i<(both?2:1);i++){
     const sign=i?1:-1
     const x=(id==='sob'?12:id==='call'?2:-5)*size
     const y=(id==='sob'?5*cos(u*6*PI)+4:id==='call'?7:-10)*size
     const spread=id==='sob'?14:36
     pin(i,local(m.ear.x+x,m.ear.y+y,sign*spread*size),clamp((u-.1)/.24))
    }
   }
   if(id==='rail')pin(0,local(112,-433,abs(c)>.95?-88:s*c>0?50:-50),1)
   if(id==='laugh'){
    pin(0,local(m.hip.x+27,m.hip.y-62,-4))
    pin(1,local(m.hip.x+32,m.hip.y-52,15))
   }
   if(id==='shake')for(let i=0;i<2;i++)pin(i,local(m.arm[i].wrist.x,m.arm[i].wrist.y,(i?1:-1)*23))
   if(id==='cover')for(let i=0;i<2;i++)pin(i,local(m.ear.x+14,m.ear.y-13,(i?1:-1)*29),clamp((u-.1)/.35))
   if(id==='scroll')pin(1,[p.arms[0].hand[0]+8,p.arms[0].hand[1]-4+4*cos(u*8*PI),p.arms[0].hand[2]],.88)
   if(id==='bat')for(let i=0;i<2;i++)pin(i,local(m.arm[i].wrist.x,m.arm[i].wrist.y,(i?1:-1)*8))
   if(id==='ride'||(id==='pillion'&&!j))for(let i=0;i<2;i++)pin(i,local(162,-320,(i?1:-1)*70))
   if(id==='pick'&&u>.45&&u<.57)pin(0,local(128*m.bones.thigh/124,-12,-56),clamp(min(u-.45,.57-u)*24))
   if(view===180&&frame.shot.group===14&&id!=='spin'){
    rearFight(p,id,m)
    if(id==='bat')p.bat=rearBat(p,u,pin)
   }
   const rearDriver=view===180&&(id==='ride'||id==='pillion')&&!j
   if(view===180&&(id==='ride'||id==='pillion')){
    // The R6.1 grip centre sits 42/34 wrist widths above the wrist.
    if(rearDriver)for(const arm of p.arms)arm.hand[1]+=7.9*size
    // Offset the passenger's upper body just enough to see the driver.
    const lean=sin(u*PI*2-(j?.4:0))*4-(j?13:0)
    p.face[0]+=lean*1.25;p.neck[0]+=lean
    for(const arm of p.arms){arm.sh[0]+=lean;arm.elbow[0]+=lean*.56}
    for(const l of p.legs){
     l.knee[0]=-l.s*(j?45:33)
     l.knee[1]=(j?-84:-97)-origin[1]
     const x=-l.s*(j?45:34),y=(j?-39:-52)-origin[1]
     const dx=x-l.foot[0],dy=y-l.foot[1]
     for(const q of [l.foot,l.toe,l.heel]){q[0]+=dx;q[1]+=dy}
    }
   }
   const actualView=Math.round(angle/45)%8*45
   const regular=p.palm
   p.palm=(g,sign,skin)=>{
    const i=sign===1?1:0,{elbow,hand}=p.arms[i]
    let pose=a.hands[i]
    if(a.phone==='held'&&i===0)pose='grip'
    if(!pose&&lifts.has(id)&&a.m.arm[i].wrist.y>-35){
     g.save();g.translate(hand[0],hand[1]);g.scale(size,size)
     box(g,s>=0?-4:-13,-3,17,7,3,skin,1);g.restore();return
    }
    if(!pose)return regular(g,sign,skin)
    const rot=rearDriver?0:p.bat?.rotation??atan2(hand[0]-elbow[0],elbow[1]-hand[1])
    const opts={side:i?'left':'right',view:actualView,width:6.4*size,angle:rot,skin,x:hand[0],y:hand[1]}
    if(pose==='point'||pose==='claw'){
     g.save();g.translate(hand[0],hand[1]);g.rotate(rot);g.scale(size*(i?1:-1),size)
     if(pose==='point'){
      box(g,-5,-12,11,13,3,skin,1.1)
      box(g,-5,-24,3.8,16,1.8,skin,1)
      line(g,ink,.7,[1,-10],[1,-5],[5,-4]);line(g,ink,.6,[-2,-5],[4,-3])
     }else{
      oval(g,0,-5,5,7,skin,1)
      for(let d=-2;d<=2;d++){
       const pts=[[d*1.9,-6],[d*3.5,-16+abs(d)*2],[d*3.2+2,-20+abs(d)*2]]
       line(g,ink,3.3,...pts);line(g,skin,1.8,...pts)
      }
     }
     g.restore();return
    }
    if(a.phone==='held'&&i===0){
     F3Hands.draw(g,pose,{...opts,angle:0,layer:'base'})
     phone(g,hand[0],hand[1]-11*size,0,size)
     F3Hands.draw(g,pose,{...opts,angle:0,layer:'cover'})
    }else F3Hands.draw(g,pose,opts)
   }
   const useMaster=profile&&(native.has(id)||id==='pillion'&&!j)&&!a.look&&!a.angle
   return {a,p,origin,useMaster,angle,depth:origin[2],local}
  })
  return {list,world,profile,yaw,s,c,id,u,frame}
 }
 function phone(g,x,y,ang,scale=1){
  g.save();g.translate(x,y);g.rotate(ang);g.scale(scale,scale)
  box(g,-7,-13,14,26,2,'#1c1d32',1.3)
  box(g,-5.5,-10,11,18,1,'#59d3cf');box(g,-4,-8,8,6,1,'#fbf3c9')
  box(g,-4,0,6,1,0,'#142843');box(g,-4,3,8,1,0,'#142843')
  oval(g,0,10,1,1,'#ffeecc');g.restore()
 }
 function shadow(g,scene,v){
  const {a,p,origin}=v
  if(scene.id==='carry'&&v===scene.list[1])return
  if(['board','exit','drive'].includes(scene.id))return
  if(scene.id==='ride'||scene.id==='pillion'){
   if(scene.profile&&v===scene.list[0])oval(g,30*scene.s,0,150,8,'#1b23372c')
   return
  }
  if(['crawl','zCrawl','riseFront','riseBack','kneel'].includes(scene.id)&&a.m.hip.y>-160)
   oval(g,origin[0]+p.hip[0],origin[1]+p.floor,48+80*abs(scene.s),9,'#1b233726')
  const f=p.floor+origin[1],h=p.hip[0]+origin[0]
  oval(g,h,f,54,6,'#1b23372c')
  for(let i=0;i<2;i++){
   const l=p.legs[i],foot=a.m.leg[i]
   if(max(foot.heel.y,foot.toe.y)>-20)oval(g,l.foot[0]+origin[0]+5*scene.s,l.foot[1]+origin[1]-foot.ankle.y*.5,16,3,'#231c3340')
  }
 }
 function body(g,scene,v){
  const {a,p,origin,angle,useMaster}=v,{id}=scene
  g.save();g.translate(origin[0],origin[1])
  if(id==='drive'){
   g.beginPath();g.rect(-300,-450,600,364);g.clip()
  }
  if(useMaster){
   a.rig.draw(g,a.m,a.face,{x:0,y:0,flip:angle===270,scale:.5,shadow:false,props:id!=='board'&&id!=='exit'})
  }else{
   P9.drawPart(g,{face:a.face},p,'motion')
   // Bring the wrist in front of the near cheek when touching the face.
   if(['call','head','sob','cover','scroll','bat'].includes(id)&&scene.u>.15&&!(id==='bat'&&scene.c<0)){
    const skin=p.z?'#c2aa65':p.m.profileSpec.id==='R02'?'#ffb461':'#fca04b'
    for(const arm of p.arms){
     if(arm.s*scene.s>.2&&id!=='bat')continue
     if(arm.s===1&&!['head','cover','bat'].includes(id))continue
     g.save();p.palm(g,arm.s,skin);g.restore()
    }
   }
  }
  g.restore()
 }
 function action(g,frame,view){
  const scene=project(frame,view)
  g.save();g.lineJoin=g.lineCap='round'
  for(const v of scene.list)shadow(g,scene,v)
  S.props(g,scene,false)
  const order=[...scene.list].sort((a,b)=>a.depth-b.depth)
  if(scene.id==='carry'||scene.id==='pillion')order.sort((a,b)=>(scene.profile?-1:scene.c)*(a.a.x-b.a.x))
  for(const v of order)body(g,scene,v)
  S.props(g,scene,true)
  g.restore()
  return scene
 }
 Object.assign(S,{project,action,art:{box,oval,line,poly,phone}})
})(F3Scenes)
