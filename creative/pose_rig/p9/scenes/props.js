// Scenic props use the actor's floor, yaw, and camera elevation.
;(function(S){
 const {line,poly,oval,box,phone}=S.art
 const {sin,cos}=Math
 const ink='#171727',paper='#fff0c6',orange='#f76a37',steel='#396876',sun='#ffbf47'
 function chair(g,P,top,left,right){
  for(const z of [-65,65]){
   for(const x of [left,right])line(g,ink,5,P(x,top,z),P(x,0,z))
   line(g,steel,4,P(left,top,z),P(left,-293,z))
  }
  const panel=(a,b,y,v)=>poly(g,sun,1.6,P(a,y,-71),P(b,v,-71),P(b,v,71),P(a,y,71))
  panel(left,left,-292,-198);panel(left,right,top,top)
  line(g,ink,5,P(left,top,0),P(right,top,0))
  line(g,orange,5,P(right,top,-70),P(right,top,70))
 }
 function steps(g,{world:P,id,s},front){
  const up=id==='board',dir=up?1:-1
  const X=x=>up?x:288-x
  if(!front&&Math.abs(s)<.1){
   const [xx,yy]=P(X(345),-216)
   box(g,xx-217,yy-319,434,396,6,orange,2)
   box(g,xx-217,yy-284,434,174,0,'#254352',2)
   for(const dx of [-208,95])box(g,xx+dx,yy-276,113,147,5,'#719da7',2)
   box(g,xx-90,yy-309,180,312,2,'#142c39',2)
   line(g,sun,5,[xx-71,yy-257],[xx-71,yy-15])
   line(g,sun,5,[xx+71,yy-257],[xx+71,yy-15])
  }
  const far=s<0?-112:112
  if(!front){
   // High landing and the open, recessed bus door.
   const quad=(x,y,w,h,col)=>poly(g,col,1.2,P(X(x),y,far),P(X(x+w),y,far),P(X(x+w),y+h,far),P(X(x),y+h,far))
   if(Math.abs(s)>.1){
   quad(166,-805,740,800,orange)
   quad(580,-730,287,292,'#214451');quad(605,-708,229,240,'#9ecbc6');quad(171,-740,412,332,'#214451')
   quad(179,-735,201,520,'#142c39');quad(391,-729,181,295,'#75b4bc')
   quad(391,-355,482,39,paper)
   quad(391,-290,455,13,ink)
   const [wx,wy]=P(X(473),-90,far)
   oval(g,wx,wy,47*Math.abs(s),48,ink,2);oval(g,wx,wy,29*Math.abs(s),30,'#89969c',2)
   oval(g,wx,wy,14*Math.abs(s),15,steel,2)
   const [nx,ny]=P(X(456),-378,far)
   box(g,nx-26,ny-26,52,28,4,ink)
   g.textAlign='center';g.fillStyle=paper;g.font='bold 20px sans-serif';g.fillText('๘',nx,ny-6)
   line(g,sun,5,P(X(189),-690,far),P(X(189),-241,far))
   }
   for(let i=0;i<5;i++){
    const a=X(i*72-36),b=X(i*72+36),y=-44*(i+1)
    poly(g,'#455465',1,P(a,y,-113),P(a,y,113),P(a,y+44,113),P(a,y+44,-113))
    poly(g,'#98adad',1,P(a,y,-113),P(a,y,113),P(b,y,113),P(b,y,-113))
    line(g,sun,2,P(a,y,-113),P(a,y,113))
   }
   line(g,steel,6,P(X(324),-219,-112),P(X(324),-219,112))
  }else{
   const z=-far
   for(let i=0;i<5;i++){
    const x=X(i*72-36),y=-44*(i+1)
    poly(g,'#2a4856',.8,P(x,y,z),P(x+dir*72,y,z),P(x+dir*72,0,z),P(x,0,z))
    line(g,sun,1.6,P(x,y,z),P(x+dir*72,y,z))
   }
   line(g,ink,6,P(X(325),-760,z),P(X(325),-218,z))
   line(g,paper,2,P(X(325),-740,z),P(X(325),-244,z))
  }
 }
 function bike(g,scene,front){
  const {s,c,world:P,u}=scene,r=Math.abs(s)
  if(!front){
   oval(g,22*s,0,48+123*r,10,'#14223940')
   for(const x of [-130,242]){
    const [cx,cy]=P(x,-60)
    g.save();g.translate(cx,cy);g.scale(.23+.77*r,1)
    oval(g,0,0,31,31,'#222032',2)
    oval(g,0,0,23,23,'#95afb0',2);oval(g,0,0,17,17,ink)
    g.rotate(31*u)
    for(let i=0;i<5;i++){line(g,paper,2,[0,0],[0,-17]);g.rotate(Math.PI*.4)}
    oval(g,0,0,6,6,steel,1);g.restore()
   }
   const Q=(col,...points)=>poly(g,col,2,...points.map(([x,y])=>P(x,y)))
   Q(ink,[-190,-211],[48,-210],[108,-91],[178,-96],[196,-261],[239,-251],[220,-51],[26,-48],[-100,-142])
   Q(orange,[-220,-207],[-10,-193],[84,-96],[161,-86],[135,-62],[29,-65],[-69,-134],[-201,-148])
   line(g,ink,16,P(-184,-213),P(40,-213));line(g,'#394454',10,P(-183,-217),P(45,-217))
   line(g,ink,9,P(241,-59),P(190,-305))
   line(g,steel,5,P(242,-60),P(192,-293))
   line(g,ink,6,P(170,-322,-78),P(170,-322,78))
   if(c<-.5){
    const [x,y]=P(-185,-157)
    box(g,x-31,y-18,62,46,14,orange,2);box(g,x-21,y-10,42,11,4,'#af3133',1)
    box(g,x-16,y+6,32,16,3,paper,1)
   }
  }
  if(front&&c>-.3||!front&&c<=-.3){
   const [x,y]=P(202,-242)
   const w=34-r*15
   poly(g,orange,2,[x-w,y-14],[x+w,y-14],[x+w*.65,y+50],[x,y+62],[x-w*.65,y+50])
   oval(g,x,y-26,w+2,16,ink);oval(g,x+4*s,y-26,w-4,11,paper,1.5)
   line(g,ink,3,[x-w*.53,y+4],[x,y+22],[x+w*.53,y+4])
   for(const z of [-88,88]){
    const [mx,my]=P(191,-369,z)
    line(g,ink,2,P(178,-325,z*.65),[mx,my]);oval(g,mx,my,8,5,'#e7f8ea',1.5)
   }
  }
 }
 function car(g,scene,front){
  const {world:P,s,c,u}=scene,l=Math.abs(s)
  const cx=33*s,w=103+112*l
  if(!front){
   box(g,cx-w*.74,-267,w*1.42,216,32,ink,2)
   box(g,cx-w*.74+8,-258,w*1.42-16,173,26,'#86a7a5')
   box(g,-39,-193,78,115,12,'#283646',2)
   box(g,cx-28,-284,56,19,4,sun,2)
   g.fillStyle=ink;g.font='bold 13px sans-serif';g.textAlign='center';g.fillText('TAXI',cx,-270)
   for(const offset of [-1,1]){
    const mx=cx+offset*w*.85
    line(g,ink,5,[mx,-166],[cx+offset*w*.6,-145])
    box(g,mx-12,-173,24,14,5,sun,1.5)
   }
   poly(g,'#d0efe650',0,[cx-w*.55,-247],[cx-w*.35,-247],[cx-w*.61,-184],[cx-w*.66,-184])
   for(const x of [cx-w*.64,cx+w*.64]){
    oval(g,x,-34,17+16*l,34,ink,2);oval(g,x,-34,11+10*l,23,'#b1a993',2)
    oval(g,x,-34,5+4*l,10,steel,1)
   }
   return
  }
  if(c>-.3){
   const [x,y]=P(140,-316)
   g.save();g.translate(x,y);g.scale(.32+.68*Math.abs(c),1);g.rotate(.27*sin(u*Math.PI*4))
   g.strokeStyle=ink;g.lineWidth=5;g.beginPath();g.arc(0,0,26,0,Math.PI*2);g.stroke()
   line(g,ink,5,[-24,0],[0,0],[0,24]);line(g,ink,5,[0,0],[24,0]);g.restore()
  }
  box(g,cx-w,-125,w*2,89,19,'#138474',2)
  box(g,cx-w,-139,w*2,46,16,sun,2)
  box(g,cx-w+4,-76,w*2-8,6,2,'#174350')
  for(const z of [-1,1])box(g,cx+z*(w-29)-17,-103,34,14,5,c<-.3?'#ee4b2e':paper,1.2)
  if(l<.55){
   box(g,cx-32,-72,64,18,2,paper,1)
   line(g,ink,3,[cx-30,-100],[cx,-95],[cx+30,-100])
   g.font='bold 11px sans-serif';g.fillStyle=ink;g.textAlign='center';g.fillText('ทข 82',cx,-59)
  }
  if(c<-.4)box(g,cx-w*.72,-181,w*1.44,62,11,sun,2)
 }
 S.props=(g,scene,front)=>{
  const {world:P,s,c,profile,u,id,list}=scene,{a,p,useMaster}=list[0]
  const m=a.m
  if(id==='sit'&&!front&&!useMaster){
   const {top,left,right}=m.props.chair
   chair(g,P,top,left,right)
  }
  if(id==='vault'&&!front&&!useMaster){
   const {x,width,height}=m.props.vault
   for(const z of [-87,87])line(g,ink,9,P(x,-height,z),P(x,0,z))
   poly(g,orange,1.6,...[[-1,-1],[-1,1],[1,1],[1,-1]].map(([i,j])=>P(x+i*width/2,-height,j*90)))
   line(g,sun,6,P(x,-height,-90),P(x,-height,90))
  }
  if(id==='pick'&&a.phone==='ground'&&!front){
   const q=P(128*m.bones.thigh/124,-9,-56)
   phone(g,q[0],q[1],Math.PI/2,.76)
  }
  if(id==='bat'&&!useMaster&&!front){
   const {grip,angle}=m.props.bat
   const start=P(grip.x,grip.y)
   const end=P(grip.x+185*sin(angle),grip.y-185*cos(angle))
   line(g,ink,12,start,end);line(g,'#d38342',8,start,end);oval(g,end[0],end[1],6,6,sun,1)
  }
  if((id==='ride'||id==='pillion')&&!profile)bike(g,scene,front)
  if(id==='pillion'&&profile&&front)line(g,ink,4,P(-104,-69),P(-60,-69))
  if(id==='board'||id==='exit')steps(g,scene,front)
  if(id==='drive')car(g,scene,front)
  if(id==='rail'&&!front){
   const lane=Math.abs(c)>.95?-88:s*c>0?50:-50,top=P(112,-588,lane),base=P(112,0,lane)
   line(g,ink,8,top,base);line(g,'#bdced0',5,top,base)
   line(g,ink,6,[top[0]-190,top[1]],[top[0]+190,top[1]])
   for(const dx of [-105,85]){
    line(g,ink,5,[top[0]+dx,top[1]],[top[0]+dx,top[1]+36])
    box(g,top[0]+dx-14,top[1]+29,28,19,7,sun,2)
   }
  }
 }
})(F3Scenes)
