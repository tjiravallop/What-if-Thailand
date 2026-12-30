globalThis.phase2=(()=>{
 const A=AdaptiveFX,E=WitExpression,W=432,H=768,N=60
 const make=(w,h)=>Object.assign(document.createElement('canvas'),{width:w,height:h})
 const base=make(W,H),ctx=base.getContext('2d'),sheet=make(720,1280),g=sheet.getContext('2d')
 const ids=[3,2,4,8,9,10],pairs=['W05/T05','07/07A','04/04A']
 const context={width:W,height:H,safe:{x:16,y:26,w:400,h:710},blocked:[{x:24,y:635,w:384,h:92}]}
 let plans,record
 function draw(j,f){
  const shot=Math.floor(j/6),i=ids[j%6],pair=pairs[(j+shot)%3]
  const q={...demo.cue(i),holdFrames:42,releaseFrames:9,blink:[6],fxDuration:38,fxIntensity:97}
  const actor={pair,motion:'idle',angle:0},t=f/24,u=f/N
  const p=P9.pose(actor,t,u),z=[5.45,4,585/(40-p.face[1])][shot]
  const bg=ctx.createLinearGradient(0,0,0,H);bg.addColorStop(0,'#123247');bg.addColorStop(.68,'#648e94');bg.addColorStop(1,'#203b48')
  ctx.fillStyle=bg;ctx.fillRect(0,0,W,H);ctx.fillStyle='#142d4133'
  for(let x=22;x<W;x+=98)ctx.fillRect(x,0,6,660)
  ctx.fillRect(0,660,W,108)
  ctx.save();ctx.translate(216-z*p.face[0],shot===2?682:[355,266][shot]-z*p.face[1]);ctx.scale(z,z)
  let track
  E.draw(ctx,actor,q,f,t,u,'C',v=>track=v)
  ctx.restore()
  track.body={x:216-42*z,y:track.box.y+track.box.r,w:84*z,h:-p.face[1]*z}
  return {track,q,pair,shot}
 }
 function start(j){
  const tracks=Array.from({length:N},(_,f)=>draw(j,f).track)
  const {q,pair,shot}=draw(j,0),e=q.emotion,[name,at]=A.details[e]
  const scene={...context,actor:pair,accent:['Angry','Shock'].includes(e),readable:shot===0&&['Angry','Shock','Embarrassed'].includes(e)}
  const manual=(name,placement)=>({...q,fxMode:'manual',fxPlacement:placement,emotionFX:[{name,enabled:true}]})
  plans=[{...q,fxMode:'off'},manual(name,at),manual(A.symbols[e],shot===2?'Beside Head':'Above Head'),{...q,fxMode:'auto'}].map(v=>A.compile(v,scene,tracks))
  if(!plans[1].length||!plans[2].length)throw Error('missing comparison '+j)
  record={trial:j+1,startSeconds:j*N/24,pair,shot:['Close','Medium','Full'][shot],emotion:e,
    panels:plans.map(a=>a.map(({name,placement,start,end})=>({name,placement,start,end})))}
  return record
 }
 function frame(j,f){
  draw(j,f)
  plans.forEach((plan,k)=>{
   const x=k%2*360,y=Math.floor(k/2)*640
   const tile=make(W,H),c=tile.getContext('2d')
   c.drawImage(base,0,0);A.paint(c,plan,f)
   g.drawImage(tile,x,y,360,640)
  })
  g.fillStyle='#0b1c29';g.fillRect(358,0,4,1280);g.fillRect(0,638,720,4)
  return sheet.toDataURL('image/jpeg',.94).split(',')[1]
 }
 return {start,frame,draw,context}
})()
