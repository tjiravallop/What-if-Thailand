const canvas=document.createElement('canvas')
canvas.width=1080;canvas.height=656
const g=canvas.getContext('2d')
const rig=F3Wardrobe.bind('02','02A')
function drawPilot(points,frame,count,startX,batch=null){
 const abc=batch?.compare
 let baseline
 const label=(text,x,y,size,color='#e7edf6')=>{
  g.font='600 '+size+'px sans-serif';g.fillStyle=color;g.fillText(text,x,y)
 }
 g.fillStyle='#101720';g.fillRect(0,0,1080,656)
 label('WHAT IF THAILAND    /    MOTION LAB',32,42,21,'#fbc562')
 label('CMU '+(batch?.id||'02_01')+'   •   24 FPS   /   F'+String(frame).padStart(2,'0'),735,42,18)
 for(const [j,base,title] of [[0,65,'BVH   /   SOURCE'],[1,65,'RIG F   /   65°'],[2,0,'RIG F   /   FRONT']]){
  const angle=abc?abc.angle:batch&&j?(base+batch.yaw+360)%360:base
  const yaw=angle*Math.PI/180,c=Math.cos(yaw),s=Math.sin(yaw)
  const project=([x,y,z])=>[x*c+z*s,-y,z*c-x*s]
  const diff=(a,b)=>a.map((x,i)=>x-b[i])
  const delta=(a,b)=>project(diff(points[b],points[a]))
  const x=j*356+12
  g.fillStyle='#1b2633';g.fillRect(x,72,344,510)
  const caption=!j?'ORIGINAL   /   '+batch?.group.toUpperCase()+(batch?.group==='turn'?' 180°':''):
    (batch?.hybrid?'C   /   ':'BVH   /   ')+(j===1?'65°':'FRONT')+(batch?.group==='turn'?' START':'')
  label(abc?['A    /    ORIGINAL','B    /    BVH 01','C    /    F3 ARMS'][j]:batch?caption:title,x+24,108,18,(batch?.hybrid&&j||abc&&j===2)?'#64e4d3':'#a8bccd')
  g.save();g.translate(x+172,544);g.scale(1.42,1.42)
  g.fillStyle='#0d1421';g.beginPath();g.ellipse(0,6,88,9,0,0,2*Math.PI);g.fill()
  const sides=['Right','Left']
  if(!j&&batch){
   const motion=batch.group
   const cycle=motion==='walk'||motion==='run'
   const u=cycle?(frame/(24*F3Rig.actions[motion].seconds))%1:frame/(count-1)
   const m=rig.sample(motion,u)
   const view=abc?angle:motion==='turn'?(425-Math.acos(Math.max(-1,Math.min(1,m.face)))*180/Math.PI)%360:65
   const pose=WitMotion.projectMaster(rig,{motion,m},view)
   g.translate(-pose.hip[0],-Math.max(...pose.legs.map(l=>l.foot[1]))-7)
   P9.drawPart(g,{angle:view,pair:'02/02A',face:'worry',motion},pose,'motion')
  }else if(!j){
   g.lineCap='round'
   for(const side of sides){
    for(const chain of [['Hips',side+'UpLeg',side+'Leg',side+'Foot',side+'ToeBase'],['Neck',side+'Arm',side+'ForeArm',side+'Hand'],['Hips','Neck','Head']]){
     g.strokeStyle=chain[1]==='Neck'?'#ffffff':side==='Left'?'#64e4d3':'#ffbf63'
     g.lineWidth=3;g.beginPath()
     for(const k of chain){
      const [a,b]=delta('Hips',k),u=a*7.4,v=b*7.4-123
      g.lineTo(u,v);g.fillStyle=g.strokeStyle;g.fillRect(u-3,v-3,6,6)
     }
     g.stroke()
    }
   }
  }else{
   // A single static rig sample supplies the proportions; no native walking cycle.
   const p=F3Motion.project(angle,'idleBreath',0,rig,rig.sample('idleBreath',0),{elevation:0})
   const native=batch?.hybrid||(j===2&&abc)
   function drive(l,keys,bones){
    const lengths=keys.slice(1).map((k,i)=>Math.hypot(...diff(l[k],l[keys[i]])))
    lengths.forEach((length,i)=>{
     const axis=diff(points[bones[i+1]],points[bones[i]])
     // The F3 hip span is narrower relative to shoe width than CMU.
     // Damp cross-body swing before normalization; retain depth and stride.
     if(keys[0]==='h')axis[0]*=.42
     const v=project(axis),norm=Math.hypot(...v)
     if(!(norm>0&&length>0))throw Error('Zero segment')
     const end=l[keys[i+1]]
     v.forEach((d,k)=>end[k]=l[keys[i]][k]+length*d/norm)
     if(Math.abs(Math.hypot(...diff(end,l[keys[i]]))-length)>1e-6)throw Error('Bone drift')
    })
   }
   sides.forEach((side,i)=>{
    const arm=p.arms[i],leg=p.legs[i]
    if(!native){
     drive(arm,['sh','elbow','hand'],['Arm','ForeArm','Hand'].map(k=>side+k))
     if(batch?.group==='turn')arm.layer=arm.sh[2]
     else if(angle===0&&batch?.running){
      arm.advance=.65
      arm.layer=1000
     }else if(angle===0)frontSwing(arm,i?1:-1,delta(side+'Arm',side+'Hand')[2])
    }
    drive(leg,['h','knee','foot','toe'],['UpLeg','Leg','Foot','ToeBase'].map(k=>side+k))
    // Keep the near thigh behind the belt, retaining near/far leg order.
    const z=(leg.knee[2]+leg.foot[2]+leg.h[2])/3
    leg.layer=Math.min(z-6,(p.hip[2]+p.neck[2])/2-1)
    const v=diff(leg.toe,leg.foot)
    leg.heel=leg.foot.map((x,k)=>x-.32*v[k])
    const toe=delta(side+'Foot',side+'ToeBase')
    p.m.leg[i].angle=Math.atan2(toe[1],Math.hypot(toe[0],toe[2]))-.23
   })
   let hands=0
   p.palm=(ctx,sign,skin)=>{
    const i=sign>0?1:0,side=sides[i],{hand,elbow}=p.arms[i]
    const axis=delta(side+'Hand',side+'HandIndex1')
    if(Math.hypot(...axis)<1e-6)throw Error("Missing hand direction")
    const forearm=diff(hand,elbow)
    const heading=v=>Math.atan2(v[0],-v[1])
    const turn=heading(axis)-heading(forearm)
    // Limit wrist deviation when the camera foreshortens a hand.
    const bend=Math.max(-.48,Math.min(.48,Math.atan2(Math.sin(turn),Math.cos(turn))))
    // The frontal finger ray includes sideways knuckle offset, not wrist yaw.
    const frontal=angle===0&&batch?.group!=='turn'
    const rotation=heading(forearm)+(frontal?.09*Math.tanh(bend*2):bend)
    if(!Number.isFinite(rotation))throw Error('Invalid wrist')
    if(frontal)frontPalm(ctx,hand,rotation,sign,skin,p.limbWidth,p.arms[i].advance)
    else relaxedHand(ctx,hand,rotation,sign,angle,skin,p.limbWidth,axis)
    hands++
   }
   if(abc||native){
    const lower=JSON.stringify([p.hip,p.legs,p.m.leg])
    if(!abc||j===1)baseline=lower
    if(native){
     const palm=applyNativeArms(p,angle,native)
     p.palm=(...args)=>{hands++;palm(...args)}
     if(JSON.stringify([p.hip,p.legs,p.m.leg])!==baseline)throw Error('Leg mismatch')
    }
   }
   const floor=Math.max(...p.legs.map(l=>l.foot[1]))
   const sway=points.Hips[0]-startX
   g.translate(4*c*sway,-floor-7)
   g.rotate(.025*(points.Neck[0]-points.Hips[0])*c)
   P9.drawPart(g,{angle,pair:'02/02A',face:'worry',motion:'idleBreath'},p,'motion')
   if(hands!==2)throw Error('Both hands required')
   if(p.legs.some(l=>!(l.layer<(p.hip[2]+p.neck[2])/2)))throw Error('Belt overlap')
  }
  g.restore()
 }
 g.fillStyle='#344256';g.fillRect(32,609,1016,4)
 g.fillStyle='#ffca66';g.fillRect(32,609,1016*(frame+1)/count,4)
 if(batch){
  label(batch.hybrid?'C    /    BVH LEGS + F3 ARMS     •     '+batch.title.toUpperCase()+'     /     IN PLACE     •     INDEPENDENT REFERENCE':abc?batch.title.toUpperCase()+'   /   '+abc.angle+'°     •     B + C   SAME LEGS     /     C   NATIVE F3 ARMS + HANDS':'RIG F    /    02 + 02A      •      '+batch.title.toUpperCase()+'      /      IN PLACE      •      REFERENCE TIMING INDEPENDENT',32,640,14,'#a8bccd')
  return canvas.toDataURL('image/jpeg',.94).split(',')[1]
 }
 label('INTERNAL REVIEW     /     IN-PLACE WALK',32,640,14,'#a8bccd')
 return canvas.toDataURL('image/png').split(',')[1]
}

