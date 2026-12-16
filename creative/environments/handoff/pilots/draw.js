// All dimensions are in output pixels except the car, in 500-unit figure space.
const {abs,sin,cos,PI,max,min,floor,ceil,round}=Math
const ink='#101629',night='#16273e',petrol='#19475b',teal='#50ddcb',ice='#9af1df',
      gold='#ffac41',cream='#ffe5a7',fire='#f46a22',rust='#9a3525'
const cfg=CONFIG,run=F3Rig.sample('run',0),speed=run.rootSpeed,period=run.cycleTravel/speed
const clamp=t=>max(0,min(t,1)), smooth=t=>clamp(t)**2*(3-2*clamp(t)),mix=(a,b,t)=>a+(b-a)*t
const rnd=n=>{let f=sin(n*13.157+1.266)*47231.422;return f-floor(f)}
let c
function begin(canvas){c=canvas.getContext('2d');c.lineJoin='bevel';c.lineCap='butt'}
function ctx(x=0,y=0,s=1,h=s,r=0){c.save();c.translate(x,y);c.rotate(r);c.scale(s,h)}
function end(){c.restore()}
function grad(x,y,X,Y,...cols){
 let g=c.createLinearGradient(x,y,X,Y)
 cols.forEach((a,i)=>g.addColorStop(i/(cols.length-1),a))
 return g
}
function fade(y,Y,...a){return grad(0,y,0,Y,...a)}
function rect(fill,x,y,w,h){c.fillStyle=fill;c.fillRect(x,y,w,h)}
function path(a){c.beginPath();c.moveTo(a[0],a[1]);for(let i=2;i<a.length;i+=2)c.lineTo(a[i],a[i+1])}
function p(f,...a){path(a);c.closePath();c.fillStyle=f;c.fill()}
function l(f,w,...a){path(a);c.strokeStyle=f;c.lineWidth=w;c.stroke()}
function el(f,x,y,w,h){c.beginPath();c.ellipse(x,y,w,h,0,0,2*PI);c.fillStyle=f;c.fill()}
function txt(s,x,y,n,col=cream,align='center'){
 c.textAlign=align;c.font='700 '+n+'px F3, "Noto Sans Thai", sans-serif';c.fillStyle=col;c.fillText(s,x,y)
}
function halo(x,y,r,col){
 let g=c.createRadialGradient(x,y,0,x,y,r);g.addColorStop(0,col);g.addColorStop(1,col.slice(0,7)+'00');rect(g,x-r,y-r,r*2,r*2)
}
function tile(dist,span,fn,reach=0){
 for(let i=floor((dist-900-reach)/span);i<=ceil((dist+900+reach)/span);i++){
  ctx(540+i*span-dist,0);fn(i);end()
 }
}
function sky(d){
 rect(fade(0,460,'#152944','#394979','#956078','#fe9061',cream),-300,0,1700,1920)
 for(let j=0;j<2;j++)tile(d*(.035+j*.037),480,i=>{
  for(let k=0;k<4;k++){
   let n=i*4+k,h=72+rnd(n+8*j)*207,top=430-h+j*31
   ctx(k*120,top)
   rect(j?'#273551':'#514666',0,0,126,h)
   rect(j?'#173048':'#413f61',79,0,47,h)
   rect('#fca06a',0,1,4,h)
   if(h>160){rect(ink,15,-18,51,19);rect(ink,45,-60,3,42);rect(fire,42,-61,8,7)}
   for(let m=0;m<h/17;m++)for(let v=0;v<5;v++)
    rect([gold,'#7b8db0','#12192e','#f27a50'][floor(4*rnd(v*11+n+m*8))],10+v*22,13+m*17,12,5)
   end()
  }
 })
 rect('#eb855833',-300,254,1700,233)
}
function roof(d){
 rect(ink,-300,-20,1700,116)
 tile(d*.86,980,()=>{
  rect('#233545',0,0,965,63)
  for(let i=0;i<9;i++)rect(ink,66+i*106,0,7,67)
  p(ink,0,25,163,25,318,169,721,169,887,24,980,24,742,213,262,213)
  p('#355264',83,80,139,80,294,185,704,185,841,83,897,83,719,203,276,203)
  l('#529294',6,49,86,259,219,748,219,917,91)
  rect('#ad5732',300,109,394,23);rect(cream,311,110,372,14)
  halo(505,115,219,'#ff9c362a')
 })
 l(ink,12,-300,232,1400,232);l('#eb9954',3,-300,239,1400,239)
}
// Tall windows alternate with lit door recesses. Door zero is the matching exit.
function carriage(i){
 const open=i===0||i===2||i===-2
 rect(ink,-395,358,2472,931)
 rect(fade(378,1249,'#afc0b7','#73828b','#405c70','#204765'),-395,379,2472,882)
 rect('#ffe2a5',-395,377,2472,10)
 for(let k=0;k<4;k++)rect('#334555',-395,416+k*12,2472,4)
 rect('#162237',-395,491,2472,534)
 rect('#a33930',-395,1027,2472,71);rect(gold,-395,1029,2472,7)
 for(let j=0;j<2;j++){
  ctx(435+803*j,0)
  p(ink,0,552,28,522,736,522,764,552,764,971,735,1000,25,1000,0,970)
  rect(fade(541,986,'#142031','#20445a','#326274','#1b344b'),16,542,731,439)
  rect('#ffba655c',30,552,695,21)
  p('#9cd9dd1f',18,894,341,542,533,542,144,981,18,981)
  p('#8ae6e315',186,980,570,542,612,542,230,980)
  for(let k=0;k<5;k++){
   const x=83+k*142
   l('#c7d4cb62',8,x,574,x,644,x-24,679,x+24,679,x,644)
   rect('#0a172a70',x-52,848,128,127);rect('#c77a443a',x-47,853,116,55)
  }
  rect(ink,375,532,13,462)
  rect('#ebc48280',18,545,5,396)
  end()
 }
 rect(ink,-391,449,782,817)
 rect('#18253a',-363,472,726,770)
 if(open){
  rect(fade(470,1243,'#f58839','#ffcf7e','#a35435','#654039'),-343,477,686,761)
  rect('#7d482d',-339,501,678,10);rect(cream,-316,516,632,19)
  rect(ink,-339,613,678,342);rect(fade(632,920,'#543d46','#e5864b','#fcb05d'),-318,631,636,306)
  for(let k=-2;k<=2;k++){
   let x=k*131
   l(ink,9,x,585,x,688,x-34,733,x+34,733,x,688)
   l(cream,4,x-2,587,x-2,680)
   rect(ink,x-65,942,132,189);rect('#db6828',x-59,953,117,107)
   rect(gold,x-59,1046,117,32);rect('#93331e',x-59,1078,117,17)
  }
  l(ink,18,-342,583,342,583);l(cream,5,-342,577,342,577)
  for(let x of [-280,280]){rect(ink,x,548,18,615);rect(cream,x+2,548,7,615)}
  rect(fade(1136,1240,'#af6840','#ffe3a4'),-343,1136,686,106)
  for(let x of [-346,332])rect(cream,x,477,14,763)
  halo(0,544,484,'#ffad3a50')
 }else for(let k of [-1,1]){
  ctx(k*181,0)
  rect(fade(467,1248,'#c0b8a0','#527383','#224a65'),-175,468,350,778)
  rect(ink,-145,530,290,471);rect(fade(555,990,'#142940','#376578','#21334d'),-128,548,256,437)
  p('#b8f4e223',-126,791,63,550,126,550,126,695,-126,967)
  rect('#a4372d',-175,1027,350,71);rect('#e6b866',-175,1027,350,7)
  rect('#d4caab',k*152,478,5,758)
  end()
 }
 rect(ink,-390,1243,780,13);rect('#9ba9ac',-383,1257,766,7)
}
function gates(i){
 for(let k of [-1,1]){
  ctx(0,0,k,1)
  let edge=(i===0||abs(i)===2)?423:3
  rect('#1225397d',edge,817,1485-edge,504)
  rect(ink,edge,801,1485-edge,22);rect('#b7d9d0',edge,802,1485-edge,6)
  rect('#132237',edge,1299,1485-edge,46)
  for(let x of [edge,863,1447]){
   rect(ink,x,794,33,553);rect('#547688',x+5,796,18,541);rect('#e4c181',x+5,796,4,540)
   rect(gold,x+3,837,27,25)
  }
  rect('#fff9bc77',edge,1089,1485-edge,6)
  for(let x=edge+53;x<1420;x+=58)rect('#8acec489',x,1106,26,7)
  end()
 }
}
function stationSign(d){
 const x=540+120-d*.77
 if(abs(x-540)>1050)return
 ctx(x,0)
 for(let k of [-1,1])rect(ink,k*248,100,11,165)
 rect(ink,-376,239,752,160);rect('#ecae62',-366,248,732,141)
 rect(night,-361,253,722,131);rect('#91bf51',-361,367,722,17)
 el('#a0cc5b',-281,312,46,46);txt('E4',-281,327,40,ink)
 txt('อโศก   ASOK',39,339,78)
 end()
}
function pavement(d){
 const h=cfg.T15.horizon
 rect(fade(1258,1920,'#16243b','#346071','#142c41','#173749'),-300,1260,1700,700)
 for(let k=-2;k<=6;k++){
  let y=h+695*2**(k*.17)
  l('#0e1f33',4,-300,y,1400,y);l('#6da19c72',2,-300,y+4,1400,y+4)
 }
 for(let x=floor(d/320)*320-d-1600;x<1600;x+=320)
  l('#132639',4,540+x*445/695,1260,540+x*1105/695,1920)
 tile(d*.8,3066,i=>{
  if(i!==0&&abs(i)!==2)return
  p(fade(1260,1930,'#ffb541d9','#f4832550','#ff892600'),-324,1260,324,1260,720,1920,-732,1920)
  for(let j=0;j<108;j++){
   let y=rnd(j)*608
   rect(j%2?'#ffdd884f':'#1c304065',(rnd(j+301)-.5)*(820+y)-57,y+1267,40+rnd(j+3)*173,2+rnd(j+5)*9)
  }
 })
 rect('#0e1b30',-300,1343,1700,18);rect('#fbac37',-300,1362,1700,47)
 rect('#fee49b',-300,1362,1700,6)
 tile(d*.82,176,()=>{
  for(let y of [1378,1396])for(let x=15;x<168;x+=30){
   el('#934c24',x,y,9,4);el(cream,x-1,y-2,7,2)
  }
  rect('#a65821',0,1362,3,47)
 })
 tile(d,680,i=>{
  for(let j=0;j<85;j++){
   let y=rnd(j+3)*498+1416
   rect(j%3?'#8ae6db38':'#11182e72',rnd(j+i*135)*656,y,rnd(j+200)*120+8,1+rnd(j+15)*4)
  }
 })
}
function column(x){
 ctx(x,0)
 rect(ink,-115,-5,230,1940);rect('#183449',-98,-5,36,1940)
 rect('#508182',-101,-5,6,1940);rect('#713e32',87,-5,20,1940)
 rect(gold,105,0,5,1940)
 for(let y of [392,1232,1620]){
  rect('#070e1d',-111,y,222,42);rect('#355062',-111,y,222,7)
  for(let q of [-80,80])el('#60767b',q,y+21,6,6)
 }
 end()
}
function platform(d,mode,shutter){
 let a=cfg.T15
 if(mode.far){
  // Camera exposure samples. Draw the sign only once, after exposure.
  const n=shutter?4:1
  for(let j=0;j<n;j++){
   let k=d+(j/(n-1||1)-.5)*shutter
   ctx();c.globalAlpha=1/(j+1)
   if(j){
    // Accumulate complete opaque exposures rather than individual translucent shapes.
    let dest=c;begin(buffer);back(k);c=dest;c.drawImage(buffer,-260,0)
   }else back(k)
   end()
  }
  stationSign(d);stationSign(d+6700);stationSign(d-7250)
 }
 function back(k){
  sky(k);roof(k);tile(k*a.train,2472,carriage);pavement(k)
 }
 if(mode.mid)tile(d*a.barrier,2472*a.barrier/a.train,gates,1500)
 if(mode.person){
  let x=mode.x??540,y=a.feet,s=a.actorScale
  el('#0a1327a0',x,y+2,226,24)
  ctx(x,y,1,-.68);c.globalAlpha=.14
  F3Rig.draw(c,mode.pose,{scale:s,flip:mode.flip,shadow:false});end()
  F3Rig.draw(c,mode.pose,{x,y,scale:s,flip:mode.flip})
 }
 if(mode.near){
  for(let pos of [-12940,-9390,-6340,-2740,2690,6190,9830,13320,16930]){
   const x=540+pos-d*a.columns
   if(x< -450||x>1530)continue
   for(let j of [-1,1]){
    ctx();c.globalAlpha=.2;column(x+j*shutter*.62);end()
   }
   column(x)
  }
 }
}
