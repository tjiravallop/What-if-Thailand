function boarding(){
 for(let k of [-1,1]){
  ctx(k===1?0:1600,0,k,1)
  rect(ink,0,0,421,1920)
  rect(grad(0,0,395,0,'#14203a','#56727c','#b9ad91'),0,0,393,1920)
  rect('#13263b',-116,316,464,844)
  rect(fade(354,1133,ink,'#345770','#1a3c57'),0,342,322,791)
  p('#bbd4cc28',0,714,256,342,321,342,321,581,0,1042)
  p('#ffe59531',0,470,83,342,151,342,0,575)
  rect('#9c3123',0,1246,393,116);rect(gold,0,1246,393,12)
  rect('#ffdb89',388,0,8,1869)
  rect(ink,0,1766,398,12)
  for(let y of [241,1269,1704])el(ink,368,y,8,8)
  end()
 }
}
function doorway(layer){
 if(layer==='far'){
  skyline(1062,31);tiles(850,811)
  rect(fade(798,991,blue,night),0,799,1600,174)
  for(let x of [60,478,1160,1404])pillar(x,1081,85)
  railing(0,1062,1600,1062,197,197)
  roof(752,743,410)
  halo(1022,697,538,'#ff983f88')
  p('#ffc15356',824,1046,1053,1046,657,1920,236,1920)
  rect('#f7a229',0,1444,1600,55)
  for(let i=0;i<60;i++)for(let j=0;j<2;j++)el('#854826',i*30,1456+22*j,8,5)
  rect(ink,0,1566,1600,354)
  for(let i=0;i<9;i++)rect(i%2?steel:'#889696',0,1572+13*i,1600,9)
  rect(gold,0,1696,1600,12);rect(blue,0,1712,1600,208)
 }
 if(layer==='mid'){
  station(800,424,'E4','อโศก','ASOK',.98)
  rect(ink,0,0,1600,289);rect(steel,0,217,1600,59);rect(cream,0,261,1600,5)
  panel(485,59,632,107);txt('โปรดระวังช่องว่าง',800,130,51)
 }
 if(layer==='near')boarding()
}
function cars(x,y,n,s,r){
 ctx(x,y,s,s,r)
 for(let i=0;i<n;i++){
  let u=(i%3)*67,v=floor(i/3)*105+29*rnd(i+304)
  ctx(u,v,1,1,(rnd(i+31)-.5)*.07)
  rect(dark,-26,-48,56,95)
  rect([cream,'#55859c','#c96334',gold,'#a1bba8'][i%5],-24,-45,48,88)
  rect(night,-22,-27,44,17);rect(night,-21,19,42,12)
  for(let k of [-18,12]){rect(fire,k,38,9,6);rect(cream,k,-45,8,5)}
  end()
 }
 end()
}
function landing(layer){
 if(layer==='far'){
  skyline(554,26)
  rect(fade(448,1432,steel,blue,night),0,448,1600,1240)
  for(let k of [-1,1]){
   let x=k===1?1355:0
   for(let j=0;j<4;j++)tower(x+63*j,703+j*106,166,393+j*40,j)
  }
  // Road junction viewed down from the landing, with crossings and a median.
  ctx(880,862,1,.75,-.36)
  rect(steel,-1780,-712,3340,2500)
  rect('#373e51',-343,-700,686,1500)
  rect('#42465b',-1230,-202,2460,404)
  for(let m of [-1,1]){
   ctx(0,0,m,m)
   rect('#d7b57d',325,202,8,655);rect('#d7b57d',343,194,940,8)
   for(let x=392;x<1330;x+=78)rect(light,x,106,42,5)
   for(let i=0;i<19;i++)rect('#dbcca0',-280+i*31,244,17,86)
   for(let i=0;i<10;i++)rect('#dbcca0',405,-179+i*37,84,22)
   cars(-248,378,9,.88,0);cars(572,147,17,.76,-PI/2)
   cars(224,-78,3,.78,PI/2)
   rect(ink,-29,365,58,440)
   for(let i=0;i<4;i++)crown(-39,375+i*87,.55)
   end()
  }
  end()
  for(let i=0;i<10;i++)tower(118+i*181,197+105*sin(i*.67),141,186+i*12,i)
  for(let i=0;i<5;i++)tower(1372+83*i,516+i*117,118,370,i+36)
  for(let x of [32,252,1354,1448])crown(x,1024,1.33)
  ctx(0,283,1,1,.075)
  rect(ink,-51,0,1940,76);rect(steel,-51,0,1940,42);rect('#cfb989',-51,4,1940,7)
  for(let x of [298,1340])rect(night,x,53,66,302)
  end()
  // The stairs descend away from the viewer. All placement marks stay on the landing.
  for(let j=0;j<8;j++){
   let y=1052+j*42,w=174+j*39
   rect(ink,790-w,y,w*2,54);rect('#577483',790-w,y+3,w*2,32)
   rect('#e7bf78',790-w,y+32,2*w,5)
  }
  rect(fade(1380,1920,'#788782','#344f62',night),0,1380,1600,540)
  for(let x=45;x<1650;x+=233)l(night,5,x,1380,x+(x-800)*.44,1920)
  for(let y of [1433,1570,1752])rect(night,0,y,1600,5)
  rect(gold,0,1380,1600,39)
  for(let i=0;i<70;i++)el('#9d5024',i*25,1399,7,5)
 }
 if(layer==='mid'){
  for(let k of [-1,1])railing(790+k*453,1384,790+k*177,1052,311,156)
  railing(793,1380,793,1052,292,156)
  guide(1043,128,'แยกอโศก','ASOK',PI/2,.84)
  rect(ink,1056,0,11,133)
 }
 if(layer==='near'){
  for(let k of [-1,1])railing(800+k*749,1896,790+k*456,1383,541,304)
 }
}
// Train and elevated track recede to a common vanishing point. The viewer stays on the platform.
function track(v,h,train){
 ctx(v,h)
 function band(col,a,b,far=0.03){
  p(col,a[0]*1.56,a[1]*1.56,b[0]*1.56,b[1]*1.56,b[0]*far,b[1]*far,a[0]*far,a[1]*far)
 }
 band(ink,[-2220,965],[-365,965])
 band('#745045',[-2080,965],[-880,965])
 for(let i=1;i<44;i++){
  let t=1/(.4+i*.23)
  l(dark,23*t,-1980*t,962*t,-770*t,962*t)
 }
 for(let x of [-1780,-1284,-980,-819]){
  band(ink,[x-49,964],[x+47,964]);band(light,[x-11,964],[x+21,964])
 }
 band('#b7a889',[-401,969],[-359,969]);band('#df872a',[-319,971],[-256,971])
 band(cream,[-319,971],[-311,971])
 if(train){
  for(let j=10;j>=0;j--){
   let near=1/(.53+j*.84),far=1/(1.37+j*.84)
   function wall(color,y,H,f=0,F=1){
    let t=mix(far,near,f),u=mix(far,near,F)
    p(color,-616*t,y*t,-616*u,y*u,-616*u,H*u,-616*t,H*t)
   }
   wall(ink,-724,758);wall('#bdb29c',-704,695,.017,.985)
   wall(night,-532,257);wall('#9f3a35',283,405)
   wall('#265576',413,655);wall(cream,-676,-659)
   for(let k=0;k<3;k++){
    let a=.024+k*.328
    wall(dark,-487,195,a,a+.276)
    wall(fade(-430,300,'#173149','#547584','#18364e'),-445,158,a+.012,a+.257)
    wall('#ffe2a74d',-423,128,a+.03,a+.065)
   }
   if(j%2===1){
    wall(ink,-587,694,.14,.93)
    wall(steel,-573,657,.16,.91);wall(ink,-566,656,.526,.539)
    for(let k of [.188,.576]){
     wall(ink,-473,184,k,k+.287);wall(petrol,-449,151,k+.016,k+.268)
    }
    wall('#b74334',281,409,.16,.91)
   }
  }
 }
 end()
}
function steelArch(x,y,s){
 ctx(x,y,s)
 for(let k of [-1,1]){
  ctx(0,0,k,1)
  p(ink,884,830,884,-176,758,-406,509,-567,0,-661,0,-583,456,-503,714,-334,807,-138,807,830)
  l('#508190',28,848,816,848,-161,729,-371,484,-528,0,-620)
  l('#f4b062',7,804,-138,713,-325,455,-495,0,-573)
  end()
 }
 end()
}
function bangChak(layer){
 if(layer==='far'){
  skyline(872,40);tiles(974,769)
  p(ink,0,0,1600,0,1600,630,1080,698,0,196)
  for(let k=0;k<16;k++){
   let x=133*k-410
   p(k===6||k===7?'#6b98a0':blue,x,0,x+117,0,mix(x+117,974,.86),660,mix(x,974,.86),660)
  }
  for(let i=8;i>=0;i--)steelArch(974-246/(1+i*.55),769,1/(.73+i*.57))
  track(974,769,true)

  p('#ff9a4842',1111,793,1311,891,1593,1868,0,1476)
  halo(1075,701,346,'#ffc05f73')
 }
 if(layer==='mid'){
  station(751,177,'E10','บางจาก','BANG CHAK',1.15)
  guide(981,460,'คูคต','KHU KHOT',-PI/2,.84)
 }
 if(layer==='near')pillar(1364,1890,218)
}
function onNut(layer){
 if(layer==='far'){
  skyline(806,41);tiles(712,704)
  ctx(1600,0,-1,1);track(926,704,false);end()
  railing(-20,1010,563,936,273,182)
  roof(695,709,407)
  pillar(171,1173,138)
  // Stairs down across a dark well. Horizontal nosings narrow in the distance.
  p(ink,154,1168,765,1168,610,806,366,806)
  for(let i=0;i<8;i++){
   const w=119+i*21
   rect(steel,475-w,909+i*31,2*w,25)
   rect('#d2b585',475-w,927+i*31,2*w,5)
  }
  for(let k of [-1,1])railing(475+k*293,1162,475+k*123,808,310,151)
  l('#ffc764',13,204,1163,738,1163)
  p('#09182e85',133,1162,734,1162,419,1503,0,1438)

  halo(1216,479,460,'#ffa45154')
 }
 if(layer==='mid'){
  station(930,124,'E9','อ่อนนุช','ON NUT',.99)
  guide(692,372,'ทางออก','EXIT',PI*.75,.77)
  railing(85,1494,261,1163,346,210)
 }
 if(layer==='near'){
  p(night,0,0,572,0,302,773,0,1286);l(ink,81,539,-8,179,922)
  l('#8a9d97',13,569,0,199,930);l(gold,6,582,0,213,935)
  pillar(188,1978,195)
 }
}
function phraKhanong(layer){
 if(layer==='far'){
  skyline(850,24)
  tiles(890,818)
  track(890,819,false)
  p('#1a293e',0,699,875,803,0,891)
  l(gold,6,0,702,860,802)
  for(let i=1;i<12;i++){
   let k=1/(1+i*.45)
   l(ink,24*k,890-1530*k,819-195*k,890-1530*k,819-827*k)
  }
  p(night,0,204,890,788,0,535)
  l('#c48653',9,0,532,871,778)

  p(ink,1267,0,1600,0,1600,383,1006,748)
  p(steel,1388,0,1470,0,1042,719,1015,733)
  railing(1078,854,1686,1293,94,476)

  halo(563,468,455,'#ff8b565c')
 }
 if(layer==='mid')station(894,246,'E8','พระโขนง','PHRA KHANONG',.94)
 if(layer==='near')pillar(1383,2094,287)
}
function ekkamai(layer){
 if(layer==='far'){
  skyline(780,23);tiles(912,765)
  rect(ink,670,599,974,375)
  rect('#a36a48',676,645,943,236)
  rect(night,684,696,941,127)
  for(let k=0;k<11;k++){
   let x=701+k*87
   rect('#43808b',x,702,74,100);rect(cream,x+6,709,61,6)
   rect('#dcc495',x,828,18,138)
  }
  for(let i=0;i<3;i++){
   ctx(684+i*303,846)
   rect(ink,-4,-9,286,146)
   rect('#d4ccb2',0,0,271,119);rect('#107084',0,71,270,41)
   for(let k=0;k<6;k++)rect('#19324a',5+k*44,9,39,54)
   for(let k of [45,222])el(ink,k,119,22,22)
   end()
  }
  railing(711,1116,1720,1198,134,160)
  // Glazed shophouse entrance, on the sheltered side of the concourse.
  p(ink,0,73,684,503,684,1021,0,1402)
  for(let i=0;i<4;i++){
   let x=i*164,y=213+i*84,Y=1311-i*91
   p(fade(447,1207,'#f79537','#ffdf88','#914535'),x,y,x+140,y+74,x+140,Y-80,x,Y)
   p('#2c4555af',x,y+102,x+140,y+182,x+140,Y-142,x,Y-49)
   l('#ffc76d',6,x+12,y+102,x+12,Y-47)
   l(cream,11,x+23,y+49,x+122,y+102)
  }
  l(ink,27,0,741,648,765)
  p('#ffb5414a',0,1411,667,1034,1025,1716,0,1920)
  roof(930,757,224)
  halo(446,598,318,'#ff9c4047')
 }
 if(layer==='mid'){
  station(743,151,'E7','เอกมัย','EKKAMAI',1.04)
  guide(993,429,'ขนส่งเอกมัย','BUS TERMINAL',0,.83)
 }
 if(layer==='near')railing(1109,1450,1659,1883,466,689)
}
function thongLo(layer){
 if(layer==='far'){
  skyline(867,6);tiles(632,727)
  roof(625,728,472)
  for(let x of [138,691,1420])pillar(x,1010,137)
  for(let i=0;i<5;i++)gate(20+i*159,1082,.83,i!==2)
  // Descending stairs at the outer edge, leaving the dry level strip clear.
  p(ink,912,1190,1238,915,1600,915,1600,1190)
  for(let i=0;i<8;i++){
   let y=935+31*i
   rect(steel,1227-37*i,y,638,23);rect('#dcb669',1227-37*i,y,636,5)
  }
  railing(916,1189,1238,921,339,183)
  railing(916,1189,1599,1189,343,343)
  tactile(580,1112,380,1920,28,74)
  p('#ffac492f',904,1198,1458,1198,785,1920,343,1920)
  halo(1090,746,348,'#ff9b4868')
 }
 if(layer==='mid'){
  station(647,271,'E6','ทองหล่อ','THONG LO',.96)
  guide(1108,551,'ลงถนน','STREET',PI/4,.79)
 }
 if(layer==='near'){
  ctx(1267,0)
  rect(ink,150,0,90,1920)
  panel(-31,294,435,1176)
  rect(grad(0,0,376,0,blue,steel),-15,309,404,1145)
  p('#b3ffec19',-15,889,390,432,390,752,-15,1195)
  l('#b8fee659',13,-15,1240,379,818);end()
 }
}
