globalThis.placementBoard=()=>{
 const A=AdaptiveFX,E=WitExpression,make=(w,h)=>Object.assign(document.createElement('canvas'),{width:w,height:h})
 const page=make(1080,1560),g=page.getContext('2d')
 g.fillStyle='#0b1c29';g.fillRect(0,0,1080,1560)
 const frame=16,q={...demo.cue(0),fxMode:'manual',fxDuration:20}
 function actor(pair,x,y,z){
  const cv=make(360,480),c=cv.getContext('2d'),a={pair,angle:0,motion:'idle'}
  const t=frame/24,u=frame/35,p=P9.pose(a,t,u)
  c.translate(x-z*p.face[0],y-z*p.face[1]);c.scale(z,z)
  let track
  E.draw(c,a,q,frame,t,u,'C',v=>track=v)
  track.body={x:x-26*z,y:y+track.box.r,w:52*z,h:Math.min(138,-p.face[1]*z)}
  return {cv,track}
 }
 const log=[]
 for(const [i,at] of [...A.placements,'Two actors'].entries()){
  const cv=make(360,480),c=cv.getContext('2d')
  c.fillStyle='#486977';c.fillRect(0,0,360,480)
  const multi=i===11,reserved={}
  const actors=multi?[actor('W05/T05',110,143,1.55),actor('07/07A',250,143,1.55)]:[actor('W05/T05',180,170,3)]
  const plans=actors.map(({track},j)=>{
   const name=['sweatDrop','sweatDrop','blush','tears','sweatDrop','questionMark','ideaBulb','shockLines','sparkle','exclamationMark','sparkle','questionMark'][i]
   const blocked=actors.filter((_,k)=>k!==j).map(({track:{box:{x,y,r}}})=>({x:x-r,y:y-r,w:r*2,h:r*2}))
   const config={actor:String(j),width:360,height:360,reserved,blocked,screen:[310,54]}
   const plan=A.compile({...q,fxPlacement:multi?'Beside Head':at,emotionFX:[{name,enabled:true,side:j?'left':'right'}]},config,Array(36).fill(track))
   if(plan.length!==(i===10?0:1))throw Error(at)
   A.reserve(plan,reserved)
   return plan
  })
  if(multi&&A.hit(...reserved[frame]))throw Error('collision')
  plans.forEach(p=>A.paint(c,p,frame,'behind'))
  actors.forEach(a=>c.drawImage(a.cv,0,0))
  plans.forEach(p=>A.paint(c,p,frame))
  const x=i%3*360,y=Math.floor(i/3)*390
  g.drawImage(cv,0,0,360,360,x+3,y+3,354,354)
  g.fillStyle='#f9d9a2';g.font='bold 18px sans-serif';g.fillText(at,x+14,y+380)
  log.push({at,boxes:reserved[frame]||[]})
 }
 return {data:page.toDataURL('image/jpeg',.95).split(',')[1],log}
}
