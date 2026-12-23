// Build with node build.mjs. The packer inserts the shared F3 portrait here.
// Drawing is independent of playback. All attachments use the sampled joints.
// @castSkins
const atlas=typeof Image==='undefined'?null:new Image()
if(atlas)atlas.src='data:image/png;base64,@atlas'
const ready=Promise.all([atlas?atlas.decode():Promise.resolve(),castReady])
function draw(c,m,{x=0,y=0,scale=1,flip=false,props=true,bones=false,shadow=true,helmet=true,layer='all',character='hero',variant='A',expression='auto',wardrobe=null,handRenderer=null,rim:useRim=true,rimStrength=1,rimColor='#14b5b2'}={}){
 const black='#111323',paper='#fff0c3',rim=(useRim&&rimStrength>0)?rimColor:'transparent',gold='#ffa33e',warm='#fa571c'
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
  const bk=s.top/-137
  enter(0,s.top)
  for(const i of [0,16*bk]){
   const tone=i?'#25303a':black
   line(tone,11*bk,(-50*bk)+i,0,(-67*bk)+i,-141*bk)
   line(tone,11*bk,(-34*bk)+i,0,(-51*bk)+i,-141*bk)
   line(tone,12*bk,(-41*bk)+i,0,(-54*bk)+i,-s.top)
   line(tone,12*bk,(64*bk)+i,0,(78*bk)+i,-s.top)
   line('#578082',2,(-45*bk)+i,4*bk,(-57*bk)+i,-s.top-6*bk)
   line('#578082',2,(60*bk)+i,6*bk,(74*bk)+i,-s.top-6*bk)
  }
  p(black,`M${-81*bk} ${-148*bk}L${-21*bk} ${-148*bk} ${-14*bk} ${-73*bk} ${-74*bk} ${-73*bk}Z`)
  p('#b95829',`M${-76*bk} ${-144*bk}L${-26*bk} ${-144*bk} ${-20*bk} ${-84*bk} ${-69*bk} ${-84*bk}Z`)
  p('#f79b49',`M${-76*bk} ${-144*bk}L${-26*bk} ${-144*bk} ${-25*bk} ${-139*bk} ${-75*bk} ${-139*bk}Z M${-72*bk} ${-111*bk}L${-27*bk} ${-125*bk} ${-72*bk} ${-117*bk}Z`)
  b(black,s.left,0,s.right-s.left,21*bk);b('#ae4924',s.left+4,3*bk,s.right-s.left-8,13*bk)
  b('#e58e42',s.left+4,3*bk,s.right-s.left-8,4*bk);exit()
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
 const P=m.profileSpec||null
 const wX=P?P.limbWidth:1,tX=P?P.torsoWidth:1,tY=P?P.bones.collar/163:1,hS=P?P.headScale:1
 const fSx=P?P.foot.toe/45:1,fSy=P?P.foot.height/19:1
 const handK=P?Math.max(0.72,Math.min(1.12,P.bones.fore/78)):1
 function leg(l,near){
  const base=near?'#323240':'#222331',shine=near?'#615151':'#393440'
  const thY=hypot(l.knee.x-l.hip.x,l.knee.y-l.hip.y)/124
  from(l.hip,l.knee)
  if(P)c.scale(wX,thY)
  if(near)p(rim,'M-22 -12L-28 19 -20 109 -11 126 0 16Z')
  p(black,'M-19 -15L13 -19 24 19 23 66 17 130 2 143 -19 133 -24 39Z')
  p(base,'M-16 -11L10 -14 19 16 11 124 -14 128 -19 56Z')
  p(shine,'M-19 -5L12 9 -10 28Z M-18 44L6 27 -11 90Z M-13 119L12 76 4 111Z')
  p(black,'M-14 38L23 30 1 39 -8 66Z M15 64L-8 118 19 94Z')
  exit()
  const shY=hypot(l.ankle.x-l.knee.x,l.ankle.y-l.knee.y)/122
  from(l.knee,l.ankle)
  if(P)c.scale(wX,shY)
  ellipse(black,0,0,19);ellipse(base,0,0,14)
  p(black,'M-17 -7L13 -10 21 24 12 95 17 117 12 125 -17 124 -13 98 -21 33Z')
  p(base,'M-13 -4L9 -5 14 24 6 109 -11 118 -9 98 -17 37Z')
  p(shine,'M-15 13L9 -3 -13 66Z M-11 96L11 81 -6 100Z')
  p(black,'M12 41L-7 82 14 69Z M-16 116L13 96 1 109 11 113Z')
  exit()
  enter(l.ankle.x,l.ankle.y,l.angle)
  if(P)c.scale(fSx,fSy)
  p(black,'M-16 -8L11 -8 23 1 42 5 45 19H-18V7Z')
  p(near?'#ffc870':'#b57749','M-13 -5H10L25 5 40 9 41 14H-15Z')
  p('#b65421','M-11 0L-1 1 8 10 -13 9Z M11 -3L20 3 11 4Z M17 4L25 6 14 9Z')
  b(near?paper:'#a99575',-16,13,58,4);exit()
 }
 function fingers(l,near,skin){
  const {digits,thumb,press,upturn=0,drop=0,spread=0,scale:ps=1}=l.palm
  const shade=m.infected?'#695c39':near?'#cc5925':'#8b381f',light=m.infected?'#ebd889':near?'#ffda83':'#ed9245'
  const under=(8+press*.8+upturn*4.8)*ps+drop
  const axis=atan2(l.wrist.y-l.elbow.y,l.wrist.x-l.elbow.x)
  const a=axis-l.hand-PI/2
  const root=(x,y)=>[x*ps*cos(a)-y*ps*sin(a),x*ps*sin(a)+y*ps*cos(a)]
  const top=root(-9,-7),bottom=root(-9,7)
  c.rotate(PI/2)
  c.lineCap='round'
  function stroke(points,width,tone){
   line(tone,width,...points.flatMap(q=>[q.x,q.y]))
  }
  stroke(thumb,7.2*ps,black)
  stroke(thumb,4.6*ps,shade)
  const topY=(-8+press*4)*ps+drop*.8
  const outline='M'+top+' Q0 '+(-8*ps)+' '+(12*ps)+' '+topY+' L'+(20*ps)+' '+(topY+1.8*ps)+' '+(22*ps)+' '+((4*ps)+drop)+' Q'+(20*ps)+' '+under+' '+(15*ps)+' '+under+' L'+(11*ps)+' '+under+' Q'+(6*ps)+' '+under+' 0 '+(7*ps)+' L'+bottom+'Z'
  c.strokeStyle=black;c.lineWidth=2.4*ps;c.stroke(new Path2D(outline))
  // One silhouette for resting fingers. Full outlines appear as they fan out.
  const widths=[5.7,5.6,5,4.5].map(w=>w*ps)
  digits.forEach((path,j)=>stroke(path,widths[j],black))
  for(let j=3;j>=0;j--){
   const path=digits[j],width=widths[j]
   const tone=j===3?shade:j===2?(near?'#e9883d':'#ad5026'):skin
   stroke(path,width-1*ps,near?'#903b21':'#71321f')
   stroke(path,width-2.05*ps,tone)
  }
  p(skin,outline)
  const index=digits[0]
  stroke(index.slice(0,3),3.7*ps,skin)
  p(skin,'M'+(11*ps)+' '+topY+'L'+(19*ps)+' '+(topY+1*ps)+' '+(24*ps)+' '+(drop-1*ps)+' '+(21*ps)+' '+(under-3*ps)+' '+(12*ps)+' '+(6*ps)+'Z')
  p(shade,'M0 '+(5*ps)+'L'+(12*ps)+' '+(under-4*ps)+' '+(20*ps)+' '+(under-2*ps)+' '+(14*ps)+' '+under+' '+(7*ps)+' '+(under-1*ps)+'Z')
  p(light,'M'+(-1*ps)+' '+(-6*ps)+'L'+(12*ps)+' '+(topY+.5*ps)+' '+(19*ps)+' '+(topY+1.5*ps)+' '+(11*ps)+' '+(topY+3*ps)+'Z')
  if(spread>0){
   c.globalAlpha*=spread
   line(light,2*ps,6*ps,-4*ps,thumb[2].x,thumb[2].y)
   line(shade,1.4*ps,9*ps,-3*ps,14*ps,0,18*ps,.4*ps)
  }
 }
 function arm(l,near){
  const upY=hypot(l.elbow.x-l.shoulder.x,l.elbow.y-l.shoulder.y)/86
  from(l.shoulder,l.elbow)
  if(P)c.scale(wX,upY)
  const sleeve=m.infected?'#d1aa6a':near?warm:'#ac361b',skin=m.infected?(near?'#aca16d':'#796842'):near?'#ffb153':'#c66b33'
  if(near)p(rim,'M-15 -16L-26 -5 -22 41 -26 65 -14 80Z')
  p(black,'M-22 -6L-7 -19 14 -14 21 9 17 55 22 69 16 82 -17 84 -23 69 -18 48Z')
  p(sleeve,'M-18 -4L-6 -15 11 -11 17 11 13 46 17 55 -15 62Z M-18 66L13 59 17 69 -13 78Z')
  p(m.infected?'#584938':'#822521','M13 0L-10 31 12 19 10 41 -9 57 14 48Z')
  p(m.infected?'#fff1b0':'#f79040','M-16 1L-8 -11 -13 22Z M-15 70L9 62 -10 71Z')
  exit()
  const foY=hypot(l.wrist.x-l.elbow.x,l.wrist.y-l.elbow.y)/78
  from(l.elbow,l.wrist)
  if(P)c.scale(wX,foY)
  ellipse(black,0,0,16)
  p(black,'M-15 -4L12 -8 16 8 10 81 -10 81 -15 14Z')
  p(skin,'M-12 -5L10 -4 11 10 7 77 -7 76 -12 11Z')
  p(m.infected?'#544a33':'#b54b1e','M-12 2L9 -1 -10 10Z M10 4L3 73 9 67Z')
  if(near&&!m.infected){b(black,-11,56,23,10);b(gold,-9,58,8,5)}
  exit()
  if(handRenderer?.(c,l,near,skin,17*wX))return
  enter(l.wrist.x,l.wrist.y,l.hand)
  if(m.id==='ride'||l.fist){
   if(handK!==1)c.scale(handK,handK)
   p(black,'M-11 -7L12 -6 19 1 20 12 8 18 -7 15 -14 8Z')
   p(skin,'M-8 -4L9 -3 15 2 16 10 7 14 -6 12 -11 7Z')
   for(let j=0;j<3;j++)line('#892d16',1.7,-4+j*6,4,-3+j*6,12)
  }else if(l.palm){
   fingers(l,near,skin)
  }else{
   // Legacy V1 pose JSON.
   if(handK!==1)c.scale(handK,handK)
   p(black,'M-8 -6L9 -5 10 11 7 33 2 38 -6 35 -10 14Z')
   p(skin,'M-6 -4L6 -3 7 12 4 32 -4 32 -7 9Z')
   p('#b54320','M-6 9L-1 19 -2 29Z M1 15L5 31 2 32Z')
  }
  exit()
 }
 function infectedTorso(){
  enter(m.hip.x,m.hip.y,m.lean)
  if(P)c.scale(tX,tY)
  p(rim,'M-43 -140L-50 -93 -39 1 -28 1 -28 -136Z')
  p(black,'M-33 -150L5 -155 39 -124 34 -55 39 -1 -35 4 -45 -92Z')
  p('#293642','M-30 -145L4 -147 34 -121 30 -55 33 -9 -32 -6 -41 -94Z')
  p('#536264','M-32 -141L29 -122 13 -97 -19 -112 -34 -53Z')
  p('#18202c','M-41 -115L21 -77 -23 -36 22 -23 -33 -16Z')
  for(const y of [-75,-48]){
   b('#a08358',-35,y,68,10)
   b('#eee1a5',-35,y,49,6)
  }
  p(black,'M-20 -143L-20 -181 17 -186 20 -137 4 -114Z')
  p('#968451','M-14 -147L-14 -178 11 -184 17 -146 5 -127Z')
  p('#f7d07c','M-31 -150L-10 -147 1 -119 -25 -132Z M19 -146L31 -132 10 -117Z')
  b(black,10,-104,22,39);b('#465058',14,-99,14,10)
  b(black,25,-126,4,25);b('#ff6131',16,-82,7,5)
  b(black,-36,-19,73,16);b('#ab7747',9,-18,18,11)
  exit()
  enter(m.ear.x,m.ear.y,m.tilt,hS)
  if(atlas?.naturalWidth){
   c.drawImage(atlas,0,0,atlas.naturalWidth/4,atlas.naturalHeight/2,-39,-51,103,103)
  }
  const bite=m.chew||0
  p(black,'M24 21L32 19 42 21 31 25 37 '+(31+5*bite)+' 28 30Z')
  p('#fce3a4','M32 20L40 21 36 25 35 22 33 24Z')
  p('#ffdd71','M29 0L36 1 34 4Z')
  exit()
 }
 function platform(q){
  const {x,width:w,height:h}=q
  enter(x,-h)
  b(black,0,0,w,h)
  b('#23565a',4,4,w-8,h-8)
  b('#317c7a',6,7,w-64,h-13)
  b('#78dbbd',4,4,w-8,5)
  b('#18373f',8,13,w-17,6)
  for(let i=0;i<3;i++)p('#f6c068','M'+(16+22*i)+' 82l13 -23h13l-13 23Z')
  b(black,w-51,24,34,10)
  exit()
 }
 function vaultArt(q){
  const {x,width:w,height:h}=q
  enter(x-w*0.5,-h)
  b(black,0,0,w,h)
  b('#41535a',4,4,w-8,h-8)
  b('#5f757c',6,6,w-12,8)
  b('#e49b39',6,14,w-12,7)
  b('#28363d',8,23,w-16,Math.max(4,h-27))
  exit()
 }
 function rampArt(q){
  const {slope=0.268,y0=-80,offset=0}=q
  const x0=-280,x1=280
  const ty0=Math.min(0,y0-slope*x0),ty1=Math.min(0,y0-slope*x1)
  p(black,`M${x0} 0L${x0} ${ty0-4} ${x1} ${ty1-4} ${x1} 0Z`)
  p('#23323e',`M${x0+4} 0L${x0+4} ${ty0+1} ${x1-4} ${ty1+1} ${x1-4} 0Z`)
  p('#637778',`M${x0+4} ${ty0+1}L${x1-4} ${ty1+1} ${x1-4} ${ty1+11} ${x0+4} ${ty0+11}Z`)
  line('#8ea3a0',2.5,x0+4,ty0+2,x1-4,ty1+2)
  const sp=64,shift=((offset%sp)+sp)%sp
  for(let gx=-240-shift;gx<270;gx+=sp){
   if(gx<x0+8||gx>x1-8)continue
   const sy=y0-slope*gx
   if(sy<-6)b('#de9e47',gx-3,sy+2,6,4)
  }
 }
 function ladderArt(q){
  const lx=q.x||0,hw=28,H=q.height||520,stepY=q.rungStep||56
  const off=((q.offset||0)%stepY+stepY)%stepY
  for(const sx of [lx-hw,lx+hw]){
   line(black,11,sx,0,sx,-H)
   line('#435b66',5,sx,0,sx,-H+2)
   line('#8ea3a0',1.6,sx-1.5,0,sx-1.5,-H+2)
  }
  for(let ry=-off-12;ry>-H+14;ry-=stepY){
   line(black,10,lx-hw,ry,lx+hw,ry)
   line('#de9e47',4.2,lx-hw+3,ry,lx+hw-3,ry)
   line('#ffe4a8',1.5,lx-hw+4,ry-1,lx+hw-4,ry-1)
  }
 }
 function stairElev(x,q){
  const {tread,rise,steps,dir}=q
  if(dir>=0)return x<0?0:-Math.min(steps,Math.floor(x/tread)+1)*rise
  return x<0?-steps*rise:-Math.max(0,steps-(Math.floor(x/tread)+1))*rise
 }
 function stairsArt(q){
  const {tread,rise,steps,dir}=q
  const totalW=steps*tread,topH=steps*rise
  // Steel BTS rear handrail behind limbs
  const rx0=dir>=0?-tread*0.4:totalW+tread*0.4
  const rx1=dir>=0?totalW-tread*0.4:-tread*0.4
  const ry0=dir>=0?0:-topH,ry1=dir>=0?-topH:0
  const postStep=Math.max(1,Math.floor(steps/2))
  for(let k=0;k<=steps;k+=postStep){
   const px=dir>=0?(k===0?-tread*0.35:(k-0.5)*tread):(k===steps?totalW-tread*0.35:(k-0.5)*tread)
   const py=dir>=0?-k*rise:-(steps-k)*rise
   line('#1c2a35',7,px,py,px,py-96)
   line('#6b888c',2,px-1,py,px-1,py-94)
  }
  const hx0=-tread*0.55,hx1=(steps-0.3)*tread
  const hy0=(dir>=0?0:-topH)-96,hy1=(dir>=0?-topH:0)-96
  line('#111323',11,hx0,hy0,hx1,hy1)
  line('#d99d4a',4,hx0,hy0-2,hx1,hy1-2)
  // Reinforced concrete stair body & step nosings
  if(dir>=0){
   let d=`M${-tread-14} 0L0 0`
   for(let k=1;k<=steps;k++)d+=` ${(k-1)*tread} ${-k*rise} ${k*tread+(k===steps?20:0)} ${-k*rise}`
   d+=` ${totalW+20} 0Z`
   p(black,d)
   let inner=`M${-tread-10} 0L3 0`
   for(let k=1;k<=steps;k++)inner+=` ${(k-1)*tread+3} ${-k*rise+4} ${k*tread+(k===steps?16:0)} ${-k*rise+4}`
   inner+=` ${totalW+16} 0Z`
   p('#23323e',inner)
   for(let k=1;k<=steps;k++){
    const sx=(k-1)*tread,sy=-k*rise,sw=k===steps?tread+20:tread+2
    b('#637778',sx+2,sy+2,sw-4,10)
    b('#8ea3a0',sx+2,sy+2,sw-4,3)
    b('#de9e47',sx+2,sy+2,8,6)
    b('#324453',sx+2,sy+12,4,Math.max(4,rise-10))
   }
  }else{
   let d=`M${-tread-20} 0L${-tread-20} ${-topH}`
   for(let k=0;k<steps;k++)d+=` ${k*tread} ${-(steps-k)*rise} ${k*tread} ${-(steps-k-1)*rise}`
   d+=` ${totalW+14} 0Z`
   p(black,d)
   let inner=`M${-tread-16} 0L${-tread-16} ${-topH+4}`
   for(let k=0;k<steps;k++)inner+=` ${k*tread-3} ${-(steps-k)*rise+4} ${k*tread-3} ${-(steps-k-1)*rise+4}`
   inner+=` ${totalW+10} 0Z`
   p('#23323e',inner)
   for(let k=0;k<steps;k++){
    const sx=k===0?-tread-20:(k-1)*tread,sw=k===0?tread+20:tread+2,sy=-(steps-k)*rise
    b('#637778',sx+2,sy+2,sw-4,10)
    b('#8ea3a0',sx+2,sy+2,sw-4,3)
    b('#de9e47',sx+sw-10,sy+2,8,6)
    b('#324453',sx+sw-6,sy+12,4,Math.max(4,rise-10))
   }
  }
 }
 function bat(q){
  enter(q.grip.x,q.grip.y,q.angle)
  p(black,'M-9 32L-9 22 -6 21 -7 -51 -14 -151 -13 -183 -6 -190 7 -190 14 -182 14 -146 7 -50 6 21 9 22 9 32Z')
  p('#cb8049','M-6 29L-3 21 -4 -53 -10 -150 -10 -180 -5 -186 5 -186 10 -180 10 -150 4 -53 3 21 6 29Z')
  p('#ffe19a','M-7 -148L-7 -179 -3 -183 3 -183 -2 -174 -2 -71Z')
  b('#b03721',-10,-153,20,7);b('#eead57',-10,-145,20,4)
  exit()
 }
 function slashCrescent(cx,cy,tipAng,rOut,rIn,sweep,dir,alpha){
  if(alpha<=0.03)return
  const mx=(a,b,t)=>a+(b-a)*t,N=18
  const traceArc=(outerScale,inRad,fill,aMul)=>{
   c.save();c.globalAlpha*=alpha*aMul;c.fillStyle=fill
   c.beginPath()
   for(let j=0;j<=N;j++){
    const t=j/N,a=tipAng-dir*sweep*t,ro=rOut*outerScale*(1-0.06*t*t)
    const x=cx+ro*sin(a),y=cy-ro*cos(a)
    if(j===0)c.moveTo(x,y);else c.lineTo(x,y)
   }
   for(let j=N;j>=0;j--){
    const t=j/N,a=tipAng-dir*sweep*t,ro=rOut*outerScale*(1-0.06*t*t)
    const ri=mx(inRad,ro,Math.pow(t,0.72))
    c.lineTo(cx+ri*sin(a),cy-ri*cos(a))
   }
   c.closePath();c.fill();c.restore()
  }
  traceArc(1.04,rIn,'#e94624',0.72)
  traceArc(1.00,mx(rIn,rOut,0.45),'#fff3cf',0.88)
  c.save();c.globalAlpha*=alpha*0.85;c.strokeStyle='#ffffff';c.lineWidth=2.6;c.lineCap='round'
  c.beginPath()
  for(let j=0;j<=10;j++){
   const t=j/10,a=tipAng-dir*(sweep*0.58)*t,r=(rOut+2)*(1-0.03*t)
   const x=cx+r*sin(a),y=cy-r*cos(a)
   if(j===0)c.moveTo(x,y);else c.lineTo(x,y)
  }
  c.stroke();c.restore()
 }
 function thrustStreaks(gx,gy,ang,tipDist,scale,intensity){
  if(intensity<=0.05)return
  const fx=sin(ang),fy=-cos(ang),nx=cos(ang),ny=sin(ang)
  const tx=gx+tipDist*fx,ty=gy+tipDist*fy
  const streaks=[
   [0,88,5.2,'#fff3cf',0.88],
   [-11,132,3.4,'#e94624',0.76],
   [11,116,3.4,'#e94624',0.72],
   [-18,74,1.8,black,0.42]
  ]
  for(const [off,len,lw,col,al] of streaks){
   const dLen=len*scale*(0.55+0.45*intensity)
   const sx=tx+off*scale*nx-10*scale*fx,sy=ty+off*scale*ny-10*scale*fy
   c.save();c.globalAlpha*=intensity*al;c.lineCap='round'
   line(col,lw*scale,sx,sy,sx-dLen*fx,sy-dLen*fy)
   c.restore()
  }
  enter(tx+6*scale*fx,ty+6*scale*fy,ang,scale*(0.7+0.35*intensity))
  c.save();c.globalAlpha*=intensity*0.92
  p('#fff3cf','M0 -18L4 -4 14 0 4 4 0 12 -4 4 -14 0 -4 -4Z')
  c.restore();exit()
 }
 function poleArt(q){
  const s=q.scale||1,tail=q.tail??44*s,head=q.head??((q.length||190)-tail)
  enter(q.grip.x,q.grip.y,q.angle)
  p(black,`M${-5.5*s} ${tail}L${-5*s} ${-head} ${5*s} ${-head} ${5.5*s} ${tail}Z`)
  p('#7c4f2e',`M${-3*s} ${tail-2*s}L${-2.8*s} ${-head+2*s} ${2.8*s} ${-head+2*s} ${3*s} ${tail-2*s}Z`)
  p('#c88a55',`M${-2.6*s} ${tail-4*s}L${-2.5*s} ${-head+6*s} ${-0.6*s} ${-head+6*s} ${-0.6*s} ${tail-4*s}Z`)
  b('#1d2530',-6*s,tail-7*s,12*s,7*s)
  b('#2a3642',-5*s,-10*s,10*s,22*s)
  if(q.tip==='spear'){
   b('#26323a',-7*s,-head-2*s,14*s,10*s)
   p(black,`M${-11*s} ${-head+4*s}L${-4*s} ${-head-16*s} 0 ${-head-42*s} ${4*s} ${-head-16*s} ${11*s} ${-head+4*s} 0 ${-head+10*s}Z`)
   p('#667b87',`M${-8*s} ${-head+3*s}L0 ${-head-36*s} 0 ${-head+7*s}Z`)
   p('#e4eff3',`M0 ${-head+7*s}L0 ${-head-36*s} ${8*s} ${-head+3*s}Z`)
   p('#ffffff',`M${2*s} ${-head+2*s}L0 ${-head-34*s} ${5*s} ${-head+2*s}Z`)
  }else{
   b('#26323a',-8*s,-head-6*s,16*s,20*s)
   p(black,`M${-18*s} ${-head+2*s}L${-6*s} ${-head-16*s} ${6*s} ${-head-18*s} ${38*s} ${-head-26*s}Q${41*s} ${-head+2*s} ${32*s} ${-head+30*s}L${8*s} ${-head+18*s} ${-6*s} ${-head+14*s} ${-16*s} ${-head+10*s}Z`)
   p('#4e626e',`M${-13*s} ${-head+2*s}L${-4*s} ${-head-12*s} ${6*s} ${-head-14*s} ${33*s} ${-head-21*s}Q${35*s} ${-head+2*s} ${27*s} ${-head+24*s}L${8*s} ${-head+14*s} ${-4*s} ${-head+11*s}Z`)
   p('#d9e7ec',`M${12*s} ${-head-16*s}L${33*s} ${-head-21*s}Q${35*s} ${-head+2*s} ${27*s} ${-head+24*s}L${12*s} ${-head+16*s}Q${22*s} ${-head+3*s} ${12*s} ${-head-16*s}Z`)
   p('#ffffff',`M${25*s} ${-head-18*s}L${33*s} ${-head-20*s}Q${36*s} ${-head+2*s} ${28*s} ${-head+22*s}L${21*s} ${-head+18*s}Q${29*s} ${-head+2*s} ${25*s} ${-head-18*s}Z`)
  }
  exit()
 }
 function poleFx(q){
  const s=q.scale||1,head=q.head??((q.length||190)-(q.tail??44*s))
  if(Math.abs(q.arc||0)>0.04){
   const mag=Math.min(1,Math.abs(q.arc))
   slashCrescent(q.grip.x,q.grip.y,q.angle,head+28*s,head*0.36,1.88*mag,q.arc>0?1:-1,mag)
  }
  if((q.thrust||0)>0.05)thrustStreaks(q.grip.x,q.grip.y,q.angle,head+36*s,s,q.thrust)
 }
 function weaponArt(q){
  const s=q.scale||1,ang=q.angle||0,gx=q.grip.x,gy=q.grip.y
  if(q.kind==='bow'){
   const sa=sin(ang),ca=cos(ang)
   const toW=(lx,ly)=>({x:gx+(lx*ca-ly*sa)*s,y:gy+(lx*sa+ly*ca)*s})
   const topT=toW(-60,21),botT=toW(60,21),rest=toW(0,21),pull=q.drawPt||rest
   const dp=q.fired?{x:pull.x+(rest.x-pull.x)*q.stringReturn,y:pull.y+(rest.y-pull.y)*q.stringReturn}:pull
   line('#f4ebd0',2.2*s,topT.x,topT.y,dp.x,dp.y,botT.x,botT.y)
   enter(gx,gy,ang,s)
   p(black,'M-63 23Q-14 -16 0 -10Q14 -16 63 23L56 26Q10 -7 0 2Q-10 -7 -56 26Z')
   p('#b56e39','M-59 22Q-13 -12 0 -6Q13 -12 59 22L56 24Q10 -9 0 -1Q-10 -9 -56 24Z')
   p('#ffd89b','M-52 16Q-11 -9 0 -5Q-10 -12 -52 16Z')
   b('#26323a',-9,-6,18,12)
   exit()
   if(!q.fired){
    const al=140*(q.arrowScale||s),tx=dp.x+al*sa,ty=dp.y-al*ca
    line(black,5*s,dp.x,dp.y,tx,ty)
    line('#e3c088',2.2*s,dp.x,dp.y,tx,ty)
    enter(tx,ty,ang,s);p(black,'M-6 9L0 -8 6 9Z');p('#dce8ed','M-3 7L0 -5 3 7Z');exit()
   }
   return
  }
  if(q.kind==='grenade'){
   if(!q.fired){
    enter(gx,gy,ang,s)
    ellipse(black,0,0,12,14);ellipse('#3f5b3c',0,0,9,11);ellipse('#769668',-3,-4,3,5)
    p(black,'M-4 -17H6V-11H-4Z');line('#ffd269',2.4,-4,-14,-9,-8)
    exit()
   }
   return
  }
  enter(gx,gy,ang,s)
  if(q.kind==='sword'){
   const L=q.length||138
   p(black,`M-5 28L-4 -8 -14 -8 -14 -16 -5 -16 -5 ${-L+20} -1 ${-L} 8 ${-L+14} 6 -16 14 -16 14 -8 4 -8 5 28Z`)
   p('#8a3826','M-2.5 23H2.5V-8H-2.5Z');b('#e4a84d',-11,-14,22,4);b('#f7d07c',-4,23,8,4)
   p('#586d7a',`M-3 -16L-2 ${-L+18} 0 ${-L+2} 1 -16Z`)
   p('#e4f0f4',`M0 -16L0 ${-L+2} 6 ${-L+14} 4 -16Z`)
   p('#ffffff',`M2 -16L3 ${-L+13} 5 ${-L+14} 4 -16Z`)
  }else if(q.kind==='knife'){
   const L=q.length||68
   p(black,`M-5 19L-5 -3 -10 -3 -10 -10 -5 -10 -5 ${-L+18} -2 ${-L} 7 ${-L+16} 5 -10 10 -10 10 -3 5 -3 5 19Z`)
   p('#2a323a','M-3 15H3V-3H-3Z');b('#d0a04f',-8,-8,16,3.5);b('#8b9ba6',-3.5,15,7,3)
   p('#526571',`M-3 -10L-2 ${-L+16} 0 ${-L+3} 1 -10Z`)
   p('#edf6f8',`M0 -10L0 ${-L+3} 5 ${-L+15} 3.5 -10Z`)
   p('#ffffff',`M1.5 -10L2 ${-L+13} 4.5 ${-L+15} 3 -10Z`)
  }else if(q.kind==='pistol'){
   p(black,'M-15 11L-15 -34 -3 -34 -3 -6 19 -1 19 10 11 11 9 2 -2 2 -2 11Z')
   p('#374752','M-13 8V-32H-5V8Z')
   p('#8ea3ad','M-13 8V-32H-10V8Z')
   p('#1c252c','M-3 1H16V8H-3Z')
  }else if(q.kind==='rifle'){
   const L=q.length||102
   if(q.bipod){
    for(const tip of [-76,-46]){
     const ground=(-gy/s-tip*cos(ang))/sin(ang)-2
     line(black,5,-6,-60,ground,tip);line('#5a6d77',2,-6,-60,ground,tip)
    }
   }
   p(black,`M-11 54L-11 14 -14 -46 -13 ${-L} -5 ${-L} -4 -46 -1 -28 24 -22 23 -12 3 -12 20 -3 20 8 -2 8 -1 54Z`)
   p('#30414d',`M-9 50V15L-11 -44H-6V15H-3V50Z`)
   p('#566d78',`M-10 ${-L+4}H-7V-42H-10Z`)
   p('#232e36','M-2 0H17V6H-2Z M-2 -25L21 -21 20 -14 -2 -16Z')
   if(q.scope){
    p(black,'M-24 6V-44H-12V6Z');p('#455a66','M-22 4V-42H-15V4Z')
    p('#78dbbd','M-21 -42H-16V-38H-21Z')
   }
  }else if(q.kind==='rpg'){
   p(black,'M-12 68L-15 58 -11 50 -11 -66 -15 -74 -15 -80 5 -80 5 -74 1 -66 1 -36 18 -34 18 -26 1 -26 1 -10 18 -8 18 0 1 0 1 50 5 58 2 68Z')
   p('#465e40','M-9 63L-9 -76 -1 -76 -1 63Z')
   p('#8ca282','M-9 63L-9 -76 -6 -76 -6 63Z')
   p('#d99d4a','M-10 48H0V54H-10Z M-10 -68H0V-62H-10Z')
   if(!q.fired){
    p(black,'M-11 -80L-11 -96 -5 -116 1 -96 1 -80Z')
    p('#384d35','M-9 -82L-9 -95 -5 -111 -1 -95 -1 -82Z')
   }
  }
  exit()
 }
 function weaponFx(q){
  const s=q.scale||1,ang=q.angle||0,sa=sin(ang),ca=cos(ang)
  if(q.kind==='sword'&&Math.abs(q.arc||0)>0.04){
   const L=(q.length||138)*s,mag=Math.min(1,Math.abs(q.arc))
   slashCrescent(q.grip.x,q.grip.y,ang,L+14*s,L*0.26,1.90*mag,q.arc>0?1:-1,mag)
  }
  if(q.kind==='knife'&&(q.thrust||0)>0.05){
   const L=(q.length||68)*s
   thrustStreaks(q.grip.x,q.grip.y,ang,L+8*s,s,q.thrust)
  }
  if(q.flash>0.05){
   const offset=(q.kind==='rpg'?5:9)*s
   const d=(q.flashDist||86)*s,fx=q.grip.x+d*sa-offset*ca,fy=q.grip.y-d*ca-offset*sa
   enter(fx,fy,ang,s*(0.65+0.55*q.flash))
   p('#ff6b2b','M0 -34L9 -12 28 -22 14 -2 30 12 8 6 0 18 -8 6 -30 12 -14 -2 -28 -22 -9 -12Z')
   p('#fff4b8','M0 -24L6 -9 18 -14 9 -1 16 7 4 3 0 11 -4 3 -16 7 -9 -1 -18 -14 -6 -9Z')
   exit()
   if(q.kind==='rpg'){
    const bd=72*s,bx=q.grip.x-bd*sa,by=q.grip.y+bd*ca
    enter(bx,by,ang,s*(0.6+0.6*q.flash))
    c.save();c.globalAlpha*=0.65
    ellipse('#d6ded8',-6,18,16,22);ellipse('#ff9e44',-4,8,9,13)
    c.restore();exit()
   }
  }
  if(q.proj){
   const pr=q.proj,ps=pr.scale||s
   enter(pr.x,pr.y,pr.angle||ang,ps)
   if(pr.kind==='arrow'){
    c.scale(1,1.48)
    p(black,'M-3 46H3V-36L7 -34 0 -52 -7 -34 -3 -36Z')
    p('#e3c088','M-1.5 44H1.5V-36H-1.5Z')
    p('#dce8ed','M-4 -36L0 -48 4 -36Z')
    p('#de9e47','M-4 45L-1 34 1 34 4 45Z')
   }else if(pr.kind==='grenade'){
    ellipse(black,0,0,11,13);ellipse('#3f5b3c',0,0,8,10);ellipse('#e94624',0,-9,4,2)
   }else if(pr.kind==='rocket'){
    p(black,'M-7 36L-7 6 -10 2 -6 -24 0 -44 6 -24 10 2 7 6 7 36Z')
    p('#384d35','M-5 6L-4 -23 0 -38 4 -23 5 6Z')
    p('#ff7a2b','M-5 8H5L2 34 -2 34Z');p('#fff4b8','M-2 8H2L0 26Z')
   }
   exit()
  }
 }
 function clawArt(q){
  const s=q.scale||1,rad=q.radius||84,al=q.alpha??1
  if(al<=0.02)return
  c.save();c.globalAlpha*=al
  enter(q.x,q.y,q.angle||0.35,s)
  const strokes=[-15,0,15]
  for(const sy of strokes){
   const len=rad*(sy===0?1.08:0.92)
   p(black,`M${-len*0.28} ${sy-22}Q${len*0.26} ${sy-8} ${len*0.58} ${sy+24}Q${len*0.22} ${sy} ${-len*0.28} ${sy-14}Z`)
   p('#b82924',`M${-len*0.24} ${sy-20}Q${len*0.24} ${sy-7} ${len*0.54} ${sy+21}Q${len*0.20} ${sy-1} ${-len*0.24} ${sy-15}Z`)
   p('#efe2b6',`M${-len*0.16} ${sy-18}Q${len*0.18} ${sy-8} ${len*0.42} ${sy+11}Q${len*0.14} ${sy-4} ${-len*0.16} ${sy-15}Z`)
  }
  if(q.dbl){
   enter(-12,18,-0.16,0.92)
   for(const sy of [-12,4]){
    const len=rad*0.85
    p('#b82924',`M${-len*0.22} ${sy-16}Q${len*0.22} ${sy-6} ${len*0.48} ${sy+18}Q${len*0.18} ${sy-2} ${-len*0.22} ${sy-12}Z`)
   }
   exit()
  }
  exit()
  c.restore()
 }
 function torso(){
  if(m.infected)return infectedTorso()
  enter(m.hip.x,m.hip.y,m.lean)
  if(P)c.scale(tX,tY)
  if((m.id==='faceUp'||m.supine) && m.lean<-.9)c.scale(1-.12*step(.65,.83,m.fall??m.u),1)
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
  const fSign=m.face!==undefined&&m.face<0?-1:1
  const fW=m.face!==undefined?(0.44+0.56*Math.abs(m.face)):1
  enter(m.ear.x,m.ear.y,m.tilt,.358*hS)
  if(m.look!==undefined&&Math.abs(m.look)<0.36){
   enter(0,0,0,0.74/fW,1)
   p(rim,'M-92 10Q-105 -48 -58 -88Q0 -114 58 -88Q105 -48 92 10Q62 66 0 72Q-62 66 -92 10Z')
   p(black,'M-84 8Q-96 -46 -54 -82Q0 -106 54 -82Q96 -46 84 8Q58 58 0 64Q-58 58 -84 8Z')
   p('#1f2638','M-62 -20Q-52 -66 0 -76Q52 -66 62 -20Q44 36 0 42Q-44 36 -62 -20Z')
   p(paper,'M-44 -48Q0 -74 42 -42Q4 -58 -22 -30Z')
   exit()
  }else{
   const lSign=m.look!==undefined&&m.look<0?-1:1
   const lW=m.look!==undefined?(0.56+0.44*Math.abs(m.look))/fW:1
   enter(0,0,0,lSign*fSign*lW,1)
   if(m.id==='ride'&&helmet){
    // Only the cheek, jaw and ear show below the shell.
    c.clip(new Path2D('M-45 -24L81 -50 125 -35 128 31 135 113 -43 112Z'))
   }
   portrait(m.faceTime??(m.id==='ride'?1+.12*sin(m.u*PI*2):1+m.t),.13,m.shock,0)
   if(m.expression==='cry')p('#9ddfea','M72 14 Q68 29 70 40 L76 44 78 21Z')
   if(['smirk','happy','laugh'].includes(m.expression)){
    p('#ffb451','M64 44L96 44 95 69 71 64Z')
    if(m.expression==='laugh')p(black,'M66 45Q80 56 96 52Q89 83 66 45Z')
    else p(black,m.expression==='happy'?'M65 46Q78 57 96 52Q79 64 65 46Z':'M73 48L97 53 79 55Z')
   }
   if(m.closed){
    c.globalAlpha*=m.closed
    p('#ffac4c','M56 -4L92 -4 94 11 66 13Z')
    line(black,4,62,1,79,5,91,3)
   }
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
 if(layer==='heldProp'){
  const {pole,weapon,bat:club}=m.props
  if(club)bat(club)
  if(pole){poleArt(pole);poleFx(pole)}
  if(weapon){weaponArt(weapon);weaponFx(weapon)}
  exit()
  return
 }
 const z=m.partner
 if(z)draw(c,z,{flip:z.mirror,shadow,layer:'back'})
 if(props&&m.props.stairs)stairsArt(m.props.stairs)
 if(props&&m.props.ramp)rampArt(m.props.ramp)
 if(props&&m.props.ladder)ladderArt(m.props.ladder)
 if(props&&m.props.box)platform(m.props.box)
 if(props&&m.props.vault)vaultArt(m.props.vault)
 if(props&&m.props.chair)chairArt(m.props.chair)
 const turning=m.face!==undefined
 if(m.projection!==undefined){
  // Preserve the physical skeleton, only foreshorten the projected pose.
  const project=v=>({...v,x:v.x*m.projection})
  const limb=(v,keys)=>({...v,...Object.fromEntries(keys.map(k=>[k,project(v[k])]))})
  m={...m,hip:project(m.hip),neck:project(m.neck),ear:project(m.ear),
   lean:m.lean*m.projection,arm:m.arm.map(v=>limb(v,['shoulder','elbow','wrist'])),
   leg:m.leg.map(v=>limb(v,['hip','knee','ankle','toe','heel']))}
 }
 if(turning){
  const px=m.pivotX??m.hip.x,fW=0.44+0.56*Math.abs(m.face),fS=m.face<0?-1:1
  enter(px,0,0,fS*fW,1);c.translate(-px,0)
 }
 if(shadow){
  if(m.props.bike)ellipse('#1225302e',62,2,314,10)
  else {
   for(const f of m.leg){
    const groundY=m.props.stairs?stairElev(f.ankle.x,m.props.stairs):(m.props.ramp?m.props.ramp.y0-m.props.ramp.slope*f.ankle.x:0)
    const lift=Math.max(0,groundY-Math.max(f.toe.y,f.heel.y))
    ellipse('#12253028',f.ankle.x,groundY+1,54*fSx/(1+lift/200),4)
   }
   if(m.hip.y>-140&&(m.shock||m.fall))ellipse('#1225302b',m.hip.x,1,159*(P?P.bones.collar/163:1),6)
  }
 }
 const effectiveRim=useRim?rimStrength:0
 const isZCast=typeof character==='string'&&/^Z0[1-5]$/.test(character)
 const skin=wardrobe
  ?createCastRenderer(c,m,{charId:wardrobe.id,wardrobe,infectedCast:wardrobe.zombie,helmet:false,rimColor,rimStrength:effectiveRim},{black,paper,rim,enter,exit,p,b,grad,ellipse,line,from,fingers,step,handRenderer})
  :isZCast
  ?createCastRenderer(c,m,{charId:character.slice(1),variant:'A',expression:'neutral',helmet:false,infectedCast:true,rimColor,rimStrength:effectiveRim},{black,paper,rim,enter,exit,p,b,grad,ellipse,line,from,fingers,step,handRenderer})
  :(character&&character!=='hero'&&character!=='zbase'&&(!m.infected||P?.id==='R08')
   ?createCastRenderer(c,m,{charId:character,variant,expression,helmet,rimColor,rimStrength:effectiveRim},{black,paper,rim,enter,exit,p,b,grad,ellipse,line,from,fingers,step,handRenderer})
   :null)
 const drawLeg=skin?skin.leg:leg
 const drawArm=skin?skin.arm:arm
 const drawTorso=skin?skin.torso:torso
 const drawPelvis=skin?skin.pelvis:()=>ellipse(black,m.hip.x,m.hip.y,31*tX,P?P.hipRadius:24)
 enter()
 // Garment edges flatten at the contact plane.
 c.beginPath();c.rect(-2000,-2000,4000,2000);c.clip()
 if(layer!=='front'){
  if(skin&&layer==='all'){
   if(props&&m.props.bike)skin.drawRim('backOnly')
   else skin.drawRim('all')
  }
  drawLeg(m.leg[1],false)
  if(props&&m.props.bat)bat(m.props.bat)
  drawArm(m.arm[1],false)
  if(props&&m.props.bike){
   scooter(m.props.bike)
   if(skin&&layer==='all')skin.drawRim('frontOnly')
  }
  drawPelvis()
  drawTorso()
  if(!skin&&m.swing!==undefined){
   enter(m.hip.x,m.hip.y,m.lean,tX,tY)
   enter(-26,-17,m.swing*1.6)
   p(black,'M-10 -12 L17 -10 13 19 -19 23 Z')
   p('#aa311b','M-7 -9 L11 -7 8 15 -13 18 Z')
   p('#ff621e','M-6 -8 L11 -7 -12 14 Z')
   exit();exit()
  }
  if(layer==='back'&&m.id!=='grapple'&&!m.kneel)drawLeg(m.leg[0],true)
 }
 if(layer!=='back'){
  if(layer!=='front'||m.id==='grapple'||m.kneel)drawLeg(m.leg[0],true)
  if(props&&m.props.pole)poleArt(m.props.pole)
  if(props&&m.props.weapon)weaponArt(m.props.weapon)
  drawArm(m.arm[0],true)
  if(props&&m.props.pole)poleFx(m.props.pole)
  if(props&&m.props.claw)clawArt(m.props.claw)
  if(props&&m.props.weapon)weaponFx(m.props.weapon)
 }
 if(z)draw(c,z,{flip:z.mirror,shadow:false,bones,layer:'front'})
 exit()
 if(bones)skeleton()
 if(turning)exit()
 exit()
}
