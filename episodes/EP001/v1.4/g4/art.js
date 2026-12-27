// G4 EP001. P0 provides the unmodified F3 canvas helpers and original wardrobe.
const bank={},warm='#ffae4a',cream='#ffe4b1',mint='#7df4da',red='#f15635',navy='#15243c',blue='#275067',skin='#fda758'
Object.assign(cast,{ST01:'05/05A',ST02:'05/05B',JIM:'10/10A',WIN:'07/07A',FOCUS:'W12/T12',BYSTANDER:'W04/T04',AIDE:'W17/T17',WAIT:'W03/T03'})
const extras=['01/01B','15/15B','12/12A','04/04B','W11/T11','W18/T18','27/27B','14/14A','11/11A','21/21B','19/19B','23/23A']
async function loadImage([id,src]){
 const a=new Image();a.src=src;await a.decode();bank[id]=a
}
function rect(c,x,y,w,h,r=0,s=0){
 g.beginPath();g.roundRect(x,y,w,h,r);g.fillStyle=c;g.fill()
 if(s){g.strokeStyle=ink;g.lineWidth=s;g.stroke()}
}
function dot(c,x,y,r,h=r){g.fillStyle=c;g.beginPath();g.ellipse(x,y,r,h,0,0,Math.PI*2);g.fill()}
function line(c,w,...a){
 g.beginPath();g.moveTo(a[0],a[1]);for(let j=2;j<a.length;j+=2)g.lineTo(a[j],a[j+1])
 g.strokeStyle=c;g.lineWidth=w;g.stroke()
}
function txt(t,x,y,size,color=cream,max=950,align='center'){
 g.fillStyle=color;g.font='800 '+size+'px F3, sans-serif';g.textAlign=align;g.fillText(t,x,y,max)
}
function grad(y,y2,...cs){
 let v=g.createLinearGradient(0,y,0,y2);cs.forEach((c,i)=>v.addColorStop(i/(cs.length-1),c));return v
}
function move(x,y,s=1,r=0){g.save();g.translate(x,y);g.rotate(r);g.scale(s,s)}
function glow(x,y,r,c){let a=g.createRadialGradient(x,y,0,x,y,r);a.addColorStop(0,c);a.addColorStop(1,c.slice(0,7)+'00');dot(a,x,y,r)}
function stamp(t,sub,y=280){
 layer('time');rect(ink,67,y-93,620,153,12);rect(warm,67,y-93,13,153);txt(t,112,y-23,58,cream,539,'left');txt(sub,112,y+30,35,mint,525,'left')
}
function plate(id,k,z,cx,cy,a=0,w=1600,name=k){
 layer(name);g.drawImage(bank[id+k],a,0,w,H,540+(a-cx)*z,960-cy*z,w*z,H*z)
}
function room(z=1,cx=800,cy=960){
 const id=meta.bg;meta.camera={zoom:z,center:[cx,cy]}
 for(const k of ['far','mid'])plate(id,k,z,cx,cy)
 return ()=>{
  if(id==='T09'){plate(id,'near',z,cx,cy,1000,600,'pole');plate(id,'near',z,cx,cy,0,1000,'rail')}
  else if(id==='T18'){plate(id,'near',z,cx,cy,0,800,'door_L');plate(id,'near',z,cx,cy,800,800,'door_R')}
  else plate(id,'near',z,cx,cy)
 }
}
function person(id,x,y,s,pose='idleBreath',e='worry',flip=false,t=.38,arms={}){
 actor(id,x,y,s,pose,e,flip,t,arms)
}
function crowd(points,panic=false){
 points.forEach(([x,y,s,flip],j)=>{
  const id='P7_'+(j+1);cast[id]=extras[j%extras.length]
  person(id,x,y,s,'idleBreath',panic?'fear':'worry',flip??!!(j%2),.12+j*.061)
 })
}
function sling(id='DAN'){
 const m=meta.actors[id],s=m.scale/2.99
 bag()
 const img=layers.DAN_bag
 delete layers.DAN_bag
 layer(id+'_satchel')
 g.translate(m.x,m.y);g.scale(m.flip?-s:s,s);g.translate(-100,-2045);g.drawImage(img,0,0)
}
function handheld(id,prop='phone',side=0){
 const m=meta.actors[id],s=m.scale,[x,y]=m.arms[side][2]
 layer(id+'_'+prop); move(x,y,s,m.flip?-.11:.11)
 if(prop==='radio'){rect(ink,-14,-84,5,46);rect(ink,-19,-53,38,57,3);rect(mint,-13,-45,25,8);for(let a=0;a<4;a++)rect('#56738a',-12,-31+a*5,24,2)}
 else if(prop==='map'){rect(cream,-36,-48,78,57,1,3);line('#429c93',5,-31,1,-18,-30,6,-10,32,-40);dot(red,6,-10,5);line('#b28962',2,14,-48,14,9)}
 else{rect(ink,-16,-58,32,62,5);rect('#395472',-13,-54,26,54,4);dot(ink,-6,-46,6);dot(mint,-6,-46,3)}
 rect(skin,-17,-9,19,13,4,2);g.restore()
}
function band(id,which){
 const m=meta.actors[id],s=m.scale,index=(id==='G01'?0:1)^(m.flip?1:0)
 const arm=m.arms[index],j=which==='upper'?0:1,[x,y]=arm[j],[u,v]=arm[j+1]
 const a=which==='hand'?1:.52
 layer(id+'_wrap_'+which);move(x+(u-x)*a,y+(v-y)*a,s,Math.atan2(v-y,u-x))
 rect('#e0dcc3',-20,-17,40,34,3,2)
 for(let j=-17;j<16;j+=9)rect('#fff7d6',j,-16,5,31)
 rect('#78a79e',-9,-6,19,9);g.restore()
}
function sky(){
 rect(grad(0,1200,'#192342','#59547b','#fd8c51','#ffcf71'),0,0,W,H)
 dot(cream,829,643,113);glow(826,640,347,'#ffb52e80')
 for(let k=0;k<2;k++)for(let j=0;j<15;j++){
  let x=81*j-47*k,y=519+k*223+Math.sin(31*j+3*k)*224
  rect(k?navy:'#544963',x,y,92,1260)
  for(let l=0;l<14;l++)rect(l%3?blue:warm,x+9,y+25*l+14,50,6)
 }
}
function rain(){
 layer('rain')
 for(let j=0;j<210;j++){let x=j*103%1097,y=j*229%1711;line('#97e9ef6b',2,x,y,x-9,y+44)}
}
function pole(x,w=56){
 layer('occluder');rect(ink,x-6,0,w+12,H);rect('#597f8a',x,0,w,H)
 rect(cream,x+4,0,6,H);rect('#bdf7ec',x+w*.66,0,8,H);rect(ink,x,330,w,22)
}
function trainShots(i){
 if(i===10){
  const near=room(1,757,960)
  layer('rain')
  for(let j=0;j<90;j++){
   const x=j*103%1080,y=422+x*.29+j*31%104
   line('#a9deeb85',2,x,y,x-6,y+27)
  }
  layer('E4_bin');dot('#121e34af',967,1134,89,17);g.drawImage(bank.bin,912,969,106,171)
  crowd([[575,832,.78],[714,835,.89],[749,838,1.07],[833,834,1.2]])
  person('Z01',640,795,1.57,'zWalkLurch','infected',true)
  person('YUM',812,859,1.96,'guard','worry',true)
  handheld('YUM','map')
  person('DAN',449,846,2.17,'idleBreath','happy',true)
  sling()
  person('TON',148,891,2.31,'idleBreath','worry')
  near();stamp('อโศก  •  E4','17:45 น.',154)
 }
 if(i===11){
  const near=room()
  crowd([[475,794,.88],[623,807,1.04],[368,829,1.09],[704,813,1.15]])
  person('Z01',606,875,1.52,'zIdleHunch','infected',true)
  person('TON',442,877,1.65,'walk','worry',true)
  near()
  person('BYSTANDER',863,890,2.59,'walk','worry')
  person('passenger',116,843,2.92)
 }
 if(i===13||i>=22){
  const near=room(i===24?1.33:1,800,i===24?820:960)
  if(i!==25){
   crowd([[510,760,.76],[603,763,.86],[443,744,1.02],[620,750,1.22],[370,769,1.4],[710,751,1.62],[246,780,1.86],[880,765,2.01]],i!==13)
   if(i===13){
    person('Z01',727,886,2.12,'zIdleHunch','infected',true)
    person('TON',285,821,2.41,'guard','worry')
    person('DAN',80,784,2.7);sling()
   }
   if(i===22){
    person('FOCUS',317,815,3.39,'guard','shock',false,.38,{0:[480,1155,261,886]})
    layer('earphones');move(305,858,1)
    line(ink,24,-97,-13,-83,-169,-33,-215,65,-196,101,-139)
    line(mint,7,-96,-11,-79,-171,-30,-210,59,-191)
    rect(ink,-112,-50,76,146,27);rect(warm,-103,-28,36,92,14)
    line(ink,7,-74,86,-17,302,138,398);g.restore()
   }
   if(i===23){person('FOCUS',498,814,2.29,'runPanic','fear',true,.35);person('BYSTANDER',947,740,3.1,'guard','shock',true)}
   if(i===24)person('passenger',489,878,3.36,'guard','shock',false,.15,{0:[707,1170,664,937]})
  }
  near()
  if(i>=24)route(i===25)
 }
 if(i===14||i>=18&&i<=20){
  const near=room(1.47,857,885)
  crowd([[477,735,1.98],[733,743,2.03],[171,747,2.27]],true)
  if(i===14){
   person('G02',529,845,2.61,'idleBreath','shock')
   person('Z01',727,946,2.78,'zIdleHunch','infected',true)
   person('FAH',159,899,2.87,'guard','fear');handheld('FAH')
  }
  if(i===18){
   person('G02',667,771,2.56,'idleBreath','shock',true)
   person('G03',354,835,2.83,'idleBreath','fear')
   person('FAH',932,952,3.1,'guard','fear',true);handheld('FAH','phone',1)
  }
  if(i===19){
   person('G01',102,846,2.16,'idleBreath','fear',true)
   person('G02',263,728,3.16,'guard','shock',false,.38,{1:[439,1046,659,950],0:[506,1025,729,1159]})
   person('Z01',759,850,3.22,'zBiteLunge','infected',true,.47)
   pole(564,132)
  }
  if(i===20){
   person('G03',364,787,2.84,'guard','fear',true,.4,{0:[538,1088,465,1306]})
   person('Z01',657,839,2.96,'zBiteLunge','infected',true,.47)
   pole(492,134)
  }
  near()
  if(i===20){
   layer('emergency');rect(ink,704,1234,381,611,18);rect('#46627a',723,1253,373,582)
   txt('ขอความช่วยเหลือ',899,1364,39,cream,324)
   dot(ink,894,1513,100);dot(red,894,1513,82);dot(warm,897,1500,51)
   finger(909,1510,.94)
  }
 }
}
function route(big){
 layer('route');move(540,big?840:401,big?1:.83)
 rect(ink,-510,-201,1020,420,19,6);rect(blue,-492,-184,984,382,14)
 line('#97cfbc',14,-423,-98,425,-98);dot(ink,-310,-98,36);dot(mint,210,-98,43)
 txt('E4',-310,-85,30);txt('E5',210,-85,31,navy);txt('อโศก',-321,7,43)
 txt('สถานีต่อไป',211,8,40,mint);txt('พร้อมพงษ์',205,128,99);g.restore()
}
function drawShot([i,bg]){
 layers={};meta={actors:{},bg}
 if(i===21)topView()
 else if(i>=26&&i<=31)platform(i)
 else if(i===12)sardine()
 else if(i>=10&&i<=25)trainShots(i)
 else if(i<=6)street(i)
 else if(i===32||i>=36&&i<=37)outside(i)
 else if(i===38)endCard()
 else interior(i)
 if(i!==38)light()
 const list=[]
 for(const [id,l] of Object.entries(layers)){
  const ctx=l.getContext('2d'),data=ctx.getImageData(0,0,W,H).data
  let x=W,y=H,r=-1,b=-1
  for(let j=3;j<data.length;j+=4)if(data[j]){
   const p=j>>2,u=p%W,v=Math.floor(p/W)
   if(u<x)x=u;if(v<y)y=v;if(u>r)r=u;if(v>b)b=v
  }
  if(r>=0)list.push({id,x,y,w:r-x+1,h:b-y+1})
 }
 meta.layers=list
 return meta
}
function pack(id){
 const item=meta.layers.find(a=>a.id===id)
 const {x,y,w,h}=item,l=canvas(w,h)
 l.getContext('2d').drawImage(layers[id],-x,-y)
 return {...item,data:l.toDataURL(id.startsWith('vehicle_')?'image/png':'image/webp',.96).split(',')[1]}
}
function flush(){for(const c of Object.values(layers))c.width=1;layers={}}

