// Profile-space layer, after the original trajectory and support solve.
;(function(root){
 const rad=Math.PI/180,style={Subtle:.53,Cinematic:1,Cartoon:1.16,Comedy:1.1}
 const ease=x=>x*x*(3-2*x)
 function bind(cues,book,count){
  let end=0
  const spans=cues.map(c=>{
   const [action]=book[c.emotion]||[]
   const {onsetFrames:o,holdFrames:h,releaseFrames:r}=c
   if(!action||action!==c.bodyAction||!Object.hasOwn(style,c.actingStyle)||
    ![o,h,r].every(x=>Number.isInteger(x)&&x>=0)||!h||
    !Number.isFinite(c.intensity)||c.intensity<0||c.intensity>100||
    !(c.gazeTarget===null||Number.isFinite(c.gazeTarget)&&Math.abs(c.gazeTarget)<=120))throw Error('Invalid body cue')
   const start=end
   end+=o+h+r
   return {start,end,c,o,h,r}
  })
  if(end!==count)throw Error('Cue duration mismatch '+end+' vs '+count)
  return function apply(p,i){
   const {start,c,o,h,r}=spans.find(s=>i<s.end),f=i-start
   const u=Math.min(1,(f+1)/Math.max(o,1)),t=Math.max(0,f-o)
   const gain=ease(u)*(t<h?1:ease(1-(t-h+1)/r))
   const [action,,lean,raise,tilt,turn,shift,arms]=book[c.emotion]
   const beat=Math.sin(f*.39),shiver=Math.sin(f*2.1)
   let w=gain*c.intensity/100*style[c.actingStyle]
   if(c.actingStyle==='Comedy')w*=1+.12*Math.sin(u*Math.PI)
   if(action==='startle')w*=1-.55*ease(Math.min(1,t/16))
   if(!w)return
   const scale=p.limbWidth,side=Math.sin(p.yaw)
   const bob=action==='bounce'?5*beat:action==='pant'?4*beat:action==='shrug'?3*beat:0
   const tremble=action==='guard'?shiver*1.6:action==='clench'?shiver*.65:0
   const dx=w*(shift+tremble)*scale*side
   const theta=lean*rad*w*side
   const [x,y]=p.hip
   // Weight transfer without moving heels, toes or the locked world root.
   p.hip[0]+=dx
   for(const l of p.legs){l.h[0]+=dx;l.knee[0]+=.45*dx}
   function torso(v,shoulder=0){
    const a=v[0]-x,b=v[1]-y
    v[0]=x+dx+a*Math.cos(theta)-b*Math.sin(theta)
    v[1]=y+a*Math.sin(theta)+b*Math.cos(theta)+w*(bob+shoulder)*scale
   }
   torso(p.neck);torso(p.face)
   p.head+=rad*w*(c.gazeTarget??(action==='scan'?turn*Math.sin(.16*f):turn))
   p.m={...p.m,tilt:p.m.tilt+rad*w*tilt*side}
   const grip=['clench','brace'].includes(action)
   for(const [j,l] of p.arms.entries()){
    const a=l.sh,b=l.elbow,d=l.hand
    const angles=[Math.atan2(b[0]-a[0],b[1]-a[1]),Math.atan2(d[0]-b[0],d[1]-b[1])]
    const lengths=[Math.hypot(a[0]-b[0],a[1]-b[1]),Math.hypot(d[0]-b[0],d[1]-b[1])]
    for(const v of [a,b,d])torso(v,raise)
    if(!arms)continue
    const jitter=action==='fidget'?Math.sin(f*.81+j*2)*14:0
    const blend=Math.min(1,w*(p.key==='walk'?.65:1))
    for(const [k,v] of [b,d].entries()){
     const from=angles[k]-theta,target=side*rad*(arms[j*2+k]+jitter)
     const ang=from+(target-from)*blend
     const origin=k?b:a
     v[0]=origin[0]+lengths[k]*Math.sin(ang)
     v[1]=origin[1]+lengths[k]*Math.cos(ang)
    }
   }
   if(arms&&w>.2&&root.F3Hands)p.palm=(g,sign,skin)=>{
    const {hand,elbow}=p.arms[sign===1?1:0]
    F3Hands.draw(g,grip?'fist':'open',{side:sign===1?'left':'right',view:Math.round(p.yaw/rad/45)*45,width:6.4*scale,angle:Math.atan2(hand[0]-elbow[0],elbow[1]-hand[1]),skin,x:hand[0],y:hand[1]})
   }
  }
 }
 root.WitBody={bind}
})(globalThis)
