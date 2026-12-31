// S01: project the physical Asok rail, including both its slope and apparent diameter.
function wetGrip(f){
 const kit=parts.stairs
 const [x,,z]=kit.anchors.s01HeroRailGrip
 const point=z=>screenPoint(x,kit.railY(z),z)
 const [a,b]=point(z),[c,d]=point(z+.05)
 const angle=Math.atan2(c-a,b-d)
 const diameter=2*.035*cam.projectionMatrix.elements[5]*480 /
    -V(x,kit.railY(z),z).applyMatrix4(cam.matrixWorldInverse).z
 const tremor=sin(f*2.31)*(.65+2*ease((f-14)/4))
 const release=ease((f-18)/5),loosen=ease((f-16)/4)
 const w=diameter/42
 const local=(fn)=>{
  g.save();g.translate(a+tremor,b);g.rotate(angle);g.scale(w,w)
  g.translate(199*release,371*release);g.rotate(.22*release);fn();g.restore()
 }
 // Back of the bent fingers wraps under the tube. Wrist runs down out of frame.
 g.drawImage(parts.rail.canvas,tremor,0)
 const skin='#edaa65',light='#f7bb78',shade='#b96840'
 local(()=>{
  strokeHand(g,'M-27 -47 Q-38 -38 -33 -9 L-31 30 Q-29 52 3 58 L54 92 L360 505 L463 419 L105 21 Q81 -3 55 -19 L11 -51 Q-13 -61 -27 -47Z',skin,3)
  strokeHand(g,'M-21 -38 Q-39 -31 -33 4 L-28 34 Q-27 48 -4 49 L18 29 L21 -42Z',shade,1.4)
 })
 // Only the tube passes in front of the far knuckles. Keep the railing
 // uprights and mounting plates behind the forearm, even during the slip.
 if(f<=18){
  g.save();g.translate(a+tremor,b);g.rotate(angle);g.scale(w,w)
  g.beginPath();g.moveTo(-19,-64);g.lineTo(19,-64);g.lineTo(25,110);g.lineTo(-25,110);g.closePath();g.clip()
  g.scale(1/w,1/w);g.rotate(-angle);g.drawImage(parts.rail.canvas,-a,-b);g.restore()
 }
 local(()=>{
  // Four distal phalanges approach from the far edge and release in sequence.
  for(let j=3;j>=0;j--){
   const open=ease((f-16-(3-j)*.65)/3)

   g.save();g.translate(-23,-27+j*20);g.rotate(.12-j*.073-open*(1.8+.21*j))
   g.scale((1-.12*Math.abs(1-j))*(1-.25*open),1)
   strokeHand(g,'M-7 3 Q-6 -9 4 -11 L24 -11 Q36 -10 36 0 Q35 10 23 10 L1 10 Q-8 9 -7 3Z',j===3?skin:light,2.6)
   strokeHand(g,'M19 -6 Q31 -9 32 -1 Q32 5 21 5 Q18 2 19 -6Z','#ffd5a2',.9)
   g.restore()
  }
  // Thumb pad crosses the crest from the near side. No hard edge at the wrist.
  g.save();g.translate(27,-7);g.rotate(.46*loosen)
  strokeHand(g,'M29 -3 C12 -17 1 -27 -12 -35 L-34 -45 C-51 -49 -54 -31 -43 -22 L-22 -10 Q-6 4 2 20 Q19 44 46 48',skin,2.9)
  strokeHand(g,'M-45 -37 Q-40 -43 -33 -40 L-24 -35 L-30 -25 Q-46 -28 -45 -37Z','#ffd6a2',1.1)
  g.strokeStyle=shade;g.lineWidth=1.7;g.beginPath();g.moveTo(-14,-26);g.quadraticCurveTo(-10,-20,-17,-16);g.stroke()
  g.restore()
 })
}
const atStop=i=>i>=6&&i<=8