// The CMU track gives a hand axis, not four articulated fingers.
// Curl the three phalanges progressively; keep the fingers together at rest.
function relaxedHand(ctx,hand,angle,sign,view,skin,width,axis){
 ctx.save()
 ctx.translate(hand[0],hand[1]);ctx.rotate(angle-Math.PI)
 const edge=view===0
 ctx.scale(width*(edge?.76:1)*sign,width)
 ctx.lineCap='round';ctx.lineJoin='round'
 const palm=new Path2D('M-4 -1 Q-6 4 -5 10 Q-1 13 5 10 L4 -1Z')
 const thumb=new Path2D('M-3 3 Q-7 5 -6 11 L-5 13')
 const curl=.22+.09*Math.tanh(axis[2]*2)
 const fingers=[]
 for(let j=0;j<4;j++){
  let x=-3.65+j*2.4,y=8.7
  const line=new Path2D()
  line.moveTo(x,y)
  const len=[8.8,9.5,8.7,7][j]
  for(const [k,fraction] of [.48,.30,.22].entries()){
   const tilt=(edge?.8:0.26)*sign*curl*(k+1)+(.02*(j-1))
   x+=Math.sin(tilt)*fraction*len
   y+=Math.cos(tilt)*fraction*len
   line.lineTo(x,y)
  }
  fingers.push(line)
 }
 for(const outline of [true,false]){
  ctx.strokeStyle=outline?'#161829':skin
  ctx.lineWidth=outline?4.2:2.4
  for(const line of fingers)ctx.stroke(line)
  ctx.lineWidth=outline?1.7:.4
  ctx.fillStyle=skin;ctx.fill(palm);ctx.stroke(palm)
 }
 ctx.strokeStyle='#a85f39';ctx.lineWidth=.54
 for(let j=0;j<3;j++){
  const x=-2.4+j*2.4
  ctx.beginPath();ctx.moveTo(x,11.4)
  ctx.quadraticCurveTo(x,14,x+(edge?2:.65)*sign,16-j*.25);ctx.stroke()
 }
 ctx.strokeStyle='#161829';ctx.lineWidth=4.7;ctx.stroke(thumb)
 ctx.strokeStyle=skin;ctx.lineWidth=3;ctx.stroke(thumb)
 ctx.restore()
}


