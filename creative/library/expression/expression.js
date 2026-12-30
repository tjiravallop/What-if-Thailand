// Phase 1 • browser Canvas2D • all time arguments are absolute integer frames.
globalThis.WitExpression = (() => {
 const ink='#181320', clamp=(x,a=0,b=1)=>Math.max(a,Math.min(b,x))
 const ease=x=>clamp(x)**2*(3-2*clamp(x))
 const styles={Subtle:.62,Cinematic:1,Cartoon:1.18,Comedy:1.32,Suspense:.9}
 // Measured on P9 front 224px tiles. Eye centres, half width, mouth centre, painted skin and masks.
 const heads={
  T05:[94,151,142,17,123,187,'#fbae61','M73 125 L90 111 L118 104 L121 127 L112 155 L82 156 L72 144Z M129 106 L153 109 L171 126 L173 140 L163 155 L133 155Z'],
  '07A':[89,147,133,17,119,184,'#fb9e4b','M62 104 L172 104 L173 127 L160 145 L76 145 L65 131Z'],
  '04A':[97,146,149,14,122,188,'#fca34b','M79 136 L94 126 L112 125 L116 155 L105 161 L82 157Z M127 125 L145 124 L161 133 L162 156 L132 161Z']
 }
 // brow lift, inner rise, eye aperture, iris size, mouth half-width, smile, jaw, asymmetry, blush, tremor
 const poses={
  Neutral:[0,0,1,1,13,0,0,0,0,0],Happy:[4,0,.63,1,22,11,12,0,.25,0],
  Angry:[-5,-10,.72,.89,18,-5,8,0,.24,.5],Sad:[1,10,.61,1.08,14,-8,0,0,.05,0],
  Fear:[5,9,1.38,.7,15,-6,12,0,0,1.5],Surprise:[9,0,1.45,.87,8,0,15,0,0,0],
  Suspicious:[-3,-3,.4,1,13,-1,0,4,0,0],Confused:[1,2,.86,.95,12,-4,4,9,0,0],
  Embarrassed:[0,5,.69,1,11,3,0,-2,.95,.32],Shock:[10,2,1.68,.42,13,0,22,0,0,1.1],
  Exhausted:[-2,3,.31,.88,11,-3,7,0,0,0],Determined:[-3,-7,.89,1.02,16,1,0,0,0,0]
 }
 const paths={
  angerMark:'M-18 -6 Q-4 -5 -6 -18 M6 -18 Q4 -5 18 -6 M18 6 Q4 5 6 18 M-6 18 Q-4 5 -18 6',
  sweatDrop:'M1 -21 C-4 -9 -20 4 -10 15 C1 26 18 14 12 2Z',
  surpriseLines:'M-17 11 L-24 -6 M-3 5 L-4 -20 M11 9 L24 -11',
  questionMark:'M-12 -8 C-13 -26 16 -23 11 -7 Q10 -3 2 2 L1 7 M1 17 L1 18',
  exclamationMark:'M-2 -20 L2 5 M3 16 L3 17',
  stressShadow:'M-18 -16 L-16 3 M-8 -18 L-5 13 M3 -14 L5 18 M13 -12 L16 10',
  blush:'M-20 9 L-10 -9 M-7 10 L3 -8 M6 9 L16 -9',
  tears:'M-8 -18 Q-23 1 -10 3 Q1 3 -8 -18 M9 -2 Q-4 17 10 18 Q22 16 9 -2',
  sparkle:'M0 -22 Q3 -2 20 0 Q4 3 0 22 Q-3 3 -20 0 Q-4 -3 0 -22Z',
  shockLines:'M-22 -13 L-9 1 L-16 3 L-4 18 M2 -18 L17 -6 L10 -3 L22 12',
  dizzyStars:'M-10 -19 L-6 -11 L3 -10 L-4 -4 L-2 5 L-10 0 L-18 5 L-16 -4 L-23 -10 L-14 -11Z M12 0 L15 6 L22 7 L17 12 L18 19 L12 15 L6 19 L7 12 L2 7 L9 6Z',
  ideaBulb:'M-6 8 C-6 1 -15 0 -13 -10 C-11 -24 11 -24 13 -10 C15 0 6 1 6 8Z M-5 14 H5 M-2 20 H2'
 }
 const colors=['#ff6357','#6cddff','#ffd161','#fee8b1','#ff7045','#947ab8','#ff8b89','#77d9ff','#fff6a3','#ffbf4b','#ffdf66','#fff179']
 function sample(q,f){
  const t=f-(q.startFrame??0), a=q.onsetFrames,h=q.holdFrames,r=q.releaseFrames
  const envelope=t<0||t>=a+h+r?0:t<a?ease((t+1)/a):t<a+h?1:1-ease((t-a-h+1)/r)
  const k=envelope*q.intensity/100*styles[q.actingStyle]
  const from=poses[q.fromEmotion||'Neutral'],to=poses[q.emotion]
  const v=from.map((n,i)=>n+(to[i]-n)*k)
  const blink=Math.max(0,...(q.blink||[]).map(b=>clamp(1-Math.abs(t-b)/2)))
  return {t,v,k,blink,envelope}
 }
 function oval(c,x,y,w,h,color){
  c.beginPath();c.ellipse(x,y,w,h,0,0,Math.PI*2);c.fillStyle=color;c.fill()
 }
 function face(c,id,q,f){
  const [l,r,y,w,mx,my,skin,mask]=heads[id],{v,t,k,blink}=sample(q,f)
  const [lift,tilt,ap,iris,width,smile,jaw,asym,heat,shake]=v
  const micro=q.micro||{}, pulse=Math.sin(2.61*t)*shake
  c.save();c.lineCap='round';c.lineJoin='round';c.fillStyle=skin;c.fill(new Path2D(mask))
  oval(c,mx,my,22,9,skin)
  for(const s of [-1,1]){
   const x=s<0?l:r
   const h=clamp(10*ap+asym*s*.42+5*k*((micro.widen||0)-(micro.squint||0)),2,17)*(1-blink)
   const by=Math.max(id==='04A'?130:99,y-20-lift-s*asym-6*k*(micro.browRaise||0))
   const a=tilt*.56
   c.strokeStyle=ink;c.lineWidth=id==='07A'?6:4
   c.beginPath();c.moveTo(x-s*(w-2),by-a)
   c.quadraticCurveTo(x,by-4,x+s*(w-2),by+a);c.stroke()
   c.save();c.translate(x,y+pulse*.42)
   const slope=clamp(-tilt*.035,-.18,.35)
   c.rotate(-s*slope)
   const eye=new Path2D();eye.moveTo(-w,0);eye.bezierCurveTo(-w*.68,-h*1.45,w*.68,-h*1.45,w,0)
   eye.bezierCurveTo(w*.7,h*1.27,-w*.7,h*1.27,-w,0)
   c.fillStyle='#fff2df';c.fill(eye);c.lineWidth=1.3;c.stroke(eye)
   c.save();c.clip(eye)
   const gaze=q.gazeTarget||[0,0],gx=-s*2+clamp(gaze[0]+(micro.sideGlance||0)*Math.sin(Math.PI*clamp(t/16)),-1,1)*w*.55*k
   const gy=gaze[1]*5*k,rad=w*.42*iris
   oval(c,gx,gy,rad,rad*1.12,'#392022');oval(c,gx,gy,rad*.72,rad*.9,ink)
   oval(c,gx-1.8,gy-2.6,1.65,1.8,'#fff9e5');c.restore()
   c.lineWidth=3.2;c.beginPath();c.moveTo(-w,0);c.bezierCurveTo(-w*.68,-h*1.45,w*.68,-h*1.45,w,0);c.stroke()
   if(heat>0){c.globalAlpha=clamp(heat*.67);oval(c,0,16,w*.86,4.4,'#e65544')}
   c.restore()
  }
  c.translate(mx,my+pulse+(micro.tremble||0)*2*k*Math.sin(t*2.1));c.rotate(asym*.025)
  const gap=clamp(jaw+(micro.mouth||0)*12*k,0,23),d=smile*.55
  const mouth=new Path2D();mouth.moveTo(-width,-d);mouth.quadraticCurveTo(0,d*2-gap,width,-d)
  if(gap>1){
   mouth.quadraticCurveTo(0,d*2+gap*1.45,-width,-d);c.fillStyle='#461d27';c.fill(mouth)
   c.save();c.clip(mouth);oval(c,0,gap*.58+3,width*.66,4,'#e77565')
   if(smile>3||tilt< -5)oval(c,0,-gap*.5,width*1.3,gap*.56,'#fff7e8')
   c.restore()
  }
  c.strokeStyle=ink;c.lineWidth=2.7;c.stroke(mouth);c.restore()
 }
 function glyph(c,name,x,y,size,alpha,color){
  c.save();c.translate(x,y);c.scale(size/64,size/64);c.globalAlpha=alpha
  const path=new Path2D(paths[name]);c.lineJoin='round';c.lineCap='round'
  c.strokeStyle='#0B1C29';c.lineWidth=10;c.stroke(path)
  c.strokeStyle=color||colors[Object.keys(paths).indexOf(name)];c.lineWidth=5;c.stroke(path)
  if(['sweatDrop','sparkle','tears','dizzyStars','ideaBulb'].includes(name)){c.fillStyle=c.strokeStyle;c.fill(path)}
  c.restore()
 }
 function effects(c,q,f,box,view){
  const {t,envelope}=sample(q,f),placed=[],W=c.canvas.width,H=c.canvas.height
  for(const fx of q.emotionFX||[]){
   const u=t-(fx.start||0),duration=fx.duration??q.onsetFrames+q.holdFrames+q.releaseFrames
   const alpha=clamp(envelope*q.fxIntensity/100*(fx.intensity??100)/100)
   if(!fx.enabled||u<0||u>=duration||!alpha)continue
   const n=clamp(box.r*(fx.size??.72),30,Math.min(W,H)*.18)
   const sign=(fx.side==='left'?-1:1)*(view>180?-1:1)
   for(const [dx,dy] of [[sign,-.72],[-sign,-.72],[0,-1],[sign,.25],[-sign,.25]]){
    const x=box.x+dx*(box.r+n*.55),y=box.y+dy*(box.r+n*.57)
    if(x<n/2||x>W-n/2||y<n/2||y>H-n/2||placed.some(p=>Math.hypot(p.x-x,p.y-y)<(p.n+n)*.74))continue
    glyph(c,fx.name,x,y,n,alpha,fx.color);placed.push({x,y,n});break
   }
  }
  return placed
 }
 // Intercept only this canvas during P9.draw. Never change the shared rig or its assets.
 function draw(c,actor,q,f,t,u,mode='D',capture=null){
  const id=actor.pair.split('/')[1], original=c.drawImage,view=actor.angle
  const old=Object.getOwnPropertyDescriptor(c,'drawImage')
  const yaw=(P9.pose(actor,t,u).head*180/Math.PI+360)%360
  const front=Math.abs(yaw-180)>157.5,visible=Math.abs(yaw-180)>67.5
  const profile=['worry','happy','anger','cry','fear','shock','smirk','worry','smirk','shock','strain','anger']
  if(mode!=='A'&&visible&&Math.abs(yaw-180)<=112.5&&sample(q,f).k>.48)
   actor={...actor,face:profile[Object.keys(poses).indexOf(q.emotion)]}
  let box,painted=false
  c.save()
  try{
   c.drawImage=function(img,...p){
    const [sx,sy,w,h,x,y,dw,dh]=p
    if((w===224||w===176)&&h===w&&heads[id]&&visible&&mode!=='A'){
     const m=c.getTransform(),pt=m.transformPoint({x:x+dw/2,y:y+dh/2})
     box={x:pt.x,y:pt.y,r:dw*.59*Math.hypot(m.a,m.b)}
     if(capture)capture({box,yaw,id,front,transform:m.translate(x,y).scale(dw/224,dh/224)})
     original.call(c,img,...p)
     if(!front||w!==224)return
     c.save();c.translate(x,y);c.scale(dw/224,dh/224);face(c,id,q,f);c.restore();painted=true
    }else original.call(c,img,...p)
   }
   P9.draw(c,actor,t,u,()=>{})
  }finally{if(old)Object.defineProperty(c,"drawImage",old);else delete c.drawImage;c.restore()}
  c.save();c.resetTransform()
  const placed=box&&mode==='D'?effects(c,q,f,box,yaw):[]
  c.restore()
  return {box,placed,painted}
 }
 return {sample,draw,glyph,effects,poses,paths,styles}
})()
