// Reuse static Three.js scenery within each shot. Re-sample and paint P9 actors at 24 fps.
const stageActor=actor,stageRadio=radio, plate=canvas(540,960)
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
function paintActor({args,d}){
 let [id,x,y,z,angle=0,action='idleBreath',u=.16,face='worry',mod,grey]=args
 const ch=cue.channels,t=cue.phase,run=action==='runPanic',walk=action.startsWith('walk')
 const dt=offset/24
 if(n===13&&id==='Z')u=t
 else if(action==='pickupLow')u=.08+.78*ease(t)
 else u=((u+dt*(run?1.62:walk?.92:id==='Z'?.39:.44))%1+1)%1
 if(run||walk){
  let step=dt*(run?2.05:grey?.48:.65)
  if(n===1){
   z-=dt*1.12
   const floor=EP001AsokStairsKit.surfaceYAt
   y=(floor(x,z-.08)+floor(x,z+.08)+2*floor(x,z))/4
  }
  else if(n===9){z-=step*.62;x+=step*.44}
  else if(n===15||n===18){x+=step*.79;z+=step*.69}
  else if(n>=41){z-=step}
  else x+=step*.57
 }
 if(id==='Z'&&[9,10].includes(n))x+=.31*dt
 if(n===7&&id==='01')x-=.27*ease((t-.46)*2)
 if(n===17&&id==='W08'){z-=.51*ch.duck;y-=.23*ch.closeTaxi;if(ch.closeTaxi>.58)return}
 if(n===44&&id==='W05')y+=.033*ch.shoulderTwitch
 if(n===39&&id==='02')y-=.014*ch.swallow
 if(n===20&&id==='W05')z+=.42*ease((t-.58)*2.5)
 if(n===26&&id==='02'&&ch.halfSmile<.4)face='worry'
 const [px,py]=screenPoint(x,y,z)
 const [mx,my]=screenPoint(x,y+1,z)
 const scale=.00692*Math.hypot(px-mx,py-my)
 g.save()
 g.translate(px,py);g.rotate(Math.atan2(mx-px,py-my));g.scale(scale,scale)
 g.fillStyle='#10172c40';g.beginPath();g.ellipse(0,0,44,7,0,0,2*PI);g.fill()
 projection=(c,p)=>{
  if(n===6){
   const h=p.arms[id==='08'?0:1].hand
   if(id==='01'){h[0]-=18*ease((t-.55)*2.3);h[1]-=9*ease((t-.55)*2.3)}
   else {h[0]+=20*ease((t-.51)*2.3);h[1]+=18*ease((t-.51)*2.3)}
  }
  if(n===12)p.headRoll+=.085*ch.chinDown
  if(n===4)p.headRoll+=.085*ch.lookMap
  if(id==='05'){
   const a=p.arms[1],lift=ch.raiseRadio??1
   a.hand[1]=-158-33*lift+(ch.tremble||0)*sin(88*t)
   a.hand[0]=16-2*lift
  }
  if(n===20&&id==='W05'){
   const a=p.arms[1],touch=ease(t*3)*ease((1-t)*3)
   a.hand[0]=24-39*touch;a.hand[1]=-111-67*touch
  }
  if(n===33)p.headRoll=.16*ch.earTilt
  if(n===44&&id==='02')p.headRoll=.06+.10*ch.lookDown
  if(action==='idleBreath')p.headRoll=(p.headRoll||0)+.035*sin(dt*3)
  if(id==='02'&&[4,12,28,31,33].includes(n)){
   const a=p.arms[0];a.hand[1]+=3*sin(3*dt)
  }
 }
 stageActor(id,x,y,z,angle,action,u,face,mod,grey)
 projection=null;g.restore()
}
function movingRadio(){
 if(!prop)return
 let [x,y,z,yaw,roll]=prop
 const t=cue.phase
 if(n===11){
  const fall=cue.channels.radioFall
  y+=.64*(1-fall*fall)+.053*Math.abs(sin(Math.max(0,t-.44)*23))*Math.exp(-Math.max(0,t-.44)*6)
  roll+=1.42*ease(fall)
 }
 if(n===3){y+=.34*(1-ease(t*1.4));roll+=.52*offset/24}
 if(n===10){y+=.13*(1-ease(t));roll+=.21*sin(t*6)}
 const [a,b]=screenPoint(x,y,z),h=2*Math.abs(screenPoint(x,y+.16,z)[1]-b)
 g.save()
 if(n===11){
  g.fillStyle='rgba(22,18,33,'+(.4*cue.channels.radioFall)+')'
  g.beginPath();g.ellipse(a+25,636,156,29,-.17,0,Math.PI*2);g.fill()
 }
 g.translate(a,b);g.rotate(n===11?roll:-roll);g.drawImage(img.front,-h*.25,-h*.76,h*.5,h);g.restore()
}
function movieFrame(i,f,r){
 if(loaded!==i){
  parts={};cast=[];prop=null;ref=r;draw(i,r)
  plate.drawImage(renderer.domElement,0,0)
  cast.sort((a,b)=>b.d-a.d);loaded=i
 }
 cue=sample(f);offset=f-ref
 const t=cue.phase,zoom=1+.037*ease(t)
 g.save()
 g.translate(270,480);g.scale(zoom,zoom)
 if(i===2){const slip=ease((t-.33)*2);g.scale(1+.28*slip,1+.28*slip);g.rotate(.12*slip);g.translate(0,-60*slip)}
 g.translate(-270,-480)
 if(i===34){g.translate(270,480);g.scale(1.16,1.16);g.translate(-270,-480-58*(1-cue.channels.strapPass))}
 g.drawImage(plate.canvas,0,0)
 for(const a of cast)paintActor(a)
 if(parts.hand)g.drawImage(parts.layers[0],0,-150*(1-ease(cue.channels.tapCard)))
 if(parts.door)g.drawImage(parts.layers[Math.round(10*cue.channels.closeTaxi)],0,0)
 movingRadio()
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
