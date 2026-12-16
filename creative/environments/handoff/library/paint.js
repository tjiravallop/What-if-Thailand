// Fixed-point layout for the BG plates. Artboard 1600 × 1920, phone crop starts at X260.
const steel='#416375', light='#94b4b1', blue='#263e59', violet='#554162', dark='#090f20'
function skyline(h,seed){
 rect(fade(0,h,'#14243e','#3f5483','#995879','#ff9252','#ffdb81'),0,0,1600,1920)
 const sun=seed%2?1080:546
 halo(sun,h-274,482,'#ffae5999');el(cream,sun,h-274,81,81)
 for(let i=1;i<86;i++){
  let x=rnd(i+seed)*1950-350,y=rnd(i+410)*h,w=70+rnd(i+92)*350
  p(i%3?'#974c6252':'#ffd68359',x,y,x+w*.6,y-rnd(i)*18,x+w,y-3,x+w*.75,y+6)
 }
 for(let j=0;j<3;j++){
  let x=-88
  for(let i=0;x<1640;i++){
   let n=seed*27+i*9+j*5342,w=78+rnd(n)*132,top=h-118-rnd(n+3)*410+j*95
   ctx(x,top)
   rect([violet,'#293b58',night][j],0,0,w,780)
   rect('#1518316b',w*.61,0,w*.39,780)
   rect(j===1?gold:'#ff9656',0,0,4,642)
   rect('#242b45',w*.14,-24,w*.62,25)
   if(rnd(n+1)>.5){rect(night,18,-61,4,61);rect(fire,16,-66,8,6)}
   for(let y=14;y<550;y+=23){
    if(j===1)rect('#51688a60',2,y-2,w-6,16)
    for(let k=12;k<w-10;k+=23)rect([gold,'#121d34','#8ba3b7','#ef9e6b','#314a6c'][floor(5*rnd(n+y*31+k*4))],k,y,12,8)
   }
   end();x+=w+5+rnd(n+7)*67
  }
  rect('#ff91601c',0,0,1600,h+200)
 }
}
function tiles(x,h,seed=0){
 rect(fade(h,1950,'#4c6870','#527581','#29495f','#17293e'),0,h,1600,1960-h)
 for(let i=-9;i<10;i++){
  const t=x+i*420
  l('#0f2439',4,x,h,t,1920);l('#9fc3ae6e',2,x,h,t+5,1920)
 }
 for(let i=0;i<25;i++){
  let y=h+(1980-h)/(1+i*.21)
  l('#102634',4,0,y,1600,y);l('#afdecc66',2,0,y+4,1600,y+4)
 }
 for(let j=0;j<8;j++){
  let u=200*j+seed*13%80
  p(j%3?'#ffa84919':'#4de5ce13',u,h,u+52,h,x+(u+128-x)*1.63,1920,x+(u-x)*1.63,1920)
 }
 for(let i=0;i<410;i++){
  let y=h+rnd(i+51)*1150
  rect(i%3?'#93cece33':'#15203547',rnd(i+seed)*1600,y,12+rnd(i+92)*118,1+rnd(i+69)*4)
 }
}
function pillar(x,y,w){
 ctx(x,y,w/150)
 rect(ink,-81,-3600,162,3600);rect(blue,-73,-3600,132,3586)
 rect(steel,-68,-3600,44,3586);rect('#18253c',32,-3600,36,3586)
 rect('#ffc47d',-75,-3600,6,3586);rect('#658d95',-20,-3600,7,3486)
 rect(ink,-89,-99,178,100);rect('#526578',-82,-92,164,19)
 for(let y of [-274,-846,-1313]){
  rect(ink,-81,y,162,21);rect('#708081',-81,y+1,162,5)
  for(let x of [-61,61])el(light,x,y+12,4,4)
 }
 end()
}
function roof(v,h,level=520){
 p(ink,0,0,1600,0,1600,level,v,h-146,0,level-89)
 for(let k=-9;k<10;k++){
  let u=100*k+800
  p(k%4===0?'#102333':blue,u,0,u+88,0,v+(u+88-v)*.24,h*.76,v+(u-v)*.24,h*.76)
 }
 for(let k=0;k<9;k++){
  let s=1/(1+k*.33),y=h-(h-53)*s
  let left=v+(0-v)*min(1,s*2.6),right=v+(1600-v)*min(1,s*2.6)
  l(ink,59*s,left,y,right,y)
  l(steel,13*s,left,y-16*s,right,y-16*s)
  l('#a67c59',4*s,left,y+29*s,right,y+29*s)
 }
 for(let u of [163,1224]){
  p('#ab6432',u,0,u+93,0,v+(u+93-v)*.24,h*.76,v+(u-v)*.24,h*.76)
  p(cream,u+14,0,u+77,0,v+(u+77-v)*.24,h*.76,v+(u+14-v)*.24,h*.76)
  halo(u+44,20,228,'#ffd76a46')
 }
}
function panel(x,y,w,h){
 rect(dark,x-7,y-7,w+14,h+14);rect('#f1b46c',x,y,w,h)
 rect(night,x+4,y+4,w-8,h-8)
}
function station(x,y,code,thai,en,s=1){
 ctx(x,y,s)
 for(let u of [-216,216]){rect(ink,u,-900,9,900);rect(steel,u+1,-900,3,900)}
 panel(-314,0,628,154)
 rect('#92c458',-310,133,620,17)
 el('#a3cd5e',-236,67,49,49);txt(code,-236,81,39,ink)
 txt(thai,42,68,60);txt(en,42,113,32,'#b5ded6')
 end()
}
function arrow(x,y,r,s=1,col=cream){
 ctx(x,y,s,s,r)
 p(col,-39,-9,8,-9,-8,-27,12,-27,43,0,12,27,-8,27,8,9,-39,9)
 end()
}
function guide(x,y,text,en,r=0,s=1){
 ctx(x,y,s)
 panel(-225,0,450,121)
 arrow(-162,58,r);txt(text,36,55,42);txt(en,36,97,26,ice)
 end()
}
function railing(x,y,X,Y,h,H){
 let n=ceil(abs(X-x)/102)
 for(let j=0;j<=n;j++){
  let t=j/n,u=mix(x,X,t),v=mix(y,Y,t),w=mix(h,H,t)
  l(ink,w*.075,u,v,u,v-w);l(light,w*.021,u-w*.016,v,u-w*.016,v-w)
 }
 for(let t of [.18,.35,.52,.69,1]){
  let v=y-h*t,V=Y-H*t
  l(ink,t===1?29:10,x,v,X,V);l(t===1?'#e1be88':'#719494',t===1?7:3,x,v-3,X,V-3)
 }
}
function tactile(x,y,X,Y,w,W){
 p('#b9612b',x-w,y,x+w,y,X+W,Y,X-W,Y)
 p('#ffc149',x-w,y-5,x+w,y-5,X+W,Y-5,X-W,Y-5)
 for(let i=0;i<26;i++){
  let t=i/26,u=mix(x,X,t),v=mix(y,Y,t),s=mix(w,W,t)
  for(let k of [-.6,0,.6])el('#a35720',u+k*s,v-4,s*.13,s*.06)
 }
}
function gate(x,y,k,open=true){
 ctx(x,y,k)
 p('#10193466',-55,0,64,0,182,74,27,74)
 p(ink,-67,0,-73,-309,-39,-381,42,-381,75,-329,65,0)
 p(steel,-59,-16,-63,-306,19,-306,21,-16)
 p('#82a6a8',-55,-17,-57,-300,-25,-300,-38,-17)
 p(blue,26,-16,27,-308,67,-331,60,-16)
 p('#dbba85',-65,-316,-35,-372,38,-372,66,-337,23,-316)
 rect(night,-42,-350,83,23);rect(gold,-25,-345,49,11)
 rect(ink,-46,-282,58,73)
 if(open)arrow(-17,-246,-PI/2,.54,teal)
 else{el(fire,-18,-246,21,21);rect(cream,-33,-251,31,10)}
 rect(ink,-43,-146,47,9)
 for(let u of [-47,46])el(light,u,-32,4,4)
 end()
}
function vending(x,y,s){
 ctx(x,y,s)
 p('#0d1a30b3',-130,0,135,0,276,67,-66,60)
 rect(ink,-139,-594,279,594)
 rect(blue,-128,-583,242,555)
 rect('#733328',-128,-583,242,81)
 rect('#ee863b',-128,-577,242,62);txt('ตั๋วโดยสาร',-6,-531,36,ink)
 rect(ink,-99,-467,185,192)
 rect('#92cbc3',-87,-454,162,156)
 for(let i=0;i<6;i++)rect(i%2?petrol:'#45867d',-75,-434+i*22,138,12)
 for(let i=0;i<4;i++)el(i===2?gold:teal,-70+41*i,-248,8,8)
 rect(ink,-90,-212,166,53);rect(gold,-74,-194,88,7)
 rect(ink,-64,-87,124,31);rect('#ecbc83',-119,-580,6,552)
 end()
}
function timetable(x,y,s){
 ctx(x,y,s)
 panel(0,0,395,1340)
 rect(gold,14,20,368,108);rect(light,28,153,331,490)
 for(let i=0;i<13;i++){rect(steel,21,681+i*43,349,3);rect(i%4?cream:gold,39,693+i*43,146,7)}
 l(night,14,48,406,155,406,243,228,327,228)
 l('#b24732',10,192,604,192,378,298,378)
 for(let y=228;y<603;y+=42)el(cream,192,y,9,9)
 end()
}
function concourse(layer){
 if(layer==='far'){
  skyline(777,2);tiles(866,733,2);roof(871,734,343)
  for(let x of [69,495,1247,1511])pillar(x,987,116)
  railing(472,945,1276,945,200,200)
  p('#efab4c32',297,825,590,825,1372,1920,749,1920)
  for(let i=0;i<6;i++)gate(308+i*213,1095,1,i!==4)
  tactile(841,1100,1024,1920,26,69)
  halo(710,718,500,'#ffbb4c5b')
 }
 if(layer==='mid'){
  vending(415,1286,1.08);vending(91,1280,1.08)
  station(824,222,'E4','อโศก','ASOK',1.14)
  guide(840,521,'ชานชาลา','PLATFORM',-PI/2,.83)
 }
 if(layer==='near'){pillar(1473,1920,218);timetable(1209,398,1.18)}
}
