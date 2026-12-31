// Reuse static Three.js scenery within each shot. Re-sample and paint P9 actors at 24 fps.
const stageActor=actor,plate=canvas(540,960)
let cast=[],prop,ref,offset,loaded=0
const clamp=x=>Math.max(0,Math.min(1,x))
function ease(x){x=clamp(x);return x*x*(3-2*x)}
function screenPoint(x,y,z){
 const p=V(x,y,z).project(cam)
 return [270*(1+p.x),480*(1-p.y)]
}
actor=function(...args){
 const [id,x,y,z]=args
 if(args[9]||id==="07"&&n>=25)return stageActor(...args)
 cast.push({args,d:cam.position.distanceTo(V(x,y,z))})
 const a=stageActor(...args)
 sc.children.at(-2).visible=false
 sc.children.at(-1).visible=false
 return a
}
radio=function(...args){prop=args}
function paintActor(member){
 const {args}=member;let terrainPose
 let [id,x,y,z,angle=0,action='idleBreath',u=.16,face='worry',mod,grey]=args
 const ch=cue.channels,t=cue.phase,run=action==='runPanic',walk=action.startsWith('walk')
 const dt=offset/24
 if(n===12&&id==='26')u=.48+.49*ease((cue.frame-634)/13)
 else if(n===13&&id==='Z')u=t
 else if(action==='pickupLow')u=.08+.78*ease(t)
 else u=((u+dt*(run?1.62:walk?.92:id==='Z'?.39:.44))%1+1)%1
 if((run||walk)&&n<41){
  let step=dt*(run?2.05:grey?.48:.65)
  if(n===1){
   const track=member.track??=WitTerrain.compileTerrainTrack({scenario:'stairs_up',pair:id+'/'+id+'A',actor:id,heightM:1.71,origin:[x,-1.60,10.62],floorHeightM:-1.60,directionDeg:180,stepHeightM:.16,stepDepthM:.28,stepCount:10,stepFrames:7,surface:'concrete_stairs',landingSurface:'landing_tile',fps:24})
   const local=cue.frame+(id==='01'?29:12)
   ;[x,y,z]=track.rows[local].root
   terrainPose=WitTerrain.poseFrame(track,local,cam.position.toArray())
   // Foreshorten the bend when the knee travels toward the camera.
   const p=terrainPose.p
   for(const leg of p.legs){
    const mid=(leg.h[0]+leg.foot[0])/2
    leg.knee[0]=mid+(leg.knee[0]-mid)*Math.abs(sin(p.yaw))
   }
   window.castSeen[track.cfg?.pair??id+'/'+id+'A']=[0,23]
  }
  else if(n===9){
   const advance=ease(t*1.55)
   z-=advance*.41;x-=advance*.12;u=(.14+advance*.35+z*.2+1)%1
  }
  else if(n===15||n===18){
   if(!parts.paths){
    const sim=flow.layout('panic',4)
    sim.people.forEach((a,j)=>Object.assign(a,{x:-2.9+j*.96,z:.43+.46*j,dx:1,dz:0,speed:1.62+j*.14,delay:j*2,radius:.21}))
    parts.paths=flow.simulate(sim,96)
   }
   const pos=parts.paths[cue.frame-(n===15?768:936)][['13','01','07','03'].indexOf(id)]
   x=pos.x;z=pos.z;u=(args[6]+pos.dist/2.05)%1
  }
  else x+=step*.57
 }
 if(n>=41&&n<=43&&id!=='07'){
  let travel=0
  if(n===41&&['01','03'].includes(id)){travel=.68*ease(ch.mergeQueue);x*=1-.39*travel}
  if(n===42&&id==='13')travel=.41*ch.frontSteps
  if(n===43){
   if(id==='13')z-=.82
   else travel=id==='02'?.59*ease((cue.frame-2769)/36):.54*ease((cue.frame-2760)/36)
  }
  z-=travel
  if(travel===0)action='idleBreath'
  else {action='walk';u=(args[6]+travel/1.24)%1}
 }
 if(id==='Z'&&n===9)x+=.2*ease(t)
 if(id==='Z'&&n===10){x+=.31*ch.hipStumble;y-=.064*sin(PI*ch.hipStumble)}
 if(n===7&&id==='01'&&t>.46){const step=ease((t-.46)*2);action='walk';x-=.29*step;z-=.22*step;u=.12+.31*step}
 if(n===17&&id==='W08'){z-=.72*ease(ch.duck);x+=.43*ease(ch.duck);y-=.24*ch.closeTaxi;u=.3+.21*ch.duck-.19*ch.closeTaxi}
 if(n===44&&id==='W05')y+=.033*ch.shoulderTwitch
 if(n===39&&id==='02')y-=.014*ch.swallow
 if(n===20&&id==='W05'&&t>.53){const step=ease((t-.53)*2.2);z+=.44*step;x-=.29*step;action='walk';angle=270;u=.05+.45*step}
 if(n===26&&id==='02'){face='worry';y-=.028*ch.relax}
 if(n===14){
  const split=ease((t-.22)*1.55)
  if(id==='W05'){z+=split*.33;x+=split*.32}
  if(id==='26'){z-=split*.36;x+=split*.18}
  if(id==='W08')x-=.3*split
  if(t>.22){action='walk';u=split*.59}
 }
 if(n===13&&id==='26')x-=.055*ch.guardGrip
 const [px,py]=screenPoint(x,y,z)
 const [mx,my]=screenPoint(x,y+1,z)
 const scale=(member.track?.unitM??.00692)*Math.hypot(px-mx,py-my)
 g.save()
 if(n===17&&id==='W08'){
  g.beginPath();g.rect(0,0,540,960-492*ease((cue.frame-886)/18));g.clip()
 }
 g.translate(px,py);g.rotate(Math.atan2(mx-px,py-my));g.scale(scale,scale)
 g.fillStyle='#10172c40';g.beginPath();g.ellipse(0,0,44,7,0,0,2*PI);g.fill()
 projection=(c,p)=>{
  if(n===6){
   // Share one screen-space contact, including the grip offset of the skewer.
   const r=ch.receiveSkewer, buyer=id==='01',take=r>=.5
   const i=buyer?1:0, a=p.arms[i], attach=buyer===take
   const close=buyer?ease(2*r):ease(2-2*r)
   const aim=screenPoint(.112,1.178,1.04)
   const tx=(aim[0]-px)/scale-(attach?3:0),ty=(aim[1]-py)/scale
   a.grip=attach?'skewer':'hold'
   a.hand[0]=tx*close+(buyer?34:-34)*(1-close)
   a.hand[1]=ty*close+(buyer&&take?-177:-145)*(1-close)
   a.elbow[0]+=(a.hand[0]-(buyer?46:-46))*.48
  }
  if(n===17&&id==='W08'){
   const pull=ease(ch.duck)
   reach(p,0,[-35,-88-12*pull],[-12,-56-38*pull],'hold')
  }
  if(n===12&&id==='02')p.headRoll+=.085*ch.chinDown
  if(n===14&&id==='26')reach(p,1,[31,-145],[-8,-164],'hold')
  if(n===13&&id==='26')p.headRoll=-.14*ch.guardGrip
  if(n===4){p.headRoll+=.14*ch.lookMap;p.arms[0].hand[1]+=24*ch.lookMap-5*ch.scroll}
  if(n===10){parts.belt=[px-22*scale,py-126*scale,scale];p.headRoll+=.19*ch.shoulderFollow;p.arms[0].hand[0]+=12*ch.beltContact}
  if(n===28)p.headRoll-=.11*ch.brake
  if(n===31)p.headRoll+=.12*ch.volumeUp
  if(n===32&&id==='05')p.headRoll-=.16*ch.lookPA
  if(id==='05'){
   const a=p.arms[1],lift=ch.raiseRadio??1
   a.hand[1]=-158-33*lift+(ch.tremble||0)*sin(88*t)
   a.hand[0]=16-2*lift
  }
  if(n===20&&id==='W05'&&t<.54){
   const a=p.arms[1],touch=ease((cue.frame-1119)/7)*(1-ease((cue.frame-1128)/7))
   a.hand[0]=24-39*touch;a.hand[1]=-111-67*touch
  }
  if(n===33)p.headRoll=.16*ch.earTilt
  if(n===44&&id==='02')p.headRoll=.06+.10*ch.lookDown
  if(action==='idleBreath')p.headRoll=(p.headRoll||0)+.035*sin(dt*3)
  if(id==='02'&&[4,12,28,31,33].includes(n)){
   const a=p.arms[0];a.hand[1]+=3*sin(3*dt)
  }
 }
 if(n===12&&id==='26'&&cue.frame<636){
  g.save();g.translate(-65,-9);g.rotate(1.43)
  g.fillStyle='#16142e66';g.beginPath();g.ellipse(4,-17,6,20,0,0,2*PI);g.fill()
  if(cue.frame<632)g.drawImage(img.front,-10,-38,20,40)
  g.restore()
 }
 if(id==='05'){
  rect(g,-53,-410,6.4,510,ink);rect(g,-52,-410,4.6,510,'#bac9cb');rect(g,-50,-410,1.5,510,'#fdf8de')
 }
 if(terrainPose)P9.drawPart(g,{angle:0,pair:id+'/'+id+'A',face,motion:'idleBreath'},terrainPose.p,'motion')
 else stageActor(id,x,y,z,angle,action,u,face,mod,grey)
 if(n===26&&id==='02'){
  const q={emotion:'Happy',actingStyle:'Cinematic',onsetFrames:16,startFrame:1540,holdFrames:60,releaseFrames:0,intensity:100}
  g.save();g.globalAlpha=WitExpression.sample(q,cue.frame).k
  stageActor(id,x,y,z,angle,action,u,'smirk',mod,grey);g.restore()
 }
 if(id==='W05'&&n===14){
  g.strokeStyle='#243749';g.lineWidth=2.4;g.beginPath();g.moveTo(-10,-190);g.lineTo(1,-149);g.lineTo(10,-189);g.stroke()
  g.translate(1,-149);g.rotate(.2*sin(t*9))
  rect(g,-3,-5,6,10,'#f2c92e');rect(g,-3,-3,6,2,'#fbe196');rect(g,-8,5,16,21,ink);rect(g,-7,6,14,19,'#d7e4e1');rect(g,-5,7,10,2,'#476180');rect(g,-3,11,6,6,'#386e7d');rect(g,-5,20,10,2,ink)
 }
 projection=null;g.restore()
}
function movingRadio(){
 if(!prop)return
 const f=cue.frame
 g.save()
 if(n===10){
  const [x,y,k]=parts.belt
  g.translate(x,y);g.rotate(.14+.19*cue.channels.beltContact)
  g.drawImage(img.front,-3*k,-19*k,19*k,38*k)
 }else if(n===3||n===11){
  // S03 is a phone insert of the impact, S11 is the floor camera.
  const hit=n===3?115:566
  const a=f-hit,drop=clamp(1+a/11),settle=ease(a/6)
  const bounce=a<=0?0:Math.abs(sin(a*.62))*Math.exp(-a*.28)
  const h=n===3?219:386
  const x=(n===3?294:258)+52*(drop-1)+21*settle
  const y=(n===3?761:605)-(n===3?640:453)*(1-drop*drop)-61*bounce+Math.min(0,a+11)*2.3
  if(n===11){
   g.fillStyle='rgba(22,18,33,'+(.38*drop)+')'
   g.beginPath();g.ellipse(x+8,630,149,25,-.09,0,2*PI);g.fill()
  }
  g.translate(x,y);g.scale(1,1-.42*ease((a+2)/5))
  g.rotate(-.49+1.48*drop+.44*settle+.19*bounce)
  g.drawImage(img.front,-h*.25,-h*.5,h*.5,h)
 }
 g.restore()
}
function movieFrame(i,f,r){
 if(loaded!==i||(i===12&&f===624)){
  parts={};cast=[];prop=null;ref=r;draw(i,i===12?f:r)
  plate.drawImage(renderer.domElement,0,0)
  cast.sort((a,b)=>b.d-a.d);loaded=i
 }
 cue=sample(f);offset=f-ref
 const t=cue.phase,zoom=1+.037*ease(t)
 g.save()
 g.translate(270,480);g.scale(zoom,zoom)
 if(i===1){const slip=ease((f-16)/9);g.scale(1.17,1.17);g.rotate(.09*slip+.013*sin(f*.5));g.translate(0,38*slip)}
 if(i===2){const slip=ease((t-.33)*2);g.scale(1+.28*slip,1+.28*slip);g.rotate(.12*slip);g.translate(0,-60*slip)}
 g.translate(-270,-480)
 if(i===34){g.translate(270,480);g.scale(1.16,1.16);g.translate(-270,-480-58*(1-cue.channels.strapPass))}
 g.drawImage(plate.canvas,0,0)
 if(parts.blur){
  const shift=Math.round(900*t)%109
  for(const x of [shift-109,shift]){g.save();g.beginPath();g.rect(x===shift?shift:0,0,x===shift?540:shift,960);g.clip();g.drawImage(parts.blur.canvas,x,0);g.restore()}
 }
 if(i===1){
  const s=ease((f-14)/9)
  g.save();g.translate(421,787);g.rotate(.34)
  rect(g,-27,-325,54,730,ink,20);rect(g,-23,-324,46,730,'#95acb6',18);rect(g,-14,-312,9,726,'#ede8d9',4)
  g.translate(-198*s,200*s);g.rotate(-.38*s)
  strokeHand(g,'M-229 277 L-107 49 Q-101 -9 -53 -45 L-3 -50 Q27 -38 19 -10 L-13 2 L-31 82 L-92 290Z','#df955c',4)
  for(let i=0;i<4;i++){rect(g,-14,-25+i*27,57-3*i,29,ink,13);rect(g,-11,-22+i*27,51-3*i,23,'#f5b872',11)}
  g.restore()
 }
 if(i===5){
  g.save();g.translate(352+6*sin(7*t),557-22*ease(t*4));g.rotate(-.11+.021*sin(t*6))
  strokeHand(g,'M42 485 L44 318 Q-29 264 -26 197 L-21 29 Q-15 -9 9 5 Q20 9 20 31 L27 144 Q52 120 73 154 Q107 140 121 175 Q159 165 169 211 L178 474Z','#edaa65',5)
  rect(g,-14,15,26,39,'#ffd095',11)
  g.strokeStyle='#9e5e41';g.lineWidth=3
  for(let [x,y] of [[27,145],[73,155],[122,175]]){g.beginPath();g.moveTo(x,y);g.lineTo(x+4,y+50);g.stroke()}
  g.restore()
 }
 if(i===25&&cue.channels.green){
  g.save();g.fillStyle='#b3ff56';g.shadowColor='#bfff39';g.shadowBlur=13
  g.beginPath()
  for(const [x,z] of [[-.137,1.495],[.137,1.495],[.137,1.765],[-.137,1.765]])g.lineTo(...screenPoint(x,1.17,z))
  g.closePath();g.strokeStyle='#a7ed4a';g.lineWidth=7;g.stroke();g.restore()
 }
 for(const a of cast)paintActor(a)
 if(parts.hand)g.drawImage(parts.layers[0],0,-150*(1-ease(cue.channels.tapCard)))
 if(parts.door)g.drawImage(parts.layers[Math.round(10*cue.channels.closeTaxi)],0,0)
 movingRadio()
 if(i===14&&f>=744){
  g.save();g.translate(700-300*ease((f-743)/15),805);g.rotate(-.35)
  g.shadowBlur=32;g.shadowColor='#402616';rect(g,-155,-610,380,1200,'#35251f',182);g.restore()
 }
 for(const fn of over){
  g.save()
  if(fn===handScreen)g.translate(2*sin(6*t),6*sin(7*t)+((i===38)?260*cue.channels.lowerPhone-120:0))
  fn();g.restore()
 }
 g.restore()
 const v=g.createRadialGradient(270,450,180,270,450,620)
 v.addColorStop(0,'#15223b00');v.addColorStop(1,'#0e1a313f');g.fillStyle=v;g.fillRect(0,0,540,960)
 return g.canvas.toDataURL('image/jpeg',.955).split(',')[1]
}

function prepareParts(){
 if(parts.train){
  const front=new T.Scene()
  for(const o of parts.train)front.add(o)
  renderer.setClearColor(0,0);renderer.render(front,cam)
  parts.blur=canvas(540,960);parts.blur.drawImage(renderer.domElement,0,0)
  front.traverse(o=>{o.geometry?.dispose();o.material?.dispose?.()})
 }
 if(!parts.door&&!parts.hand)return
 const front=new T.Scene()
 for(const o of parts.hand||[parts.door])front.add(o)
 parts.layers=[]
 for(let k=0;k<=(parts.door?10:0);k++){
  if(parts.door)parts.door.rotation.y=1.02*(1-k/10)
  renderer.setClearColor(0,0);renderer.render(front,cam)
  const layer=canvas(540,960)
  layer.drawImage(renderer.domElement,0,0);parts.layers.push(layer.canvas)
 }
 front.traverse(o=>{o.geometry?.dispose();o.material?.dispose?.()})
}