// One axis and one clock across the bus stop. Only the camera pitch changes for S08.
function stopCamera(f){
 const tilt=ease((f-369)/34)
 const pitch=(-2.4+26*tilt)*PI/180
 view([.025,1.37,5.39],[.025,1.37+5*Math.tan(pitch),.39],53+5*tilt)
}
function stopPose(id,f){
 if(id==='08')return {x:.48,y:.08,z:1.04,angle:315+21*ease((f-320)/24)-31*ease((f-379)/17),
  action:'idleBreath',u:((f-216)/66+.25)%1}
 const step=ease((f-216)/22),leave=ease((f-306)/24),board=ease((f-321)/21),inside=ease((f-337)/16)
 return {x:-.59+.286*step-.29*leave-1.12*inside,z:.25+.86*step-.22*leave-.84*board-.48*inside,
  y:.08+.36*(1-ease((f-217)/17))+.31*ease((f-322)/11)+.31*ease((f-332)/10),
  angle:17+28*step-184*ease((f-299)/25)-39*board+78*inside,
  action:f<239||f>305?'walk':'idleBreath',u:(.09+.72*step+.37*leave+.63*board+.78*inside+.23*ease((f-239)/67))%1}
}
function stopHands(p,id,f){
 const buyer=id==='01',i=buyer?1:0
 const approach=ease((f-228)/16),withdraw=ease((f-249)/13)
 const bite1=ease((f-257)/12)*(1-ease((f-270)/7))
 const bite2=ease((f-277)/10)*(1-ease((f-288)/9))
 const eat=bite1+bite2,turn=ease((f-296)/24),look=ease((f-376)/21)
 const own=buyer?f>=246:f<246
 const closed=approach*(1-withdraw)
 const st=stopPose(id,f)
 const [px,py]=screenPoint(st.x,st.y,st.z),[mx,my]=screenPoint(st.x,st.y+1,st.z)
 const k=.00692*Math.hypot(mx-px,my-py)
 const [hx,hy]=screenPoint(.085,1.151,1.08)
 let ax,ay,ex,ey
 if(buyer){
  const biteX=p.face[0]+23,biteY=p.face[1]+(f<277?38:30)
  ax=29+9*approach-69*turn+(biteX-38)*eat
  ay=-109-53*approach+9*turn+(biteY+162)*eat
  // Foreshorten the elbow through the turn while the skewer tracks the mouth.
  const arc=sin(PI*turn)
  ex=30-55*turn-10*eat+(70*turn-31)*arc
  ey=-145-16*eat-27*arc
  p.headRoll=.12*eat+.04*withdraw

 }else{
  const cook=ease((f-257)/28)
  const toss=sin((f-290)*.23)*(1-look)
  ax=-37-2*cook;ay=-151+43*cook+2*toss
  ex=-16-9*cook;ey=-129-27*cook
  p.headRoll=.12*cook+.4*look
  p.face[1]-=3*look
  p.head+=.15*look
 }
 const blend=(u,v)=>u+(v-u)*closed
 const tx=blend(ax,(hx-px)/k-(buyer?6:-4))
 const ty=blend(ay,(hy-py)/k+(buyer?5:-2))
 reach(p,i,[blend(ex,buyer?32:-35),blend(ey,-142)],[tx,ty],own?'skewer':'hold')
 const a=p.arms[i]
 if(own){
  // Match the stick's projected origin as ownership changes between the hands.
  const pin=ease((f-240)/4)*(1-ease((f-248)/4))
  a.skewer={angle:-.15-.31*eat+.32*turn,count:f<270?3:f<289?2:1,
   dx:pin*((hx-px)/k-tx-3),dy:pin*((hy-py)/k-ty),
   lift:4*ease((f-270)/8)+2*ease((f-289)/8)}
  if(f>322){a.layer=-100;a.forceBehind=true}
 }
 if(!buyer){
  const stir=ease((f-258)/18),roll=sin((f-276)*.23)*(1-look)
  reach(p,1,[29+5*stir,-141],[24+17*stir,-104-(40+3*roll)*stir],f>=276?'skewer':'loose')
  p.arms[1].skewer={angle:1.57-.29*ease((f-276)/8)+.19*roll,count:3}
 }
}
function doorway(){
 const [x0,y0]=screenPoint(-1.12,2.535,.215)
 const [x1,y1]=screenPoint(-.08,.345,.215)
 return [x0,y0,x1-x0,y1-y0]
}
function doorMask(f){
 if(f<336)return
 const [x,y,w,h]=doorway()
 g.beginPath();g.rect(x,y,w,h);g.clip()
}
function foldingPanels(f){
 const [x,y,w,h]=doorway()
 const closed=ease((f-353)/6)
 g.save();g.translate(x,y)
 for(const side of [0,1]){
  g.save()
  if(side){g.translate(w,0);g.scale(-1,1)}
  const width=3+(w*.25-3)*closed
  for(let j=0;j<2;j++){
   rect(g,j*width,0,width,h,ink)
   if(width>5){
    rect(g,j*width+1,3,width-2,h*.64,'#f6dd9b')
    rect(g,j*width+2,8,width-4,h*.6,j?'#34465c':'#455972')
    rect(g,j*width+1,h*.65,width-2,h*.34,'#b94232')
    rect(g,j*width+1,h*.74,width-2,5,'#f6cb74')
   }
  }
  g.restore()
 }
 g.restore()
}
function buildTrain(){
 const train=parts.express=new T.Group()
 sc.add(train)
 // Local carriage coordinates. Every window and seam moves with its parent.
 function panel(x,y,z,w,h,d,col,edge=false){return box(x,y,z,w,h,d,col,edge,train)}
 for(let j=0;j<3;j++){
  const a=9.45*j
  panel(a+4.6,7.87,-4,9.2,2.44,2.62,'#ebe8d9',true)
  panel(a+4.6,9.095,-4,9.16,.13,2.5,'#909db2')
  panel(a+4.6,6.62,-4,8.72,.22,2.28,'#1f2d43')
  panel(a+4.6,7.29,-2.65,9.2,.27,.082,'#bf3934')
  panel(a+4.6,7.055,-2.65,9.2,.16,.084,'#1b487c')
  panel(a+4.6,8.01,-2.66,9.2,1.13,.06,'#15263e')
  if(j)panel(a-.13,7.71,-4,.25,2.12,2.33,'#354656')
  for(const dx of [1.01,3.99,5.28,8.22]){
   panel(a+dx,8,-2.61,1.13,.9,.06,'#597183')
   panel(a+dx,8.33,-2.56,1.06,.07,.035,'#ffdf9e')
   panel(a+dx,7.89,-2.57,.035,.83,.03,'#384b5f')
  }
  for(const dx of [2.5,6.73]){
   panel(a+dx,7.76,-2.58,1.38,2.13,.06,'#c2c9cc',true)
   for(const s of [-1,1])panel(a+dx+s*.31,8.04,-2.53,.52,.99,.05,'#263a52')
   panel(a+dx,7.76,-2.53,.037,2.13,.02,'#202e45')
  }
 }
 panel(0,7.86,-4,.16,2.27,2.64,'#183952',true)
 panel(.25,8.83,-2.57,.56,.24,.08,'#203449')
 panel(.25,8.8,-2.51,.39,.065,.04,'#ffbe65')
 panel(.14,7.48,-2.53,.55,.4,.10,'#ab3835')
 panel(.15,7.55,-2.47,.26,.16,.06,'#fff7c3')
 panel(.19,8.09,-2.55,.33,.89,.06,'#1c304a')
 train.position.z=.68
 train.position.x=10
}
function moveTrain(f){
 stopCamera(f)
 const x=4.25-(f-377)*.31
 parts.express.position.x=x
 renderer.render(sc,cam)
 plate.drawImage(renderer.domElement,0,0)
}
function finishStop(f){
 if(n!==8)return
 const [x,y]=screenPoint(parts.express.position.x+.15,7.55,-1.79)
 const light=g.createRadialGradient(x,y,1,x,y,64)
 light.addColorStop(0,'#ffefaecc');light.addColorStop(1,'#ffdd8000')
 g.fillStyle=light;g.fillRect(x-64,y-64,128,128)
 const night=ease((f-396)/15)
 g.fillStyle='rgba(28,41,92,'+.19*night+')';g.fillRect(0,0,540,960)
}