// E5 study. Only the outside view sees the paired doors head on.
function e5sign(x,y,s){
 layer('E5_marker');move(x,y,s)
 rect(ink,-422,-110,844,220,6,8);rect('#25495a',-405,-96,810,192)
 rect(mint,-405,88,810,8);dot(mint,-290,0,77);txt('E5',-290,23,64,ink)
 txt('พร้อมพงษ์',86,0,82,cream,524);txt('PHROM PHONG',84,63,40,mint);g.restore()
}
function platform(i){
 const front=i===27||i===28
 meta.camera={axis:front?'platform toward bay':'along platform',horizon:800,door:[540,1360]}
 layer('E5_sunset');sky()
 layer('E5_structure')
 rect(grad(0,470,ink,blue),0,0,W,461)
 for(let x=-800;x<2000;x+=229)line('#131d33',29,x,0,714,743)
 for(let j=0;j<4;j++){
  const y=25+j*111
  rect(navy,0,y,W,36);rect('#74a6a5',0,y+31,W,4)
  rect(cream,118+j*94,y+16,853-j*174,9)
 }
 for(let x of [29,875]){rect(navy,x,419,82,982);rect('#507677',x,419,13,928)}
 rect(grad(1160,H,'#ad9e8a','#507482',navy),0,1160,W,800)
 for(let j=-6;j<=6;j++)line('#172e43aa',4,540+j*165,1160,540+j*312,H)
 for(let y of [1244,1328,1474,1690])line('#203851',5,0,y,W,y)
 rect('#f4ac43',0,1370,W,48)
 for(let x=11;x<W;x+=26)for(let y of [1382,1403])dot('#825339',x,y,6)
 if(front){
  layer('bay')
  rect(navy,0,381,W,973);rect('#1b344d',120,470,844,846)
  for(let x of [144,465,787]){
   rect('#427180',x,527,162,443,18,12);rect('#eeab65',x,874,162,69)
   line('#ece0b0',7,x+55,487,x+55,580,x+24,658,x+89,658,x+55,580)
  }
  for(let x of [0,991])rect(cream,x,396,94,918)
  for(let j=0;j<8;j++)rect(j%2?'#3e5061':'#a4ac9e',0,1304+8*j,W,8)
  crowd([[229,761,1.26],[467,770,1.22],[808,743,1.35]],true)
  if(i===27){
   person('FOCUS',315,763,1.73,'waveCall','shock',false,.38,{0:[440,872,403,737,3.18]})
   person('G02',725,739,1.72,'guard','fear',true,.38,{0:[624,887,661,759]})
  }else person('Z01',602,790,1.24,'zIdleHunch','infected',true)
  for(const name of Object.keys(layers)){
   if(name.startsWith('P7_') || name in cast || name.startsWith('Z01_'))
    layers[name].getContext('2d').clearRect(0,1304,W,616)
  }
  for(let j=0;j<2;j++){
   layer(j?'door_R':'door_L');move((j?540:60)+(i===28?(j?389:-389):0),425)
   rect(grad(0,880,'#ffe5b4','#b5d5cd','#578191'),0,0,480,875,5,11)
   rect(ink,30,80,420,547,36);g.globalCompositeOperation='destination-out';rect(ink,46,96,388,515,25)
   g.globalCompositeOperation='source-over';rect('#6ac8da33',46,96,388,515,25)
   path('#e2fff83b','M56 402L284 100H381L54 520Z M269 610L435 393V458L329 610Z')
   rect('#d85037',0,672,480,108);rect(navy,0,780,480,58)
   rect(ink,j?12:439,558,28,86,5);g.restore()
  }
  for(let side of [-1,1]){
   layer(side<0?'platform_gate_L':'platform_gate_R')
   const x=540+(side<0?-540:0)+side*(i===28?422:0)
   rect('#1939554b',x,976,540,386,3,7)
   rect(navy,x,951,540,34);rect(warm,x,962,540,8)
   rect(navy,x+(side<0?492:0),948,48,411)
   rect('#87b2b6',x+(side<0?499:7),965,7,391)
   rect('#314660',x,1296,540,67)
  }
  if(i===27){
   layer('glass_tap')
   for(let j=0;j<5;j++){let a=3.4+j*.6;line(cream,7,394+68*Math.cos(a),670+68*Math.sin(a),394+110*Math.cos(a),670+110*Math.sin(a))}
   person('passenger',86,930,2.65,'idleBreath','shock')
   person('BYSTANDER',1012,931,2.68,'idleBreath','shock',true)
  }else{
   person('YUM',736,843,1.71,'walk','fear',false,.14)
   person('DAN',313,863,2.12,'runPanic','shock',true,.28);sling()
   person('WAIT',1033,896,2.62,'idleBreath','shock',true)
   person('passenger',48,913,2.63,'idleBreath','fear')
  }
  e5sign(540,284,.84);return
 }
 layer('E5_train')
 path('#f1d4a6','M-80 374L1090 643V1060L-80 1362Z',9)
 path('#162942','M-20 467L1080 661V921L-20 1076Z')
 for(let j=0;j<6;j++){
  const x=1120*(1-Math.pow(.70,j)),w=(1120-x)*.29
  path(grad(505,996,'#183048','#41858b','#ffc279'),`M${x+9} ${510+x*.162}l${w-21} ${w*.156}v${524-x*.30-w*.28}l${21-w} ${w*.128}Z`,6)
  line(ink,6,x,389+x*.222,x,1323-x*.245)
  line('#a5e1d4',5,x+38,541+x*.17,x+w*.75,566+x*.17)
 }
 path(red,'M0 1090L1080 936V994L0 1214Z');path(navy,'M0 1224L1080 997V1057L0 1346Z')
 layer('platform_barrier')
 for(let x=-60;x<W;x+=297){
  rect('#32637787',x,991,288,354,5,6);rect('#79a099',x,980,287,18)
  rect(navy,x+14,988,24,360);rect(warm,x+41,1014,209,9)
 }
 layer('canopy')
 for(let j=0;j<4;j++){
  const x=1008-j*199
  line('#1b253b',32,x+180,6,x,413+j*28)
  line('#74918c',9,x+178,6,x-5,413+j*28)
 }
 path('#1b3045','M920 658 Q740 346 226 475 Q772 295 969 617Z',5)
 line('#88a9a7',6,225,475,528,431,694,451,824,533,950,656)
 rect('#506979',924,449,80,864)
 rect('#87a89f',935,449,14,844)
 dot(navy,864,540,66);dot(cream,864,540,53)
 line(ink,7,823,516,864,540,867,574)
 e5sign(i===29?636:534,272,i===29?.78:.91)
 crowd(i===26?[[925,783,1.15],[774,783,1.36],[609,785,1.53],[152,794,1.72]]:[[988,783,1.16],[45,780,1.36]],i!==26)
 if(i===26){
  person('FOCUS',480,813,1.87,'walk','worry',true,.19)
  person('passenger',872,814,2.37,'idleBreath','worry',true)
  person('WAIT',99,865,2.59)
  stamp('17:50 น.','พร้อมพงษ์',1630)
 }else if(i===29){
  person('G02',871,800,1.95,'guard','fear',true)
  person('G03',695,857,2.02,'idleBreath','shock',false,.38)
  person('G01',421,814,2.06,'guard','fear',true)
  person('BYSTANDER',289,1440,1.62,'faceUp','shock',false,.82)
  pole(119,109)
  person('passenger',986,805,2.52,'guard','worry',true,.41,{0:[746,1153,684,958]})
 }else if(i===30){
  person('ST02',781,759,2.32,'guard','worry',true,.38,{0:[624,1012,640,883]});handheld('ST02','radio')
  person('ST01',309,805,2.84,'waveCall','shock',false,.36,{0:[456,1067,551,807,3.18]})
 }else{
  person('ST01',116,744,1.77,'guard','worry')
  person('ST02',900,727,1.86,'idleBreath','worry',true)
  person('G02',413,834,2.06,'guard','fear',true,.38,{0:[288,1111,205,995]});band('G02','hand')
  person('G03',657,883,2.09,'idleBreath','worry');band('G03','upper')
  layer('first_aid_detail');rect(ink,31,1314,1018,495,18,9);rect(blue,49,1332,982,459,12)
  move(0,0);path(skin,'M55 1374L888 1541L832 1719L55 1602Z',13)
  path('#ffc169','M58 1389L810 1540L767 1541L56 1454Z');path(warm,'M58 1368L274 1409L205 1651L58 1615Z',9)
  g.restore();layer('G01_left_forearm_wrap')
  move(546,1555,1,.18);rect('#d9d7b5',-159,-114,325,228,13,8)
  for(let j=-138;j<154;j+=63)rect('#fff5cf',j,-110,45,220)
  rect('#7da69a',-62,-37,125,74,6);g.restore()
  meta.insert='G01 anatomical left forearm'
 }
}
function topView(){
 meta.camera={axis:'overhead',door:'right closed',forward:'top'}
 layer('aisle')
 rect(ink,0,0,W,H);rect(grad(0,H,'#1c4757','#65858a','#273951'),87,0,906,H)
 for(let j=0;j<16;j++)line('#20334777',4,0,124*j,W,124*j)
 for(let x of [97,859])for(let j=0;j<13;j++){
  if(x>800&&j>=4&&j<=8)continue
  rect('#bc582e',x,150*j,125,148,12,7);rect('#ff9f4a',x,150*j+6,121,91,15)
  rect('#ffd691',x+8,150*j+16,100,6)
 }
 for(let k=0;k<2;k++){
  layer('closed_'+k);rect('#9cbbb6',886,598+381*k,114,374,3,9)
  rect(navy,919,627+k*381,55,306,5);rect(warm,886,610+381*k,8,343)
 }
 layer('light_pool');glow(664,904,509,'#ffb75488')
 const ids=['G02','Z01','G01','G03','FAH','DAN','YUM','TON']
 const pts=[[465,696],[721,869],[492,1024],[667,1206],[305,1292],[568,1482],[714,496],[338,1533],[354,203],[653,255],[422,429],[788,1727],[333,1807],[781,1412]]
 pts.forEach(([x,y],j)=>{
  const id=ids[j]||'P7_'+j
  const color=['#707785','#1d4946','#f79e20','#00969f','#efe6cb','#067477','#e6d3a4','#15505a'][j]||['#427979','#a55f48','#b4b791'][j%3]
  layer(id);move(x,y,1,Math.atan2(869-y,721-x)+Math.PI/2)
  dot('#11132988',12,41,95,90)
  for(const k of [-1,1]){rect(color,66*k-23,-64,45,112,16,8);dot(j===1?'#afa86b':skin,68*k,-63,20)}
  rect(color,-84,-32,168,99,24,9);dot(ink,0,0,64,73);dot(j===1?'#667046':'#2f2d3b',-6,-5,51,60)
  path('#94909888','M-42 18L-8 39 22 17 7 38 36 19 18 49 -18 54Z')
  if(j===1){path('#798870','M-64 -23L-38 -96 -26 -60 6 -95 44 -41 59 -66 55 -8Z');line(red,8,-47,-46,0,-72,48,-44)}
  g.restore();meta.actors[id]={pair:cast[id]||extras[j%12],center:[x,y],view:'overhead',scale:1}
 })
 layer('roof_rails')
 for(const x of [254,822]){rect('#14283b80',x,0,21,H);rect('#b2ccbc',x,0,7,H);for(let j=0;j<6;j++)dot(cream,x+4,93+j*343,16)}
}
function finger(x,y,s=1){
 layer('finger');move(x,y,s,-.35)
 path('#d66c36','M-43 59Q-52 -17 4 -22Q59 -20 50 62L66 214L196 263L259 366L240 671H-55L-108 345L-59 297Z',10)
 path('#ffb467','M-39 68Q-34 -22 20 -7L44 73L32 223L163 275L4 264L-24 469L-55 309Z')
 rect('#ffe09e',-24,14,58,73,20);g.restore()
}