// Front projection only: clear the waist on the return stroke and bring
// the hand inward in front of the hip. Preserve both 3D segment lengths.
function frontSwing(a,sign,depth){
 const {sh,elbow,hand}=a
 const advance=Math.max(0,Math.min(1,(depth+2)/6))
 a.advance=advance
 const length=(u,v)=>Math.hypot(...u.map((x,k)=>x-v[k]))
 const upper=length(elbow,sh),lower=length(hand,elbow)
 const uz=elbow[2]-sh[2],lz=hand[2]-elbow[2]
 function place(end,start,len,x,z){
  const y=Math.sqrt(len*len-x*x-z*z)
  if(!Number.isFinite(y))throw Error('Front arm out of reach')
  end.splice(0,3,start[0]+x,start[1]+y,start[2]+z)
 }
 sh[1]+=(.5-advance)*2
 place(elbow,sh,upper,sign*(9-2*advance),uz)
 place(hand,elbow,lower,sign*(1-14*advance),lz*.88)
 // P9 layeredArms places the sleeve root behind the shirt.
 a.layer=1000
}

function frontPalm(ctx,wrist,angle,sign,skin,w,advance){
 ctx.save()
 ctx.translate(wrist[0],wrist[1]);ctx.rotate(angle-Math.PI)
 ctx.scale(sign*w,w*(1-.18*advance))
 ctx.lineJoin='round';ctx.lineCap='round'
 const shape=new Path2D('M-4 -1 Q-5 3 -5 8 L-4 13 Q-4 16 -2 16 Q0 18 2 16 Q4 16 5 13 Q6 7 4 -1')
 ctx.fillStyle=skin;ctx.strokeStyle='#161829';ctx.lineWidth=1.15
 ctx.fill(shape);ctx.stroke(shape)
 ctx.strokeStyle='#a85f39';ctx.lineWidth=.6
 ctx.stroke(new Path2D('M-2 16 L-2 12 M.5 16 L1 12 M3 15 L3.5 12'))
 const thumb=new Path2D('M-4 3 Q-7 6 -6 10 Q-5 12 -3 10 L-2 7')
 ctx.strokeStyle='#161829';ctx.lineWidth=1
 ctx.fill(thumb);ctx.stroke(thumb)
 ctx.restore()
}
