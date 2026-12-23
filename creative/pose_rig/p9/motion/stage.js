// A camera follows the walk only. Other moves play out in world space.
globalThis.R8Stage=(()=>{
 const lib=F3Motion,keys=Object.keys(lib.names)
 const ink='#103137',gold='#ffca70',mint='#a6e0ce',paper='#fff6e3'
 function text(g,t,x,y,size,color=ink,align='left'){
  g.fillStyle=color;g.font='bold '+size+'px system-ui,sans-serif';g.textAlign=align;g.fillText(t,x,y)
 }
 function panel(g,a,u,x,y,w,h,bg,tag,large=false){
  const m=a.motion,walk=m==='walk',p=lib.pose(a,u),s=Math.sin(p.yaw),c=Math.cos(p.yaw)
  const profile=p.m.profileSpec,ratio=profile.bones.collar/163
  const center=({walk:0,jump:21,roll:128,faceDown:133,faceUp:-52})[m]*ratio
  const tall=m==='jump'?374:m==='walk'?280:289
  const wide=({walk:174,jump:236,roll:386,faceDown:343,faceUp:312})[m]
  const extent=(c>0?{walk:0,jump:30,roll:315,faceDown:290,faceUp:120}:
                        {walk:0,jump:28,roll:45,faceDown:39,faceUp:204})[m]
  const depth=extent*Math.abs(c)*Math.sin(p.pitch)
  const clearance=(walk?13:17)+depth
  const margins=large?65:45
  const scale=Math.min((h-margins-26)/(tall+clearance),(w-34)/(Math.max(155,wide*Math.abs(s)+74*Math.abs(c))))
  const slide=walk?p.travel*s:0
  const floorY=y+h-21-scale*clearance
  const floorShift=walk?p.travel*c*Math.sin(p.pitch):0
  g.save();g.beginPath();g.rect(x,y,w,h);g.clip()
  g.fillStyle=bg;g.fillRect(x,y,w,h)
  const baseX=x+w/2-scale*(center*s+slide)
  const rowY=floorY-scale*floorShift
  const horizon=floorY-scale*(m==='walk'?49:Math.max(68,Math.abs(c)*Math.sin(p.pitch)*306))
  g.fillStyle='#1536390d';g.fillRect(x,horizon,w,y+h-horizon)
  g.lineWidth=1;g.strokeStyle='#234a471a';g.beginPath()
  const grid=scale*60,step=scale*18
  for(let col=Math.floor((x-baseX)/grid);col<=(x+w-baseX)/grid;col++){
   const xx=baseX+col*grid
   g.moveTo(xx,horizon);g.lineTo(xx,y+h)
  }
  for(let r=Math.ceil((horizon-rowY)/step);r<=(y+h-rowY)/step;r++){
   const yy=rowY+r*step
   g.moveTo(x,yy);g.lineTo(x+w,yy)
  }
  g.stroke()
  g.save();g.translate(baseX,rowY);g.scale(scale,scale)
  function shadow(x,y,rx,ry,alpha){
   g.save();g.translate(x,y);g.scale(rx,ry)
   const grad=g.createRadialGradient(0,0,0,0,0,1)
   grad.addColorStop(0,'rgba(16,36,35,'+alpha+')');grad.addColorStop(1,'rgba(16,36,35,0)')
   g.fillStyle=grad;g.fillRect(-1,-1,2,2);g.restore()
  }
  const float=Math.max(0,-Math.max(...p.m.leg.map(l=>Math.max(l.toe.y,l.heel.y))))*.5
  shadow(p.hip[0],p.floor,55*ratio,9,.22/(1+float/38))
  p.legs.forEach((l,i)=>{
   const bone=p.m.leg[i],air=-Math.max(bone.heel.y,bone.toe.y)*.5
   shadow(l.foot[0]+5*s,l.foot[1]-bone.ankle.y*.5,23*ratio,4,.39/(1+air/4))
  })
  if(p.m.hip.y>-110){
   const k=Math.max(0,1+p.m.hip.y/110)
   shadow(p.hip[0],p.floor,64,13,.36*k)
   if(!walk&&m!=='jump')shadow(p.face[0],p.face[1]-p.m.ear.y*.5,35,9,.28*k)
  }
  if((m==='faceUp'||m==='faceDown')&&p.m.hip.y>-110){
   const z=Math.min(1,Math.max(0,(110+p.m.hip.y)/68))
   const dx=s,dy=c*Math.sin(p.pitch)
   g.save()
   g.translate(p.hip[0],p.floor)
   g.rotate(Math.atan2(dy,dx))
   shadow(-8,0,162*ratio*Math.hypot(dx,dy),40,.53*z)
   if(m==='faceDown'||m==='faceUp')shadow(0,0,110*ratio*Math.hypot(dx,dy),34,.24*z)
   g.restore()
  }
  lib.draw(g,a,u,p)
  g.restore()
  text(g,tag,x+18,y+(large?45:32),large?28:21,ink)
  g.restore()
 }
 function frame(g,pair,motion,u,slow){
  const i=keys.indexOf(motion),w=1600,h=900
  g.fillStyle=ink;g.fillRect(0,0,w,h)
  text(g,'F3    /    P9     •     R8',35,59,29,mint)
  text(g,'0'+(i+1)+'    '+lib.names[motion],395,62,40,gold)
  text(g,pair+'      /      '+(slow?'0.5×':'1×')+'      /      24 FPS',w-34,58,26,paper,'right')
  const a={motion,pair}
  panel(g,{...a,angle:90},u,18,91,804,741,paper,'90°    /    ด้านข้าง',true)
  for(const [j,angle] of [0,45,180,135].entries())
   panel(g,{...a,angle},u,830+j%2*380,91+Math.floor(j/2)*374,372,367,j===0||j===3?'#e5eadf':'#f6ead4',angle+'°')
  for(const [j,key] of keys.entries()){
   const x=18+j*314
   g.fillStyle=j===i?gold:'#285057';g.fillRect(x,846,306,4)
   text(g,'0'+(j+1)+'   '+lib.names[key],x+5,881,21,j===i?gold:mint)
  }
 }
 return {frame,panel}
})()
