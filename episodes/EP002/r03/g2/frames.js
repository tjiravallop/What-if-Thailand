// G2 layout keys only. Actor art is sampled by cast.py with EP001 wardrobe locks.
async function frame(n){
 const c=document.createElement('canvas');c.width=540;c.height=960
 const g=c.getContext('2d'),images={}
 const ink='#0b1c29',gold='#ffcb56',mint='#74e3c5',white='#fff6df'
 const names=['orange','grey','blue','shadow','whiteEyes','exit','nurse','rear','seat','shift','other','helper','cab','driver','run']
 const sources=Object.fromEntries(names.map(k=>[k,'cache/'+k+'.png']))
 for(let k of ['31','37','47','44'])sources['T'+k]='../../../../creative/environments/handoff/T'+k+'/far.png'
 const lib='../../../../creative/environments/handoff/props_library/'
 sources.bin=lib+'prop_h01_biohazard_bin.png'
 sources.chair=lib+'EP002_Furniture_Props/furn_hospital_patient_chair_34.png'
 sources.curtain=lib+'prop_h01_privacy_curtain.png'
 sources.street='../../../../creative/environments/handoff/T34/far.png'
 sources.sky='../../../../creative/environments/handoff/sky_parallax/Sky_BKK_RainyDusk_1751.png'
 sources.taxi='../../art/props/taxi_green_yellow_clean.png'
 sources.shutter='../../../../creative/environments/handoff/T34/near.png'
 sources.scanner='../../art/props/factory_badge_scanner.svg'
 for(let k of [0,2,4,6,8,9,12,13,14,19,20,23,24,27,28,31,'old2450','old1601'])sources[k]='cache/'+String(k).padStart(2,'0')+'.jpg'
 await Promise.all(Object.entries(sources).map(async ([k,path])=>{let im=images[k]=new Image; im.src=path;await im.decode()}))
 await document.fonts.load('bold 32px "Noto Sans Thai"')
 function box(x,y,w,h,f=ink,r=0){g.fillStyle=f;g.beginPath();g.roundRect(x,y,w,h,r);g.fill()}
 function text(s,y,size=32,f=white,x=270,w=450){
  g.fillStyle=f;g.font='bold '+size+'px "Noto Sans Thai",sans-serif';g.textAlign='center';g.fillText(s,x,y,w)
 }
 function line(x,y,X,Y,f,w){g.strokeStyle=f;g.lineWidth=w;g.beginPath();g.moveTo(x,y);g.lineTo(X,Y);g.stroke()}
 function ring(x,y,r,f=gold,w=6){g.beginPath();g.arc(x,y,r,0,Math.PI*2);g.strokeStyle=f;g.lineWidth=w;g.stroke()}
 function disc(x,y,r,f){g.fillStyle=f;g.beginPath();g.arc(x,y,r,0,Math.PI*2);g.fill()}
 function clip(x,y,w,h,r=0){g.save();g.beginPath();g.roundRect(x,y,w,h,r);g.clip()}
 function im(k,x=0,y=0,w=540,h=960){g.drawImage(images[k],x,y,w,h)}
 function plate(k){im(k,-130,0,800,960)}
 function zoom(k,x,y,z){im(k,270-x*z,480-y*z,540*z,960*z)}
 function label(s,y=110){box(38,y-45,410,62,ink+'ec',12);text(s,y,28,gold,243,386)}
 function arrow(x,y,X,Y){
  line(x,y,X,Y,gold,7);g.save();g.translate(X,Y);g.rotate(Math.atan2(Y-y,X-x));line(0,0,-25,-16,gold,7);line(0,0,-25,16,gold,7);g.restore()
 }
 function wrap(x,y,a,w=40){
  g.save();g.translate(x,y);g.rotate(a);box(-w/2,-12,w,24,ink,5);box(2-w/2,-10,w-4,20,white,4)
  line(-5,-9,3,9,'#bdb399',2);g.restore()
 }
 function actor(k,x,y,w){
  g.save();g.translate(x,y);g.scale(w/520,w/520)
  im(k,0,0,520,740)
  if(k==='blue'){wrap(214,298,.06,34);line(225,270,253,330,gold,11)}
  if(k==='rear'||k==='exit'){wrap(310,321,-.15,35);line(280,244,259,281,gold,12)}
  if(k==='orange')wrap(302,354,-.2,37)
  if(k==='grey')wrap(178,394,.56,34)
  if(k==='seat')wrap(346,426,-.82,36)
  g.restore()
 }
 const C=F3CameraScale
 function path(d,color,stroke=0){
  const p=new Path2D(d);g.fillStyle=color;g.fill(p)
  if(stroke){g.strokeStyle=ink;g.lineWidth=stroke;g.stroke(p)}
 }
 function glow(x,y,r,color){
  let f=g.createRadialGradient(x,y,0,x,y,r);f.addColorStop(0,color);f.addColorStop(1,color.slice(0,7)+'00');disc(x,y,r,f)
 }
 function mirror(eyes=false,close=false){
  zoom(20,270,382,1.43);box(0,0,540,960,'#09142177')
  if(close){g.save();g.translate(262,340);g.scale(1.57,1.57);g.translate(-262,-340)}
  box(23,200,494,300,ink,48);clip(36,213,468,274,38)
  const f=g.createLinearGradient(0,215,0,490)
  f.addColorStop(0,'#18212b');f.addColorStop(1,'#624442');box(30,200,490,300,f)
  for(const [x,y,r] of [[66,362,64],[395,312,33],[456,330,49],[123,288,35]]){
   glow(x,y,r*1.9,'#ef3711e0');glow(x,y,r*.73,'#ffaf57db')
  }
  g.save();g.shadowColor='#ff5323';g.shadowOffsetX=6;g.shadowBlur=9
  im(eyes?'whiteEyes':'shadow',-98,-72,728,1036);g.restore()
  g.restore()
  if(close)g.restore()
  if(n===1){box(48,601,394,70,ink,13);text('ใครนั่งอยู่ข้างหลัง?',647,32,gold,245,366)}
 }
 function woundECU(x,y,z){
  g.save();g.translate(x,y);g.rotate(-2.48);g.scale(z,z)
  g.save();g.clip(new Path2D("M-76 54V-55L26 -147 43 -165 43 -126 41 -35 38 -18 15 5 13 52Z"))
  actor('grey',-178,-394,520);g.restore();g.restore()
 }
 function thumb(offset){
  g.save();g.translate(offset,0);g.filter='blur(3px)'
  path('M551 806 Q436 661 426 535 C423 474 387 373 376 289 C365 202 428 174 463 239 Q498 311 504 383 L570 566Z','#b96544',6)
  path('M525 644 Q448 499 438 407 Q374 242 400 219 Q438 193 468 273 L516 463Z','#e29b68')
  path('M393 287 Q380 233 408 225 Q440 215 453 275 L457 302 Q428 319 401 310Z','#fac39a',2)
  line(416,365,463,348,'#954628',4);line(429,375,457,365,'#954628',2)
  g.restore()
 }
 function ambulance(){
  // Plate coordinates. The cyan car in the adjacent depth plane masks the bumper.
  const z=2.48
  g.save();g.translate(251,449);g.scale(z,z);g.translate(-370,-759);im(0)
  const [vx,vy]=C.projectToVP(384,816,276,474,.29)
  const tint=h=>C.sceneTintColor(h,'#593e58',.22)
  C.drawContactShadow(g,372,810,53,14)
  path('M364 708L400 738 419 777 428 811 368 811Z','#45334a',1.7)
  path('M377 726L396 738 412 781 396 775Z','#526377',1.4)
  box(402,758,23,12,ink,5);box(405,759,15,7,'#789099',2)
  g.save();g.translate(vx,vy);g.transform(1,0,.19,1,0,0)
  path('M-34 -9 Q-30 -15 28 -12 L43 16 49 88 44 105 -48 105 -45 37Z',tint('#b3c9cc'),2)
  path('M-33 -8L26 -10 35 24 -37 24Z',tint('#fff5de'),1.6)
  path('M-38 26L36 25 45 70 -46 72Z',tint('#fff5de'),2)
  path('M-34 36L32 35 39 63 -40 65Z','#203745',2)
  path('M-30 38H17L-14 62H-37Z','#587081')
  path('M-46 71H45L46 99H-47Z',tint('#f3e8da'),2)
  box(-46,86,92,10,'#a33229');box(-26,83,52,15,ink,4)
  for(const x of [-43,28])box(x,79,15,9,white,2)
  box(-29,17,58,11,ink,3);box(-27,19,26,7,'#ff4734',2);box(1,19,26,7,'#3caed8',2)
  glow(-14,22,34,'#ff3322ee');glow(15,22,22,'#71d9ffaa')
  g.restore()
  g.save();g.clip(new Path2D('M337 844L350 803Q354 790 368 791L424 791Q442 793 463 868L460 925H338Z'));im(0);g.restore()
  glow(341,685,40,'#fa381e91');g.restore()
 }
 function ticket(id,x,y,px,py){
  g.save();g.scale(.5,.5)
  C.drawCalloutCard(g,{x:x*2,y:y*2,w:314,h:198,pointer:[px*2,py*2],badgeText:'คิวตรวจ'})
  g.restore();text(id,y+76,59,ink,x+78,134)
 }
 function grounded(k,x,y,horizon,t=0){
  const h=C.scaleAtY(y,horizon,{camRatio:.82,poseCrouch:t||1})
  const w=h*520/560
  actor(k,x-w/2,y-h*690/560,w)
 }
 function fixture(k,x,y,cm){
  const h=C.propScaleAtY(y,498,cm,{camRatio:.82})
  const w=h*images[k].width/images[k].height
  C.drawContactShadow(g,x,y,w*.44,w*.084)
  g.save();g.filter='saturate(65%) brightness(88%)'
  im(k,x-w/2,y-h,w,h);g.restore()
 }
 function charm(x,y,s=1){
  g.save();g.translate(x,y);g.scale(s,s)
  line(0,-8,0,8,ink,4);box(-15,4,30,8,ink,3)
  line(0,9,0,26,gold,1.5)
  for(let j=0;j<14;j++)disc(6*Math.cos(j*.449),32+9*Math.sin(j*.449),2.6,'#e4dcb2')
  disc(0,43,4,'#f6982c')
  path('M-15 13H8L-3 50H-19Z','#a3d7e640');g.restore()
 }
 function clipPhone(offset){
  im(2);box(0,0,540,960,'#00101fcc')
  box(27,89,486,752,ink,46);clip(45,152,n===33?495:450,617,16)
  im('old2450',-5,70,560,996);box(0,100,540,750,'#0d2335ae')
  actor('orange',-111,246,531);actor('grey',74,235,551)
  if(offset>0)actor('blue',200,217,561)
  thumb(offset-32)

  g.restore();text('17:50     /     พร้อมพงษ์',135,26,white)
  box(69,794,389,5,'#577076');box(69,794,201-offset*.15,5,mint)
  if(n===7){ring(156,410,62);ring(330,406,61)}
 }
 function badge(x,y,z){
  g.save();g.translate(x,y);g.scale(z,z);g.rotate(-.16)
  line(0,0,-84,-252,ink,19);line(0,0,73,-260,ink,19);line(-45,-135,-28,-84,gold,28)
  box(-81,0,162,110,ink,10);box(-74,6,148,97,white,7);box(-74,6,148,22,'#048687')
  for(let i=0;i<17;i++)box(-59+i*7,48,2+i%4,35,ink)
  g.restore()
 }
 function ward(){plate('T37');box(0,0,540,960,'#06293738')}
 box(0,0,540,960)
 switch(n){
 case 1:mirror();break
 case 2:im(0);label('WHAT IF THAILAND');text('ถ้าเกิด…',224,58);break
 case 3:zoom(0,271,516,1.25);box(40,96,460,190,ink,20);text('EP.02   /   เรื่องสมมติ',150,26,mint);text('แชร์ก่อน วิ่งทีหลัง',214,46,gold);text('ก่อนหน้านั้น   •   17:55',257,24);break
 case 4:zoom('old2450',270,356,1.45);label('พร้อมพงษ์   /   17:50');break
 case 5:
  for(let i=0;i<3;i++){
   const y=43+i*280
   clip(0,y,540,269);im(2);box(0,0,540,960,'#0a1e29bd')
   actor(names[i],-7,y-76,500)
   text('0'+(i+1),y+84,43,gold,78)
   const [u,v]=[[302,354],[178,394],[214,298]][i]
   clip(336,y+54,113,159,13);box(336,y+54,113,159,ink)
   actor(names[i],393-u*2,y+138-v*2,1040);g.restore();g.restore()
  }break
 case 6:case 7:clipPhone(0);break
 case 8:im(4);charm(78,526,.84);break
 case 9:zoom(31,165,569,1.8);charm(113,365,1.65);label('17:55    /    ส่งรถ 18:00',675);break
 case 10:im(4);clip(52,78,436,288,22);im(6,0,-134);g.restore();woundECU(94,555,2.2);break
 case 11:clip(0,0,540,465);zoom('old1601',251,473,1.7);g.restore()
  clip(0,475,540,485);zoom(31,183,473,2);woundECU(220,604,3.5);g.restore();break
 case 12:{
  const z=1.65
  g.save();g.scale(z,z);g.translate(-24,-242);im(31);charm(78,505,.9)
  grounded('grey',270,787,484)
  // Rear door hinges at the B pillar. Keep the lower edge above the shoes.
  path('M253 552L296 541 294 701 247 718Z','#122532',2)
  path('M249 523L303 552 320 706 252 733Z','#086544',3)
  path('M254 532L298 557 305 607 255 594Z','#254254',2)
  path('M258 538L297 559 261 583Z','#526879')
  path('M253 597L306 610 310 640 253 631Z','#ecb52e')
  line(286,619,301,621,ink,4)
  line(257,723,315,701,'#09372f',4);line(249,524,251,605,'#d7ad52',2)
  g.restore();label('18:01    /    สุขุมวิท');break
 }
 case 13:im(9);break
 case 15:
  zoom(4,168,527,1.6);glow(90,724,89,'#ff9500f5')
  box(44,181,400,101,mint,18);text('ปิดทางด่วนแล้ว!',247,36,ink,244,377);break
 case 14:case 38:
  im(n===38?27:n===14?9:4);box(0,0,540,960,ink+'da');label(n===38?'22:45   /   กลุ่มกะดึก':'กลุ่มหมู่บ้าน   •   เรื่องสมมติ',190)
  if(n===38){box(47,300,439,153,white,21);text('พี่ ๆ ใครล็อก',363,37,ink);text('ประตูโรงงาน?',419,41,ink);text('•   •   •',542,42,mint)}
  else{box(42,294,456,105,white,18);text('รีบกลับก่อนเขาปิดทางด่วน',359,32,ink);line(168,370,226,370,'#df5736',5)
    box(93,479,410,102,mint,20);text('ปิดทางด่วนแล้ว!',545,39,ink,298)}
  break
 case 16:im(0);for(let x of [98,283,432])arrow(x,760,94,502);break
 case 17:ambulance();break
 case 18:
  plate('T31');C.drawContactShadow(g,92,853,73,13)
  path('M27 853Q56 820 95 837L138 825 155 841 95 857 57 848 30 863Z','#c2cdc3',3)
  line(81,835,77,850,'#839297',3);line(111,835,116,850,'#839297',2);break
 case 19:plate('T44');label('18:45    /    โรงพยาบาล');actor('orange',-102,299,452);ticket('085',278,543,183,638);break
 case 20:ward();actor('nurse',201,315,404);actor('rear',-65,316,406);box(270,702,290,188,'#1c4256');box(260,680,300,29,'#719798');label('รอตรวจ   /   2 ชั่วโมง',220);break
 case 21:ward();actor('rear',-534,-848,1490);badge(344,529,1.04);break
 case 22:ward();actor('exit',-140,-334,740);badge(333,280,.45);arrow(358,663,112,663);break
 case 23:ward();actor('seat',-228,-117,908);ticket('085',50,318,415,563);break
 case 24:ward();fixture('bin',268,868,99);path('M184 634L269 622 354 638 273 653Z',ink,2);ticket('084',156,359,263,636);break
 case 25:im(19);charm(240,238,1.5);break
 case 26:mirror(false,true);break
 case 27:mirror(true);break
 case 28:zoom(23,266,284,1.69);label('[ติ๊ด!]',677);break
 case 29:
  zoom(24,359,510,1.57);line(547,176,403,176,ink,19);line(547,172,403,172,'#57767a',5)
  box(371,118,71,185,ink,17);for(let j=0;j<3;j++)disc(406,151+59*j,21,j===2?'#58f392':'#283748')
  glow(406,269,47,'#48fe9969');break
 case 30:{
  im('sky',-330,0,1200,960);im('street',-244,0,800,960)
  im('shutter',-181,335,370,431)
  path('M0 755L183 698 183 736 0 801Z','#183040')
  box(0,0,540,960,'#10213545')
  const h=556
  for(const [k,x,t] of [['run',350,.53],['driver',222,.14]]){
   const depth=C.invDepthLerp(367,105,t)
   grounded(k,x,h+depth,h,1.18)
  }
  C.drawContactShadow(g,446,923,171,24)
  im('taxi',265,652,451,303)
  break
 }
 case 31:ward();fixture('curtain',459,771,183);fixture('chair',189,877,91);ticket('085',278,486,244,842);break
 case 32:clipPhone(32);label('ย้อน 1 เฟรม',677);break
 case 33:g.save();g.translate(263,472);g.scale(3.8,3.8);g.translate(-455,-572);clipPhone(155);g.restore();ring(273,395,123,gold,6);label('17:50   /   ย้อน 2 เฟรม');break
 case 34:ward();actor('blue',-182,12,911);badge(383,666,.8);break
 case 35:plate('T47');grounded('rear',239,850,529,1.15);label('สมุทรปราการ   /   22:30');break
 case 36:plate('T47');im('scanner',39,99,485,647);break
 case 37:plate('T47');grounded('rear',175,698,529,1.15);grounded('helper',227,795,529);grounded('other',339,930,529);break
 case 39:im(28);break
 }
 return c.toDataURL('image/jpeg',.91).split(',')[1]
}
