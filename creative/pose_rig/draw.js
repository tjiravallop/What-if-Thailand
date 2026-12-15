// Build with node build.mjs. The packer inserts the shared F3 portrait here.
// Drawing is independent of playback. All attachments use the sampled joints.
function draw(c,m,{x=0,y=0,scale=1,flip=false,props=true,bones=false,shadow=true,helmet=true}={}){
 const black='#111323',paper='#fff0c3',rim='#14b5b2',gold='#ffa33e',warm='#fa571c'
 const {sin,cos,atan2,PI,hypot}=Math
 function enter(x=0,y=0,a=0,k=1,h=k){c.save();c.translate(x,y);c.rotate(a);c.scale(k,h)}
 function exit(){c.restore()}
 function p(fill,d){c.fillStyle=fill;c.fill(new Path2D(d))}
 function b(fill,x,y,w,h){c.fillStyle=fill;c.fillRect(x,y,w,h)}
 function grad(x,y,X,Y,...colors){
  const g=c.createLinearGradient(x,y,X,Y)
  colors.forEach((cl,i)=>g.addColorStop(i/(colors.length-1),cl))
  return g
 }
 function keys(t,...a){return curve(t,...a)}
 function ellipse(color,x,y,rx,ry=rx){
  c.fillStyle=color;c.beginPath();c.ellipse(x,y,rx,ry,0,0,PI*2);c.fill()
 }
 function line(color,w,...a){
  c.strokeStyle=color;c.lineWidth=w;c.beginPath();c.moveTo(a[0],a[1])
  for(let i=2;i<a.length;i+=2)c.lineTo(a[i],a[i+1])
  c.stroke()
 }
 function from(a,d){enter(a.x,a.y,atan2(a.x-d.x,d.y-a.y))}
 // @portrait
 function chairArt(s){
  enter(0,s.top)
  for(const i of [0,16]){
   const tone=i?'#25303a':black
   line(tone,11,-50+i,0,-67+i,-141)
   line(tone,11,-34+i,0,-51+i,-141)
   line(tone,12,-41+i,0,-54+i,-s.top)
   line(tone,12,64+i,0,78+i,-s.top)
   line('#578082',2,-45+i,4,-57+i,-s.top-6)
   line('#578082',2,60+i,6,74+i,-s.top-6)
  }
  p(black,'M-81 -148L-21 -148 -14 -73 -74 -73Z')
  p('#b95829','M-76 -144L-26 -144 -20 -84 -69 -84Z')
  p('#f79b49','M-76 -144L-26 -144 -25 -139 -75 -139Z M-72 -111L-27 -125 -72 -117Z')
  b(black,s.left,0,s.right-s.left,21);b('#ae4924',s.left+4,3,s.right-s.left-8,13)
  b('#e58e42',s.left+4,3,s.right-s.left-8,4);exit()
 }
 function wheel(cx,r){
  enter(cx,-76)
  ellipse(black,0,0,76);ellipse('#334452',0,0,66);ellipse(black,0,0,63)
  ellipse('#c9c8af',0,0,54);ellipse('#273945',0,0,50);ellipse('#111827',0,0,47)
  enter(0,0,r)
  for(let j=0;j<10;j++){
   enter(0,0,PI*.2*j)
   p('#526577','M-3 -11L0 -53 8 -52 4 -10Z')
   line('#b1c3be',1.8,2,-49,0,-19)
   p('#273441','M-4 -68L4 -74 10 -74 5 -69Z')
   exit()
  }
  ellipse('#96a6a0',0,0,26);ellipse('#314154',0,0,21)
  for(let j=0;j<6;j++)ellipse(black,16*cos(j*PI/3),16*sin(j*PI/3),3)
  ellipse(gold,0,0,8);exit();exit()
 }
 function scooter(s){
  // Step-through scooter, axle spacing 362, wheel diameter 152, flat seat at -218.
  wheel(-116,s.roll);wheel(246,s.roll)
  line(black,19,-116,-76,-93,-176);line('#ffae44',10,-116,-76,-93,-176)
  for(let j=0;j<8;j++)line(black,4,-120+2*j,-98-7*j,-99+2*j,-92-7*j)
  line(black,23,200,-228,246,-76);line('#768993',11,200,-228,246,-76)
  line('#fcdda1',4,220,-160,243,-80)
  p(black,'M166 -114Q210 -204 302 -154L320 -130 272 -143Q219 -158 191 -105Z')
  p('#13b9b7','M179 -124Q213 -193 300 -150L308 -138Q228 -174 198 -127Z')
  p(black,'M-213 -208L-170 -215 -110 -206 18 -200 54 -152 34 -103 114 -102 148 -121 181 -255 160 -296 177 -310 215 -263 234 -200 213 -164 173 -117 156 -64 125 -43 -54 -45 -119 -116 -187 -142Z')
  p('#143e4b','M-207 -203L-166 -209 6 -193 38 -153 5 -104 -100 -120 -166 -138Z')
  p(grad(-140,-205,-120,-116,'#4be0d9','#0b9fa6','#084d5b'),'M-196 -192L-78 -193 23 -179 -27 -121 -114 -136 -170 -155Z')
  p('#112230','M-151 -183L-18 -171 -79 -142 -120 -150 -65 -161Z')
  p(paper,'M-144 -186L-80 -184 -102 -176Z M-93 -176L-56 -175 -85 -171Z')
  p('#fa5f23','M-207 -198L-165 -191 -176 -165 -201 -166Z')
  p(black,'M-194 -215L-193 -230 -121 -229 -115 -204Z')
  p('#313748','M-188 -220L-187 -225 -142 -224 -128 -209Z')
  p(black,'M-175 -216L-148 -228 -62 -218 16 -218 47 -207 41 -187 -128 -190 -178 -199Z')
  p('#465064','M-165 -215L-145 -222 -67 -214 12 -214 32 -207 5 -205 -141 -207Z')
  p('#00818d','M141 -90L191 -226 179 -272 204 -256 227 -204 179 -134 153 -70 116 -49 4 -51Z')
  p('#3bdaca','M166 -160L195 -225 191 -258 212 -219 195 -178 189 -202Z')
  p(black,'M-173 -93L-52 -107 8 -93 11 -49 -113 -43 -182 -63Z')
  p('#374354','M-170 -86L-31 -86 -9 -63 -124 -52 -167 -61Z')
  line('#98b8b9',5,-155,-79,-49,-74)
  b(black,-18,s.peg.y,165,22);b('#618389',-12,s.peg.y+3,156,6)
  for(let j=0;j<11;j++)b('#253b4c',j*12,s.peg.y+4,4,5)
  const {x:g,y:h}=s.grip
  line(black,17,190,-255,g+29,h+18,g,h)
  enter(g,h)
  p(black,'M6 -14L59 -22 82 13 38 31 15 20Z')
  p('#19abae','M12 -12L56 -17 64 5 26 11Z')
  p(paper,'M55 -12L69 -6 76 10 54 13 45 4Z')
  line(black,6,12,2,13,-54,37,-63)
  p(black,'M23 -74L58 -83 65 -58 38 -53Z');p('#b7e4df','M30 -71L54 -78 60 -61 40 -58Z')
  b(black,-21,-7,47,15);b('#546175',-19,-6,31,3);exit()
 }
 function leg(l,near){
  const base=near?'#323240':'#222331',shine=near?'#615151':'#393440'
  from(l.hip,l.knee)
  if(near)p(rim,'M-22 -12L-28 19 -20 109 -11 126 0 16Z')
  p(black,'M-19 -15L13 -19 24 19 23 66 17 130 2 143 -19 133 -24 39Z')
  p(base,'M-16 -11L10 -14 19 16 11 124 -14 128 -19 56Z')
  p(shine,'M-19 -5L12 9 -10 28Z M-18 44L6 27 -11 90Z M-13 119L12 76 4 111Z')
  p(black,'M-14 38L23 30 1 39 -8 66Z M15 64L-8 118 19 94Z')
  exit()
  from(l.knee,l.ankle)
  ellipse(black,0,0,19);ellipse(base,0,0,14)
  p(black,'M-17 -7L13 -10 21 24 12 95 17 117 12 125 -17 124 -13 98 -21 33Z')
  p(base,'M-13 -4L9 -5 14 24 6 109 -11 118 -9 98 -17 37Z')
  p(shine,'M-15 13L9 -3 -13 66Z M-11 96L11 81 -6 100Z')
  p(black,'M12 41L-7 82 14 69Z M-16 116L13 96 1 109 11 113Z')
  exit()
  enter(l.ankle.x,l.ankle.y,l.angle)
  p(black,'M-16 -8L11 -8 23 1 42 5 45 19H-18V7Z')
  p(near?'#ffc870':'#b57749','M-13 -5H10L25 5 40 9 41 14H-15Z')
  p('#b65421','M-11 0L-1 1 8 10 -13 9Z M11 -3L20 3 11 4Z M17 4L25 6 14 9Z')
  b(near?paper:'#a99575',-16,13,58,4);exit()
 }
 function fingers(l,near,skin){
  const {digits,thumb,press,upturn}=l.palm
  const shade=near?'#cc5925':'#8b381f',light=near?'#ffda83':'#ed9245'
  const under=8+press*.8+upturn*4.8
  // Cuff transition: blend across the joint, keeping the watch exposed.
  const axis=atan2(l.wrist.y-l.elbow.y,l.wrist.x-l.elbow.x)
  const a=axis-l.hand-PI/2
  const root=(x,y)=>[x*cos(a)-y*sin(a),x*sin(a)+y*cos(a)]
  const top=root(-8,-7),bottom=root(-8,7)
  c.rotate(PI/2)
  c.lineCap='round'
  function digit(points,width,tone){
   const coords=points.flatMap(q=>[q.x,q.y])
   line(black,width,...coords)
   line(tone,width-2.15,...coords)
   const [base,middle,tip]=points.slice(1)
   line(tone,width-1.45,base.x,base.y,middle.x,middle.y)
   line(tone,width-1.9,middle.x,middle.y,tip.x,tip.y)
  }
  digit(thumb,7.2,shade)
  const topY=-9+press*5+upturn*1.5
  const outline='M'+top+' L2 -8 12 '+topY+' 20 '+(topY+1)+' 23 5 Q20 '+under+' 15 '+under+' L9 '+under+' Q5 '+under+' 1 8 L'+bottom+'Z'
  p(black,outline)
  c.strokeStyle=black;c.lineWidth=2.4;c.stroke(new Path2D(outline))
  p(skin,outline)
  // Index overlaps the shorter fingers when viewed from the side.
  for(let j=3;j>=0;j--)digit(digits[j],[5.7,5.6,5,4.5][j],j>1?shade:skin)
  p(skin,'M0 -7L11 '+(topY+.1)+' 19 '+(topY+1.6)+' 23 2 18 '+(under-1)+' 5 7 -3 4Z')
  p(shade,'M1 5L11 4 18 6 14 '+(under-.3)+' 6 '+(under-1)+'Z')
  p(light,'M0 -6L12 '+(topY+.4)+' 19 '+(topY+1.5)+' 9 -4Z')
  c.save()
  if(upturn>0){
   c.save()
   c.globalAlpha*=upturn
   digit(thumb,7.2,skin)
   p(skin,'M1 4L1 -4 12 -9 16 -5 12 5Z')
   c.restore()
  }
  c.globalAlpha*=1-press
  const mid=thumb[2]
  line(light,2,10,-4,mid.x,mid.y+.75)
  line(shade,1.35,8,-3,14,0,17,.2)
  c.restore()
 }
 function arm(l,near){
  from(l.shoulder,l.elbow)
  const sleeve=near?warm:'#ac361b',skin=near?'#ffb153':'#c66b33'
  if(near)p(rim,'M-15 -16L-26 -5 -22 41 -26 65 -14 80Z')
  p(black,'M-22 -6L-7 -19 14 -14 21 9 17 55 22 69 16 82 -17 84 -23 69 -18 48Z')
  p(sleeve,'M-18 -4L-6 -15 11 -11 17 11 13 46 17 55 -15 62Z M-18 66L13 59 17 69 -13 78Z')
  p('#822521','M13 0L-10 31 12 19 10 41 -9 57 14 48Z')
  p('#f79040','M-16 1L-8 -11 -13 22Z M-15 70L9 62 -10 71Z')
  exit()
  from(l.elbow,l.wrist)
  ellipse(black,0,0,16)
  p(black,'M-15 -4L12 -8 16 8 10 81 -10 81 -15 14Z')
  p(skin,'M-12 -5L10 -4 11 10 7 77 -7 76 -12 11Z')
  p('#b54b1e','M-12 2L9 -1 -10 10Z M10 4L3 73 9 67Z')
  if(near){b(black,-11,56,23,10);b(gold,-9,58,8,5)}
  exit()
  enter(l.wrist.x,l.wrist.y,l.hand)
  if(m.id==='ride'){
   p(black,'M-11 -7L12 -6 19 1 20 12 8 18 -7 15 -14 8Z')
   p(skin,'M-8 -4L9 -3 15 2 16 10 7 14 -6 12 -11 7Z')
   for(let j=0;j<3;j++)line('#892d16',1.7,-4+j*6,4,-3+j*6,12)
  }else if(l.palm){
   fingers(l,near,skin)
  }else{
   // Legacy V1 pose JSON.
   p(black,'M-8 -6L9 -5 10 11 7 33 2 38 -6 35 -10 14Z')
   p(skin,'M-6 -4L6 -3 7 12 4 32 -4 32 -7 9Z')
   p('#b54320','M-6 9L-1 19 -2 29Z M1 15L5 31 2 32Z')
  }
  exit()
 }
 function torso(){
  enter(m.hip.x,m.hip.y,m.lean)
  if(m.id==='faceUp' && m.lean<-.9)c.scale(1-.12*step(.65,.83,m.u),1)
  p(rim,'M-34 -139L-48 -119 -37 -42 -41 -9 -28 -9Z')
  p(black,'M-32 -141L-9 -157 23 -149 41 -122 33 -48 39 -11 17 8 -39 0 -33 -46 -44 -116Z')
  p(grad(-34,-62,34,-121,'#ad2815','#ff4d11','#ff8a2c'),'M-29 -138L-9 -151 20 -145 37 -121 29 -54 34 -15 12 3 -34 -5 -30 -59 -40 -111Z')
  p('#791f1b','M-29 -126L24 -69 31 -53 -18 -88Z M-24 -24L22 -73 4 -33 32 -41 27 -24Z')
  p(black,'M-35 -103L28 -41 31 -28 -39 -84Z M-34 -12L22 -19 -8 -7 34 -9 18 6 -37 0Z')
  p('#ffc978','M6 -61L15 -53 10 -48 2 -56Z')
  p(black,'M-17 -148L-15 -183 16 -185 21 -142 9 -124Z')
  p('#df6820','M-13 -152L-10 -179 12 -178 17 -145 9 -133Z')
  p(black,'M-29 -149L-10 -154 10 -128 -7 -132Z M13 -130L21 -151 28 -141Z')
  exit()
  enter(m.ear.x,m.ear.y,m.tilt,.358)
  enter()
  if(m.id==='ride'&&helmet){
   // Only the cheek, jaw and ear show below the shell.
   c.clip(new Path2D('M-45 -24L81 -50 125 -35 128 31 135 113 -43 112Z'))
  }
  portrait(m.id==='ride'?1+.12*sin(m.u*PI*2):1+m.t,.13,m.shock,0)
  exit()
  if(m.id==='ride'&&helmet){
   c.translate(-378,-154)
   p(black,'M300 200Q234 78 356 27Q473 -18 529 113L512 139 455 110 407 137 414 228 350 238Z')
   p('#173d50','M302 191Q251 76 378 32Q479 18 510 107L452 90 389 123 394 209 346 221Z')
   p(rim,'M291 175Q239 41 398 24Q270 69 291 175Z')
   p(paper,'M302 105L417 48 493 87 420 70Z')
   p('#ec4817','M308 119L419 80 496 100 421 92Z')
   line(black,11,395,203,446,249,465,245)
   ellipse(black,373,167,33);ellipse('#416879',373,167,24);ellipse(black,373,167,9)
  }
  exit()
 }
 function skeleton(){
  function chain(...list){
   for(let i=1;i<list.length;i++){
    const a=list[i-1],d=list[i]
    line(black,7,a.x,a.y,d.x,d.y);line('#68fbef',3,a.x,a.y,d.x,d.y)
   }
   for(const q of list){ellipse(black,q.x,q.y,7);ellipse('#ffe490',q.x,q.y,4)}
  }
  chain(m.hip,m.neck,m.ear)
  for(const i of [1,0]){
   const l=m.leg[i],a=m.arm[i]
   chain(l.hip,l.knee,l.ankle,l.toe)
   chain(a.shoulder,a.elbow,a.wrist)
  }
  if(m.props.bike)for(const mark of [m.props.bike.seat,m.props.bike.peg,m.props.bike.grip]){
   enter(mark.x,mark.y);line('#ff368e',4,-10,0,10,0);line('#ff368e',4,0,-10,0,10);exit()
  }
 }
 enter(x,y,0,flip?-scale:scale,scale)
 c.lineJoin='round'
 if(shadow){
  if(m.props.bike)ellipse('#1225302e',62,2,314,10)
  else {
   for(const f of m.leg)ellipse('#12253028',f.ankle.x,1,54,4)
   if(m.hip.y>-140&&m.shock)ellipse('#1225302b',m.hip.x,1,159,6)
  }
 }
 if(props&&m.props.chair)chairArt(m.props.chair)
 enter()
 // Garment edges flatten at the contact plane.
 c.beginPath();c.rect(-2000,-2000,4000,2000);c.clip()
 leg(m.leg[1],false);arm(m.arm[1],false)
 if(props&&m.props.bike)scooter(m.props.bike)
 ellipse(black,m.hip.x,m.hip.y,31,24)
 torso();leg(m.leg[0],true);arm(m.arm[0],true)
 exit()
 if(bones)skeleton()
 exit()
}
