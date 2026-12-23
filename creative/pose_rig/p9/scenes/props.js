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
  // At either end of the stair flight the side panels project edge-on.
  // Use one continuous set of treads rather than painting thin wedges.
  if(Math.abs(s)<.1){
   if(front)return
   const floor=P(X(-36),0)[1],top=P(X(324),-220)[1]
   box(g,-59,top,118,floor-top,1,ink)
   for(let i=0;i<5;i++){
    const y=P(X(72*i),-44*(i+1))[1]
    const h=P(X(72*i-36),-44*i)[1]-y
    box(g,-56,y,112,h,0,'#324a57')
    box(g,-56,y,112,6,0,'#94a8ad')
    line(g,sun,1.6,[-56,y+6],[56,y+6])
   }
   return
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
 // A rear elevation needs a tyre tread, fender, saddle and lamp, not
 // two superimposed wheel profiles and the headlight from the far end.
 function rearBike(g,{world:P,id,u},front){
  if(!front){
   oval(g,0,0,61,8,'#14223940')
   box(g,-10,-61,20,62,9,'#242334',2)
   for(let i=0;i<7;i++){
    const y=-5-i*7-(u*206)%7
    line(g,'#504a5a',1.4,[-6,y-2],[0,y],[6,y-2])
   }
   for(const sign of [-1,1]){
    const grip=P(162,-320,sign*70),mirror=[sign*53,grip[1]-26]
    line(g,ink,6,[0,grip[1]+6],grip,[sign*45,grip[1]])
    line(g,ink,2.8,grip,[sign*45,grip[1]-22],mirror)
    oval(g,...mirror,10,6,ink);oval(g,...mirror,8,4,'#a4dce1')
    line(g,paper,1,[mirror[0]-5,mirror[1]+1],[mirror[0],mirror[1]-2])
    line(g,ink,5,[sign*13,-42],[sign*42,-42])
    if(id==='pillion')line(g,ink,5,[sign*16,-29],[sign*54,-29])
   }
   box(g,-26,-107,52,74,12,ink,2)
   box(g,-29,-115,58,24,9,'#343748',2)
   return
  }
  box(g,-23,-104,46,15,7,'#303140',2)
  line(g,'#6e7386',2,[-17,-99],[17,-99])
  poly(g,orange,2,[-24,-92],[24,-92],[20,-63],[13,-51],[-13,-51],[-20,-63])
  box(g,-18,-89,36,13,4,'#be202c',1.5)
  line(g,'#ff8980',2,[-14,-85],[12,-85])
  for(const sign of [-1,1])oval(g,sign*26,-80,5,4,sun,1.5)
  box(g,-14,-70,28,19,2,paper,1)
  line(g,ink,2,[-5,-65],[5,-65]);line(g,ink,2,[-9,-59],[8,-59])
  box(g,13,-46,11,23,4,'#899999',1.5);oval(g,18,-32,4,4,ink)
 }
 function bike(g,scene,front){
  if(scene.c<-.99)return rearBike(g,scene,front)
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
    if(c<-.99){
     box(g,x-14,-62,28,61,7,'#242334',2)
     for(const dx of [-8,0,8])line(g,'#474654',1.7,[x+dx,-40],[x+dx,-6])
     continue
    }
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
  if(c<-.99){
   // Rear glass, headrest, parcel shelf and brake strip.
   box(g,-28,-180,56,33,9,'#273647',1.5)
   line(g,'#617585',2,[-21,-175],[21,-175])
   box(g,-71,-155,142,19,5,'#344354',2)
   box(g,-22,-154,44,6,2,'#ce372c',1)
   box(g,-77,-141,154,17,6,sun,1.6)
   line(g,'#ffe38b',2,[-68,-137],[68,-137])
  }else if(c<-.4)box(g,cx-w*.72,-181,w*1.44,62,11,sun,2)
 }
 S.props=(g,scene,front)=>{
  const {world:P,s,c,profile,u,id,list}=scene,{a,p,useMaster}=list[0]
  const m=a.m
  if(id.startsWith('f3.')&&!useMaster){
   const {ramp,stairs,ladder}=m.props
   if(p.tool&&front===(c>=0)){
    const {grip,dx,dy,scaleY,tool}=p.tool
    g.save();g.translate(grip[0],grip[1])
    g.transform(dx/2,dy/2,0,scaleY/2,0,0)
    F3Rig.draw(g,m,{x:-tool.grip.x,y:-tool.grip.y,layer:'heldProp'})
    g.restore()
   }
   if(ladder&&front===(c>.9)){
    const {x,h,y,width}=p.ladder
    const rail=(side,v)=>P(x+side*28*s*(c<-.1?-1:1),v,side*width)
    for(const sign of [-1,1]){
     line(g,ink,6,rail(sign,0),rail(sign,-ladder.height))
     line(g,steel,3,rail(sign,0),rail(sign,-ladder.height))
    }
    for(let k=-14;k<=3;k++){
     const v=y+k*h
     if(v>0||v< -ladder.height)continue
     g.save()
     if(front)g.globalAlpha=.22+.78*Math.min(1,Math.max(0,(Math.abs(rail(0,v)[1]-p.face[1])/p.limbWidth-16)/13))
     line(g,ink,4,rail(-1,v),rail(1,v))
     line(g,'#83a4a8',2,rail(-1,v),rail(1,v));g.restore()
    }
    if(front)for(const arm of p.arms){
     g.save();p.palm(g,arm.s,'#fca04b');g.restore()
    }
   }
   if(!front&&(stairs||ramp)){
    const tread=(x,y,x2,y2)=>{poly(g,steel,1,P(x,y,-95),P(x,y,95),P(x2,y2,95),P(x2,y2,-95));line(g,sun,2,P(x,y,-95),P(x,y,95))}
    if(stairs){
     const {steps,tread:w,rise:h,dir}=stairs
     for(let j=0;j<steps;j++){
      const i=c>0?j:steps-1-j,y=-(dir>0?i+1:steps-i)*h
      tread(i*w,y,i*w+w,y)
      const x=(dir>0?i:i+1)*w
      poly(g,'#263c4d',1,P(x,y,-95),P(x,y,95),P(x,y+h,95),P(x,y+h,-95))
     }
    }else tread(-280,ramp.y0+280*ramp.slope,280,ramp.y0-280*ramp.slope)
   }
  }
  if((id==='sit'||id==='f3.chair')&&!front&&!useMaster){
   const {top,left,right}=m.props.chair
   chair(g,P,top,left,right)
  }
  if(id==='typeDesk'&&!useMaster){
   const ch=m.props&&m.props.chair
   if(!front&&ch)chair(g,P,ch.top,ch.left,ch.right)
   const drawDesk=()=>{
    const tx0=92,tx1=248,dy=-258,dz=106
    // Legs
    for(const z of [-dz+12,dz-12])for(const x of [tx0+12,tx1-12])line(g,ink,5,P(x,dy+14,z),P(x,0,z))
    // Slab & edge thickness
    poly(g,'#8d6346',1.6,P(tx0,dy,-dz),P(tx1,dy,-dz),P(tx1,dy,dz),P(tx0,dy,dz))
    poly(g,'#6b4932',1.4,P(tx0,dy,-dz),P(tx1,dy,-dz),P(tx1,dy+16,-dz),P(tx0,dy+16,-dz))
    poly(g,'#6b4932',1.4,P(tx0,dy,dz),P(tx1,dy,dz),P(tx1,dy+16,dz),P(tx0,dy+16,dz))
    poly(g,'#6b4932',1.4,P(tx0,dy,-dz),P(tx0,dy,dz),P(tx0,dy+16,dz),P(tx0,dy+16,-dz))
    // Compact laptop so face stays clear above lid even at 0°
    poly(g,'#cfd8dc',1.3,P(114,dy-2,-46),P(168,dy-2,-46),P(168,dy-2,46),P(114,dy-2,46))
    poly(g,'#24313f',1.5,P(168,dy-2,-46),P(194,dy-56,-46),P(194,dy-56,46),P(168,dy-2,46))
    if(c<=.25)poly(g,'#72d6cf',0.8,P(171,dy-8,-38),P(190,dy-50,-38),P(190,dy-50,38),P(171,dy-8,38))
    else{
     const [lx,ly]=P(183,dy-30,0)
     oval(g,lx,ly,5,5,'#72d6cf',0)
    }
   }
   if(c>.25&&front)drawDesk()
   else if(c<=.25&&!front)drawDesk()
  }
  if((id==='knock'||id==='openDoor')&&!useMaster){
   const open=id==='openDoor'?(a.doorOpen||0):0
   const dx=148,hingeZ=-78,dw=156,dh=540
   const swing=open*1.12
   const xEnd=dx+Math.sin(swing)*dw,zEnd=hingeZ+Math.cos(swing)*dw
   const lerp3=(t,u2)=>[dx+(xEnd-dx)*t,-u2,hingeZ+(zEnd-hingeZ)*t]
   const drawDoor=(alpha=1,outlineOnly=false)=>{
    g.save();g.globalAlpha*=alpha
    // Crisp wooden frame jambs & header
    line(g,ink,10,P(dx,0,hingeZ),P(dx,-dh,hingeZ))
    line(g,ink,10,P(dx,-dh,hingeZ),P(dx,-dh,hingeZ+dw))
    line(g,ink,10,P(dx,-dh,hingeZ+dw),P(dx,0,hingeZ+dw))
    if(!outlineOnly){
     // Dark room interior opening behind swung door
     poly(g,'#121d2b',1.2,P(dx,0,hingeZ),P(dx,-dh,hingeZ),P(dx,-dh,hingeZ+dw),P(dx,0,hingeZ+dw))
     // Articulated door slab with slight edge thickness
     const thick=10,nx=Math.cos(swing)*thick,nz=-Math.sin(swing)*thick
     poly(g,'#6e4327',1.2,P(dx+nx,0,hingeZ+nz),P(dx+nx,-dh,hingeZ+nz),P(xEnd+nx,-dh,zEnd+nz),P(xEnd+nx,0,zEnd+nz))
     poly(g,'#a86d42',1.8,P(dx,0,hingeZ),P(dx,-dh,hingeZ),P(xEnd,-dh,zEnd),P(xEnd,0,zEnd))
     // Top & bottom recessed wooden panels
     poly(g,'#8d5732',1.0,P(...lerp3(.14,492)),P(...lerp3(.84,492)),P(...lerp3(.84,310)),P(...lerp3(.14,310)))
     poly(g,'#8d5732',1.0,P(...lerp3(.14,225)),P(...lerp3(.84,225)),P(...lerp3(.84,48)),P(...lerp3(.14,48)))
    }
    // Brass lever handle
    const hx=dx+Math.sin(swing)*(dw-22),hz=hingeZ+Math.cos(swing)*(dw-22)
    const hp=P(hx,-268,hz)
    oval(g,hp[0],hp[1],6,6,sun,1.4)
    g.restore()
   }
   if(id==='knock'){
    if(!front)drawDoor(c>.55?.24:1,c>.55)
    if(front&&a.knockStrike>.55){
     const [kx,ky]=P(dx-4,-342,-28)
     g.save();g.strokeStyle=sun;g.lineWidth=3.2
     for(const [ox,oy,dx2,dy2] of [[-12,-14,-10,-9],[0,-20,0,-12],[12,-14,10,-9]]){
      g.beginPath();g.moveTo(kx+ox,ky+oy);g.lineTo(kx+ox+dx2,ky+oy+dy2);g.stroke()
     }
     g.restore()
    }
   }else{
    if(!front)drawDoor(c>.55?.24:1,c>.55)
   }
  }
  if(id==='flashlight'&&!useMaster){
   const sw=a.beam||0,nd=a.beamNod||0
   const zStart=-24+48*sw,yStart=-322+22*nd
   const tip=P(168,yStart,zStart)
   const hPt=P(148,yStart,zStart)
   const far=P(580,yStart+26*nd,zStart+86*sw)
   const isFront=c>.72,isRear=c<-.72
   if(isFront){
    // 0°: Beam points STRAIGHT AT the camera -> expanding circular glow + bright bulb (NEVER sideways!)
    if(front){
     const [tx,ty]=tip
     const [ox,oy]=P(360,yStart+14*nd,zStart+52*sw)
     const rFar=135
     const grad=g.createRadialGradient(ox,oy,6,ox,oy,rFar)
     grad.addColorStop(0,'rgba(255,248,195,0.68)')
     grad.addColorStop(0.28,'rgba(255,234,140,0.28)')
     grad.addColorStop(1,'rgba(255,234,140,0.0)')
     g.save();g.fillStyle=grad;g.beginPath();g.arc(ox,oy,rFar,0,Math.PI*2);g.fill();g.restore()
     oval(g,tx,ty,9,9,'#2b3342',1.6)
     oval(g,tx,ty,5.5,5.5,'#fff7c8',0.8)
    }
   }else if(isRear){
    // 180°: Beam shines AWAY from camera BEHIND torso into darkness -> soft diffused radial pool (no hard triangle edges!)
    if(!front){
     const [ox,oy]=P(420,yStart+22*nd,zStart+64*sw)
     const [tx,ty]=P(240,yStart+10*nd,zStart+24*sw)
     const rNear=95,rFar=175
     g.save()
     const nearG=g.createRadialGradient(tx,ty,8,tx,ty,rNear)
     nearG.addColorStop(0,'rgba(255,244,180,0.34)')
     nearG.addColorStop(1,'rgba(255,234,140,0.0)')
     g.fillStyle=nearG;g.beginPath();g.arc(tx,ty,rNear,0,Math.PI*2);g.fill()
     const farG=g.createRadialGradient(ox,oy-12,12,ox,oy-12,rFar)
     farG.addColorStop(0,'rgba(255,238,155,0.26)')
     farG.addColorStop(0.45,'rgba(255,234,140,0.12)')
     farG.addColorStop(1,'rgba(255,234,140,0.0)')
     g.fillStyle=farG;g.beginPath();g.arc(ox,oy-12,rFar,0,Math.PI*2);g.fill()
     g.restore()
    }
   }else if(front){
    // 45° / 90° / 135° / 225° / 270° / 315°: True 3D projected torch & forward beam cone
    const [tx,ty]=tip,[hx,hy]=hPt,[fx,fy]=far
    const vx=fx-tx,vy=fy-ty,len=Math.hypot(vx,vy)||1
    const ux=vx/len,uy=vy/len,nx=-uy,ny=ux
    // Torch barrel
    line(g,'#171727',13,[hx,hy],[tx,ty])
    line(g,'#333f52',9,[hx,hy],[tx,ty])
    oval(g,tx,ty,4.5,4.5,'#fff7c8',1)
    // Expanding beam cone along true projected forward direction
    const spread=76+34*Math.abs(c)
    const grad=g.createLinearGradient(tx,ty,fx,fy)
    grad.addColorStop(0,'rgba(255,242,165,0.52)')
    grad.addColorStop(1,'rgba(255,238,150,0.0)')
    g.save();g.fillStyle=grad;g.beginPath()
    g.moveTo(tx-nx*6,ty-ny*6);g.lineTo(fx-nx*spread,fy-ny*spread)
    g.lineTo(fx+nx*spread,fy+ny*spread);g.lineTo(tx+nx*6,ty+ny*6)
    g.closePath();g.fill();g.restore()
   }
  }
  if(id==='peekCorner'&&!useMaster&&!front){
   // Corner concrete wall edge positioned slightly ahead of the peeking shoulder
   const wx0=94,wx1=156,wz0=-175,wz1=-26,wh=560
   const alpha=c>.55?.26:1
   g.save();g.globalAlpha*=alpha
   poly(g,'#586575',1.8,P(wx0,0,wz1),P(wx0,-wh,wz1),P(wx1,-wh,wz1),P(wx1,0,wz1))
   poly(g,'#434f5e',1.6,P(wx0,0,wz0),P(wx0,-wh,wz0),P(wx0,-wh,wz1),P(wx0,0,wz1))
   poly(g,'#6e7d8f',1.4,P(wx1,0,wz0),P(wx1,-wh,wz0),P(wx1,-wh,wz1),P(wx1,0,wz1))
   line(g,sun,3,P(wx0,-wh,wz1),P(wx0,0,wz1))
   g.restore()
  }
  if(id==='barricade'&&!useMaster){
   const hv=a.heave||0
   const bx0=124+14*hv,bx1=246+14*hv,by=-320,bz=92
   const drawCrate=()=>{
    poly(g,'#9c6b3f',1.8,P(bx0,by,-bz),P(bx1,by,-bz),P(bx1,0,-bz),P(bx0,0,-bz))
    poly(g,'#9c6b3f',1.8,P(bx0,by,bz),P(bx1,by,bz),P(bx1,0,bz),P(bx0,0,bz))
    poly(g,'#b88250',1.8,P(bx0,by,-bz),P(bx0,by,bz),P(bx0,0,bz),P(bx0,0,-bz))
    poly(g,'#c79362',1.6,P(bx0,by,-bz),P(bx1,by,-bz),P(bx1,by,bz),P(bx0,by,bz))
    // Diagonal wood brace plank
    line(g,'#6e4327',6,P(bx0,by+18,-bz),P(bx1,-18,-bz))
    line(g,'#6e4327',6,P(bx0,by+18,bz),P(bx1,-18,bz))
    line(g,'#6e4327',5,P(bx0,by+18,-bz),P(bx0,-18,bz))
   }
   if(c>.35&&front)drawCrate()
   else if(c<=.35&&!front)drawCrate()
  }
  if(id==='sleepWake'&&!front&&!useMaster){
   // Quilted sleeping mat + pillow on the ground
   const x0=-265,x1=185,z0=-100,z1=100
   poly(g,'#3b5368',1.6,P(x0,-18,z0),P(x1,-18,z0),P(x1,-18,z1),P(x0,-18,z1))
   poly(g,'#2b3e50',1.4,P(x0,-18,z1),P(x1,-18,z1),P(x1,0,z1),P(x0,0,z1))
   poly(g,'#2b3e50',1.4,P(x1,-18,z0),P(x1,-18,z1),P(x1,0,z1),P(x1,0,z0))
   // Pillow under head side
   poly(g,'#f4eedc',1.4,P(-246,-36,-64),P(-154,-36,-64),P(-154,-36,64),P(-246,-36,64))
   poly(g,'#d8cfb7',1.2,P(-246,-36,64),P(-154,-36,64),P(-154,-18,64),P(-246,-18,64))
  }
  if((id==='vault'||id==='f3.vaultOver'||id==='f3.box')&&!front&&!useMaster){
   const {x,width,height}=m.props.vault||m.props.box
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
   const start=p.bat?.start||P(grip.x,grip.y)
   const end=p.bat?.end||P(grip.x+185*sin(angle),grip.y-185*cos(angle))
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
 S.drawParcel=(g,P,bx,by,bz,s,c)=>{
  const hx=22,y0=by-26,y1=by+16,hz=26
  const x0=bx-hx,x1=bx+hx,z0=bz-hz,z1=bz+hz
  // Top & side shaded faces drawn back-to-front by camera angle (s, c)
  if(s>=0){
   poly(g,'#a87946',1.5,P(x0,y0,z0),P(x0,y0,z1),P(x0,y1,z1),P(x0,y1,z0))
  }else{
   poly(g,'#a87946',1.5,P(x1,y0,z0),P(x1,y0,z1),P(x1,y1,z1),P(x1,y1,z0))
  }
  if(c>=0){
   poly(g,'#c99863',1.6,P(x0,y0,z0),P(x1,y0,z0),P(x1,y1,z0),P(x0,y1,z0))
   poly(g,'#d4a672',1.6,P(x0,y0,z1),P(x1,y0,z1),P(x1,y1,z1),P(x0,y1,z1))
   // Cyan tape stripe across visible side
   poly(g,'#4db6ac',0.6,P(x0,y0+12,z1),P(x1,y0+12,z1),P(x1,y0+19,z1),P(x0,y0+19,z1))
  }else{
   poly(g,'#d4a672',1.6,P(x0,y0,z1),P(x1,y0,z1),P(x1,y1,z1),P(x0,y1,z1))
   poly(g,'#c99863',1.6,P(x0,y0,z0),P(x1,y0,z0),P(x1,y1,z0),P(x0,y1,z0))
   poly(g,'#4db6ac',0.6,P(x0,y0+12,z0),P(x1,y0+12,z0),P(x1,y0+19,z0),P(x0,y0+19,z0))
  }
  // Top face with center tape strip
  poly(g,'#ddb482',1.5,P(x0,y0,z0),P(x1,y0,z0),P(x1,y0,z1),P(x0,y0,z1))
  poly(g,'#4db6ac',0.6,P(x0,y0,-4),P(x1,y0,-4),P(x1,y0,4),P(x0,y0,4))
 }
})(F3Scenes)