function sedan(x,y,s,open=false){
 move(x,y,s,-.13)
 dot('#0d1326a1',-12,48,196,335)
 path('#2e4458','M-163 204L-154 -244 -86 -296 118 -272 159 -183 138 269 82 313 -118 297Z',10)
 path('#65888a','M-149 184L-141 -233 -94 -277 94 -261 145 -186 129 197 80 244 -109 230Z')
 path(navy,'M-128 -112L-97 -192 83 -187 128 -95 112 136 74 185 -95 166 -136 96Z',6)
 path('#ed9957','M-116 -124L-93 -180 72 -172 103 -112Z')
 path('#375b72','M-110 -89L95 -81 94 77 -111 62Z',6)
 path('#92c6c1','M-103 -84L90 -76 32 -50 -100 26Z')
 path('#a9d6c8','M-149 -159L-118 -241 -30 -254 -95 -232Z')
 for(const u of [-102,98]){rect('#842f33',u-33,220,63,28,9,5);rect(open?warm:red,u-28,222,53,13)}
 if(open){
  path('#344863','M-145 -99 L-332 44 -342 158 -155 24Z',8)
  path('#192135','M-158 -73L-310 41 -313 123 -151 7Z')
  line(warm,7,-143,-100,-330,45,-335,138)
  glow(-100,230,177,'#ff761ec9')
 }
 g.restore()
}
// T12 Day 1 traffic faces the viewer. Samples in the 1080-wide master
// (plate x minus 260), measured on lane dividers at y=1000 and y=1500.
function parked(lane,y,key,id,open=false){
 const edges=[[456,64],[579,310],[688,589],[818,900]]
 const at=([a,b])=>a+(b-a)*(y-1000)/500
 const l=edges[lane],r=edges[lane+1],x=(at(l)+at(r))/2
 const slope=(l[1]-l[0]+r[1]-r[0])/1000
 const s=(at(r)-at(l))*.695/150
 const {zoom:z,center:[cx,cy]}=meta.camera
 const u=540+(x+260-cx)*z,v=960+(y-cy)*z
 if(u+150*s*z<0||v-125*s*z>H||v+210*s*z<0||u-220*s*z>W)return
 function local(name){
  layer(name)
  g.setTransform(z*s,0,slope*z*s,z*s,u,v)
 }
 local('shadow_'+id)
 g.shadowColor='#0c1327';g.shadowBlur=9*s*z
 path('#0b172bba','M-57 -52L61 -49 99 58 76 104 -54 96 -69 65Z')
 dot('#080e1ee0',1,76,66,19)
 if(open){
  path('#10193099','M-57 35L-142 4 -135 23 -54 61Z')
  local('puddle')
  path('#59869399','M-137 127Q-121 113 -86 114L-66 110 17 112 43 117 73 119 60 124 89 128 83 135 45 138 26 147 -8 145 -39 153 -68 151 -89 162 -106 157 -91 144 -118 140 -109 134Z')
  line('#accdcc99',1,-138,127,-87,114,-12,113)
  local('indicator_reflection')
  glow(-48,132,40,'#ff842baa')
  for(let j=0;j<18;j++){
   const dx=12*Math.sin(j*4),h=116+2.3*j
   line(j%3?'#ffb143cd':'#ffef9ae0',j%3?1:2,-68+dx,h,-27+dx-j*.7,h)
  }
 }
 local('vehicle_'+id)
 g.imageSmoothingQuality='high'
 g.filter='saturate(72%) brightness(82%)'
 g.drawImage(bank[key],-75,-96,150,192)
 g.filter='none'
 if(key!=='car3')rect('#182338',-10,54,20,13,3)
 g.globalCompositeOperation='source-atop'
 rect(grad(-96,96,'#ffae6444','#28547633','#161d3755'),-76,-96,152,192)
 if(open){
  local('door_open')
  path('#162134','M-60 -11L-71 -23 -144 -62 -154 -20 -67 27Z',3)
  path('#546f7b','M-70 -17L-140 -54 -146 -31 -71 6Z')
  path('#f7b87c77','M-138 -52L-112 -38 -141 -36Z')
  path('#753140','M-70 9L-149 -29 -150 -20 -68 24Z')
  line('#f6a166',2,-64,-14,-143,-60,-152,-21)
  line('#ddb5a2',2,-138,-19,-127,-14)
  local('indicator')
  glow(-52,45,36,'#ff8a1aeb')
  path('#ffda75','M-61 37L-46 48 -44 54 -59 49Z')
 }
}
function street(i){
 const shots=[[1,800,960],[3.55,725,1378],[2.53,937,790],[1,800,960],[1.34,800,1190],[1.45,743,1217]]
 const [z,cx,cy]=shots[i-1],near=room(z,cx,cy)
 if(i<=3){
  layer('day7_grade');rect(grad(0,H,'#222b4777','#244b6066','#0c192899'),0,0,W,H)
  parked(0,993,'car3','taxi')
  parked(2,1108,'car1','white')
  parked(1,1350,'car2','maroon',true)
  if(i===1){
   person('Z01',713,1243,.49,'zWalkDrag','infected',true)
   cast.Z02='04/Z04';person('Z02',276,1422,.62,'zWalkLurch','infected',false,.68)
   stamp('เรื่องสมมติ','EP001   ขบวนที่พาเชื้อไปด้วย',330)
  }
  if(i===2)stamp('วันที่ 7','กรุงเทพมหานคร')
  if(i===3){
   // Use the painted crossing in the distance, without adding road markings.
   layer('window')
   path(ink,'M579 0H1080V1920H579Z')
   rect(grad(210,1380,'#5a4856','#f9af5e','#ffdb94','#854442'),635,189,445,1160)
   path('#f4c07b66','M640 303L1080 193 1080 467 640 522Z')
   for(let k=0;k<9;k++)line('#38284170',5,633,244+k*28,1080,207+k*28)
   person('passenger',896,713,2.45,'guard','fear',true)
   layer('curtain')
   for(let j=0;j<5;j++){
    const x=621+j*38
    path(j%2?'#223552':'#405671',`M${x} 175h55q-68 590 -12 1157h-78Z`)
    line('#f8bb7966',4,x+49,186,x+10,688,x+17,1325)
   }
   layer('sill')
   rect('#283750',579,0,58,1395);rect('#c69574',628,185,7,1124)
   rect(navy,1046,0,34,1360);rect(ink,519,1304,561,101)
   line(warm,10,528,1308,1080,1308)
   rect('#22314a',579,1405,501,515)
   for(let j=0;j<6;j++)rect(navy,579,1414+j*97,501,9)
  }
 }else{
  plate('T12','traffic_mixed',z,cx,cy)
  layer('morning');rect(grad(0,H,'#bafaea33','#fff8b00d','#ff89420c'),0,0,W,H)
  if(i===4){
   crowd([[749,1059,.24],[767,1107,.31],[789,1141,.34],[813,1197,.4],[844,1255,.44]])
   stamp('วันที่ 1','ศุกร์  •  07:00 น.')
  }
  if(i===5){
   person('WIN',446,813,3.15,'guard','worry',false,.4,{0:[634,1252,779,1495]})
   layer('vest')
   path('#f36724','M243 973L387 943 366 1184 484 1234 468 1540 183 1526Z',10)
   line('#fce99f',30,196,1398,470,1392)
   txt('39',285,1306,93)
   layer('helmet');path(ink,'M222 863Q155 498 488 525Q640 539 657 705L417 748 375 903Z',10)
   path('#497b8d','M235 793Q211 511 508 550L572 597 418 624 366 804Z')
   line(warm,17,225,720,417,676,671,679)
   layer('mirror');line(ink,23,691,1560,875,1180);dot(ink,874,1159,130,79);dot('#a7c9b5',874,1159,112,62)
   line(cream,10,841,1177,899,1132)
   layer('scooter')
   path('#13646d','M64 1756L226 1574 492 1527 751 1434 1008 1710 1044 1940H0Z',17)
   path('#4babaa','M115 1753L413 1613 795 1522 948 1703 589 1587Z')
   rect(ink,512,1492,407,59,18,10);rect(blue,708,1422,247,110,35,12)
   dot(cream,847,1471,68,29);line(red,9,843,1484,896,1448)
  }
  if(i===6){
   layer('ambulance_shadow');dot('#17283b88',225,1118,88,17)
   layer('ambulance');g.drawImage(bank.ambulance,133,818,184,300)
   layer('beacon');glow(246,887,40,'#ff442388');glow(200,887,40,'#4df9ff77')
   // Clear strip of asphalt between the grey car and the bus.
   layer('pedestrian_shadows')
   const ground=g
   crowd([[818,864,.32,true],[886,881,.34,true],[959,914,.31,true]])
   for(const id of ['P7_1','P7_2','P7_3']){
    const {x,y}=meta.actors[id]
    ground.fillStyle='#14203988'
    ground.beginPath()
    ground.ellipse(x+5,y,24,5,0,0,Math.PI*2)
    ground.fill()
   }
  }
 }
 near()
}
function outside(i){
 const near=room(i===37?1.68:1.21,710,i===37?1198:1110)
 crowd([[454,927,.63],[582,934,.72],[742,960,.82],[802,955,1.1],[967,988,1.29]])
 if(i===32)person('AIDE',739,805,2.12,'guard','worry',true,.4,{0:[589,1038,498,965]})
 if(i===36)person('passenger',729,914,2.18,'walk','worry',true)
 const arms=i===32?{1:[612,1054,563,848],0:[524,1120,648,1049]}:i===36?{1:[554,1270,489,1325],0:[593,1232,738,1093]}:{0:[494,1173,765,1029],1:[762,1267,605,1112]}
 person('G01',i===37?433:399,i===37?595:735,i===37?3.93:2.72,'idleBreath','worry',false,.43,arms)
 band('G01','forearm')
 if(i!==37)handheld('G01','phone',1)
 near()
 if(i!==32)person('BYSTANDER',i===37?1012:88,637,4.13,'walk','worry',true,.14)
}
function sardine(){
 const near=room(1.65,820,852)
 crowd([[300,749,2.11],[886,774,2.29],[679,777,2.33]],true)
 person('TON',442,666,4.43,'guard','strain');near()
 layer('glass');path('#a7ffe838','M130 0H345L0 932V492Z M913 0H1010L405 1230H327Z')
 layer('tin');move(541,1308,1,-.08)
 rect(navy,-484,-277,968,564,127,14);rect('#f9b955',-480,-281,958,516,120,10)
 rect('#ecdfb2',-464,-269,925,469,110,6);rect('#194457',-437,-244,870,419,88,12)
 for(let j=0;j<18;j++)dot('#5da7a8',366*Math.sin(6*j),179*Math.cos(2*j)-30,6+j%7)
 g.restore()
 layer('sardine');move(528,1251,1,-.13)
 path('#6cb9b7','M182 -6Q298 -72 359 -139L349 -31 393 70 220 32Z',10)
 path('#66aaad','M-229 -54Q-272 -114 -202 -150L-140 -64 48 -151 82 -32Z',10)
 path('#b4ecce','M-314 17Q-226 -178 -24 -82L251 -6Q-111 214 -314 17Z',11)
 path('#479597','M-291 -8Q-184 -162 0 -64L227 -6Q-33 -37 -291 -8Z')
 line(ink,7,-257,13,-228,19,-212,5)
 path(ink,'M-312 22Q-287 34 -261 29Q-275 64 -312 22')
 for(let j=0;j<6;j++)line('#478d8c',5,-85+35*j,4,-72+35*j,22,-53+35*j,1)
 path('#7fc9b3','M-64 58L101 -94 230 2 168 31 101 -25 -20 87Z',8)
 path('#8bd1bd','M14 49L155 -144 225 -127 188 -108 74 61Z',8)
 g.restore()
}

