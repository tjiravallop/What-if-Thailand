// Frame-addressable F3 direction. All phases are local to a G3 cut.
async function prepare({i,s,assets,signature=false},F3Wardrobe=globalThis.F3Wardrobe) {
 const {sin,cos,PI,atan2,hypot,min,max}=Math
 const canvas=globalThis.document?.createElement('canvas')||{}
 canvas.width=1080;canvas.height=1920
 const g=canvas.getContext?.('2d',{alpha:false}), images={},cast={}
 await Promise.all([F3Wardrobe.ready,...Object.entries(assets).map(async ([k,url])=>{
   const im=new Image();im.src=url;await im.decode();images[k]=im
 })])
 for(const [id,c] of Object.entries(s.actors))if(c.pose)cast[id]=F3Wardrobe.bind(...c.pair.split('/'))
 const rot=(p,o,a)=>({x:o.x+(p.x-o.x)*cos(a)-(p.y-o.y)*sin(a),y:o.y+(p.x-o.x)*sin(a)+(p.y-o.y)*cos(a)})
 const mix=(a,b,t)=>a+(b-a)*t
 return (frame,preview=false,poseOnly=false)=>{
  const t=frame-s.start,u=t/(s.endExclusive-s.start-1)
  const e=(a,b)=>{let x=max(0,min(1,(u-a)/(b-a)));return x*x*(3-2*x)}
  const beat=(a,b,c)=>e(a,b)-e(b,c)
  const station=i===27||i===28
  const open=(a,b)=>i===28?e(a,b):0
  const recoil=e(.56,.71)
  const hit=beat(.14,.23,.38)+beat(.4,.49,.64)+beat(.68,.76,.88)
  const response=e(.19,.4),release=e(.55,.82), actors={}
  const angle=(a,b)=>atan2(b.y-a.y,b.x-a.x)
  function upperReach(a,B,q,w){
   const r=mix(angle(a.shoulder,a.elbow),angle(a.shoulder,q),w)
   const elbow={x:a.shoulder.x+B.upper*cos(r),y:a.shoulder.y+B.upper*sin(r)}
   a.wrist.x+=elbow.x-a.elbow.x;a.wrist.y+=elbow.y-a.elbow.y;a.elbow=elbow
  }
  function pose(id,j){
   const c=s.actors[id],rig=cast[id],k=c.flip?-1:1,z=c.scale
   let action=c.pose,phase=c.t,cycles=0,emotion=c.emotion
   const clock=i===27?t-93:t
   const crowd=id.startsWith('P7'),wave=sin(clock*.105+j*2.4),delay=(j%7)*.052
   const notice=e(.1+delay,.26+delay)
   let lean=.017*wave,nod=.036*sin(clock*.136+j),turn=0,dx=0,dy=0
   const walk=(n,offset=.5)=>{cycles=n-offset}
   if(station&&crowd){
    lean-=.064;nod+=.02;emotion='shock'
   }else if(crowd){
    lean+=i===13?.15*sin(u*PI*2):-.064*notice
    nod+=.14*notice-.12*release
    if([14,18,22,23,24,27,28,29].includes(i)&&notice>.6)emotion='shock'
    if(i===7)lean+=.13*notice
    if(i===22||i===23||i===24){
     const delayRow=(c.y-1080)/1500
     const ripple=e(delayRow,.24+delayRow)
     lean-=.16*ripple;nod-=.14*ripple
     if(ripple>.54)emotion='fear'
    }
   }else switch(i){
    case 1: walk(u*(id==='Z01'?3:2.1),1.12);break
    case 3: lean+=.24*beat(.08,.42,.7);nod-=response*.15;break
    case 5: lean+=.25*beat(.06,.58,.99);nod-=.14*response;break
    case 7: lean+=.18*beat(.14,.48,.9);nod+=.18*response-.24*release;break
    case 9: emotion=u<.14?'worry':u<.54?'happy':'strain';nod+=.18*response-.13*release;lean+=.11*release;break
    case 10: if(id==='Z01')walk(1.8*u,.86);else nod+=id==='YUM'?.24*response:-.09*notice;break
    case 11:
     if(id==='Z01'){action='zWalkLurch';walk(2*e(.32,1),.65)}
     else if(action==='walk')walk(id==='TON'?1.36*e(.29,1):1.22*e(0,.66),.65)
     break
    case 12: lean+=.12+.10*beat(0,.25,.5);emotion='strain';break
    case 13: lean+=id==='Z01'?-.25*e(.25,.73):.15*k*sin(2*PI*u);break
    case 14: lean+=id==='Z01'?.19*beat(.1,.43,.85):-.12*beat(.37,.51,.87);break
    case 18: lean-=.22*notice;nod-=.12*notice;turn=beat(0,.2,.45);break
    case 19:case 20:
     if(id==='Z01'){
      lean=-.18*(1-response)-.33*recoil
      nod=.035*beat(.32,.4,.54)
     }
     else if(id==='G02'||id==='G03'){
      if(i===20)dx=-85*recoil
      lean-=.22*recoil;nod-=.24*beat(.39,.54,.82)
      if(u>.46)emotion=u>.72?'strain':'shock'
     }
     break
    case 22: nod-=.2*notice;lean-=.1*response;break
    case 23: if(id==='FOCUS'){action='brake';phase=.999*e(0,.74);lean-=.08*beat(.49,.7,.95)}
     else lean-=.17*response;break
    case 24:
     action='runPanic';walk(.98*u,.43);turn=e(.22,.42)
     nod-=.16*response;emotion='shock';break
    case 26: if(id==='FOCUS')walk(.54*e(.34,.98),.25);else lean+=.11*notice;break
    case 27:case 28:
     if(id==='FOCUS'||id==='G02'){
      action='walk';walk(-1.16*open(0,.49),0)
      lean+=id==='FOCUS'?.07*(i===27?hit:open(0,.17)):-.12
     }else if(id==='passenger'||id==='BYSTANDER'){
      action='walk';walk(-.62*open(.05,.47),0)
      const flinch=i===27?beat(.12,.36,.94):0
      lean-=.12+.19*flinch;nod-=.15*flinch
      if(i===28||u>.22)emotion='shock'
     }else if(id==='DAN')walk(.62*open(.31,.95),.1)
     else if(id==='YUM')walk(1.09*open(.47,1),.17)
     break
    case 29:
     if(id==='BYSTANDER'){phase=.82*e(.03,.57);lean=nod=0;dy=284;dx=-115+265*e(.04,.57)}
     else if(id==='passenger'){lean+=.48*response;nod+=.18*response;dx=96}
     else {dy=-175;lean+=.05*wave;nod+=.16*response;action='walk';walk(.36*release,0)}
     break
    case 30: if(id==='ST01')dx=80;nod+=id==='ST02'?.2*response:-.12*hit;break
    case 31: nod+=.22*notice;lean+=.08*notice;break
    case 32: if(id==='AIDE')dx=80; if(id==='G01'){action='walk';walk(.105*release,0)} nod+=.11*beat(.32,.55,.81);lean+=.066*notice;break
    case 34: lean+=.12*response-.16*release;nod+=.17*response-.21*release;emotion=u>.6?'shock':'worry';break
    case 36:case 37:
     if(id==='G01'){
      action='walk'
      cycles=i===36?.72*e(.29,1):.72+.26*e(0,.28)+.58*e(.65,1)
      nod+=i===37?.26*beat(.08,.39,.74):.12*response
      if(i===37)emotion=u>.32&&u<.66?'strain':'worry'
     }else if(i===37)walk(1.65*e(.47,1),.43)
     else walk(1.55*e(.19,1),.69)
     break
   }
   const m=rig.sample(action,((phase+cycles)%1+1)%1)
   // Keep the approved upper-body pass while the lower body walks.
   if(action==='walk'&&c.pose!=='walk'){
    const ref=rig.sample(c.pose,c.t)
    const follow=p=>({x:p.x+m.hip.x-ref.hip.x,y:p.y+m.hip.y-ref.hip.y})
    m.lean=ref.lean;m.tilt=ref.tilt;m.ear=follow(ref.ear);m.neck=follow(ref.neck)
    m.arm=ref.arm.map(a=>({...a,shoulder:follow(a.shoulder),elbow:follow(a.elbow),wrist:follow(a.wrist)}))
   }
   if(cycles)dx+=k*z*m.cycleTravel*cycles
   if(id==='G01'&&i>=36)dx-=z*276*cycles*.88
   if(station&&['DAN','YUM'].includes(id)){
    const exit=id==='DAN'?open(.33,.58):open(.47,.79)
    dy=(1-exit)*(1304-c.y)
   }
   const x=c.x+dx,y=c.y+dy
   if(!Number.isFinite(x+y))throw Error('invalid root '+id)
   const world=p=>[x+k*z*p.x,y+z*p.y]
   const local=([a,b])=>({x:(a-x)/(k*z),y:(b-y)/z})
   const pivot=m.hip
   m.lean+=lean;m.tilt+=lean+nod
   m.neck=rot(m.neck,pivot,lean);m.ear=rot(rot(m.ear,pivot,lean),m.neck,nod)
   if(turn)m.look=1-2*turn
   for(const [n,a] of m.arm.entries()){
    const source=c.arms[n]
    const shifted=[20,28,29,30,32].includes(i)
    const anchor=([x0,y0])=>shifted?[x0+dx,y0+dy]:[x0,y0]
    // Preserve G4 blocking when art overrides a stock pose.
    if(i!==4 && i!==6 && action===c.pose && !cycles && phase===c.t){
     const [ex,ey]=world(a.elbow)
     if(hypot(ex-anchor(source[1])[0],ey-anchor(source[1])[1])>2){
      a.elbow=local(anchor(source[1]));a.wrist=local(anchor(source[2]));a.hand=source[3]
     }
    }
    let fore=0,target=null
    if(i===5&&!n)target=[794,1490]
    if(i===7&&id==='TON'&&!n)target=[mix(493,363,response),mix(1341,1190,response)-110*release]
    if(i===9&&id==='TON'&&!n)target=[601+43*release,947+434*release+12*hit]
    if(i===14&&id==='FAH'&&!n)target=[345,854+210*response]
    if(i===19&&id==='G02'){
     const own=[397,1060]
     target=n?[mix(667,own[0],recoil),mix(972,own[1],recoil)-310*(1-response)]:
       [mix(690,own[0]+15,release),mix(1150,own[1]+24,release)]
    }
    if(i===20&&id==='G03'&&!n){
     // Foreground anatomical right (mirrored). Drive the upper arm under the post.
     upperReach(a,m.bones,local([578,952]),response*(1-release))
     fore=-.88*recoil
    }
    if(i===20&&id==='G03'&&n){
     // Fold the free forearm up around the elbow without flipping the IK branch.
     fore=-1.37*recoil
    }
    if(i===22&&id==='FOCUS'&&!n)target=[273+146*response,826+239*response]
    if(i===24&&id==='passenger'&&!n)fore=-.19*response
    if(i===28&&!n&&id==='FOCUS')target=[348+dx+136*e(0,.17),816+172*response]
    if(i===27&&!n&&id==='FOCUS')target=[403-55*(1-hit),737+79*(1-hit)]
    if(i===27&&!n&&id==='G02')fore=.48*sin(clock*.24)
    if(i===30&&id==='ST01'&&!n)target=[620+90*hit,886-34*hit]
    if(i===30&&id==='ST02')target=n?[831,1216]:[607+9*response,979-79*response]
    if(i===32&&id==='G01')target=n?[591+dx-143*e(.24,.46),841+407*(1-e(.04,.38))]:[648+dx,1049]
    if(i===32&&id==='AIDE')target=n?[640+73*release,1087]:[516+73*release,1060]
    if(i===29&&id==='passenger'){
     target=n?[844,1220+184*response]:[829-343*e(.24,.61),1150+348*response]
     a.fist=false;a.palm=rig.sample('idleBreath',.4).arm[n].palm
    }
    if(i===34)target=n?[744,1290+27*response]:[701-162*release,1200+132*(1-response)-398*release]
    if(i>=36&&id==='G01'){
     const p=source[2]
     const pocket=i===36?e(.02,.31):1
     const relax=i===36?beat(.09,.39,.99):0
     target=[p[0]+dx-(n?95*pocket:118*relax+72),p[1]+(n?120*pocket:151*relax-95)+8*wave]
    }
    for(const key of ['shoulder','elbow','wrist'])a[key]=rot(a[key],pivot,lean)
    a.wrist=rot(a.wrist,a.elbow,fore);a.hand+=lean+fore
    if(target){
     const p=a.shoulder,q=local(target),d=hypot(q.x-p.x,q.y-p.y)
     const L=m.bones.upper,M=m.bones.fore,h=min(L+M-.2,max(d,Math.abs(L-M)+.2))
     const r=angle(p,q),b=r+(i===7?-1:1)*Math.acos((L*L+h*h-M*M)/(2*L*h))
     a.elbow={x:p.x+L*cos(b),y:p.y+L*sin(b)}
     a.wrist={x:p.x+h*cos(r),y:p.y+h*sin(r)}
     a.hand=angle(a.elbow,a.wrist)-PI/2
    }
    if(id==='G01'&&n&&i===32){
     // The far forearm turns toward the camera as the handset approaches the ear.
     const bend=e(.19,.39),rest=local([600+dx,1054])
     a.elbow={x:mix(a.elbow.x,rest.x,bend),y:mix(a.elbow.y,rest.y,bend)}
     a.hand=angle(a.elbow,a.wrist)-PI/2
    }
    if(id==='G01'&&n&&(i===32||i===36)){
     a.fist=true;a.palm=null
    }
    if(i===34){
     a.fist=false
     a.palm=rig.sample('idleBreath',.4).arm[n].palm
     a.hand=n?-1.2:-2.75-.65*release
    }
   }
   actors[id]={m,rig,emotion,x,y,world,c,lean:k*lean}
  }
  Object.keys(cast).forEach(pose)
  if(poseOnly)return actors
  g.fillStyle='#101324';g.fillRect(0,0,1080,1920)
  const push=i===2?.17*e(0,1):i===21?.08*response:i===37?.09*response:0
  const pan=i===10?41-82*u:i===21?-48*release:i===24?-50*u:0
  // Keep departing passengers behind the closed leaves until the aperture clears.
  let layers=s.layers
  if(i===29){
   layers=s.layers.filter(l=>l.id!=='BYSTANDER')
   layers.splice(layers.findIndex(l=>l.id==='atmosphere'),0,s.layers.find(l=>l.id==='BYSTANDER'))
  }
  if(station){
   const behind=l=>((l.id==='DAN'||l.id==='DAN_satchel')&&(i===27||u<.33))||(l.id==='YUM'&&(i===27||u<.47))
   layers=s.layers.filter(l=>!behind(l))
   layers.splice(layers.findIndex(l=>l.id==='FOCUS'),0,...s.layers.filter(behind))
  }
  if(station){
   const bag=layers.find(l=>l.id==='DAN_satchel')
   layers=layers.filter(l=>l!==bag)
   layers.splice(layers.findIndex(l=>l.id==='DAN'),0,bag)
  }
  // Shot 24 uses Pilot T17's distance projection. The P9 drawing unit is
  // twice the P3 unit. Keep the camera close before letting the runner go.
  const follow=signature && i===24
  const distance=follow?mix(398,1220,e(.12,1)):1
  const lens=1040/distance
  const horizon=800, ground=horizon+350*lens
  const dolly=follow?.44*(1-(1-u)**2):0
  const pushRow=y=>1/(1-dolly*(y-horizon)/1000)
  if(follow){
   const runner=layers.find(l=>l.id==='passenger')
   layers=layers.filter(l=>l!==runner)
   const j=layers.findIndex(l=>l.id==='near'||(l.id.startsWith('P7_')&&
    horizon+(actors[l.id].y-horizon)*pushRow(actors[l.id].y)>ground))
   layers.splice(j,0,runner)
  }
  for(const l of layers){
   const id=l.id,key=id.replace(/_(front|back)$/,''),a=actors[key]
   if(signature && i<=2 && id==='time')continue
   if((i===34&&id==='glasses')||(i===35&&id==='lens'))continue
   g.save()
   if(i===1&&id!=='time'&&id!=='atmosphere'){
    const z=1+.31*e(.06,.92)
    g.translate(540,1310);g.scale(z,z);g.translate(-540,-1310)
   }
   if(i===30&&id==='ST01'){g.translate(784,0);g.scale(-1,1)}
   if(follow && id==='route'){
    // Keep the route board above the nearest runner's head.
    const zoom=.70+.24*dolly
    g.translate(540,106-90*dolly);g.scale(zoom,zoom);g.translate(-540,-231)
   }else if(follow && id!=='atmosphere'){
    const zoom=a?key==='passenger'?1:pushRow(a.y):1+dolly*(id==='far'?.47:1)
    g.translate(540-7*sin(t*PI/6),horizon)
    g.scale(zoom,zoom);g.translate(-540,-horizon)
   }else if(!['time','atmosphere'].includes(id)){
    const depth=id==='far'?.47:id==='near'?1.2:1
    g.translate(540+pan*depth,960);const scale=1+push*depth+Math.abs(pan)*1.3/540
    g.scale(scale,scale);g.translate(-540,-960)
   }
   if(station&&['DAN','DAN_satchel','YUM'].includes(id)){
    const person=actors[id.split('_')[0]]
    const exit=id==='YUM'?open(.47,.79):open(.33,.58)
    const size=mix(id==='YUM'?.77:.65,1,exit)
    g.translate(person.x,person.y);g.scale(size,size);g.translate(-person.x,-person.y)
   }
   if(a){

    if((i===27||i===28)&&(key.startsWith('P7')||['Z01','FOCUS','G02'].includes(key))){
     g.beginPath();g.rect(0,0,1080,1304);g.clip()
    }
    if(signature && i===24 && key.startsWith('P7_')){
     // Nearest row clears first as the runner moves down the aisle.
     const delay=Math.max(0,(1635-a.c.y)/1020)
     g.translate((a.c.x<540?-1:1)*(a.c.scale*30+max(0,155-Math.abs(a.c.x-540)))*e(delay,delay+.31),0)
    }
    if(signature && i===24 && key==='passenger'){
     const size=2*lens
     const x=540-18*lens*(1-u), y=ground
     g.translate(x,y);g.scale(size,size)
     g.fillStyle='#11182966';g.beginPath();g.ellipse(0,0,42,9,0,0,Math.PI*2);g.fill()
     const pose=F3Scenes.sample('flee',(t%36)/36,a.c.pair,{face:'fear'})
     F3Scenes.action(g,pose,180)
     g.restore();continue
    }
    a.rig.draw(g,a.m,window.expressionAt?.(frame,key,a.emotion)??a.emotion,{x:a.x,y:a.y,scale:a.c.scale,flip:a.c.flip,shadow:false,layer:id===key?'all':id.slice(key.length+1)})
    g.restore();continue
   }
   const im=images[id]
   const around=(x,y,r,sx=1,sy=1)=>{g.translate(x,y);g.rotate(r);g.scale(sx,sy);g.translate(-x,-y)}
   const prop=id.split('_')[0],owner=actors[prop]
   if(owner&&id!=='G01_left_forearm_wrap'){
    const {m,c,world}=owner
    const wrap=id.includes('wrap'),n=wrap?Number((prop!=='G01')!==c.flip):Number(prop==='G01'||i===18)
    const arm=m.arm[n],src=c.arms[n],j=id.endsWith('upper')?0:1
    let from=src[2],to=world(arm.wrist)
    if(id.endsWith('satchel')){
     from=src[0];to=world(arm.shoulder)
     if(station)g.translate(131,-12)
    }
    if(wrap&&!id.endsWith('hand')){
     const pts=[arm.shoulder,arm.elbow,arm.wrist].map(world)
     const mid=arr=>arr[j].map((v,k)=>mix(v,arr[j+1][k],.52))
     from=mid(src);to=mid(pts)
    }
    g.translate(to[0]-from[0],to[1]-from[1])
    if(wrap){
     const points=[arm.shoulder,arm.elbow,arm.wrist].map(world)
     const axis=p=>atan2(p[j+1][1]-p[j][1],p[j+1][0]-p[j][0])
     around(...from,axis(points)-axis(src))
    }
    if(i===9)around(...from,1.53*release)
    if(id==='G01_phone'){
     // Register the illustrated thumb at the grip, relative to the moving wrist.
     g.translate(-26*sin(arm.hand)+22-(i===32?24*e(.24,.46):0), -14+26*cos(arm.hand))
     if(i===36){
      g.beginPath();g.rect(-1000,-1000,3000,2350-210*e(.16,.32));g.clip()
     }
    }
   }
   if(id.startsWith('indicator'))g.globalAlpha=.09+.91*Number((frame%22)<11)
   if(id==='curtain')around(591,176,0,2.12-1.43*beat(.04,.45,.77))
   if(i===6&&['ambulance_shadow','ambulance','beacon','near'].includes(id))g.translate(-134,0)
   if(id==='traffic_mixed'){
    if(i===4)g.translate(-34,0)
    // Expand about the vanishing point so near vehicles advance more.
    const advance=i===4?.135*e(.02,.99):i===6?.087*e(0,1):0
    around(540,960,0,1.014,1.014)
    if(advance)around(558,i===4?756:328,0,1+advance,1+advance)
   }
   if(i===6&&id==='far'){g.translate(-702,-1195);g.scale(1.91,1.91)}
   if(i===6&&id==='pedestrian_shadows'){
    g.fillStyle='rgba(30,30,54,.34)'
    for(const person of Object.values(actors)){
     g.beginPath();g.ellipse(person.x+6,person.y,26,6,0,0,2*PI);g.fill()
    }
    g.restore();continue
   }
   if(i===4&&id==='time')g.translate(0,81)
   if(i===1&&id==='time')g.translate(0,34)
   if(i===12&&id==='glass')g.translate(-127,0)
   if(i===38&&id==='EP002')around(542,893,0,1.38,1.38)
   if(['helmet','vest'].includes(id))around(...actors.WIN.world(actors.WIN.m.hip),actors.WIN.lean)
   // T19 sits in a narrow traffic gap. Keep the approved G4 position at mid-shot.
   if(['ambulance_shadow','ambulance','beacon'].includes(id)){
    const creep=e(0,1)-.5
    g.translate(-42*creep,132*creep)
   }
   if(id==='beacon'){
    const strength=.5+.5*cos(t*PI/12)
    g.globalAlpha=.32+.68*strength
    if(i===6){
     const glow=g.createRadialGradient(223,882,4,223,882,124)
     glow.addColorStop(0,'rgba(70,180,255,.77)');glow.addColorStop(1,'rgba(70,180,255,0)')
     g.fillStyle=glow;g.fillRect(99,758,248,248)
    }
   }

   if(id==='briefcase')g.translate(0,-110*release)
   if(i===7&&id==='news')g.globalAlpha=.55+.45*response
   if(id==='finger')g.translate(70*(1-response),i===8?119*(1-response)-30*release:165*(1-release))
   if(id==='reply')g.globalAlpha=e(.2,.29)*(1-e(.63,.72))
   if(id==='rain')g.translate(0,(t*12)%70-35)
   if(['tin','sardine'].includes(id)){
    g.globalAlpha=e(.23,.26)-e(.73,.76)
    if(id==='sardine')around(530,1200,.08*sin(t*.26))
   }
   if(['emergency','finger'].includes(id)&&i===20)g.globalAlpha=e(.62,.67)
   if(i===21){
    const center=s.actors[id]?.center
    if(center){const [x,y]=center;const v=e(.04+Math.abs(y-869)/2100,.67)
     g.translate((x-721)*.11*v,(y-869)*.08*v);around(x,y,.17*sin(.13*t+x)*v)}
    if(id==='light_pool')g.translate(-265*response+470*release,300*response-300*release)
   }
   if(i===36||i===37){
    if(id==='far'||id==='mid'||id==='near'){
     const travel=i===36?e(.29,1):.31*e(0,.28)+.69*e(.65,1)
     g.translate(-travel*(id==='far'?50:120),0);g.scale(1.12,1)
    }
   }
   if(id==='earphones'){g.translate(75*response,116*response);around(405,747,-.54*response)}
   if(id==='E5_train'&&i===26){g.translate(-134*(1-e(0,.73)),0);g.scale(1+.13*(1-e(0,.73)),1)}
   if(id==='glass_tap')g.globalAlpha=hit
   if(i===28&&/^(door|platform_gate)/.test(id))g.translate((id.endsWith('L')?-1:1)*(id.startsWith('door')?389:422)*e(0,.4),0)
   if(i===31&&['first_aid_detail','G01_left_forearm_wrap'].includes(id)){
    g.globalAlpha=release;g.translate(0,-540)
   }
   if(id==='play')g.globalAlpha=1-e(0,.09)+e(.84,.95)
   if(id==='share')g.globalAlpha=release
   if(id==='forward')g.translate(-900*(1-response),0)
   if(id==='spoon')around(805,1437,.65*(1-response))
   if((i===19||i===20)&&id==='occluder'){
    g.translate((i===19?668:574)-(l.x+l.w/2),0)
    around(l.x+l.w/2,0,0,.42,1)
   }


   if(id==='POV_reaction')g.drawImage(window.clip,315,566,450,800)
   else if(id.startsWith('camera_ui_'))g.drawImage(im,315,566,450,800)
   else g.drawImage(im,l.x,l.y,l.w,l.h)
   if(i===7&&id==='desk_rear'){
    for(let n=0;n<3;n++){
     g.fillStyle='rgba(4,10,21,'+e(.1+n*.19,.17+n*.19)+')'
     g.fillRect(58+n*366-135,848,271,146)
    }
   }
   if(id==='route'){
    const big=i===25
    g.fillStyle='#ffe286';g.globalAlpha=big?.65+.3*sin(t*.13):1
    g.beginPath();g.arc(big?750:283+431*response,big?742:320,13,0,PI*2);g.fill()
   }
   g.restore()
  }
  if(i===13){
   const focus=g.createRadialGradient(835,1050,170,835,1050,835)
   focus.addColorStop(0,'rgba(6,19,38,0)');focus.addColorStop(1,'rgba(6,19,38,.53)')
   g.globalAlpha=e(.12,.73);g.fillStyle=focus;g.fillRect(0,0,1080,1920);g.globalAlpha=1
  }
  if(i===21){
   const lock=e(.57,.81)
   g.strokeStyle='rgba(255,195,90,'+lock+')';g.lineWidth=8
   g.strokeRect(857,566,138,779)
   g.fillStyle=g.strokeStyle;g.fillRect(878,944,96,15)
  }
  if(i===37){g.fillStyle='rgba(0,0,0,'+e(.83,.99)+')';g.fillRect(0,0,1080,1920)}
  return canvas.toDataURL(preview?'image/jpeg':'image/png',.93).split(',')[1]
 }
}
if(typeof module!=='undefined')module.exports=prepare
