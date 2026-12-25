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
  if(high){
   // Rear 180° view of a FRONT high kick: leg drives straight UP and AWAY
   // from the camera (negative Z, behind the hip/torso) with only a slight
   // outward offset so the shin and shoe silhouette stay clearly readable.
   leg(right,8+strike*18,10+strike*24)
   leg(left,-6,-8)
   const hipShift=7*w*strike
   for(const q of [p.hip,left.h,right.h])q[0]-=hipShift
   // Slight backward lean reads as compact vertical shortening in 180° view.
   p.neck[0]-=hipShift+3*w*strike
   p.neck[1]+=8*w*strike
   p.face[0]-=hipShift+4*w*strike
   p.face[1]+=10*w*strike
   // Push kicking leg forward (away from rear camera = behind the torso).
   right.knee[2]-=38*w*strike
   right.knee[1]-=8*w*strike
   for(const q of [right.foot,right.heel,right.toe]){
    q[2]-=85*w*strike
    q[1]+=6*w*strike
   }
   p.shoe=s=>s===-1?-strike*.12:0
   const [armR,armL]=p.arms
   armL.sh[0]-=hipShift+3*w*strike
   armL.sh[1]+=5*w*strike
   armR.sh[0]-=hipShift+1*w*strike
   armR.sh[1]+=7*w*strike
   for(const [i,l] of p.arms.entries()){
    const side=-l.s*w
    if(i===0){
     // Right arm pulls slightly back/down for balance, close to ribs.
     l.elbow[0]+=side*(10+strike*8)-4*w*strike
     l.elbow[1]+=10*w*strike
     l.hand[0]+=side*(8+strike*8)-4*w*strike
     l.hand[1]+=14*w*strike
    }else{
     // Left arm holds a compact high guard near jaw.
     l.elbow[0]+=side*(6+strike*2)-6*w*strike
     l.elbow[1]+=4*w*strike
     l.hand[0]+=side*(2+strike*2)-7*w*strike
     l.hand[1]-=2*w*strike
    }
   }
   return
  }
  // Knee strike from behind (180°): drive knee straight UP and AWAY (-Z)
  // with only a slight outward offset so the bent leg stays readable.
  if(id==='knee'){
   leg(right,8+strike*16,8+strike*14)
   leg(left,-6,-8)
   const hipShift=8*w*strike
   for(const q of [p.hip,left.h,right.h])q[0]-=hipShift
   p.neck[0]-=hipShift+3*w*strike
   p.neck[1]+=4*w*strike
   p.face[0]-=hipShift+4*w*strike
   p.face[1]+=5*w*strike
   right.knee[2]-=46*w*strike
   right.knee[1]-=10*w*strike
   for(const q of [right.foot,right.heel,right.toe]){
    q[2]-=24*w*strike
    q[1]+=14*w*strike
   }
   p.shoe=s=>s===-1?-strike*.18:0
   const [armR,armL]=p.arms
   armL.sh[0]-=hipShift+3*w*strike
   armR.sh[0]-=hipShift+2*w*strike
   for(const [i,l] of p.arms.entries()){
    const side=-l.s*w
    l.elbow[0]+=side*(6+strike*2)-(i?5:3)*w*strike
    l.hand[0]+=side*(3+strike*2)-(i?6:4)*w*strike
    l.hand[1]-=6*w*strike
   }
   return
  }
  leg(right,7+strike*39,11+strike*33)
  leg(left,-6,-10)
  for(const [i,l] of p.arms.entries()){
   const advance=id==='punch'?clamp((m.arm[i].wrist.x-m.neck.x-79)/73):0
   const side=-l.s*w
   l.elbow[0]+=side*(8+advance*7+strike*5)+(raised?(i?-8:-6)*w*strike:0)
   l.hand[0]+=side*(2+advance*22+strike*4)+(raised?(i?-10:-7)*w*strike:0)
   l.hand[1]-=advance*9+(i===1&&id==='guard'?3*w:0)
   if(id==='elbow'&&!i){
    l.hand[0]=max(l.hand[0],p.face[0]+34*w)
    l.hand[1]=max(l.hand[1],p.face[1]+6*w)
   }
  }
 }
 // Front-view (0°) bat swing across the torso plane, mirroring rearBat so the
 // bat swings cleanly side-to-side instead of freezing straight up by the face.
 function frontBat(p,u,pin){
  const smooth=(start,end)=>{
   const t=clamp((u-start)/(end-start))
   return t*t*(3-2*t)
  }
  const load=smooth(.02,.28),swing=smooth(.29,.66),reset=smooth(.69,.99)
  const w=p.limbWidth
  const arc=-.72-.42*load+2.42*swing-2.00*reset
  const dx=sin(arc),dy=-cos(arc)
  const x=p.neck[0]+w*(-30-7*load+76*swing-69*reset)
  const y=p.neck[1]+w*(20-8*load+20*swing-12*reset)
  const at=d=>[x+dx*d*w,y+dy*d*w,p.neck[2]+34]
  for(let i=0;i<2;i++){
   const l=p.arms[i]
   const wrist=at(i?6:-6)
   wrist[0]-=dy*7.5*w;wrist[1]+=dx*7.5*w
   pin(i,wrist)
   l.elbow[0]=l.sh[0]-l.s*10*w+x*.22
   l.elbow[1]=p.neck[1]+w*38
  }
  return {start:at(-16),end:at(85),rotation:arc-PI/2}
 }
 // Keep crawl / zCrawl low to the ground plane in axial 0° and 180° views.
 function fixCrawl(p,view){
  const w=p.limbWidth
  const floor=p.floor
  if(view===0){
   // Legs trail behind the torso on the floor (never pointing up past the head).
   for(const l of p.legs){
    const spread=l.s*14*w
    l.h[1]=max(l.h[1],floor-24*w)
    l.knee[0]=l.h[0]+spread*.85
    l.knee[1]=floor-14*w
    l.knee[2]=p.hip[2]-40*w
    for(const q of [l.foot,l.heel,l.toe]){
     q[0]=l.h[0]+spread
     q[1]=floor-8*w
     q[2]=p.hip[2]-82*w
    }
   }
  }else if(view===180){
   // Lower upper body closer to the ground so crawling away reads flat and low.
   const drop=28*w
   p.neck[1]=min(p.neck[1]+drop,floor-34*w)
   p.face[1]=min(p.face[1]+drop,floor-42*w)
   for(const l of p.arms){
    l.sh[1]=min(l.sh[1]+drop*.9,floor-30*w)
    l.elbow[1]=min(l.elbow[1]+drop*.7,floor-18*w)
    l.hand[1]=min(l.hand[1]+drop*.45,floor-4*w)
   }
   for(const l of p.legs){
    l.knee[1]=min(l.knee[1]+8*w,floor-12*w)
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
 // Axial keys for deep bends. Keep depth from the master, but separate
 // knees and forearms in screen space as the hip drops between the feet.
 function axialLow(p,id,c){
  const {m,hip,neck,face,arms,legs,limbWidth:w}=p
  const squat=id==='squat',pick=id==='f3.pickupLow',dash=id==='f3.dash'
  const t=clamp(squat?(m.lean-.06)/.65:pick?(m.lean-.07)/.73:(m.lean-.09)/.98)
  const lean=dash?-16*t:pick?-10*t:squat?0:-23*t
  const shift=lean*c*w
  neck[0]+=shift;face[0]+=1.3*shift
  const span=m.bones.collar*.5
  const old=neck[1]
  neck[1]=hip[1]-span*(1-t*(pick?.62:squat?.29:dash?.43:.54))
  if(!squat){
   p.headRoll=-c*t*(pick?.18:dash?.12:.32)
   if(pick)neck[1]+=6*w*t
  }
  face[1]=neck[1]-m.bones.neck*.5-4*w
  const bottom=hip[1]
  for(let i=0;i<2;i++){
   const l=legs[i],a=arms[i],dir=l.s*c*w
   const lead=i===0
   const gap=squat?22:pick?26:22
   const knee=squat?19+27*t:pick?23+17*t:21+(lead?17:12)*t
   l.knee[0]=dir*knee
   l.knee[1]=Math.max(l.knee[1],bottom-12*w)
   if(squat||pick)l.knee[1]-=t*9*w
   if(!squat&&!pick){
    if(!lead){
     l.knee[1]+=t*5*w
     l.knee[0]=dir*(20-t*10)
     if(!dash)for(const q of [l.foot,l.toe,l.heel])q[1]+=t*6*w
    }else l.knee[0]=dir*(21+t*19)
   }
   for(const q of [l.foot,l.toe,l.heel])q[0]=dir*gap
   a.sh[0]+=shift;a.sh[1]+=neck[1]-old
   a.elbow[0]=shift*.6+dir*(30+t*9)
   a.hand[0]=dir*(27+t*4)+shift
   if(squat){
    a.elbow[1]+=(l.knee[1]-13*w-a.elbow[1])*t
    a.hand[0]=dir*(27-12*t)
    a.hand[1]+=(l.knee[1]-5*w-a.hand[1])*t
   }else if(pick){
    const reach=lead?p.floor-12*w:l.knee[1]-10*w
    a.hand[0]=dir*(28-(lead?21:0)*t)
    a.hand[1]+=(reach-a.hand[1])*t
    a.elbow[0]=dir*(30-(lead?13:0)*t)
    a.elbow[1]=(a.sh[1]+a.hand[1])/2
    if(lead)a.hand[1]=min(a.hand[1],p.floor-15*w)
   }else{
    const reach=clamp((m.arm[i].wrist.x-m.neck.x)/110)
    a.hand[0]=shift+dir*(29-13*reach)
    a.hand[1]+=reach*(neck[1]-a.hand[1]+12*w)
    a.elbow[1]=a.sh[1]+(27+9*(1-reach))*w
    if(!dash){
     a.hand[0]=dir*(27+12*t)
     a.hand[1]=lead?face[1]+12*w:neck[1]+w*(32+17*t)
     a.elbow[0]=dir*(32+17*t)
    }else{
     const swing=clamp((m.arm[i].wrist.x-m.neck.x+65)/165)
     a.hand[0]=dir*(39-33*swing)+shift*.3
     a.hand[1]=neck[1]+w*(62-72*swing)
     a.elbow[0]=dir*(48-14*swing)+shift*.6
     a.elbow[1]=neck[1]+w*(28+21*(1-swing))
    }
   }
   // Stable layer order even when the hips and knees cross in depth.
   l.layer=c>0?hip[2]+2:hip[2]-12
   a.layer=c>0?Math.max(hip[2],neck[2])+6:Math.min(hip[2],neck[2])-3
  }
  p.front=c>0
  p.shoe=s=>s*c*(squat?.36:.17)
 }
 // The camera follows the climber. Each planted limb moves down with
 // the rung, then lifts off and reaches two rungs higher during recovery.
 function climb(p,u,P){
  const {m,limbWidth:w}=p,{rungStep:h,offset}=m.props.ladder,x=m.props.ladder.x+68*w
  const base=-2.2*h
  p.ladder={x,h,y:base+offset,width:88*w}
  for(let i=0;i<2;i++){
   const l=p.legs[i],a=p.arms[i],side=l.s*w
   function contact(phase,high){
    const v=clamp((phase-.55)/.45)
    return [base+h*(2*phase-high-2*v*v*(3-2*v)),sin(PI*v)]
   }
   const [foot,kick]=contact((u+i*.5)%1,0)
   const [hand,lift]=contact((u+(1-i)*.5)%1,6)
   const ankle=P(x-(16+22*kick)*w,foot-19*w,side*37)
   for(const q of [l.toe,l.heel,l.foot]){
    for(let n=0;n<3;n++)q[n]+=ankle[n]-l.foot[n]
   }
   l.knee=P(m.leg[i].knee.x*.82,m.leg[i].knee.y,side*64)
   a.hand=P(x-24*w*lift,hand+16*w,side*60)
   a.elbow=P(x-55*w,(m.arm[i].shoulder.y+hand)*.5+55*w,side*80)
  }
 }
 function project(frame,view){
  const {shot:{id},cast,u}=frame
  const yaw=view*rad,s=sin(yaw),c=cos(yaw)
  const low=/^f3\.(roll|face|belly|crawl|prone|feed|zCrawl|zDeath|zRise|koCollapse)/.test(id)||['riseFront','riseBack','crawl','zCrawl'].includes(id)
  const masterPair=id.startsWith('f3.')&&cast.length===2
  const axial=abs(c)>.99
  const lowKey=['squat','f3.dash','f3.duck','f3.pickupLow'].includes(id)
  const feeding=id==='f3.feedBack'
  const pitch=(feeding?.43:lowKey?.11:masterPair?.40:low?.39:id==='escape'?.31:.15)*c*c
  const C=cos(pitch),D=sin(pitch)
  const world=(x,y=0,lane=0)=>[(x*s+lane*c)/2,(y*C+(x*c-lane*s)*D)/2,((x*c-lane*s)*C-y*D)/2]
  const profile=view===90||view===270
  const list=cast.map((a,j)=>{
   const {m,rig}=a,angle=(view+a.angle+720)%360
   const feedAngle=feeding&&axial?38:0
   const p=F3Motion.project(angle+feedAngle,a.key,u,rig,m,{elevation:pitch,hasTargets:a.targets.length>0||masterPair,shotId:id})
   if(feeding){
    // Stage the pair along a shallow diagonal and keep the victim on the floor.
    p.floor=m.hip.x*.5*c*D
    if(axial){
     // Turn the cheek toward the floor and keep the infected jaw
     // above the shoulder blade, even at the bottom of the bite.
     p.head=(view+90)*rad
     p.headRoll=j?1.12*c+m.tilt*(1-.72*c):1.26*c
     p.face[0]+=j?-5*c:4*c
     if(j){
      for(const l of p.legs){
       l.knee[0]+=l.s*c*15
       for(const q of [l.foot,l.toe,l.heel])q[0]+=l.s*c*20
      }
     }
    }
   }
   if(lowKey&&axial)axialLow(p,id,c)
   if(id==='f3.ladderClimb')climb(p,u,world)
   p.z=rig.zombie
   p.head+=a.look*rad
   // Stagger paired silhouettes along the optical axis. Keep the wrist
   // contacts close to the centre line and preserve the original profiles.
   const spread=masterPair&&!feeding?(j?1:-1)*c*c:0
   const origin=world(a.x,a.y,a.lane+spread*27)
   if(masterPair){
    p.face[0]+=spread*c*4
    for(const l of p.arms)l.hand[0]-=spread*c*10
   }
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
   if(id==='talk'&&a.talk){
    const {g1,g2}=a.talk
    pin(0,local(m.hip.x+108+28*g1,m.hip.y-126-44*g1,-48-34*g1),1)
    pin(1,local(m.hip.x+64+18*g2,m.hip.y-62-28*g2,42+26*g2),1)
   }
   if(id==='shrug'&&a.shrug>0){
    const k=a.shrug
    // Lift both shoulders toward ears & flare hands out laterally (anatomical ±lane)
    p.neck[1]+=4*size*k;p.face[1]+=6*size*k
    for(let i=0;i<2;i++){
     const sign=i?1:-1,l=p.arms[i]
     l.sh[1]-=14*size*k
     const target=local(m.hip.x+56*k,m.hip.y-88-22*k,sign*(62+48*k))
     pin(i,target,k)
     const elb=local(m.hip.x+10*k,m.hip.y-36-18*k,sign*(44+22*k))
     for(let n=0;n<3;n++)l.elbow[n]+=(elb[n]-l.elbow[n])*k
    }
   }
   if(id==='typeDesk'&&a.typeTap){
    const [t0,t1]=a.typeTap
    pin(0,local(128,-264+5*t0,-30),1)
    pin(1,local(132,-264+5*t1,28),1)
   }
   if(id==='knock'&&a.knockEnv>0){
    const env=a.knockEnv,st=a.knockStrike||0
    pin(0,local(106+40*st,-342,-28),env)
    pin(1,local(44,-235,38),env)
   }
   if(id==='openDoor'){
    const reach=a.doorReach||0,open=a.doorOpen||0
    const swing=open*1.12,dw=156,dx=148,hz0=-78
    const hx=dx+sin(swing)*(dw-22),hz=hz0+cos(swing)*(dw-22)
    pin(0,local(hx,-268,hz),reach)
    pin(1,local(32,-228,44),1)
   }
   if(id==='flashlight'){
    const sw=a.beam||0,nd=a.beamNod||0
    pin(0,local(156,-322+22*nd,-24+48*sw),1)
    pin(1,local(46,-230,42),1)
   }
   if(id==='peekCorner'){
    const pk=a.peek||0
    pin(0,local(88+10*pk,-306,-34),1)
    pin(1,local(32,-236,38),1)
   }
   if(id==='barricade'){
    const hv=a.heave||0
    for(let i=0;i<2;i++)pin(i,local(124+14*hv,-286,i?36:-36),1)
   }
   if(id==='handsUp'&&a.handsUp>0){
    const k=a.handsUp,tr=a.trem||0
    for(let i=0;i<2;i++){
     const sign=i?1:-1,l=p.arms[i]
     const target=local(m.hip.x+24*k,m.ear.y-18*k+tr,sign*(72+28*k))
     pin(i,target,k)
     const elb=local(m.hip.x+8*k,m.arm[i].shoulder.y+10*k,sign*(62+18*k))
     for(let n=0;n<3;n++)l.elbow[n]+=(elb[n]-l.elbow[n])*k
    }
   }
   if(id==='eatDrink'){
    const dr=a.drink||0
    // Bring the open rim to the lips first. Pivot about the rim while
    // drinking, rather than rotating the bottle around a fixed wrist.
    const sip=clamp((u-.37)/.11)*clamp((.69-u)/.10)
    const tilt=abs(s)<.25?-.12:-Math.sign(s)*(.10+dr*1.15+sip*.49)
    const gripAngle=-.38*s*dr
    const k=m.headScale||1
    const lipX=p.face[0]+(s*(abs(s)>.9?21:25)-c*1)*k
    const lipY=p.face[1]+(8-8*dr*abs(s))*k
    const len=24*size
    const rest=local(m.hip.x+76,m.hip.y-80,-66)
    const wrist=[rest[0]*(1-dr)+(lipX-sin(tilt)*len-sin(gripAngle)*8*size)*dr,
     rest[1]*(1-dr)+(lipY+cos(tilt)*len+cos(gripAngle)*8*size)*dr,p.face[2]+c*44+s*19]
    pin(0,wrist)
    p.drinkTilt=tilt;p.gripAngle=gripAngle;p.lip=[lipX,lipY]
    const {sh,elbow}=p.arms[0]
    const dx=wrist[0]-sh[0],dy=wrist[1]-sh[1],distance=hypot(dx,dy)||1
    const bend=Math.sqrt(max(0,(39*size)**2-distance**2/4))
    elbow[0]=sh[0]+dx*.5-dy/distance*bend*s-c*17*size
    elbow[1]=sh[1]+dy*.5+dx/distance*bend*s+abs(c)*19*size
    pin(1,local(m.hip.x+24,m.hip.y-28,44),1)
   }
   if(view===180&&frame.shot.group===14&&id!=='spin'){
    rearFight(p,id,m)
    if(id==='bat')p.bat=rearBat(p,u,pin)
   }
   if(view===0&&id==='bat')p.bat=frontBat(p,u,pin)
   if((view===0||view===180)&&(id==='crawl'||id==='zCrawl'))fixCrawl(p,view)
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
   if(id.startsWith('f3.')&&!profile){
    const tool=m.props.weapon||m.props.pole||m.props.bat
    if(tool){
     // Keep a finite projected thickness when the shaft points down the lens.
     const {x,y}=tool.grip
     const lane=tool.kind==='bow'?28:-24
     const grip=local(x,y,lane)
     const dx=abs(s)<.01?.22:s
     p.tool={grip,dx,dy:c*D,scaleY:C,tool}
     for(const [i,l] of m.arm.entries()){
      const rx=l.wrist.x-x,ry=l.wrist.y-y
      if(hypot(rx,ry)<88||tool.kind==='bow'){
       pin(i,[grip[0]+rx*dx/2,grip[1]+(ry*C+rx*c*D)/2,grip[2]])
      }
     }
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
    if(lowKey&&axial&&id==='f3.pickupLow'&&!i){
     const reach=clamp((m.lean-.18)/.57)
     return F3Hands.draw(g,'grip',{side:'right',view:actualView,width:6.4*size,angle:PI-.4*c*reach,skin,x:hand[0],y:hand[1]})
    }
    if(p.ladder)return F3Hands.draw(g,'grip',{side:i?'left':'right',view:actualView,width:6.4*size,angle:0,skin,x:hand[0],y:hand[1]})
    if(!pose)return regular(g,sign,skin)
    const rot=rearDriver?0:p.bat?.rotation??atan2(hand[0]-elbow[0],elbow[1]-hand[1])
    const opts={side:i?'left':'right',view:actualView,width:6.4*size,angle:rot,skin,x:hand[0],y:hand[1]}
    if(pose==='point'||pose==='claw'){
     const hs=pose==='claw'?(p.arms[i].handScale||1):1
     g.save();g.translate(hand[0],hand[1]);g.rotate(rot);g.scale(size*hs*(i?1:-1),size*hs)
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
    }else if(id==='eatDrink'&&i===0){
     const bTilt=p.drinkTilt
     const bOpts={...opts,angle:p.gripAngle,view:c<-.3?180:0}
     // Keep wrist locked to forearm; R6.1 grip centre sits ~8*size ahead of wrist along hand axis
     const bx=hand[0]+sin(p.gripAngle)*8*size,by=hand[1]-cos(p.gripAngle)*8*size
     F3Hands.draw(g,'grip',{...bOpts,x:hand[0],y:hand[1],layer:'base'})
     bottle(g,bx,by,bTilt,size)
     F3Hands.draw(g,'grip',{...bOpts,x:hand[0],y:hand[1],layer:'cover'})
    }else F3Hands.draw(g,pose,opts)
   }
   const useMaster=profile&&!p.ladder&&(id.startsWith('f3.')&&cast.length===1||native.has(id)||id==='pillion'&&!j)&&!a.look&&!a.angle
   return {a,p,origin,useMaster,angle,depth:feeding?j:masterPair?origin[2]+p.hip[2]:origin[2],local}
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
 function bottle(g,x,y,ang,scale=1){
  g.save();g.translate(x,y);g.rotate(ang);g.scale(scale,scale)
  box(g,-6,-10,12,24,3,'#8bd4ed',1.3)
  box(g,-6,2,12,12,2,'#349ec6',0.8)
  box(g,-5.4,-2,10.8,5,0,'#f4f7f9',0.6)
  poly(g,'#8bd4ed',1.2,[-6,-10],[-3.2,-18],[3.2,-18],[6,-10])
  box(g,-3,-24,6,6,1,'#c4f2ff',.8);box(g,-4,-24,8,2,1,'#4896bd',.7)
  g.restore()
 }
 function shadow(g,scene,v){
  const {a,p,origin}=v
  if(p.ladder)return
  if(scene.id==='f3.feedBack'){
   if(v===scene.list[0]){
    const a=p.legs[0].foot,b=p.face
    g.save();g.translate((a[0]+b[0])/2,(a[1]+b[1])/2+20)
    g.rotate(atan2(b[1]-a[1],b[0]-a[0]))
    oval(g,0,0,hypot(b[0]-a[0],b[1]-a[1])*.58,29,'#1b23372c');g.restore()
   }
   return
  }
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
 function drawAddons(g,scene,v){
  const {a,p}=v,list=a.addons
  if(!list||!list.length)return
  const w=p.limbWidth||1,u=scene.u||0
  for(const item of list){
   const spec=typeof item==='string'?{type:item}:item
   const t=spec.type
   if(t==='phone'){
    const arm=p.arms[spec.hand??0]
    const ang=atan2(arm.hand[0]-arm.elbow[0],arm.elbow[1]-arm.hand[1])
    phone(g,arm.hand[0],arm.hand[1]-6*w,ang,w*.85)
   }else if(t==='radio'){
    const arm=p.arms[spec.hand??0]
    g.save();g.translate(arm.hand[0],arm.hand[1]);g.scale(w,w)
    box(g,-5,-15,10,19,2,'#212536',1.2)
    line(g,ink,2.2,[2,-15],[2,-26])
    box(g,-3,-11,6,6,1,'#49989a')
    oval(g,0,-2,1.5,1.5,'#ff8c3a')
    g.restore()
   }else if(t==='bandage'){
    const arm=p.arms[spec.hand??0]
    const cx=(arm.elbow[0]+arm.hand[0])*.5,cy=(arm.elbow[1]+arm.hand[1])*.5
    const ang=atan2(arm.hand[0]-arm.elbow[0],arm.elbow[1]-arm.hand[1])
    g.save();g.translate(cx,cy);g.rotate(ang);g.scale(w,w)
    box(g,-7,-11,14,22,2,'#f7efd8',1.1)
    line(g,'#d5c5a3',1.3,[-6,-4],[6,0],[-6,5],[6,8])
    g.restore()
   }else if(t==='glasses'){
    const ang=((v.angle%360)+360)%360
    if(ang<=120||ang>=240){
     const fx=p.face[0]+sin(ang*rad)*5*w,fy=p.face[1]-5*w
     g.save();g.translate(fx,fy);g.scale(w,w)
     box(g,-9,-3,7,5,1,'#182230',1);box(g,2,-3,7,5,1,'#182230',1)
     line(g,ink,1.2,[-2,-1],[2,-1])
     g.restore()
    }
   }else if(t==='beacon'){
    const pulse=.4+.6*abs(sin(u*PI*6))
    g.save();g.globalAlpha*=pulse
    oval(g,p.face[0],p.face[1]-36*w,28*w,28*w,spec.color||'#ff4c38')
    g.restore()
   }
  }
 }
 function body(g,scene,v,opts={}){
  const {a,p,origin,angle,useMaster}=v,{id}=scene
  g.save();g.translate(origin[0],origin[1])
  if(id==='drive'){
   g.beginPath();g.rect(-300,-450,600,364);g.clip()
  }
  if(useMaster){
   a.rig.draw(g,a.m,a.face,{x:0,y:0,flip:angle===270,scale:.5,shadow:false,props:id!=='board'&&id!=='exit',rim:opts.rim??true,rimStrength:opts.rimStrength??1,rimColor:opts.rimColor||'#14b5b2'})
  }else{
   P9.drawPart(g,{face:a.face,fallbackSide:a.fallbackSide},p,'motion')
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
  drawAddons(g,scene,v)
  g.restore()
 }
 function action(g,frame,view,opts={}){
  const scene=project(frame,view)
  g.save();g.lineJoin=g.lineCap='round'
  for(const v of scene.list)shadow(g,scene,v)
  S.props(g,scene,false)
  const items=scene.list.map(v=>({depth:v.depth,draw:()=>body(g,scene,v,opts)}))
  if(scene.id==='carry'||scene.id==='pillion'){
   items.sort((a,b)=>(scene.profile?-1:scene.c)*(scene.list[items.indexOf(a)].a.x-scene.list[items.indexOf(b)].a.x))
  }else{
   if(scene.id==='giveItem'&&scene.list[0]&&scene.list[0].a.boxPos){
    const [bx,by,bz]=scene.list[0].a.boxPos
    const bDepth=scene.world(bx,by,bz)[2]
    items.push({depth:bDepth,draw:()=>S.drawParcel&&S.drawParcel(g,scene.world,bx,by,bz,scene.s,scene.c)})
   }
   items.sort((a,b)=>a.depth-b.depth)
  }
  for(const it of items)it.draw()
  S.props(g,scene,true)
  g.restore()
  return scene
 }
 Object.assign(S,{project,action,art:{box,oval,line,poly,phone}})
})(F3Scenes)
