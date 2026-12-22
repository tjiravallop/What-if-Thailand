// Standing study only. Each renderer owns its master-pose cache.
// Local coordinates are half master units, measured from the floor.
function bodyStudy(previous = false, {frontShoulders=false,handLibrary=null,wardrobe=null} = {}) {
 const ink='#151421',pi=Math.PI,rad=pi/180,{sin,cos}=Math
 // R5.3 only. End of the shirt shoulder in neck space, tangent into
 // the separate sleeve, and the width of the sleeve at the deltoid.
 const shoulders={
  '01':{x:17.2,y:5.8,slope:.50,width:.90},
  '02':{x:19.8,y:5.7,slope:.36,width:.91},
  '03':{x:18.2,y:6.8,slope:.55,width:.90},
  '04':{x:13.1,y:4.1,slope:.48,width:.84},
  teen:{x:16.4,y:5,slope:.44,width:.88},
  broad:{x:23.5,y:6.4,slope:.36,width:.94}
 }
 const cache=new Map()
 function pose(a){
  const id=a.pair
  if((!wardrobe&&!['01/01A','02/02A','03/03A','04/04A'].includes(id))||a.motion!=='idle'||
     (wardrobe&&(!Number.isInteger(a.angle/45)||a.angle<0||a.angle>=360)))
   throw Error('Unsupported study pose '+id+' '+a.motion)
  if(!cache.has(id))cache.set(id,F3Wardrobe.bind(...id.split('/')))
  const rig=cache.get(id),z=rig.zombie,yaw=a.angle*rad
  const o=F3Wardrobe.outfits.find(x=>x.id===rig.outfit)
  const type={R01:'02',R02:'01',R03:'teen',R04:'04',R05:'03',R06:'broad'}[o.profile]
  const m=rig.sample(z?'zIdleHunch':'idleBreath',0)
  const custom=!!wardrobe&&(z||type!==o.id)
  function project(j,x=0){
   return [x*cos(yaw)+j.x*.5*sin(yaw),j.y*.5,j.x*.5*cos(yaw)-x*sin(yaw)]
  }
  const width=m.profileSpec.torsoWidth, stand=Math.abs(cos(yaw))
  const legs=m.leg.map((l,i)=>{
   const s=i?1:-1,x=s*10*width
   const track=x+s*width*stand*9
   return {s,h:project(l.hip,x),knee:project(l.knee,x+stand*s*width*4),foot:project(l.ankle,track),
           toe:project(l.toe,track),heel:project(l.heel,track)}
  })
  if(stand>0)for(const leg of legs){
   const dz=-leg.s*sin(yaw)*stand*8
   leg.foot[1]+=dz-4*stand*Math.abs(sin(yaw))*2
   leg.knee[1]+=dz*.45
  }

  const arms=[-1,1].map(s=>({s,sh:[],elbow:[],hand:[]}))
  const center=project(m.hip), baseNeck=project(m.neck), ear=project(m.ear)
  // Preserve the four approved silhouettes and grade the other cuts by profile.
  if(['01','03','04'].includes(type)){
   const woman=type==='01', kid=type==='04', age=type==='03'
   const lateral=Math.cos(yaw), depth=Math.sin(yaw)
   const breath=z?0:baseNeck[1]-(woman?-203:kid?-153:-195)
   const set=(pt,x,y,z)=>{pt[0]=x*lateral+z*depth;pt[1]=y;pt[2]=z*lateral-x*depth}
   const ny=(woman?-204:kid?-132:-181)+breath*.6
   const hy=woman?-126:kid?-77:-111, lean=age?13:kid?(previous?2:0):1
   set(center,0,hy,0);set(baseNeck,0,ny,lean)
   // Keep the student's ear above the collar. The profile sprite already
   // places the face forward of the ear, so do not add a second lean.
   const rise=previous?(age?12:kid?11:14):(age?15:kid?17.8-1.3*depth*depth:17)
   const forward=age?(previous?4:3):kid?(previous?2:-1):1
   set(ear,0,ny-rise,lean+forward)
   if(age)m.tilt=.135*depth
   if(kid){
    m.headScale=previous?1.19:1.065
    if(!previous)m.tilt=0
   }
   for(const {s,h,knee,foot,toe,heel} of legs){
    const stride=s*(woman?13:age?17:12),off=s*(age?5:3.7)
    const k=age?8:kid?3:1
    set(h,s*(woman?11:age?10.5:7.1),hy,0)
    set(knee,s*(woman?11:age?13:9),hy*.52-2,k+off*.55)
    set(foot,stride,(kid?-7:-9)+s*depth*2.4,-2+off)
    set(heel,stride,0,-10+off);set(toe,stride,0,16+off)
   }

  }
  if(custom){
   const teen=type==='teen',broad=type==='broad',kid=type==='04'
   if(teen||broad||type==='02'){
    // Keep the eye line distinct for a teen, an adult and a broad frame.
    center[1]=teen?-118:broad?-130:-128
    baseNeck[1]=teen?-188:broad?-213:-209
    ear[1]=baseNeck[1]-(teen?16:17)
    center[0]=center[2]=0
    for(const t of [baseNeck,ear]){t[0]=sin(yaw);t[2]=cos(yaw)}
    for(const {s,h,knee,foot,toe,heel} of legs){
     const set=(p,x,y,d)=>p.splice(0,3,x*cos(yaw)+d*sin(yaw),y,d*cos(yaw)-x*sin(yaw))
     set(h,s*10*width,center[1],0)
     set(knee,s*13*width,center[1]*.51-2,2+s*2)
     for(const [pt,y,d] of [[foot,-9,-2],[toe,0,17],[heel,0,-9]])
      set(pt,s*17*width,y,s*4+d)
    }
   }
   if(z){
    const size=kid?.7:1
    for(const [point,amount] of [[baseNeck,15],[ear,23]]){
     point[0]+=sin(yaw)*amount*size
     point[2]+=cos(yaw)*amount*size
     point[1]+=size*7
    }
    m.tilt=.18
   }
  }
  // Relaxed standing study. Left/right attachments share the same 3D landmarks.
  const [shoulder,drop,upper,fore,elbowX,wrist,dzArm]=({
   '01':[19.5,16,37,35,25.6,26.6,-1],
   '02':[22,17,40,38,28.6,28.8,0],
   '03':[21.5,19,35,34,29.5,30,-7],
   '04':[14.8,12.5,24,22.5,19.7,19.8,-1],
   teen:[18.4,15,35,33,24.8,25.4,-1],
   broad:[26,18,41,39,33.8,34,0]
  })[type]
  for(const {s,sh,elbow,hand} of arms){
    const y=baseNeck[1]+drop+(previous?0:type==='04'?1.8:1)
    const spread=sin(yaw)**2*6
    const set=(pt,x,Y,fwd)=>{
     const across=s*(x+spread)
     pt[0]=across*cos(yaw)+fwd*sin(yaw)
     pt[1]=Y
     pt[2]=fwd*cos(yaw)-across*sin(yaw)
    }
    const d=(type==='03'?13:type==='04'?(previous?2:0):1)+(z?(type==='04'?10.5:15):0)
    set(sh,shoulder,y,d+dzArm)
    set(elbow,elbowX,y+upper,d+dzArm-(type==='04'?1.8:3))
    set(hand,wrist,y+upper+fore,d+dzArm+(type==='04'?3.8:5.5))
    if(z){
     // A slack arm and a half-reach retain the infected asymmetry.
     const lift=s===1?.22:.62
     set(elbow,elbowX,y+upper*cos(lift),d+dzArm+upper*sin(lift))
     set(hand,wrist,y+upper*cos(lift)+fore*cos(lift+.36),d+dzArm+upper*sin(lift)+fore*sin(lift+.36))
    }
  }

  // Optional raised forearms for the R6 gesture study. The elbow
  // and wrist remain on the original arm lengths in the drawing plane.
  if(a.gestures){
   if(!handLibrary||!handLibrary.views.includes(a.angle))throw Error('Gesture preview needs the R6.1 library and a supported angle')
   for(const arm of arms){
    const {s,sh,elbow,hand}=arm
    const side=s===1?'left':'right',pose=a.gestures[side]
    if(!pose)continue
    const upperLen=Math.hypot(sh[0]-elbow[0],sh[1]-elbow[1])
    const foreLen=Math.hypot(elbow[0]-hand[0],elbow[1]-hand[1])
    const lateral=s*cos(yaw),forward=sin(yaw)
    const upperAngle=.31*lateral+.17*forward
    const foreAngle=.55*lateral+.80*forward
    elbow[0]=sh[0]+upperLen*sin(upperAngle);elbow[1]=sh[1]+upperLen*cos(upperAngle)
    hand[0]=elbow[0]+foreLen*sin(foreAngle);hand[1]=elbow[1]-foreLen*cos(foreAngle)
    arm.gesture={pose,side,angle:foreAngle*.42,view:a.angle,handle:a.handle}
   }
  }
  return {yaw,head:yaw,arms,legs,hip:center,neck:baseNeck,face:ear,m,rig,type,z,custom}
 }
 function draw(c,a,onlyPart){
  const p=pose(a),{yaw,legs,arms,hip,neck,face}=p
  const id=p.rig.outfit,o=F3Wardrobe.outfits.find(x=>x.id===id)
  const is=(...ids)=>ids.includes(id)
  const {type,custom,z}=p
  const skin=z?'#c2aa65':/^T(1[6-9]|20)$/.test(p.rig.head)?'#ae6032':
    type==='03'?'#edaf6c':type==='01'?'#ffb461':'#fca04b'
  const handColor=is('18','20','21','23')?'#343039':skin
  p.skin=skin
  const sea='#00b4bd',paper='#fff0ce',gold='#ffbd37',shade='#100e2566',fold='#161320a8',light='#fff6d671'
  const {shirt,pants}=o, bare=is('04')
  const front=cos(yaw)>-1e-6,side=sin(yaw),oblique=Math.abs(side),dir=side<0?-1:1
  const join=!previous&&frontShoulders&&front&&oblique<1e-8?shoulders[type]:null
  const shirtY=(hip[1]-neck[1])/80
  // Trace collar to armhole in the shirt's local coordinates. The outer
  // edge and sleeve share their tangent, while the inner seam stays inked.
  function shoulderPath(scaleX){
   const x=join.x/scaleX,y=join.y/shirtY
   const dx=(x-7)*.55,dy=dx*join.slope*scaleX/shirtY
   return {
    left:`M-7 0 Q${-x+dx} ${y-dy} ${-x} ${y}`,
    right:`L${x} ${y} Q${x-dx} ${y-dy} 7 0Z`
   }
  }
  const w=p.m.profileSpec.limbWidth*(type==='01'?.84:type==='03'?.93:type==='04'?.9:1)
  p.limbWidth=w
  if(custom){
   // Graded garment block. Front seams terminate on the exact sleeve
   // tangent. Project a distinct chest and back in profile.
   const width=p.m.profileSpec.torsoWidth*(1-.20*oblique)
   p.cut={width,outline(hem){
    const woman=type==='01',age=type==='03',kid=type==='04'
    const waist=age?26:woman?(is('06','W10','W20')?19:16.9):kid?21:20
    const bust=woman?24:age?24.5:22.8
    const bias=oblique*dir*(woman?5:age?3:1)
    const seam=join&&shoulderPath(width)
    const left=join?seam.left:'M-8 0L-19 6Q-23 10 -23 16'
    const right=join?seam.right:'Q23 10 19 6L8 0Z'
    const hipW=woman?26:age?23:kid?21.5:23
    const hemW=hipW+Math.max(0,hem-79)*.14
    return left+' Q'+(-bust+bias)+' 23 '+(-bust+bias)+' 31 C'+(-bust+bias)+' 42 '+(-waist)+' 46 '+(-waist)+' 56 Q'+(-waist)+' 61 '+(-hemW)+' '+hem+' Q0 '+(hem+4)+' '+hemW+' '+hem+' Q'+waist+' 61 '+waist+' 56 C'+waist+' 46 '+(bust+bias)+' 42 '+(bust+bias)+' 31 Q'+(bust+bias)+' 23 '+(join?join.x/width:23)+' '+(join?join.y/shirtY:16)+' '+right
   }}
  }
  const part=(name,j,fn)=>{
   if(onlyPart && onlyPart!==name)return
   c.save();fn();c.restore()
  }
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

  function pattern(){
   for(let j=-5;j<12;j++)mark('M'+j*8+' -12v140 M-40 '+j*8+'h80',light,.65)
  }
  function segment(key,j,k,wide,fn){
   part(key,j,()=>{
    c.translate(j[0],j[1]);c.rotate(Math.atan2(j[0]-k[0],k[1]-j[1]))
    const len=Math.max(3,Math.hypot(k[0]-j[0],k[1]-j[1]))
    c.scale(wide,len/50);fn(len)
   })
  }
  function leg({s,h,knee,foot,toe,heel}){
   segment('thigh'+s,h,knee,id==='01'?1.08:id==='04'?.7:w,()=>{
    if(id!=='02'&&id!=='04')return
    const shape=path('M-11 -4Q-7 -10 6 -8L12 -4L11 18L8 42L9 49L4 54L-7 53L-9 47L-9 34Z',textile(bare?skin:pants),1.35)
    if(!bare){
     c.save();c.clip(shape);const end=50
     path('M-11 0L7 1L-5 13L4 9L-7 25L-9 35Z M10 4L5 24L10 17Z',fold)
     path('M8 6L6 19L2 20Z M-9 9L-6 4L-8 18Z',light)
     c.translate(0,end);path('M-9 -7L5 -13L-5 -4L6 -6L-8 0Z',shade)
     c.restore()
    }
   })
   segment('shin'+s,knee,foot,id==='01'?.88:w,()=>{
    const shape=path(bare?'M-7 -3L6 -3Q10 9 6 20L4 50L-4 50L-8 14Z':'M-8 -3L6 -4L9 3L8 13L7 30L9 38L7 40L10 47L-9 48L-8 42L-10 41L-8 33L-10 6Z',textile(bare?skin:pants),1.25)
    c.save();c.clip(shape)
    if(!bare){
     path('M-12 1L6 -4L-5 7L4 5L-8 24L-5 17L-8 38L-11 40Z M-11 36L8 30L-2 36L10 42L-4 39L-9 49Z M8 9L4 24L7 22Z',fold)
     path('M-5 1L6 0L-4 4Z M-6 28L-8 13L-5 12Z M-6 43L4 42L-1 45Z',light)
    }else path('M-9 1L6 0L-5 8L-3 28Z','#81353170')
    if(bare)path('M-12 27L11 29L11 55L-12 55Z',paper,1.1)
    if(foot[0]<hip[0])mark('M-8 4L-9 18L-8 39',sea,1.3)
    c.restore()
   })
   part('shoe'+s,foot,()=>{
    c.translate(foot[0],foot[1])
    const dx=toe[0]-heel[0],dy=toe[1]-heel[1]
    c.scale(dir,1)
    c.rotate(Math.atan2(dy,Math.max(17,Math.abs(dx))))
    c.scale(id==='01'?.88:w,w)
    const extra=oblique*(id==='02'?10:7.7)
    c.translate(extra*.6+s*1.2,0);c.scale(1+extra*.085,1)
    const sneaker=is('02')
    const leather=sneaker?'#f7dfb9':is('03')?'#784126':'#252330'
    path('M-7 7L-7 -2L-5 -5L4 -4L6 0Q11 4 9 8L5 10H-5Z',textile(leather),1.45)
    path('M-7 5Q-2 8 9 6L9 9L-6 10Z',sneaker?paper:'#332932',.8)
    mark('M-6 6Q0 8 8 7',front?paper:sea,.8)
    if(front)mark('M-3 -2L4 -1M-3 0L5 1M-2 2L5 3',sneaker?ink:light,.85)
    else path('M-4 -3H3L4 3H-4Z',shade,.7)
   })
  }

  function handShape(s){
   const fill=handColor
   if(z){
    path('M-4 -2L4 -3L6 4L9 11L8 13L4 8L4 16L2 18L1 9L0 18L-2 19L-2 9L-4 16L-6 15L-5 7L-7 12L-8 11L-6 3Z',textile(fill),1)
    return
   }
    path('M-4 -2L3 -2L5 3L4 14L2 16L-2 16L-4 13L-5 6L-7 9L-8 8L-7 3Z',textile(fill),1)
    mark('M-2 9L-1 15M1 9L2 15M-5 7L-3 4',ink,.6)
   path('M-4 0L2 -1L-3 3Z',shade)
  }
  function arm({s,sh,elbow,hand,gesture}){
   const armW=w*(['02','03'].includes(type)?.92:.96)
   const long=o.sleeve===2&&!is('06','08','18','30','W03','W19')
   const tank=!o.sleeve
   const cloth=tank?skin:is('09')?'#ffe6bb':is('05')?paper:shirt
   part('sleeve'+s,sh,()=>{
    const profile=oblique>.98
    const axis=profile?dir:s*(front?1:-1)
    const span=elbow[1]-sh[1],offset=(elbow[0]-sh[0])*axis
    const radius=armW*8.9,cap=sh[1]-neck[1]
    const hem=span*(long||tank?1:is('01','06','18')?.94:.60)
    c.translate(sh[0],sh[1]);c.scale(axis,1)
    // The upper arm is inside the shirt until the cuff.
    const x=gesture?offset*(hem-4)/span:offset*.53
    if(!tank&&!long)path('M'+(x-radius*.72)+' '+(hem-4)+'L'+(x+radius*.73)+' '+(hem-4)+' L'+(offset+radius*.69)+' '+(span-2)+'q0 4 '+(-radius*.68)+' 4t'+(-radius*.68)+' -4Z',textile(skin),1)
    const start=join?join.x-Math.abs(sh[0]):profile?-.76*radius:-radius*.67
    const top=join?join.y-cap:profile?-.77*radius:-cap+(previous?(is('04')?3.6:is('03')?4.4:4.8):(is('04')?4.6:5.2))
    const e=offset*hem/span
    const shape=new Path2D()
    shape.moveTo(start,top)
    if(join){
     const reach=radius*.87
     shape.bezierCurveTo(start+reach,top+reach*join.slope,
       radius*.62,top+reach*.68,radius*join.width,3)
    }else if(profile){
     shape.bezierCurveTo(-radius*.15,top-4,radius*.94,top-3,radius,3)
    }else{
     shape.bezierCurveTo(radius*.77,top+3,radius,top+4,radius,3)
    }
    if(tank){
     shape.quadraticCurveTo(radius+offset*.25,hem*.42,e+radius*.7,hem)
     shape.quadraticCurveTo(e,hem+4,e-radius*.68,hem)
    }else{
     shape.quadraticCurveTo(radius+offset*.32,hem*.54,e+radius*.92,hem-6)
     shape.lineTo(e+radius*1.06,hem-4)
     shape.lineTo(e+radius,hem)
     shape.quadraticCurveTo(e,hem+1.6,e-radius*1.04,hem-.7)
     shape.lineTo(e-radius,hem-4)
     shape.lineTo(e-radius*.84,hem-6)
    }
    const outer=join&&new Path2D(shape)
    if(join){
     shape.bezierCurveTo(-radius*.93,hem*.42,-radius*.81,top+5,start,top)
    }else{
     shape.quadraticCurveTo(-radius,hem*.4,-radius*.92,6)
     shape.quadraticCurveTo(-radius*.91,0,start,top)
    }
    c.fillStyle=textile(cloth,radius);c.fill(shape)
    if(!join){c.lineWidth=1.22;c.strokeStyle=ink;c.stroke(shape)}
    c.save();c.clip(shape)
    if(is('03','W04')){
     c.save()
     if(join){c.translate(-Math.abs(sh[0]),-cap);c.scale(1,shirtY)}
     pattern()
     c.restore()
    }
    if(join){
     const inner=new Path2D()
     inner.moveTo(start,top)
     inner.quadraticCurveTo(-radius*.27,top+6,-radius*.52,hem*.47)
     inner.lineTo(-radius*1.3,hem)
     inner.lineTo(-radius*1.3,top)
     c.fillStyle='#100e254a';c.fill(inner)
    }
    if(is('08','27','W06','W09','W20','17')){
     for(let i=0;i<5;i++){
      c.save();c.translate(i%2?-3:4,i*9-5);c.rotate(i*.8)
      if(is('17'))path('M-10 -2L-5 -5L0 -3L8 -5L5 0L9 4L0 2L-4 5L-3 0Z',i%2?fold:'#ca9f547a')
      else{
       for(let n=0;n<5;n++){oval(0,2,1,2,paper);c.rotate(.4*pi)}
       oval(0,0,1.15,1.15,gold)
      }
      c.restore()
     }
    }
    if(is('05','07','16','17','18','20','21','22','23')){
     path('M-5 -2L4 -3L5 6L0 10L-4 7Z',ink,1)
     path('M-3 0L3 -1L3 2L-3 3Z M-3 5L3 4L0 7Z',is('23')?'#99ed7b':gold)
    }
    c.translate(e,hem)
    c.scale(radius/9,1)
    if(!tank)path('M-12 -21L-6 -10L2 -13L-6 -8L9 -10L-5 -4L-8 0L-12 0Z',shade)
    path('M-5 -6L4 -9L1 -6L7 -6L4 -4L-4 -4Z M4 -16L7 -26L7 -16Z',light)
    if(!tank)mark('M-10 -5Q1 -2 11 -4',is('02')?paper:is('07','20','18')?gold:ink,is('02')?1.35:.85)
    if(id==='01')mark('M-7 -12L-1 -11L5 -14',shade,1.15)
    c.restore()
    if(join){
     c.strokeStyle=ink;c.lineWidth=.92;c.stroke(shape)
     c.lineWidth=1.4;c.stroke(outer)
    }
    if(axis<0&&!tank)mark('M'+(join?radius*join.width:radius-.4)+' 3L'+(radius+e*.55)+' '+(hem-7),sea,1.05)
   })
   segment('forearm'+s,elbow,hand,armW,()=>{
    const fabric=long?cloth:skin
    path(gesture&&!long?'M-7 2Q-7 -6 0 -6Q7 -6 7 2Q9 9 6 19L4 49L-4 49L-8 12Z':long?'M-8 -2L8 -3L10 4L7 11L9 20L6 41L6 48L-5 50L-7 44L-6 39L-10 17L-8 9L-10 5Z':'M-6 -2L6 -2Q9 7 6 19L4 49L-4 49L-8 12Z',textile(fabric),1.15)
    path(gesture?'M-6 -1L4 -3L-4 6L-2 29L-6 19Z':'M-7 -1L6 -1L-5 6L-2 29L-6 19Z',shade)
    path('M6 2L4 23L2 18Z',light)
    if(long){
     path('M-9 5L8 10L-8 8L-2 13L-10 16Z M-6 35L7 29L-3 36L5 39L-6 39Z',fold)
     path('M-6 40H6V49H-6Z',cloth,1)
     if(is('20','07','23','09'))mark('M-7 32L8 31',is('20')?gold:paper,3)
    }
    if(s===1&&is('01','02','07','09','13','W08','W13')){
     path('M-6 36L5 37V43L-6 42Z',ink)
     oval(0,40,3,3,paper,1)
    }
   })
   part('hand'+s,hand,()=>{
    if(gesture)return handLibrary.attach(c,gesture.pose,{elbow,hand},{...gesture,width:7.5*armW,skin:handColor})
    c.translate(hand[0],hand[1]);c.rotate(Math.atan2(elbow[0]-hand[0],hand[1]-elbow[1]))
    c.scale(w*s*(front?1:-1),w);handShape(s)
   })
  }
  function studyBody(){
   const child=id==='04',age=id==='03',woman=id==='01'
   const scaleY=(hip[1]-neck[1])/80
   c.translate(hip[0],neck[1]);c.scale(dir,scaleY)
   // Half-widths at the front/back and side outlines. Back and chest
   // are separate curves to keep a real projection in three-quarter view.
   const q=oblique,r=Math.abs(cos(yaw)),profile=q>.99
   const Z=age?14:woman?1:previous?2:0
   const x=(width,depth)=>width*(1-q*q)+depth*q*q
   const mid=(y)=>Z*q*(1-y/80)
   const a=(y,width,back,fore)=>{
    const l=mid(y)-x(width,back),h=mid(y)+x(width,fore)
    return [l,h]
   }
   const [nl,nr]=a(1,7,6,7)
   const [sl,sr]=a(11,woman?19:age?22:16,age?21:13,age?12:13)
   const [bl,br]=a(30,woman?20.3:age?25:17,age?24:14,woman?21:age?19:15)
   const [wl,wr]=a(57,woman?14.4:age?27:16.5,woman?10:age?19:14,woman?12.7:age?28:16)
   const [pl,pr]=a(79,woman?23.6:age?22:15.8,woman?19:age?17:13,woman?13:age?21:12)
   const [tl,tr]=a(68,woman?19:age?24:16,woman?16:age?17:13,woman?12.5:age?24:14)
   if(child&&q>.2&&front){
    c.save();c.translate(-q*14,0)
    path('M-14 22Q-13 8 -4 9L9 12L11 66L3 71H-11Q-15 70 -15 64Z',textile('#f6ae16'),1.7)
    path('M-14 43L-2 42L0 66L-13 68Z','#df761c',1.3)
    mark('M-14 47L-4 46M-14 41V21Q-12 11 -6 11',paper,1.4);c.restore()
   }
   // High-waisted trouser block from belt to crotch. No line across the thighs.
   const beltY=woman?56:age?67:65
   const left=woman?wl:tl,right=woman?wr:tr
   // Outline dress trousers over both thigh pivots, splitting the two legs below the rise.
   const [kL,kR]=legs.map(l=>l.knee[0]*dir).sort((a,b)=>a-b)
   const endY=(legs[0].knee[1]-neck[1])/scaleY
   const width=child?8:woman?8.7:9.8
   const gap=kR-kL>2*width
   const hemY=child?endY-11:endY+1
   const kneeL=kL-width,kneeR=kR+width
   const innerL=kL+width*.95,innerR=kR-width*.95
   const forkY=child?94:woman?94:96
   const fork=(kL+kR)*.5
   const lower='M'+left+' '+beltY+' C'+left+' '+(beltY+6)+' '+pl+' 69 '+pl+' 82 Q'+pl+' 96 '+kneeL+' '+hemY+' L'+(kneeL+3)+' '+(hemY+2)+(gap?' L'+innerL+' '+(hemY+1)+' Q'+(innerL+.4)+' '+(hemY-12)+' '+fork+' '+forkY+' Q'+(innerR-.4)+' '+(hemY-12)+' '+innerR+' '+(hemY+1):'')+' L'+(kneeR-2)+' '+(hemY+2)+' L'+kneeR+' '+hemY+' Q'+pr+' 100 '+pr+' 82 C'+pr+' 71 '+right+' '+(beltY+4)+' '+right+' '+beltY+'Z'
   const shape=path(lower,textile(pants,24),1.45)
   c.save();c.clip(shape)
   path('M-27 61L-7 66L-16 78L-4 72L-21 102L-28 123Z M21 68L6 86L16 80L17 89L26 90Z M-21 90L-12 84L-17 91L-13 88L-22 131Z',shade)
   path('M8 69L14 67L8 79L10 73Z M-20 74L-16 69L-20 82Z M-2 87L1 84L-6 102Z',light)
   if(age){
    path('M-28 75L-11 79L-18 83L-11 86L-23 100Z M17 115L8 132L20 123Z',shade)
   }
   const seam=mid(74)+(front?1:-1)*q*(front?12:15)
   if(!profile){
    c.save();c.translate(seam,0);c.scale(Math.max(.46,r),1)
    mark('M0 '+beltY+'V81L-1 88',ink,.85)
    if(front)mark('M3 '+(beltY+5)+'V78Q3 81 0 81M-15 66L-22 76M15 66L22 76',ink,.85)
    else mark('M-17 74L-6 76M6 76L17 74',ink,1.1)
    c.restore()
   }
   if(!gap){
    const x=profile?kL+width*.7:fork+q*4
    mark('M'+x+' 88Q'+(x-3)+' 109 '+(kL+width*.9)+' '+(hemY+2),fold,1.1)
   }
   if(!profile)path('M'+(fork+1)+' 90l-6 23 5 -8 2 28 2 -35 5 -12 -5 7Z',shade)
   for(const k of [kL,kR]){
    c.save();c.translate(k,hemY)
    if(child){
     mark('M-8 -3Q0 -1 8 -3',ink,1)
     mark('M-7 -4L3 -4',light,.6)
    }else{
     path('M-10 -3L7 -12L-2 -4L7 -6L9 -11L6 -4L-6 4Z',fold)
     path('M-5 -4L5 -8L-1 -4Z',light)
     mark('M-6 1L5 -1',ink,.8)
    }
    c.restore()
   }
   if(child){
    c.save();c.translate(-13+q*9,0)
    path('M-3 89H5V100L0 103L-4 101ZM-4 89H5L4 93L-4 94Z',pants,1)
    oval(1,92,.8,.8,gold);c.restore()
   }
   mark('M'+pl+' 81L'+kneeL+' '+hemY,sea,1.25)
   c.restore()
   const end=woman?58:age?72:68
   const shoulder=age?' 0 C'+(sl-3)+' 6 '+bl+' 16 '+bl+' 30 C':' 0 Q'+sl+' 4 '+sl+' 12 C'+sl+' 19 '+bl+' 20 '+bl+' 30 C'
   const yoke=join&&shoulderPath(1)
   const leftTop=join?yoke.left+' L'+bl+' 30 C':'M'+nl+shoulder
   const rightTop=join?yoke.right:'C'+br+' 21 '+sr+' 16 '+sr+' 11 Q'+sr+' 5 '+nr+' 0Z'
   const blouse=leftTop+bl+' 40 '+wl+' 49 '+wl+' 56 Q'+wl+' '+(end-1)+' '+(woman?wl-1:tl)+' '+end+' Q'+mid(end)+' '+(end+4)+' '+(woman?wr+1:tr)+' '+end+' Q'+wr+' '+(end-3)+' '+wr+' 56 C'+wr+' 47 '+br+' 41 '+br+' 30 '+rightTop
   c.save();c.clip(path(blouse,textile(shirt,23),1.6))
   if(age)pattern()
   path('M-30 3L-8 15L-17 12L-8 32L-15 23L-11 46L-2 43L-14 54L-8 51L-15 66L-38 74Z M27 31L14 41L16 42L2 55L13 51L17 56L28 40Z',shade)
   path('M-13 5L-10 17L-6 12L-7 4Z M7 15Q18 16 19 30L12 25Z M-12 40L-4 42L-8 44Z',light)
   if(woman){
    if(front){
     path('M-23 25Q-14 38 -2 32 Q-6 37 -13 37L-7 44L-16 39Z M2 32Q12 36 22 27Q18 36 10 37L5 43L8 36Z','#81503350')
     path('M-17 24Q-13 19 -5 21L-10 23L-7 24L-16 27Z M6 22Q15 18 18 25L12 23Z','#fff9d975')
     mark('M-15 42Q-12 48 -7 54M14 45L9 53',shade,.8)
    }
    mark('M-14 49L-5 56M14 52L8 57',shade,1)
   }
   if(front){
    c.save()

    const cx=y=>mid(y)+q*(age?12+y*.18:woman?12+8*Math.sin(y/57*Math.PI):13)
    if(age)path('M'+(cx(0)-8*r)+' 0 Q'+(cx(35)-10*r)+' 38 '+(cx(70)-14*r)+' 73 L'+(cx(70)+11*r)+' 72 Q'+(cx(35)+10*r)+' 30 '+(cx(0)+7*r)+' 0Z',paper,1.3)
    if(!age){
     mark('M'+cx(10)+' 11 Q'+(cx(30)+q*6)+' 29 '+cx(57)+' 63',fold,.85)
     for(const y of [22,32,42,52])oval(cx(y),y,.85,1,ink)
    }
    c.translate(cx(1),1);c.scale(.27+.73*r,1)
    path('M-9 0L-14 10L-7 19L0 10L7 19L13 9L8 -1L0 9Z',shirt,1.25)
    path('M-14 9L-7 19L-5 16L-9 10Z',shade)
    c.restore()
    if(woman){
     mark('M'+(-16*r+mid(7))+' 5 Q'+(q*19)+' 28 '+(16*r+11*q)+' 59','#49302c',3.4)
     const clip=cx(41)-4*q
     if(!profile)mark('M'+(mid(4)-7*r)+' 3Q'+cx(24)+' 21 '+clip+' 41L'+(mid(4)+9*r)+' 4','#983720',1.45)
     if(!profile){c.save();c.translate(clip,40);c.scale(.38+.62*r,1)
     path('M-5 0H5V13H-5Z',paper,1)
     path('M-3 2H3V7H-3Z','#2a6668');mark('M-3 10H3',ink,.65);c.restore()}
    }
    if(child){
     path('M4 26L13 26L13 38L8 41L4 38Z',paper,1)
    }
   }else{
    mark('M-29 18Q0 22 29 18',ink,.8)
    path('M-22 19L-8 31L-12 24L10 24L20 18L4 32L7 26L-5 29Z',shade)
    if(woman)mark('M'+(16*r-mid(5))+' 2L'+(-14*r-mid(52))+' 59','#5d4134',3.5)
   }
   mark('M'+(bl+.6)+' 14V45',sea,1.25)
   c.restore()
   if(woman&&profile){
    mark('M7 6Q25 27 18 39','#8b3326',1.5)
    path('M17 38L20 39L17 51L14 50Z',paper,.95)
    mark('M16 44L18 41','#276c75',1)
   }
   if(age&&front&&!profile){
    c.save();c.clip(new Path2D(blouse));c.translate(q*14,0);c.scale(r,1)
    path('M-9 56L5 61L-6 60L-8 67L-16 70Z M15 42L8 59L13 54L9 67L21 55Z','#5024294d')
    path('M-21 28H-11V39L-16 42L-21 39Z M-21 28V31L-16 33L-11 31V28Z',shirt,.85)
    oval(-16,31,1,.85,paper,.4)
    for(let i=0;i<4;i++)oval(11,23+12*i,.85,.85,paper,.5)
    c.restore()
   }
   const bx=woman?wl:tl,ex=woman?wr:tr
   path('M'+bx+' '+end+'Q0 '+(end+3)+' '+ex+' '+end+'L'+(ex+1)+' '+(end+5)+'Q0 '+(end+8)+' '+(bx-1)+' '+(end+5)+'Z','#362333',1)
   if(front&&!profile){
    c.save();c.translate(q*(age?20:11),end+1);c.scale(r,1)
    path('M-4 0H4V5H-4Z',gold,1);mark('M-1 2H3',ink,.8);c.restore()
   }
   if(child&&join){
    // A single strap on each side follows the seam up to the shoulder.
    for(const side of [-1,1]){
     c.save();c.scale(side,1)
     const strap='M10.3 6Q9.1 21 10 42'
     mark(strap,'#4f3221',5.5);mark(strap,gold,3.4)
     c.restore()
    }
   }else if(child&&front){
    mark('M'+(-8.8+q*4)+' 5 Q'+(-10+q*3)+' 17 '+(-10+q*5)+' 42','#4f3221',5.5)
    mark('M'+(-8.8+q*4)+' 5 Q'+(-10+q*3)+' 17 '+(-10+q*5)+' 42',gold,3.4)
    if(profile){
     mark('M-11 11Q-6 -2 1 5Q14 21 10 36Q-3 53 -17 52','#4c3020',5)
     mark('M-11 11Q-6 -2 1 5Q14 21 10 36Q-3 53 -17 52',gold,3)
    }
    if(!profile){mark('M'+(9+q*6)+' 6Q'+(9+q*6)+' 25 '+(10+q*6)+' 42','#59361d',5.4);mark('M'+(9+q*6)+' 6Q'+(9+q*6)+' 25 '+(10+q*6)+' 42',gold,3.1)}
   }
   if(child&&!front){
    c.save();c.translate(-q*13,0);c.scale(1-.28*q,1)
    path('M-17 25Q-17 10 -3 10H6Q17 10 17 25V64Q16 70 10 70H-12Q-18 69 -18 61Z',textile('#ffb319',18),1.65)
    path('M-14 42Q0 38 14 42L14 62H-14Z','#eb8518',1.4)
    mark('M-13 45H13M-13 27Q-12 13 6 16',paper,1.6)
    mark('M-12 48H11M8 48V53',ink,1.1);c.restore()
   }
  }

  function torso(){
   if(custom)return wardrobe.drawPart(c,a,p,'torso')
   if(id!=='02')return studyBody()
   c.translate(...hip.slice(0,2));c.rotate(Math.atan2(neck[0]-hip[0],hip[1]-neck[1]))
   const height=Math.hypot(neck[0]-hip[0],neck[1]-hip[1])
   c.scale(p.m.profileSpec.torsoWidth*(1-.22*oblique),height/80);c.translate(0,-80)
   const waist=20,hem=79
    path('M-20 65H20L22 84L4 93L0 89L-7 93L-22 84Z',textile(pants,22),1.3)
    path('M-20 73L-3 81L-15 80L-19 86ZM18 74L4 86L12 84Z',shade)
    mark(front?'M0 75V84L4 85M-17 75L-21 82M17 75L21 82':'M-18 78L-5 80M18 78L5 80',ink,1)
   const seam=join&&shoulderPath(p.m.profileSpec.torsoWidth)
   const left=join?seam.left:'M-8 1L-19 6Q-23 11 -23 19'
   const right=join?seam.right:'L23 17Q23 10 19 6L8 1Z'
   const shape=path(left+'L-23 38L-'+waist+' 57L-'+(waist+3)+' '+hem+'Q0 '+(hem+4)+' '+(waist+3)+' '+hem+'L'+waist+' 56L23 35'+right,textile(shirt,27),1.45)
   c.save();c.clip(shape)
   path('M-27 12L-12 31L-19 25L-15 49L-3 41L-16 58L-9 57L-20 64L-9 79L-27 82Z M25 31L4 53L16 47L9 55L24 43Z M18 58L-2 70L22 65Z M-16 62L6 70L-10 69Z',shade)
   path('M-24 12L-6 2L-10 9Z M23 18L7 11L22 13Z M20 33L13 43L18 30Z M-18 52L-7 49L-19 55Z',light)
   if(front){
    c.translate(side*11,0);c.scale(1-.19*oblique,1)
     mark('M0 9L1 68',ink,.85)
     for(let i=22;i<67;i+=11)oval(1,i,1,1,paper,.55)
     path('M-9 0L-14 11L-6 21L0 12L7 20L13 9L8 0L0 10Z',shirt,1.2)
     path('M-13 11L-6 21L-4 18L-10 10Z',shade)
     path('M6 25H19V38L13 41L6 38ZM6 25V29L13 31L19 29V25Z',shirt,.95)
     mark('M8 27H17',paper,1.7)
   }else{
    path('M-25 12L-4 33L-12 22L14 24L22 18L2 32L-6 42Z',shade)
    mark('M-23 18Q0 23 23 18',ink,.65)

   }
   c.restore()
   path('M-22 67Q0 71 22 67L22 74Q0 77 -22 74Z','#33232a',1)
   if(front){
    path('M-5 69H5V75H-5Z',gold,1)
    mark('M-16 25L-7 26M8 25L17 24',gold,.9)
   }
  }
  function portrait(){
   if(wardrobe&&(custom||a.face))return wardrobe.drawPart(c,a,p,'head')
   const k=p.m.headScale||1
   c.translate(face[0],face[1])
   c.rotate(p.m.tilt||0)
   c.imageSmoothingQuality='high'
   const angle=Math.round(Math.acos(cos(yaw))/rad)
   c.scale(dir*k,k)
   if(angle!==90)return F3Wardrobe.portrait(c,p.rig.head,angle)
   c.translate(2,-5.3)
   c.scale(60/54,60/54)
   F3Wardrobe.sheetHead(c,p.rig.head,'worry')
  }
  const order=(a,b)=>(a.foot||a.elbow)[2]-(b.foot||b.elbow)[2]
  if(!custom&&id==='02'&&oblique>.99){
   // The original 02A profile draws the far arm in Master coordinates.
   const far=arms.find(b=>b.s*side>0)
   let model=p.m,handRenderer
   if(far.gesture){
    const point=v=>({x:2*v[0]*dir,y:2*v[1]})
    const limb={...model.arm[1],elbow:point(far.elbow),wrist:point(far.hand)}
    model={...model,arm:[model.arm[0],limb]}
    handRenderer=handLibrary.renderer({far:{...far.gesture,view:90,side:'left',angle:dir*far.gesture.angle}})
   }
   p.rig.draw(c,model,a.face||'worry',{x:0,y:0,scale:.5,flip:side<0,shadow:false,layer:'back',handRenderer})
   arm(arms.find(b=>b.s*side<0))
   c.restore();return
  }
  legs.sort(order);arms.sort(order)
  if(custom)wardrobe.drawPart(c,a,p,'legs')
  else legs.forEach(leg)
  const behind=b=>b.s*side>.25
  arms.filter(behind).forEach(arm)
  part('torso',hip,torso)
  part('neck',neck,()=>{
   c.translate(neck[0],neck[1])
   if(!previous&&type==='04'){
    // The collar wraps toward the viewer on the front, away at the nape.
    c.scale(dir,1)
    const opening=front?7-3*oblique:2
    const x=front?oblique*5:0
    path('M-5 -21L4.5 -21L4.5 -3Q4.5 -1 7 1L'+x+' '+opening+'L-7 1Q-4.5 -1 -4.5 -4Z',skin,1)
    path('M-4.6 -14L4.4 -11L-1 -5L-3 0L-4.4 -1Z',shade)
    if(!front){
     path('M-7 0Q0 2 7 0L8 4Q0 6 -8 4Z',shirt,.9)
    }else if(oblique>.98){
     path('M-7 -1L6 1L9 7L4 6L1 8L-6 4Z',shirt,1)
    }else if(oblique>.3){
     path('M-6 0L4 5L1 11L-7 6Z',shirt,1)
    }
    return
   }
   c.rotate(Math.atan2(face[0]-neck[0],neck[1]-face[1]))
   c.scale(w,custom?(front?1:.85):id==='02'?(front?1:.5):1)
   path('M-6 -18L5 -18L6 0L8 3L0 10L-8 3L-6 0Z',skin,1)
   path('M-6 -13L6 -9L-2 4L0 8L-6 1Z',shade)
  })
  arms.filter(b=>!behind(b)).forEach(arm)
  part('head',face,portrait)
  c.restore()
 }
 return {pose,draw}
}