function monitor(x,y,s){
 move(x,y,s);rect(ink,-157,-169,314,183,10);rect('#213450',-144,-156,288,155)
 line('#54758a',10,-87,-145,-139,-97);rect(blue,-20,11,40,41);rect(ink,-78,49,156,9)
 dot(mint,132,6,4);g.restore()
}
function office(){
 layer('office');sky()
 rect('#23596e42',0,0,W,H)
 for(let x=0;x<1200;x+=274){rect(ink,x,80,24,1100);rect('#566778',x+3,93,6,1100)}
 rect(navy,0,48,W,178);rect(ink,0,1091,W,829)
 for(let y=213;y<430;y+=22){rect('#2e4156',0,y,W,13);rect('#ffc881',0,y,850,2)}
 rect(blue,0,837,W,38);rect(ink,0,1071,W,67)
 layer('desk_rear')
 rect('#326069',0,1041,W,97);rect('#ec9355',0,1032,W,12)
 for(let x=58;x<1160;x+=366)monitor(x,994,.94)
 layer('news')
 rect(ink,329,225,699,304,7,12);rect(blue,346,242,664,265)
 rect(red,347,250,221,74);txt('ข่าวด่วน',457,306,45)
 for(let j=0;j<7;j++)rect('#52898b',662+44*j,293-32*Math.sin(j),32,53)
 txt('พบผู้มีอาการผิดปกติ',674,428,58,cream,612)
 for(let j=0;j<5;j++)rect(mint,378+j*124,467,88,6)
}
function home(){
 layer('home')
 rect(grad(0,H,'#192439','#8c5151','#f4ae57'),0,0,W,H)
 rect(ink,62,168,575,936);rect('#324760',84,191,530,889)
 for(let j=0;j<10;j++){
  let h=240+161*Math.sin(j*9)
  rect(navy,84+52*j,1050-h,53,h+31)
  for(let k=0;k<4;k++)rect(k%2?warm:blue,90+52*j,1060-h+35*k,23,14)
 }
 rect(ink,324,188,32,916);rect(ink,84,614,537,25)
 path('#543049','M0 116H275L144 770 204 1160H0Z');path('#8c4052','M57 125H229L101 785Z')
 line(ink,9,816,0,816,357)
 path(warm,'M768 310H864L987 526H640Z',11)
 dot(cream,814,522,167,33);glow(802,549,465,'#ffb637a5')
 layer('plant')
 for(let k=0;k<8;k++){move(911,1241,1,k*.31-1.2);path('#196a65','M0 0Q-100 -220 0 -378Q70 -180 0 0Z',6);line(mint,3,0,0,0,-254);g.restore()}
 rect('#e38351',810,1223,226,265,16,7)
}
function chatShell(i){
 layer('phone_case')
 rect(ink,125,274,830,1319,89,14);rect('#658394',144,290,791,1285,74)
 rect('#192a46',159,305,762,1257,65);rect(ink,427,326,222,24,16)
 rect('#1f4e61',167,383,746,152,16)
 rect(cream,455,1518,159,9,8)
 layer('chat')
 const title=i===33?'เพื่อนสนิท':i===35?'หมู่บ้านของเรา':'หัวหน้า'
 dot(mint,257,453,48);dot(blue,257,444,16);dot(blue,257,479,29,15)
 txt(title,334,477,61,cream,519,'left')
 if(i===33){
  rect('#325777',289,550,502,832,22)
  layer('POV_reaction')
  // Preserve the source aspect and stop the crop before the second face.
  g.drawImage(bank.pov,0,243,504,896,315,566,450,800)
  layer('POV_pole')
  g.drawImage(bank.pov,880,243,88,896,686,566,79,800)
  layer('POV_shoulder')
  g.clip(new Path2D('M546 1366Q552 1185 636 1136L765 1096V1366Z'))
  g.drawImage(bank.pov,580,1200,460,570,546,1096,219,270)
  for(const id of ['guides','focus','record']){
   layer('camera_ui_'+id)
   g.drawImage(bank['ui_'+id],315,566,450,800)
  }
  layer('play')
  dot('#0e162bdb',540,1233,51);path(cream,'M526 1203L573 1233 526 1263Z')
  layer('share');rect(mint,402,1391,465,90,42);txt('ส่งต่อ',637,1453,48,ink)
 }else if(i===35){
  txt('ผู้ดูแลกลุ่ม',435,631,45,mint)
  rect('#38667c',210,694,654,192,28)
  txt('คลิปจากครอบครัว',536,805,55)
  rect(mint,337,993,478,149,71);txt('ส่ง',576,1092,70,ink)
 }else{
  rect('#e5ebd5',205,616,654,238,29)
  txt('ฝากแก้งานนิดนึงนะ',530,730,57,ink,579)
  for(let k of [-1,1]){move(529,808,k===1?1:1);g.scale(k,1);path(warm,'M0 -48Q-14 -72 -24 -13L-42 0 -22 24 -2 6Z',4);path(blue,'M-58 4L-39 -8 -12 23 -32 34Z');g.restore()}
  if(i===9){rect(mint,508,931,335,147,24);txt('ได้ครับ',679,1025,61,ink)}
  rect(blue,197,1260,685,141,60)
  txt('ข้อความ',357,1349,41,'#c1ceca')
  dot(mint,802,1330,51);path(ink,'M779 1303L838 1329 779 1356 788 1331Z')
 }
}
function interior(i){
 if(i<10)office();else if(i===33){layer('city');sky();rect('#0a1529aa',0,0,W,H)}
 else home()
 if(i===7||i===9){
  crowd([[117,850,1.28],[940,850,1.22]])
  person('TON',462,858,2.37,i===9?'guard':'idleBreath',i===9?'happy':'worry')
  if(i===9)handheld('TON')
  layer('worktop');rect('#b96d45',0,1406,W,514);rect('#fab364',0,1407,W,14)
  monitor(947,1349,1.46)
  rect(cream,732,1459,133,168,18,8);rect(red,740,1497,120,48)
  if(i===7){
   layer('briefcase');rect(ink,114,1266,508,395,43);rect('#366373',134,1288,465,300,25)
   rect('#597a81',150,1303,427,111,16);rect(ink,290,1163,164,143,23,12)
   rect('#a35b40',309,1190,124,74,12);rect(warm,323,1385,68,68,11,6)
  }else{
   layer('reply');rect(mint,547,598,414,129,38,6)
   path(mint,'M612 709L579 770 693 700Z');txt('ได้ครับ',762,688,68,ink)
  }
 }else if(i===34){
  person('JIM',465,768,2.92,'guard','worry',false,.38,{0:[622,1102,702,1200]})
  layer('dining');rect('#7c3f3c',0,1326,W,625);rect(warm,0,1326,W,12)
  for(let j=0;j<9;j++)line('#532944',5,0,1400+j*71,W,1400+j*71)
  dot(ink,341,1517,311,149);dot('#99dacf',341,1500,301,134);dot(cream,343,1487,223,98)
  for(let j=0;j<12;j++)dot(j%2?red:'#4b8347',335+123*Math.cos(j*11),1492+39*Math.sin(j*23),32,19)
  layer('spoon');line(ink,32,627,1678,850,1437);line('#b3cdcb',21,627,1678,850,1437);dot(cream,854,1435,47,68)
  layer('glasses');for(let x of [684,851]){dot(ink,x,1223,77,60);dot('#69979c',x,1223,66,49);line(cream,7,x-36,1234,x+7,1193)}
  line(ink,14,747,1213,780,1213)
  layer('forward');rect(ink,93,274,889,153,21);txt('ออฟฟิศ    →    ครอบครัว',532,373,59)
 }else{
  chatShell(i)
  if(i===35){
   layer('lens');rect(ink,122,164,840,145,50)
   for(let x of [340,741]){dot(ink,x,188,186,108);dot('#52818a',x,189,169,92);glow(x,196,109,'#5ef1e498');txt('ส่ง',x,213,54,mint)}
   finger(654,1098,1.24)
  }else if(i===8)finger(763,1428,1.3)
 }
}
function endCard(){
 layer('black');rect('#050a10',0,0,W,H)
 layer('EP002');txt('EP002',540,836,56,mint);txt('แชร์ก่อน วิ่งทีหลัง',540,988,84)
}
