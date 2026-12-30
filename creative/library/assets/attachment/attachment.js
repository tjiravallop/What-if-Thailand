// Local projected coordinates from F3Scenes.project. s=-1 is anatomical right.
globalThis.PropAttachment=(()=>{
 const mix=(a,b,t)=>a.map((x,i)=>x+(b[i]-x)*t)
 const distance=(a,b)=>Math.hypot(...a.map((x,i)=>x-b[i]))
 const smooth=x=>{x=Math.min(1,Math.max(0,x));return x*x*(3-2*x)}
 const valid={placed:['pickup'],pickup:['held'],held:['use','transfer','stored'],use:['held','transfer','stored'],transfer:['held','use'],stored:['pickup']}
 function anchors(p){
  const {hip,neck,arms,yaw,limbWidth:w}=p
  const front=(v,d,l=0)=>[v[0]+w*(d*Math.sin(yaw)+l*Math.cos(yaw)),v[1],v[2]+w*(d*Math.cos(yaw)-l*Math.sin(yaw))]
  return {rightHand:arms[0].hand,leftHand:arms[1].hand,rightShoulder:arms[0].sh,leftShoulder:arms[1].sh,
   chest:front(mix(neck,hip,.34),15),neck,waist:front(hip,14),back:front(mix(neck,hip,.45),-17),
   pocket:front(mix(neck,hip,1.16),2,-24)}
 }
 const hands=['leftHand','rightHand']
 const mounts=['leftShoulder','rightShoulder','neck','chest','back','waist','pocket']
 function validate(events){
  if(!events.length)throw Error('empty track')
  for(let i=0;i<events.length;i++){
   const a=events[i-1],b=events[i]
   if(!Object.hasOwn(valid,b.state)||!Number.isInteger(b.frame)||b.frame<0)throw Error('invalid event')
   const allowed=b.state==='placed'?['world']:b.state==='stored'?mounts:
    ['held','use'].includes(b.state)?hands.concat(mounts):hands
   if(!allowed.includes(b.anchor))throw Error('incompatible anchor')
   if(b.state!=='transfer'&&('duration' in b||'to' in b))throw Error('unexpected transfer fields')
   if(i&&(a.frame>=b.frame||!valid[a.state].includes(b.state)))throw Error('illegal transition')
   if(b.state==='transfer'&&(!['rightHand','leftHand'].includes(b.to)||!['rightHand','leftHand'].includes(b.anchor)||b.anchor===b.to||!Number.isInteger(b.duration)||b.duration<1))throw Error('invalid transfer')
   if(a?.state==='transfer'&&(a.to!==b.anchor||b.frame<a.frame+a.duration))throw Error('premature release')
   if(a&&[a.anchor,b.anchor].every(k=>['leftHand','rightHand'].includes(k))&&a.anchor!==b.anchor&&a.state!=='transfer')throw Error('hand jump')
  }
 }
 function resolve(events,f,pose,world,limit=16){
  validate(events)
  const e=events.filter(a=>a.frame<=f).at(-1)
  if(!e)return null
  const points={...anchors(pose),world},a=points[e.anchor]
  if(!a)throw Error('unknown anchor')
  if(!a.every(Number.isFinite)||a.length!==3||!Number.isFinite(limit)||limit<=0)throw Error('invalid coordinates or limit')
  if(f===e.frame&&['pickup','stored'].includes(e.state)){
   const prev=events[events.indexOf(e)-1]
   if(prev&&(!points[prev.anchor]||distance(a,points[prev.anchor])>limit))throw Error('MISSING contact')
  }
  let pos=a,owner=e.anchor
  if(e.state==='transfer'){
   const b=points[e.to],u=(f-e.frame)/e.duration
   if(u<1&&distance(a,b)>limit)throw Error('MISSING hand contact')
   pos=mix(a,b,smooth(u));if(u>=.5)owner=e.to
  }
  return {state:e.state,owner,pos,visible:e.state!=='stored'}
 }
 // Reuse P9 depth ordering on a transient projected pose, never mutate shared rig data.
 function paint(g,v,drawHand,drawBody){
  const p=v.p,paint=p.paint,palm=p.palm,phone=v.a.phone
  if(drawHand&&phone==='held')v.a.phone=null
  p.palm=(c,s,skin)=>{
   const hand=s===1?'leftHand':'rightHand'
   if(!drawHand?.(c,hand,skin))palm(c,s,skin)
  }
  p.paint=(c,layers)=>paint(c,{...layers,torso:()=>{
   drawBody?.(c,'far');c.save();layers.torso();c.restore();drawBody?.(c,'near')
  }})
  g.save()
  try{
   g.translate(v.origin[0],v.origin[1])
   P9.drawPart(g,{face:v.a.face},p,'motion')
  }finally{v.a.phone=phone;p.paint=paint;p.palm=palm;g.restore()}
 }
 return {anchors,resolve,paint,validate,mix,distance,smooth}
})()
