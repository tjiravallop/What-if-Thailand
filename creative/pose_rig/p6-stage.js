// The pilot drawing helpers share this closure. Art is in a 1080 x 1920 world.
function streets(d,water){
 ctx(0,0,1,2.44);sky(d);end()
 halo(800,590,390,'#ffd28588')
 rect(fade(980,1920,'#497681','#214656','#101f36'),0,980,1080,940)
 for(let i=0;i<94;i++){
  const y=1000+880*rnd(i)
  rect(i%2?'#ffb25739':'#70e2ee44',rnd(i+210)*1240-140,y,28+rnd(i+49)*182,4)
 }
 if(water)return
 tile(d*.32,407,i=>{
  rect('#1e314b',0,670,398,530)
  rect('#705457',3,674,392,24)
  for(let n=0;n<4;n++){
   rect('#132033',18+n*94,734,77,110)
   rect(n===1?gold:'#315570',22+n*94,739,69,98)
   rect('#14273d',52+n*94,739,6,104)
  }
  rect('#e2a971',0,887,394,23)
  rect('#1f4858',8,917,380,282)
  for(let k=0;k<8;k++)rect('#10253a',k*48,920,8,280)
  rect(ink,0,1160,407,85)
 })
 tile(d*.65,720,i=>{
  const paint=i%2?'#f78936':'#289e90'
  p(ink,0,1330,12,1180,114,1130,220,1011,510,1011,596,1120,690,1150,708,1330)
  p(paint,11,1308,22,1191,134,1152,225,1021,499,1021,592,1132,679,1159,696,1308)
  p(night,155,1145,236,1035,491,1035,567,1123)
  l(ink,15,366,1031,376,1134)
  rect(cream,614,1168,67,17)
  rect('#c33e23',29,1207,53,25)
  for(let x of [129,563]){el(ink,x,1301,70,70);el('#5b7080',x,1301,39,39)}
 })
 rect(fade(1370,1920,'#58747a','#29465a',night),0,1370,1080,550)
 tile(d,348,()=>{rect(gold,0,1620,216,16);rect('#89b1af55',13,1653,192,6)})
}
function stepsArt(f,origin,depth){
 const {tread:w,rise:h,steps:n}=f.steps
 ctx(origin.x,origin.y,origin.scale)
 for(let i=-6;i<n+10;i++){
  const y=-max(0,n-1-max(-1,i))*h,x=i*w
  rect(fade(y,y+depth,'#48818a','#1a344b',ink),x,y,w+1,depth)
  rect('#091827',x,y,w+1,9)
  rect(gold,x,y,w,4)
  rect('#a3e8db66',x+3,y+11,w-6,3)
  if(i>=0&&i<n)rect(ink,x-4,y-h,5,h+11)
 }
 end()
}
function rail(f){
 const a=f.origin,q=f.steps,L=(q.steps-1)*q.tread
 ctx(a.x,a.y,a.scale)
 const x=-36,X=L+112,y=-332-(L-x)*q.rise/q.tread,Y=-332+(X-L)*q.rise/q.tread
 for(const [u,v] of [[x,y],[X,Y]]){rect(ink,u-7,v,14,-v-(u<0?q.steps*q.rise:0));rect('#aac6bd',u-3,v,4,-v-(u<0?q.steps*q.rise:0))}
 l(ink,18,x,y,X,Y);l('#9bd1ce',10,x,y,X,Y);l(cream,3,x,y-3,X,Y-3)
 end()
}
function transit(id,f,t){
 const d=f.pan||0
 streets(d,id==='D3')
 if(id==='D1'){
  rect('#182439',0,1338,1080,38)
  tile(d,265,()=>{rect('#ffc966',0,1340,130,16);l('#193448',5,24,1376,-83,1920)})
  tile(d*.79,1540,()=>{
   rect(ink,0,310,24,1028);rect('#8ca1a2',4,310,6,1028)
   rect(ink,-196,290,420,118);rect('#244661',-189,297,406,104)
   txt('สุขุมวิท    SUKHUMVIT',10,365,38)
  })
 }
 if(id==='D3'){
  rect(ink,0,1280,280,640);rect('#e5974d',0,1280,280,10)
  for(let i=0;i<4;i++){rect(ink,710+i*120,710,16,744);rect(cream,713+i*120,710,5,706)}
  p(ink,534,733,665,607,1080,607,1080,745)
  p('#ca4627',560,725,671,622,1080,622,1080,721)
  rect(gold,561,715,519,8)
  l('#181a2d',8,0,413,247,572,555,739)
  const wave=sin(t*4)*6
  for(let i=0;i<46;i++)rect('#d4925666',rnd(i)*1100,1595+i*7+wave,120*rnd(4+i),4)
 }
 if(id==='D4'){
  rect(ink,-40,251,617,1090)
  rect('#af3d2a',0,273,562,992);rect('#f7bd74',0,321,561,86)
  rect(night,37,442,464,870);rect(fade(458,1230,'#d88f4b','#43586d',ink),53,458,403,790)
  for(let x of [62,425]){rect(ink,x,448,17,736);rect('#ffca72',x+2,454,6,701)}
  rect(ink,80,305,355,105);txt('สาย   2     •     ๒',259,377,55)
  el(ink,12,1335,124,124);el('#556270',12,1335,72,72)
  rect(gold,518,1124,32,60)
 }
 if(f.steps){stepsArt(f,f.origin,id==='D3'?170:103);rail(f)}
}
function background(id,f,t){
 if(id==='A'||id==='B2'){platform(id==='A'?-465:0,{far:true,mid:true},0);return}
 if(id==='B1'){
  platform(0,{far:true,mid:true},0)
  rect('#0c233b7e',0,0,1080,1920)
  rect(ink,66,280,946,1412)
  rect(fade(319,1630,'#efaa60','#447383','#19334b'),93,315,884,1339)
  for(let i=0;i<4;i++){
   const x=135+220*i
   l(ink,12,x,300,x,456,x-48,527,x+48,527,x,456)
   l(cream,5,x,326,x,441)
  }
  for(let i=0;i<5;i++){rect(ink,99+172*i,1147,174,391);rect('#c54c2a',104+172*i,1155,159,155)}
  return
 }
 if(id==='C'){
  ctx(0,0,1,2.47);sky(0);end()
  roof(0);halo(732,436,455,'#ffc66288')
  rect(fade(910,1920,'#294658','#1a253c',ink),0,910,1080,1100)
  for(let x of [47,964]){rect(ink,x,0,54,1270);rect('#538489',x+8,80,9,1140)}
  rect(ink,132,237,816,140);rect('#23515b',144,248,792,117)
  txt('ทางออก    EXIT',488,331,69)
  l(cream,10,775,281,824,330,782,330);l(cream,10,824,330,824,288)
  l(ink,25,0,914,148,914,590,1162,1080,1162)
  l('#c8e2d1',7,0,910,148,910,590,1158,1080,1158)
  stepsArt(f,SCENES.C.actors[1],720)
  return
 }
 transit(id,f,t)
}
function foreground(id,f,t){
 if(id==='B1'){
  rect('#abf7ff1e',95,317,880,1330)
  p('#ecfcff23',100,1230,809,320,936,320,100,1401)
  p('#ecfcff17',408,1640,973,850,973,914,458,1640)
  rect(ink,0,1460,1080,460);rect('#a43f29',0,1478,1080,98)
  rect(gold,0,1478,1080,10)
  rect('#3d5564',0,1588,1080,332)
  txt('ระวังประตูปิด',540,1544,47)
  if(f.hit>0&&f.hit<1){
   const u=f.hit
   ctx(f.glass.x,f.glass.y-35);c.globalAlpha=1-u
   for(let i=0;i<9;i++){c.rotate(PI*2/9);p(cream,58+u*38,0,144+u*52,-9,116+u*69,9)}
   end()
  }
 }
 if(f.radio){
  const v=f.radio
  ctx(v.x,v.y,1.36,1.36,v.angle)
  rect(ink,-12,-62,8,41);rect(ink,-22,-31,44,63)
  rect('#405263',-17,-27,34,53)
  rect('#95ffe2',-13,-24,25,9)
  for(let i=0;i<3;i++)rect(ink,-13,i*5-11,26,3)
  p('#ff3987',-24,11,23,3,23,18,-24,25)
  rect('#ff9bbb',-21,12,12,4);end()
 }
 if(f.phone){
  ctx(f.phone.x,f.phone.y,1.25,1.25,-.16*f.cast[2].dir)
  rect(ink,-15,-48,30,61);rect('#47d7cf',-11,-43,22,44)
  rect('#f9ecc1',-8,-36,15,6);rect('#0c4355',-8,-25,12,4);end()
 }
 if(id==='D3'){
  p(ink,324,1502,1080,1502,1080,1736,531,1736)
  p('#b83c29',354,1514,1080,1514,1080,1681,514,1681)
  rect(gold,442,1540,638,16);txt('เรือด่วน',784,1641,56)
 }
 rect(fade(0,284,'#071428a8','#08152c00'),0,0,1080,284)
 rect(fade(1610,1920,'#07142800','#08152c8c'),0,1610,1080,310)
}
function frame(id,f,t,mirror,bones){
 ctx(mirror?1080:0,0,mirror?-1:1,1)
 if(id==='B2'&&t>=5.67){
  // Cut in on the bite, then follow the glasses and eyes on the recoil.
  const reaction=smooth((t-5.83)/.52)
  const zoom=1.86+reaction*1.03
  ctx(540,960,zoom)
  c.translate(-mix(448,f.focus.x+68,reaction),-mix(925,f.focus.y+34,reaction))
 }
 background(id,f,t)
 const cast=id==='B2'&&t>=5.55?[...f.cast].reverse():f.cast
 for(const [i,a] of cast.entries()){
  if(id==='C'&&i===1)stepsArt(f,f.origin,670)
  const options={x:a.x,y:a.y,scale:a.scale,flip:a.dir<0,props:!!a.bike,bones}
  if(id==='A'||id==='B2'||id==='D1'){
   ctx(a.x,a.y,1,-.47);c.globalAlpha=.13
   a.actor.draw(c,a.m,a.emotion,{...options,x:0,y:0,shadow:false,bones:false})
   end()
  }
  a.actor.draw(c,a.m,a.emotion,options)
  if(id==='D2'){
   const head=P6.world(a,a.m.ear)
   ctx(head.x,head.y,a.scale)
   l(ink,4,-10,-6,11,40,33,36)
   const shell=new Path2D('M-54 7 Q-65 -62 -3 -66 Q43 -72 63 -21 L32 -22 -11 -4 -19 16 -46 19Z')
   c.fillStyle=i?'#236879':'#e6581e';c.fill(shell);c.strokeStyle=ink;c.lineWidth=5;c.stroke(shell)
   l(cream,5,-44,-24,-24,-46,2,-51)
   el(ink,-16,0,8,8);el(gold,-16,0,4,4)
   end()
  }
 }
 foreground(id,f,t)
 if(id==='B2'&&t>=5.67)end()
 end()
}
