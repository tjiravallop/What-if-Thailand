// P9 R8. Master measurements are halved to P9 units. Ground at y=0.
// u is measured in cycles for walk and normalized time for a one-shot.
globalThis.F3Motion=(()=>{
 const {sin,cos,atan2,PI,hypot,abs}=Math,rad=PI/180
 const names={walk:'เดิน',jump:'กระโดด',roll:'กลิ้งม้วนหน้า',faceDown:'ล้มคว่ำหน้า',faceUp:'ล้มหงายหลัง'}
 const views=[0,45,90,135,180,225,270,315]
 const clamp=x=>Math.max(0,Math.min(1,x))
 function ease(a,b,u){const k=clamp((u-a)/(b-a));return k*k*(3-2*k)}
 const rigs=new Map()
 function actor(pair){
  if(!rigs.has(pair)){
   const rig=F3Wardrobe.bind(...pair.split('/'))
   if(rig.zombie)throw Error('Use a human pair for R8')
   rigs.set(pair,rig)
  }
  return rigs.get(pair)
 }
 function seconds(a){
  const id=a.motion
  if(!Object.hasOwn(names,id))throw Error('Unknown R8 motion '+id)
  const o=F3Wardrobe.outfits.find(o=>o.id===actor(a.pair).outfit)
  return F3Rig.actions[id].seconds/(id==='walk'?F3Rig.profiles[o.profile].cadence:1)
 }
 function pose(a,u){
  const {angle,motion:key,pair}=a
  if(!views.includes(angle)||!Number.isFinite(u)||!Object.hasOwn(names,key))throw Error('Invalid P9 R8 sample')
  const rig=actor(pair),walk=key==='walk'
  const phase=walk?u-Math.floor(u):clamp(u)
  return project(angle,key,phase,rig,rig.sample(key,phase),{cycles:a.inPlace?0:u})
 }
 // Project a caller-sampled Master pose too, including IK and paired actors.
 function project(angle,key,phase,rig,m,{cycles=0,elevation,hasTargets=false,shotId=''}={}){
  const profile=m.profileSpec,walk=key==='walk',jump=key==='jump',roll=key==='roll'
  const zk=(m&&m.id&&/^z[A-Z]/.test(m.id))?m.id:key
  const running=['run','runPanic','zRunChase','zRunStagger'].includes(zk)
  const zIdle=['zIdleHunch','zIdleTwitch','zIdleStop','zAlertTurn'].includes(zk)||['twitch','alert'].includes(shotId)
  const zDrag=zk==='zWalkDrag'||shotId==='drag'
  const zLurch=['zWalkLurch','zRunStagger'].includes(zk)||['lurch','stagger'].includes(shotId)
  const zChase=zk==='zRunChase'||shotId==='chase'
  const zLunge=['zBiteLunge','zWalkReach'].includes(zk)||['bite','lunge'].includes(shotId)
  const zUp=!!(rig.zombie&&!hasTargets&&(zIdle||zDrag||zLurch||zChase||zLunge))
  const zWalk=zDrag||zk==='zWalkLurch'||shotId==='lurch'
  const hWalk=['walkBrisk','walkHeavy','hurtStagger'].includes(key)
  const axialLoc=running||zWalk||hWalk||zUp

  const yaw=angle*rad,side=sin(yaw),across=cos(yaw),oblique=abs(side),axialK=axialLoc?abs(across):0
  const ax=zUp?across*across:0
  const width=profile.torsoWidth,w=profile.limbWidth
  const kid=profile.id==='R04',woman=profile.id==='R02',elder=profile.id==='R05'
  const travel=walk?m.cycleTravel*cycles*.5:0
  // An elevated view keeps the feet, hands and torso legible along the
  // optical axis. Running/zombie upright modes use gentler pitch + true T17 perspective scale (k).
  const away=(key==='faceDown'&&angle===180)||(key==='faceUp'&&angle===0)
  const basePitch=elevation??(walk?.20:axialLoc?.13:jump?.16:roll?.53:away?.36:.65)*across*across
  const pitch=axialLoc?basePitch*.55:basePitch
  const landing=(key==='faceDown'||key==='faceUp')?ease(.38,.86,phase):0
  const C=cos(pitch),S=sin(pitch)
  const beat=2*PI*phase,runSide=sin(beat-.52)
  const zNum=rig.zombie?(parseInt(String(rig.head||'').replace(/\D/g,''),10)||1):1
  const zSide=(zNum%2===1)?-1:1
  const sway=walk?-3.5*width*sin(2*PI*(phase-.035))
   :running?-4.2*width*cos(beat-1.02)
   :zWalk?(-6.4*width*sin(beat-.35)+(zDrag?2.8*width*zSide:0))
   :hWalk?-(key==='hurtStagger'?5.6:3.8)*width*sin(beat-.2)
   :0
  function project(j,lateral=0,weight=1){
   const f=j.x*.5+travel,x=lateral+sway*weight,y=j.y*.5
   const z=f*across-x*side
   if(axialLoc&&axialK>.01){
    // T17 perspective foreshortening: advancing knee/hand grows, trailing limb recedes.
    const focal=zLunge?560:running?580:zWalk?610:zIdle?680:740
    const k=1/Math.max(.70,Math.min(1.38,1-z*axialK/focal))
    const py=(y*C+z*S+134)*k-134
    return [(x*across+f*side)*k,py,z*C-y*S]
   }
   return [x*across+f*side,y*C+z*S,z*C-y*S]
  }
  const hip=project(m.hip),neck=project(m.neck),face=project(m.ear)
  const floor=(m.hip.x*.5+travel)*across*S
  const tilt=m.tilt,lean=m.lean
  const front=cos(lean)*across*C-sin(lean)*S>=0
  const pitchAxis=t=>atan2(side*sin(t),C*cos(t)-S*across*sin(t))
  const facing=cos(tilt)*across*C-sin(tilt)*S
  const head=atan2(side*C,facing)
  const zRear=zUp&&!front
  // Zombie upright height lift (~93-95% of normal human, feet stay planted on y=0).
  const zLiftExtra=zLunge?1.85:zChase?1.25:1.0
  const zNeckLift=(front?13.5:15.5)*w*ax*zLiftExtra
  const zFaceLift=(front?11.5:10.5)*w*ax*zLiftExtra
  if(zUp&&ax>.001){
   hip[1]-=5.5*w*ax*zLiftExtra
   neck[1]-=zNeckLift
   face[1]-=zFaceLift
  }
  const legs=m.leg.map((l,i)=>{
   const s=i?1:-1
   const zLane=zDrag?(i?11.8:8.6):10.2
   const lane=s*(walk?10.5:running?8.8:zWalk?zLane:zUp?10.4:hWalk?10.2:jump?13:14+landing*(i?6:3))*width
   const kneeLane=lane+(running?s*2.6*width*axialK:zWalk?s*(i?2.2:-1.0)*width*axialK:0)
   const hPt=project(l.hip,s*(running?9.6:10)*width)
   const kPt=project(l.knee,kneeLane,.42)
   if(zUp&&ax>.001){
    hPt[1]-=5.5*w*ax*zLiftExtra
    kPt[1]-=2.5*w*ax*zLiftExtra
   }
   return {s,h:hPt,knee:kPt,foot:project(l.ankle,lane,0),heel:project(l.heel,lane,0),toe:project(l.toe,lane,0)}
  })
  const arms=m.arm.map((l,i)=>{
   const s=i?1:-1
   const brace=key==='faceUp'?ease(.2,.65,phase):key==='faceDown'?ease(.18,.57,phase):0
   const reach=jump?ease(.23,.4,phase)*(1-ease(.6,.8,phase)):0
   const contact=roll?ease(.12,.23,phase)*(1-ease(.42,.56,phase)):brace
   if(running||zWalk||zUp){
    const rSwing=Math.tanh((l.wrist.x-m.neck.x)/80)
    const fwd=clamp((l.wrist.x-m.neck.x)/90)
    const isZ=rig.zombie
    const sh=project(l.shoulder,s*20.5*width,.48)
    const elbow=project(l.elbow,s*((isZ?24.5:27.5)-(isZ?2.0:4.8)*rSwing)*width,.42)
    const hand=project(l.wrist,s*((isZ?19.0:22)-(isZ?4.0:9.5)*rSwing)*width,.25)
    sh[0]-=s*rSwing*2.6*width*across
    if(zUp&&ax>.001){
     sh[1]-=zNeckLift
     elbow[1]-=zNeckLift*.78
     hand[1]-=zNeckLift*.62
    }
    if(zDrag){
     const drop=(i===0?4.2:-2.0)*width*axialK*zSide+s*2.6*width*sin(beat)*axialK
     sh[1]+=drop
     elbow[1]+=drop*.85
     hand[1]+=drop*.7+sin(beat+i*1.9)*3.0*width*axialK
     hand[0]+=sin(beat+i*1.5)*3.2*width*axialK
    }else if(running&&!zUp){
     sh[1]+=s*width*1.7*runSide*axialK
    }else if(running&&zUp){
     sh[1]+=s*width*1.5*runSide*axialK
    }
    let handScale=1,forceBehind=false
    if(zUp&&ax>.001){
     if(zIdle){
      if(front)elbow[0]+=s*3*w*ax
     }else if(zLurch){
      if(front){
       elbow[0]+=s*(3+7*fwd)*w*ax
       handScale=1+.20*fwd*ax
       const capY=neck[1]+18*w
       if(hand[1]<capY)hand[1]=capY+(hand[1]-capY)*.15
      }else{
       elbow[0]-=s*(4+10*fwd)*w*ax
       hand[0]-=s*(8+15*fwd)*w*ax
       if(fwd>.12)forceBehind=true
      }
     }else if(zChase){
      const capY=neck[1]+24*w
      if(hand[1]<capY)hand[1]=capY
      if(elbow[1]<sh[1]+18*w)elbow[1]=sh[1]+18*w
      if(front){
       elbow[0]+=s*(3+5*fwd)*w*ax
       handScale=1+.24*fwd*ax
      }else{
       elbow[0]-=s*(4+10*fwd)*w*ax
       hand[0]-=s*(9+15*fwd)*w*ax
       forceBehind=true
      }
     }else if(zLunge){
      if(front){
       const minHandY=neck[1]+(22+(1-fwd)*14)*w
       if(hand[1]<minHandY)hand[1]=minHandY
       const minElbY=sh[1]+17*w
       if(elbow[1]<minElbY)elbow[1]=minElbY
       elbow[0]+=s*(5+6*fwd)*w*ax
       handScale=1+.26*fwd*ax
      }else{
       const minElbY=sh[1]+17*w,minHandY=sh[1]+24*w
       if(elbow[1]<minElbY)elbow[1]=minElbY
       if(hand[1]<minHandY)hand[1]=minHandY
       elbow[0]-=s*(6+11*fwd)*w*ax
       hand[0]-=s*(11+17*fwd)*w*ax
       forceBehind=true
      }
     }
    }
    return {s,sh,elbow,hand,handScale,forceBehind}
   }
   const shoulder=21.2*width,spread=28*width
   const sh=project(l.shoulder,s*shoulder)
   const elbow=project(l.elbow,s*(spread+width*(contact*7+reach*4)),.64)
   const hand=project(l.wrist,s*(spread+width*(contact*6+reach*11)),1-contact)
   if(walk||hWalk){
    // A counter-rotation through the shoulders makes the advancing wrist
    // cross the outline on face-on views, without moving a planted foot.
    const forward=clamp(.45+(l.wrist.x-m.neck.x)/130)
    const twist=(forward-.45)*width*across
    sh[0]-=s*twist*2.5
    sh[1]+=s*width*(key==='hurtStagger'?2.6:1.3)*sin(2*PI*phase)
    elbow[0]-=s*twist*5
    hand[0]-=s*twist*13
    hand[1]-=width*forward*forward*6
   }
   return {s,sh,elbow,hand}
  })
  const p={yaw,phase,m,rig,key,hip,neck,face,head,legs,arms,travel,floor,pitch,front,limbWidth:w,shift:0}
  if(zUp&&ax>.001){
   p.zHeadScale=front?1+(zLunge?.09:.085)*ax:1-.04*ax
   p.zShoulderBoost=1+(front?.065:.04)*ax
   // Alternating left/right neck tilt per zombie ID (~7-9 deg, capped <=12 deg on drag).
   const baseTilt=zDrag?.15:.135
   const zRoll=Math.max(-.205,Math.min(.205,zSide*across*ax*(baseTilt+.03*sin(beat))))
   p.zHeadRoll=(1-ax)*(pitchAxis(tilt)-tilt)+ax*zRoll
  }else if(running&&axialK>.25){
   p.headRoll=runSide*.065*across
  }else if(key==='hurtStagger'&&axialK>.25){
   p.headRoll=sin(beat-.4)*.11*across
  }
  // Shoulder curve and silhouette follow the R7 blocks. A rigid sleeve
  // rotates around the joint instead of following the chest during a reach.
  p.sleeve='M-9 3Q-9 -9 0 -10Q9 -10 9 3L9 26L8 32L10 40L8 44L9 49Q0 52 -9 49L-10 45L-8 39L-9 34Z'
  p.cut={width:width*(1-.20*oblique),outline(hem){
   const waist=woman?17:elder?25:kid?21:20
   const bust=woman?24:elder?24.5:22.7
   const end=(woman?25:23)+Math.max(0,hem-79)*.13
   return 'M-7 0 Q-23 6 -23 14 Q-'+bust+' 31 -'+waist+' 55 Q-'+waist+' 61 -'+end+' '+hem+' Q0 '+(hem+4)+' '+end+' '+hem+' Q'+waist+' 61 '+waist+' 55 Q'+bust+' 31 23 14 Q23 6 7 0Z'
  }}
  p.shoe=s=>m.leg[s>0?1:0].angle*oblique
  // Toe-first fall and heel-first slide expose opposite soles. Use the
  // foot's actual rotation so the tread appears only as it faces camera.
  function sole(g,l){
   const angle=m.leg[l.s>0?1:0].angle
   const show=running&&across<-.5
    ?clamp((angle-.22)/.76)
    :clamp((-sin(angle)*across-.25)/.7)
   if(!show)return
   g.save()
   const liftY=running&&across<-.5?-show*5.5*w:3*w
   g.translate(l.foot[0],l.foot[1]+liftY)
   g.scale(w*(1+.18*show),w*(running&&across<-.5?(.32+.78*show):show*Math.sign(angle)))
   g.beginPath();g.ellipse(0,0,8.4,14,0,0,2*PI)
   g.fillStyle='#242535';g.fill()
   g.lineWidth=1.5;g.strokeStyle='#121620';g.stroke()
   g.strokeStyle='#937d6b'
   for(let y=-8;y<=9;y+=4){
    g.beginPath();g.moveTo(-5,y);g.lineTo(0,y+1.7);g.lineTo(5,y);g.stroke()
   }
   g.restore()
  }
  p.palm=(g,s,skin)=>{
   const i=s>0?1:0,l=m.arm[i],{hand,elbow,handScale=1}=arms[i]
   const glove=['18','20','21','23'].includes(rig.outfit)
   const color=glove?'#343039':skin
   const d=l.hand+PI/2
   let dx=cos(d)*side,dy=sin(d)*C+cos(d)*across*S
   const flat=clamp((32*w+l.wrist.y)/(22*w))
   const along=atan2(hand[0]-elbow[0],elbow[1]-hand[1])
   if(walk||jump||axialLoc){dx=sin(along);dy=-cos(along)}
   if(flat>0&&abs(dx)<.2)dx+=s*.17*flat
   const rot=atan2(dx,-dy)
   const open=(key==='faceDown'||key==='faceUp')&&phase>.25
   if(open&&!glove){
    g.translate(hand[0],hand[1]);g.rotate(rot)
    g.scale(1,1-flat*(1-Math.max(.48,hypot(dx,dy))))
    F3Hands.draw(g,'open',{side:s>0?'left':'right',view:angle,width:w*6.6,skin})
    return
   }
   g.translate(hand[0],hand[1]);g.rotate(rot)
   g.scale(w*handScale*s*(front?1:-1),w*handScale*Math.max(.54,hypot(dx,dy)))
   const outline=new Path2D('M-4 1Q-7 -5 -7 -10Q-6 -12 -4 -10L-4 -15Q-3 -19 0 -18Q5 -18 5 -14L5 -6L4 1Z')
   g.fillStyle=color;g.fill(outline);g.strokeStyle='#151421';g.lineWidth=1.1;g.stroke(outline)
   g.lineWidth=.75;g.stroke(new Path2D('M-4 -10L-2 -7M-1 -17V-12M2 -17V-12'))
  }
  p.paint=(g,{arm,leg,torso,portrait,skin})=>{
   const layers=[]
   function put(z,paint){layers.push({z,paint})}
   // At the edge-on point of a somersault, show the volume of the
   // shoulders even when the neck and hip project onto the same point.
   const trunkZ=(hip[2]+neck[2])*.5
   for(const l of legs){
    const legZ=axialLoc&&oblique<=.3
     ?Math.min(trunkZ-1,(l.knee[2]*.48+l.foot[2]*.42+l.h[2]*.10))
     :(l.knee[2]+l.foot[2]+l.h[2])/3-6
    put(l.layer??legZ,()=>{
     leg(l)
     sole(g,l)
    })
   }
   for(const l of arms){
    const z=l.sh[2]*.32+l.elbow[2]*.38+l.hand[2]*.3
    if(l.forceBehind){
     put(l.layer??Math.min(trunkZ-4,z),()=>arm(l))
    }else if(axialLoc&&oblique<=.3){
     // T17 axial depth sort: back-pumping elbow draws OVER torso at 180°, forward arm draws OVER torso at 0°.
     const armZ=l.elbow[2]*.52+l.hand[2]*.48
     put(l.layer??(armZ>=trunkZ?Math.max(trunkZ+3,armZ):Math.min(trunkZ-3,armZ)),()=>arm(l))
    }else{
     const near=oblique>.3?l.s*side<0:front
     put(l.layer??(near?Math.max(trunkZ+2,z):Math.min(trunkZ-2,z)),()=>arm(l))
    }
   }
   put(trunkZ,()=>{
    const length=hypot(neck[0]-hip[0],neck[1]-hip[1])
    if(length<30*width){
     g.beginPath();g.ellipse(hip[0],(hip[1]+neck[1])/2,22*width,14*width,0,0,PI*2)
     g.fillStyle=F3Wardrobe.outfits.find(o=>o.id===rig.outfit).shirt
     g.fill();g.strokeStyle='#151421';g.lineWidth=1.3;g.stroke()
    }
    torso()
   })
   put((neck[2]+face[2])*.5,()=>{
    g.beginPath();g.moveTo(neck[0],neck[1]);g.lineTo(face[0],face[1])
    g.lineWidth=12*w+2;g.strokeStyle='#151421';g.stroke()
    g.lineWidth=12*w;g.strokeStyle=skin;g.stroke()
   })
   put(face[2]+4,()=>{
    // Roll in screen space, including a reversed sign on left-facing views.
    g.translate(face[0],face[1]);g.rotate(p.zHeadRoll!==undefined?p.zHeadRoll:(p.headRoll??pitchAxis(tilt))-tilt)
    if(away)g.scale(1-landing*.09,1-landing*.21)
    g.translate(-face[0],-face[1])
    portrait()
   })
   for(const layer of layers.sort((a,b)=>a.z-b.z)){g.save();layer.paint();g.restore()}
  }
  return p
 }
 function draw(g,a,u,p=pose(a,u)){
  if(a.angle===90||a.angle===270){
   g.save();g.translate(p.travel*sin(p.yaw),0)
   p.rig.draw(g,p.m,a.face||'worry',{x:0,y:0,scale:.5,flip:a.angle===270,shadow:false})
   g.restore()
  }else P9.drawPart(g,a,p,'motion')
  return p
 }
 return {names,views,seconds,pose,draw,project}
})()
