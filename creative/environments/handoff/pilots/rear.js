// Rear-view costume drawn around the same P3 joints. Local forward becomes +Z.
function runner(pose,z,offset,yaw){
 const a=cfg.T17,scale=a.focal/z,h=a.horizon,hip=pose.hip
 function project(x,j){
  const k=a.focal/(z+j.x*cos(yaw)-x*sin(yaw))
  return [(x*cos(yaw)+offset+j.x*sin(yaw))*k,h+(a.eye+j.y)*k,k]
 }
 const side=sin(2*PI*pose.u-.52),sway=side*7
 const ground=project(0,{x:0,y:0})
 el('#0c162976',ground[0],ground[1]+scale*3,scale*87,scale*12)
 function limb(A,B,r,t,base,light){
  let [x,y,u]=A,[X,Y,v]=B
  const m=r*u,n=t*v
  p(ink,x-m,y-3*u,x+m,y-3*u,X+n,Y+3*v,X-n,Y+3*v)
  el(ink,X,Y,n,n*.6);el(ink,x,y,m,m*.55)
  el(base,x,y,m*.78,m*.37)
  p(base,x-m*.77,y,x+m*.79,y,X+n*.8,Y,X-n*.8,Y)
  p(light,x-m*.75,y,x-m*.32,y,X-n*.76,Y)
 }
 function shoe(j,k){
  let [x,y,u]=project(k*17,j.ankle)
  const heel=project(k*17,j.heel),toe=project(k*17,j.toe),lift=smooth((j.angle-.28)/.85)
  const base=(max(heel[1],toe[1])-y)/u
  ctx(x,y,u,u,k*.08)
  p(ink,-14,-15,11,-15,21,base-9,17,base+1,-14,base+1,-20,base-9)
  p('#31495d',-10,-12,9,-12,15,base-9,-14,base-8)
  l(teal,3,-14,-7,-11,5,8,8)
  ctx(0,base-2)
  const top=-6-lift*41
  p(ink,-17,0,-20,top+3,-12,top-7,11,top-7,20,top,18,0,11,5,-11,5)
  p(cream,-17,-2,-15,top+1,-10,top-4,10,top-4,16,top+2,16,-2,10,1,-9,1)
  if(lift>.1){
   p(ink,-13,-5,-12,top+3,-7,top,8,top,12,top+5,12,-5)
   for(let y=top+6;y< -6;y+=8)l('#8e8b76',2,-9,y,0,y+2,9,y)
  }
  end();end()
 }
 const order=pose.leg[0].ankle.x>pose.leg[1].ankle.x?[0,1]:[1,0]
 for(let i of order){
  let j=pose.leg[i],k=i?1:-1
  let A=project(sway+k*22,j.hip),B=project(sway*.5+k*22,j.knee),D=project(k*17,j.ankle)
  limb(A,B,26,19,'#23364c','#41717d')
  limb(B,D,19,13,'#172b43','#346171')
  shoe(j,k)
 }
 const arms=pose.arm.map((j,i)=>{
  let k=i?1:-1
  let A=project(k*51-sway,j.shoulder),B=project(k*(72-j.elbow.x*.055),j.elbow),D=project(k*(61-j.wrist.x*.13),j.wrist)
  return {j,k,A,B,D}
 })
 function arm({k,A,B,D}){
  let half=A.map((v,i)=>mix(v,B[i],.68))
  if(D[2]<B[2])limb(B,D,13,10,'#e67b39','#ffbf6a')
  ctx(...D.slice(0,2),D[2])
  p(ink,-10,-7,-13,-19,-6,-29,9,-26,14,-11,8,4,-7,4)
  p('#f39a4b',-8,-9,-9,-18,-4,-25,6,-23,10,-11,6,0,-5,0)
  l(rust,2,-7,-16,3,-17,7,-11);end()
  if(D[2]>=B[2])limb(B,D,13,10,'#e67b39','#ffbf6a')
  limb(half,B,15,14,'#e88039','#ffbf6a')
  el('#e88039',B[0],B[1],10*B[2],6*B[2])
  limb(A,half,23,19,'#e64613','#ff9621')
  l(ink,5*half[2],half[0]-17*half[2],half[1],half[0]+17*half[2],half[1])
 }
 for(let a of arms)if(a.j.elbow.x>=0)arm(a)
 const [X,Y,S]=project(sway,hip)
 ctx(X,Y,S,S)
 const shoulder=(project(-sway,pose.neck)[1]-Y)/S+7
 c.transform(1,-side*.035,2*sway/(-shoulder),-shoulder/155,0,0)
 p(ink,-58,-4,-47,-67,-72,-134,-53,-150,-19,-162,22,-162,62,-145,69,-110,51,-64,58,1,25,9,-34,5)
 p(grad(-55,0,53,0,'#b53518','#ff5718','#fb7116'),-52,-10,-42,-69,-65,-134,-22,-155,23,-155,57,-143,63,-109,45,-65,52,-4,16,2)
 p('#ff9c24',-55,-130,-6,-152,52,-142,29,-133,19,-136)
 p('#93271a',-45,-23,17,-46,-17,-26,49,-42,10,-13,-47,-9)
 p(ink,-49,-110,-22,-82,-41,-90,-34,-51)
 p(ink,55,-121,21,-74,49,-95,34,-66)
 l(teal,4,-51,-7,-44,-67,-65,-134,-20,-155)
 p(ink,-42,-150,-21,-161,60,-24,47,-12)
 p('#3c4151',-35,-147,-28,-151,54,-19,49,-17)
 l(cream,3,0,-95,14,-103,21,-91,7,-83,0,-95)
 ctx(50,-12+4*cos(4*PI*pose.u),1,1,side*.15)
 p(ink,-28,-32,23,-32,33,-18,30,26,-19,31,-32,14)
 p('#33465b',-24,-27,20,-27,26,-21,23,18,-17,24,-26,12)
 p(ink,-28,-17,28,-21,28,-3,-24,1)
 rect('#d6b369',-8,-13,13,11);l('#ee7d39',3,26,-21,24,17,-14,23)
 end();end()
 for(let a of arms)if(a.j.elbow.x<0)arm(a)
 let [x,y,s]=project(-sway,pose.neck)
 ctx(x,y,s,s,side*.072)
 p(ink,-31,-31,31,-31,22,7,39,13,0,23,-37,12,-22,4)
 p('#cd5823',-22,-24,20,-24,15,8,0,14,-18,6)
 for(let k of [-1,1]){
  ctx(0,0,k,1);p(ink,28,-47,46,-48,46,-30,32,-16)
  p('#f09144',33,-43,42,-42,41,-32,34,-25);end()
 }
 p(ink,-34,-22,-48,-57,-40,-54,-54,-72,-31,-69,-42,-85,-13,-80,-19,-94,23,-82,39,-64,51,-68,38,-40,30,-11,17,-17,8,-7,-17,-13,-25,-7)
 p('#264058',-33,-36,-43,-61,-19,-56,-24,-64,18,-63,8,-57,31,-48,-12,-50)
 p(cream,6,-83,29,-82,42,-60,27,-70,24,-53)
 l(teal,4,-35,-28,-47,-58,-38,-55,-50,-70,-28,-67,-36,-81,-13,-78)
 end()
}
