globalThis.Proof=(()=>{
 const S=F3Scenes,A=PropAttachment,cast=['W05/T05','07/07A','04/04A']
 const canvas=document.createElement('canvas'),g=canvas.getContext('2d')
 canvas.width=540;canvas.height=960
 const cases=['pick','scroll','call','eatDrink','f3.walk']
 const pickup=[{frame:0,state:'placed',anchor:'world'},{frame:36,state:'pickup',anchor:'rightHand'},{frame:48,state:'held',anchor:'rightHand'}]
 const stow=[{frame:0,state:'held',anchor:'rightHand'},{frame:20,state:'use',anchor:'rightHand'},{frame:46,state:'held',anchor:'rightHand'},{frame:67,state:'stored',anchor:'pocket'}]
 function mesh(c,key,x,y,height,yaw,pivot){
  const faces=[],cs=Math.cos(yaw),sn=Math.sin(yaw)
  let lo=Infinity,hi=-Infinity
  for(const [pts,ids,col] of meshes[key]){
   const points=[]
   for(let i=0;i<pts.length;i+=3){
    const [a,b,d]=pts.slice(i,i+3)
    points.push([cs*a+sn*d,b,cs*d-sn*a]);lo=Math.min(lo,b);hi=Math.max(hi,b)
   }
   for(let i=0;i<ids.length;i+=3){
    const tri=ids.slice(i,i+3).map(j=>points[j])
    faces.push({tri,col,z:tri.reduce((s,v)=>s+v[2],0)})
   }
  }
  c.save();c.translate(x,y)
  const k=height/(hi-lo)
  for(const {tri,col} of faces.sort((a,b)=>a.z-b.z)){
   c.fillStyle=c.strokeStyle=col;c.lineWidth=.22;c.beginPath()
   for(const [a,b] of tri)c.lineTo(a*k,(hi-b)*k-height*pivot)
   c.closePath();c.fill();c.stroke()
  }
  c.restore()
 }
 function draw(index,shot,f,angle=null){
  const pair=cast[index],id=cases[shot],wear=shot===4
  const view=angle??[90,45,90,90,0][shot]
  const u=wear?f/48:shot===2?Math.max(0,Math.min(.36,f*.015,(64-f)*.015)):f/71
  const sample=(phase)=>S.project(S.sample(id,phase,pair),view).list[0]
  const v=sample(u),p=v.p,w=p.limbWidth,pts=A.anchors(p)
  const ref=S.project(S.sample('call',0,pair),0).list[0]
  const z=698/(-ref.p.face[1]+42),floor=827
  const ca=Math.cos(p.yaw),sa=Math.sin(p.yaw)
  const bg=g.createLinearGradient(0,0,0,960);bg.addColorStop(0,'#122b40');bg.addColorStop(.84,'#719ba0');bg.addColorStop(1,'#254358')
  g.fillStyle=bg;g.fillRect(0,0,540,960)
  g.fillStyle='#18394a33';for(let i=0;i<6;i++)g.fillRect(i*105,0,6,780)
  g.fillStyle='#18394a55';g.fillRect(0,780,540,180)
  g.font='bold 21px sans-serif';g.fillStyle='#ffcc78';g.fillText('02   /   ATTACHMENT     •     '+pair,27,47)
  g.save();g.translate(shot===0?204:260,floor);g.scale(z,z)
  g.fillStyle='#10243570';g.beginPath();g.ellipse(0,0,57,7,0,0,Math.PI*2);g.fill()
  let finish,r,contact=null,draws=0,front=null
  const pos=(a)=>[a[0],a[1],a[2]]
  if(shot===0){
   const world=v.local(128*v.a.m.bones.thigh/124,-12,-56)
   r=A.resolve(pickup,f,p,world)
   if(f===36)contact=A.distance(world,r.pos)
  }
  if(shot===1)r=A.resolve(example.events,f,p,null,18)
  if(shot===2){
   r=A.resolve(stow,f,p)
   if(f===67)contact=A.distance(pts.pocket,pts.rightHand)
  }
  if(wear)r={state:'held',owner:'leftHand',pos:pts.leftHand,visible:true}
  function phone(c){
   const turn=shot===0?A.smooth((f-36)/13):1
   const hide=shot===2?A.smooth((f-61)/6):0
   c.save();c.translate(r.pos[0],r.pos[1]);c.rotate((turn-1)*Math.PI/2)
   // Keep device width fixed in hand. Turn the blank back toward the camera in rear shots.
   if(shot===2)c.translate(-4*w*A.smooth(u/.32),0)
   if(wear&&ca<-.2)S.art.box(c,-6*w,-19*w,12*w,23*w,2,'#354355',1)
   else {if(hide){c.beginPath();c.rect(-20,-30*w,40,(37-30*hide)*w);c.clip()} S.art.phone(c,0,-7*w*turn,0,w*.84)}
   c.restore();draws++
  }
  if(r?.owner==='world')phone(g)
  const hand=(c,k,skin)=>{
   if(!r||!r.visible||r.owner!==k)return false
   const h=pts[k],opts={skin,side:k==='leftHand'?'left':'right',x:h[0],y:h[1],view,width:6.4*w,angle:0}
   F3Hands.draw(c,'grip',{...opts,layer:'base'})
   const top=()=>{phone(c)
   F3Hands.draw(c,'grip',{...opts,layer:'cover'})}
   if(shot===1)finish=top;else top()
   return true
  }
  function torso(c,layer){
   if(!wear)return
   const near=layer==='near'
   if(near===(ca>=0)){
    const a=pts.neck
    mesh(c,'staff_lanyard_badge',a[0]+sa*13*w,a[1]+2*w,51*w,p.yaw,0)
    front=near
   }
   if(near===(sa>=0)){
    mesh(c,'walkie_talkie',pts.pocket[0]+sa*12*w-ca*3*w,pts.pocket[1]-12*w,38*w,p.yaw,0.62)
   }
   if(near===(ca<0)){
    const a=pts.back
    c.save();c.translate(a[0],a[1]);c.scale((sa<-.1?-1:1)*Math.max(.45,Math.abs(ca))*w,w)
    c.drawImage(bag,27,811,447,592,-25,-28,50,66);c.restore()
   }
  }
  A.paint(g,v,shot===3?null:hand,torso)
  if(finish)finish()
  if(shot===3){
   const h=pts.rightHand,a=p.gripAngle
   const grip=[h[0]+Math.sin(a)*8*w,h[1]-Math.cos(a)*8*w,h[2]]
   r={state:v.a.drink>.8?'use':'held',owner:'rightHand',pos:grip,visible:true}
   if(v.a.drink>.99)contact=Math.hypot(grip[0]+Math.sin(p.drinkTilt)*24*w-p.lip[0],grip[1]-Math.cos(p.drinkTilt)*24*w-p.lip[1])
  }
  g.restore()
  g.fillStyle='#f9ead1';g.font='bold 24px sans-serif'
  g.fillText(wear?'WEAR   /   '+view+'°':id.toUpperCase()+'   /   '+r.state.toUpperCase(),26,903)
  g.font='16px sans-serif';g.fillText('P9    •    '+r.owner+'    /    INTERNAL',26,932)
  const h=pts[r.owner],d=h?A.distance(h,r.pos):null
  const face=Math.hypot(r.pos[0]-p.face[0],r.pos[1]-p.face[1])
  const trunk=[p.neck,p.hip],vY=(r.pos[1]-p.neck[1])/(p.hip[1]-p.neck[1])
  const axis=A.mix(...trunk,vY)
  return {pair,id,view,f,owner:r.owner,state:r.state,pos:pos(r.pos),visible:r.visible,
   delta:d,contact,draws,front,faceRisk:r.visible&&face<26*w,
   torsoRisk:r.visible&&vY>0&&vY<1&&Math.abs(axis[0]-r.pos[0])<15*w&&Math.abs(axis[2]-r.pos[2])<10*w}
 }
 const jpeg=()=>canvas.toDataURL('image/jpeg',.95).split(',')[1]
 return {draw,jpeg,canvas}
})()
