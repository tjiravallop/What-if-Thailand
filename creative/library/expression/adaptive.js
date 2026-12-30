// Phase 2 • compile once in timeline order, render in any order.
globalThis.AdaptiveFX=(()=>{
 const E=WitExpression
 const placements=['Forehead','Temple','Cheek','Eye','Mouth','Beside Head','Above Head','Behind Character','Around Body','Screen Space','None']
 const defaults={fxMode:'auto',actingStyle:'Cinematic',allowNoFX:true,fxIntensity:78,fxDuration:24,fxCooldown:48}
 const details={Sad:['tears','Eye'],Fear:['sweatDrop','Temple'],Embarrassed:['blush','Cheek'],
  Exhausted:['sweatDrop','Forehead'],Angry:['blush','Cheek'],Shock:['sweatDrop','Temple'],
  Surprise:['sweatDrop','Temple'],Happy:['blush','Cheek'],Confused:['sweatDrop','Temple']}
 const symbols={Angry:'angerMark',Sad:'stressShadow',Embarrassed:'surpriseLines',Fear:'shockLines',
  Shock:'exclamationMark',Happy:'sparkle',Confused:'questionMark',Exhausted:'dizzyStars',Surprise:'surpriseLines',Suspicious:'questionMark'}
 const clamp=t=>Math.max(0,Math.min(1,t)), ease=t=>clamp(t)**2*(3-2*clamp(t))
 const rect=(x,y,w,h=w)=>({x:x-w/2,y:y-h/2,w,h})
 const hit=(a,b)=>a.x<b.x+b.w&&b.x<a.x+a.w&&a.y<b.y+b.h&&b.y<a.y+a.h
 const inside=(a,b)=>a.x>=b.x&&a.y>=b.y&&a.x+a.w<=b.x+b.w&&a.y+a.h<=b.y+b.h
 function choose(q,ctx,track){
  const {emotion:e,actingStyle:s}=q
  if(q.fxMode==='off'||q.fxPlacement==='None'||!q.fxIntensity)return []
  if(q.fxMode==='manual')return (q.emotionFX||[]).filter(f=>f.enabled).map(f=>({...f,at:f.placement??q.fxPlacement??'Beside Head'}))
  const force=!q.allowNoFX, playful=['Cartoon','Comedy'].includes(s)
  if(!force&&(ctx.readable||ctx.bodyClear||ctx.quiet||q.intensity===0||e==='Neutral'))return []
  const options=[],detail=details[e],symbol=symbols[e]
  const large=track.box.r>=ctx.width*.20
  if((s!=='Subtle'||ctx.accent||force)&&detail&&track.front&&(large||force)&&(!playful||!ctx.punchline))
   options.push({name:detail[0],at:detail[1]})
  if(symbol&&(playful||force||(s==='Cinematic'&&ctx.accent&&!large)))
   for(const at of ['Beside Head','Above Head','Around Body'])options.push({name:symbol,at})
  if(q.fxPlacement)return options.length?[{...options[0],at:q.fxPlacement}]:[]
  return options
 }
 // Local P9 portrait positions in 224px art space. Eye and mouth mean adjacent, never centred.
 const marks={T05:[94,151,142,123,187], '07A':[89,147,133,119,184],'04A':[97,146,149,122,188]}
 function target(t,fx,sign,ctx){
  const {x,y,r}=t.box,at=fx.at,b=t.body
  const detail=placements.slice(0,5).includes(at)
  if(detail){
   if(!t.front||!marks[t.id])return
   const [l,h,ey,mx,my]=marks[t.id],eye=sign<0?l:h
   const [u,v,d]={
    Forehead:[mx,ey-43,14],Temple:[eye+sign*15,ey+22,13],
    Cheek:[eye+sign*3,ey+23,17],Eye:[eye+sign*5,ey+27,15],
    Mouth:[mx+sign*29,my-3,11]
   }[at]
   const p=t.transform.transformPoint({x:u,y:v})
   const n=d*Math.hypot(t.transform.a,t.transform.b)*Math.min(1,fx.size??1)
   if(n<3)return
   return {x:p.x,y:p.y,n,detail,angle:Math.atan2(t.transform.b,t.transform.a)}
  }
  const room=at==='Above Head'?(y-r-(ctx.safe?.y??0))/1.2:Infinity
  if(room<22)return
  const n=Math.min(room,ctx.width*(at==='Beside Head'?.12:.17),Math.max(28,r*(fx.size??.8)))
  const gap=r+n*.6
  switch(at){
   case 'Beside Head':return {x:x+sign*gap,y:y-r*.25,n}
   case 'Above Head':return {x,y:y-gap,n}
   case 'Around Body':if(b)return {x:b.x+(sign>0?b.w+n*.62:-n*.62),y:b.y+b.h*.38,n};break
   case 'Behind Character':if(b)return {x:b.x+(sign>0?b.w:0),y:b.y+b.h*.32,n,behind:true};break
   case 'Screen Space':return {x:ctx.screen?.[0]??ctx.width*(sign>0?.82:.18),y:ctx.screen?.[1]??ctx.height*.18,n}
  }
 }
 function compile(input,ctx,tracks,history=[]){
  const q={...defaults,...input},base=q.startFrame??0,span=q.onsetFrames+q.holdFrames+q.releaseFrames
  const first=tracks.find(t=>t?.box)
  const result=[]
  if(!first)return result
  const safe=ctx.safe??{x:0,y:0,w:ctx.width,h:ctx.height}
  for(const fx of choose(q,ctx,first)){
   const start=fx.start??Math.min(q.onsetFrames,8)
   const end=Math.min(span,start+(fx.duration??q.fxDuration))
   if(start>=end||fx.at==='None'||fx.intensity===0)continue
   if(history.some(a=>a.actor===ctx.actor&&a.name===fx.name&&base+start<a.end+q.fxCooldown))continue
   const side=(fx.side==='left'?-1:1)*(first.yaw>180?-1:1)
   for(const sign of [side,-side]){
    const samples=[]
    for(let f=start;f<end;f++){
     const t=tracks[f]
     if(!t?.box)break
     const p=target(t,fx,sign,ctx)
     if(!p)break
     const bounds=rect(p.x,p.y,p.n)
     const avoid=[...(ctx.blocked||[]),...(t.blocked||[]),...(ctx.reserved?.[base+f]||[])]
     if(!p.detail)avoid.push(rect(t.box.x,t.box.y,t.box.r*2))
     if(!inside(bounds,safe)||avoid.some(a=>hit(bounds,a))||result.some(a=>a.samples[base+f-a.start]&&hit(bounds,a.samples[base+f-a.start].bounds)))break
     samples.push({...p,bounds})
    }
    if(samples.length!==end-start)continue
    result.push({actor:ctx.actor,name:fx.name,placement:fx.at,start:base+start,end:base+end,
     intensity:q.fxIntensity*(fx.intensity??100)/10000,color:fx.color,style:q.actingStyle,samples})
    break
   }
   if(result.length&&q.fxMode==='auto')break
  }
  return result
 }
 function reserve(plan,table){
  for(const a of plan)a.samples.forEach((p,i)=>(table[a.start+i]??=[]).push(p.bounds))
 }
 function paint(c,plan,f,layer='front'){
  c.save();c.resetTransform()
  for(const a of plan){
   const i=f-a.start,p=a.samples[i]
   if(!p||!!p.behind!==(layer==='behind'))continue
   const u=(i+1)/Math.min(7,a.samples.length),out=(a.end-f)/6
   const pop=!p.detail&&['Comedy','Cartoon'].includes(a.style)
   const scale=pop?.55+.45*ease(u*1.6)+.10*Math.sin(Math.PI*clamp(u)):.86+.14*ease(u)
   const alpha=a.intensity*ease(u*1.5)*ease(out)
   c.save();c.translate(p.x,p.y);c.rotate(p.angle||0)
   if(a.name==='blush'&&p.detail){
    c.globalAlpha=alpha;c.fillStyle=a.color||'#d74b3f'
    c.beginPath();c.ellipse(0,0,p.n*.48,p.n*.24,0,0,7);c.fill()
    c.strokeStyle='#ffb58d';c.lineWidth=p.n*.07
    for(const x of [-.21,0,.21]){c.beginPath();c.moveTo(x*p.n,p.n*.12);c.lineTo((x+.1)*p.n,-p.n*.12);c.stroke()}
   }else E.glyph(c,a.name,0,0,p.n*scale,alpha,a.color)
   c.restore()
  }
  c.restore()
 }
 return {compile,reserve,paint,placements,defaults,details,symbols,hit,inside}
})()
