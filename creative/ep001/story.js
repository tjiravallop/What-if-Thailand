// Shared locations, characters and props for the two recordings.
function radio(t){
 p(ink,'M-45 -73H-39V-181H-27V-74H-13V-87H7V-74H24V-92H41V-68L48 -64V75H-46Z')
 b('#344457',-39,-64,79,131);b('#121623',-32,-38,65,92)
 b('#91a99c',-32,-53,21,7);b(fire,20,-54,12,8)
 for(let j=0;j<8;j++)b('#485369',-25,-28+6*j,51,2.7)
 b('#afa887',-24,29,47,15);txt('04',0,41,14,ink)
 p('#ff3e91','M-47 -124L-20 -120 -23 -91 -46 -96Z M-46 -108L-1 -101 -15 -94 -43 -102Z')
 line('#ffb7d2',4,-45,-118,-23,-111)
 glow(26,-50,26,24,sin(t*12)>0?'#ff462bc2':'#ff462b26')
}
function palm(){
 p(ink,'M-31 160L-28 61 -59 -10 -76 -35 -67 -45 -55 -42 -31 -15 -44 -88 -32 -96 -23 -91 -11 -37 -11 -109 1 -115 11 -109 11 -40 24 -102 37 -104 44 -94 33 -25 56 -71 70 -72 75 -59 52 2 34 64 42 150Z')
 p('#ed8a3b','M-26 156L-23 60 -55 -10 -70 -34 -64 -40 -54 -36 -24 -2 -38 -86 -31 -90 -27 -88 -11 -26 -6 -24 -6 -104 2 -109 6 -105 6 -28 13 -28 29 -97 36 -97 39 -94 26 -17 33 -16 60 -66 67 -66 69 -60 46 2 29 64 36 145Z')
 p('#a43f20','M-26 155L-22 60 -53 -7 -22 14 -26 -7 9 27 -9 22 11 54 33 27 15 69 4 132Z M-13 -5L26 -16 8 -6Z')
 p('#ffcc6c','M15 16L34 -3 23 27Z M30 -40L35 -93 29 -79Z')
}
function interior(t){
 b(grad(0,0,0,960,'#0c1927','#466575','#112734'),-500,-400,1600,1800)
 for(let j=0;j<4;j++){
  let x=(t*440)%1000-1000+j*1000
  c.drawImage(bg,0,0,1942,240,x,218,1000,310)
 }
 b('#05203974',-500,218,1620,310)
 for(let y of [175,202,522,539])b(ink,-520,y,1600,11)
 b(paper,-420,95,1600,18);glow(263,107,544,125,'#f9c36368')
 for(let j=-2;j<8;j++){
  enter(j*135+40,120,.14*sin(2*t+j*.25))
  b(ink,-7,0,14,102)
  line(ink,21,0,95,-33,145,33,145,0,95)
  line('#ffc060',11,0,95,-33,145,33,145,0,95);exit()
 }
 for(let j=0;j<6;j++)person(j,104*j-28,774,1.18,j%2?1:-1,t*.19,0,0,0)
 b('#03152b9e',-320,150,1380,830)
}
function knock(t){
 let hit=Math.pow(Math.max(0,sin((t-37.1)*9)),5),open=e(t,42,43.61)
 zoom(270,440,1.08+.03*sin(3*t),.015*sin(t*6))
 interior(t)
 enter(-540*e(t,41.55,42.7),0)
 enter(149+18*sin(t*6),416+6*cos(6*t),.1*sin(6*t),1.14)
 p(ink,'M-103 432L-94 140 -26 75 54 75 136 138 107 500Z')
 p('#ed4d18','M-94 420L-84 145 -21 89 37 81 124 146 73 430Z')
 p('#82251e','M-70 150L55 328 38 236 76 361 -42 347Z')
 portrait((t-37)%2.5,.27,1,.5+.48*sin(17*t));exit()
 enter(341+11*sin(5*t),388-14*hit,-.12+.1*sin(4*t),1.16+hit*.23)
 line(ink,83,3,100,18,262,-52,254)
 line('#e3772d',65,3,100,18,262,-52,254)
 palm();exit();exit()
 for(let d of [-1,1]){
  enter(270+264*d*open,0,0,d,1)
  b('#12355645',0,-60,331,1100)
  p('#b9fcff29','M12 192H84L12 454Z M72 656L222 162H279L135 656Z')
  b('#adb2a1',0,0,390,171);b('#191c28',0,142,402,25)
  b('#c6ae8b',0,654,353,275);b('#12212e',0,648,386,17)
  b('#ab301c',0,727,400,94)
  b(ink,0,-40,10,1050);b('#b8b595',10,0,7,970);b(ink,17,147,5,519)
  exit()
 }
 if(hit>.18&&t<42)for(let j=0;j<9;j++){
  enter(341,362,j*.63)
  p('#fff4cc',`M0 142l5 7 -4 ${hit*72}Z`);exit()
 }
 if(open>0){
  enter(270,723,0,1.41*open)
  guardAtDoor(t)
  exit()
 }
 exit()
}
function guardAtDoor(t){
 const m=pose(5+.46*e(t,42,44),true)
 enter(-m.x,-m.y);actor(m);exit()
}
function chase(s){
 enter();paint(s*24);exit()
}
function station(t){
 if(t<31){
  enter(270,133)
  let move=-920*(1-e(t,26.7,30.8))
  for(let j=-1;j<=1;j++)c.drawImage(bg,-992+j*1984+move,-94,1985,827)
  b(ink,-320,-160,640,176);b(sea,-320,14,640,3)
  b(ink,-148,22,296,63);b('#ed5625',-145,25,9,57);txt('อโศก  /  ASOK',0,66,33)
  exit()
  for(let j=0;j<5;j++){
   const shift=12*e(t,27.3,30.8)
   if(j===1||j===3){
    const guest=j===1?'09A':'10A'
    const x=j===1?106:422,dir=j===1?1:-1
    // Keep their camera and umbrella attached, and pivot about planted soles.
    enter(x,846,dir*.024*sin(t*2+j),dir*.63,.63)
    c.translate(-looks[parseInt(guest)-1].cx,-997);stampLook(guest);exit()
   }else person(j+1,140*j-23+(j===4?-shift:shift),884,1.78,j<2?1:-1,t*.28,0,0,.08)
  }
  weather(t,true)
 }else if(t<37){
  let m=t<34?1.1+(t-31)*.73:3.24+(t-34)*.57
  chase(m)
  for(let j=0;j<3;j++)person(j+2,(-280+122*j)+208*e(t,31,34)-160*e(t,34.4,36),873+j*22,1.6,1,t,0,0,.46)
 }else if(t<44)knock(t)
 else if(t<47)chase(5+(t-44)*.965)
 else if(t<54){
  zoom(270,431,1+.11*e(t,47,53))
  c.drawImage(asok,0,-250,540,1120)
  b('#06172cb0',-50,-20,700,1120);b('#12384882',-50,521,700,451)
  for(let i=0;i<52;i++)b(i%4?'#8ececc54':'#ffc46b73',250+291*sin(17*i)+7*sin(i+t*4),527+i*8,20+16*sin(i),2)
  let d=clamp((t-48.39)/.92),up=e(t,52.2,54),j=Math.max(0,t-49.31)
  let y=327+192*d*d-52*Math.abs(sin(j*12))*Math.exp(-j*4)-186*up
  if(t<50.32){
   let x=35-380*e(t,48.42,50.27)
   enter(x,-116)
   let m=pose(7.2+.4*e(t,47,50),true)
   enter(169,836,0,1.72);c.translate(-m.x,-m.y);actor(m);exit();exit()
  }
  glow(271,579,139,16,'#020a1ef3')
  enter(204+73*d,y,-.13+1.7*d+.27*sin(j*12)*Math.exp(-j*3)-1.13*up,.5+.65*d)
  radio(t);exit()
  if(t>50){
   let h=e(t,50,52.29)
   bust('03A',517-70*h,169+85*h-100*up,.96,-1,-.38*h+.29*up)
   let x=609-306*h
   line(ink,71,503,361-94*up,x,y-24);line('#bd602d',56,503,361-94*up,x,y-24)
   for(let i=0;i<4;i++)box(x-42+18*i,y-38,21,58-i*3,9,'#ffb051')
  }
  weather(t,true);exit()
 }else if(t<57){
  let snap=e(t,55.07,55.42)
  zoom(270,440,1.12+.13*snap,.05*sin(41*t)*Math.exp(-8*Math.abs(t-55.42)))
  interior(t)
  enter(40+66*snap,440+55*snap,.21+.25*snap,7.25)
  p(ink,'M-80 80V12L-6 -8 8 -15 31 53 24 90Z');infectedHead(0,.97);exit()
  line(ink,96,670,570,262-134*snap,438+45*snap);line('#dd743a',76,670,570,262-134*snap,438+45*snap)
  enter(242-134*snap,406+45*snap,.18,1.21);radio(t);exit()
  for(let i=0;i<4;i++)box(230-134*snap,396+20*i+45*snap,82,19,9,'#fcaf5f')
  if(snap>.76){
   for(let j=0;j<19;j++){enter(249,447,j*.35);p(j%2?cream:fire,'M0 127L12 247 0 528Z');exit()}
   if(t<55.52)b('#ffedc4bb',-240,-200,1000,1460)
  }
  exit()
 }else if(t<65)chase(7.98+(t-57)*.872)
}
function stairs(t){
 city(t)
 b('#03081975',0,0,540,960)
 const y=x=>316+x*.72
 for(let j=-1;j<15;j++){
  let x=j*42
  b(ink,x,y(x),43,720);b('#637778',x,y(x),42,7);b('#de9e47',x,y(x)+8,43,3)
  b('#324453',x,y(x)+21,43,5)
 }
 line(ink,19,-50,142,640,639)
 for(let j=0;j<5;j++)line(ink,10,j*129,182+j*93,j*129,333+j*93)
 for(let id=0;id<6;id++){
  let x=((t-65)*150+id*158)%948-220
  person(id,x,y(x)-9,.92,1,t+id,1,0,.67,.72)
 }
 for(let id=0;id<3;id++){
  let x=740+id*144-94*(t-69)
  person(id+2,x,y(x)+100,1.22,-1,t,0,0,.49,-.72)
 }
 for(let id=0;id<5;id++){
  let x=((t-65)*221+id*214)%1070-170
  person(id+3,x,y(x)+166,1.27,1,t,1,0,.69,.72)
 }
 line(ink,23,-15,326,590,761);line('#f0bc7a',5,-15,315,590,750)
 weather(t,true)
}
function panic(t){
 if(t<68){
  chase(11.54+(t-65))
  for(let j=0;j<8;j++)person(j,((t-65)*205+j*141)%1010-250,968+j%2*61,1.75+j%2*.72,1,t,1)
 }else if(t<76){
  if(t<72)zoom(201,360,1.34-.08*(t-68))
  else zoom(338,557,1.37-.08*(t-72))
  stairs(t);exit()
 }else if(t<80){
  chase(5+(t-76)*.708)
  for(let j=0;j<3;j++)person(j,((t-76)*380+j*217)%915-190,1081,2.15,1,t,1)
 }else{
  zoom(285,598,1.16+.05*(t-80))
  stairs(75+.4*(t-80));b('#030a22aa',-150,-200,920,1440)
  let f=e(t,80.45,81.25)
  person(1,90-51*f,619,1.08,1,Math.min(81.25,t),1,f*1.46)
  for(let j=0;j<2;j++)person(j+3,((t-80)*487+j*256)%1700-170,995,2.24,1,t,1)
  exit()
 }
}
function story(t){
 if(t<65)station(t)
 else if(t<84)panic(t)
 else news(t)
}
function feed(t){
 let u=t-84
 city(t);b('#031023bb',0,0,540,960)
 enter(263,467+370*(1-e(u,0,.42))-203*e(u,3,4),.04*sin(u*1.8)-.09*(1-e(u,0,1)),.93+.11*e(u,2,4))
 box(-230,-383,460,830,45,'#819fa6');box(-226,-379,452,822,43,ink)
 box(-212,-363,424,800,33,'#efebd8');box(-52,-352,104,18,14,ink)
 disk(-164,-290,27,'#227479');txt('!',-164,-280,26,paper)
 txt('ชาวอโศก',-121,-291,23,ink,'left');txt('เมื่อสักครู่  •  คลิปจากชานชาลา',-121,-267,15,'#40626e','left')
 txt('เกิดอะไรขึ้นที่อโศก?',-184,-222,27,ink,'left')
 enter();crop(-212,-202,424,318)
 enter(-160,-284,0,.51);stairs(69+u*.84);exit()
 enter(-215,-319,0,.61)
 for(let j=0;j<5;j++)person(j,((u*270+j*174)%870)-132,706,1.64,1,t,1)
 exit()
 b('#03141ed4',-197,-188,112,36);disk(-178,-170,7,fire);txt('18:02',-136,-162,20)
 exit()
 for(let j=0;j<3;j++){disk(-180+j*24,148,15,[fire,'#1da9a2','#30384e'][j]);txt(['!','+','↗'][j],-180+j*24,154,16,paper)}
 txt('แชร์ '+Math.floor(12+u*u*8.7).toLocaleString('en-US')+' ครั้ง',183,157,21,'#275060','right')
 line('#c5c4b7',2,-187,177,187,177)
 if(u>3.4){
  enter(0,240+32*(1-e(u,3.4,3.72)),0,.98+.035*sin(6*u))
  box(-191,-47,382,128,14,'#102633')
  txt('เลี่ยงอโศก  E4',0,3,25,paper);txt('ลงที่  E5  พร้อมพงษ์',0,53,31,'#ffbb57');exit()
 }
 exit()
 for(let j=0;j<18;j++){
  let q=(t-89.5-j*.21)
  if(q<0||q>2.5)continue
  enter(269+(j%2?1:-1)*(158+35*sin(j+q*3)),670-q*241,.1*sin(q*9),.8+.44*sin(q))
  disk(0,0,31,j%2?fire:'#20b6af')
  p(paper,'M-18 14Q-15 -9 2 -9V-21L21 -3 2 12V3Q-8 3 -18 14Z');exit()
 }
}
function recording(t){
 let u=t-95
 let reach=e(u,5.9,7.34),pan=e(u,10.95,14.02)
 let k=1+.54*e(u,2.58,3.52)-.44*e(u,5.92,6.9)
 zoom(263+88*e(u,2.58,3.52)-47*reach+3*sin(t*7),425+97*e(u,2.58,3.52)-149*reach-213*pan,k,-.036+.027*sin(t*2))
 interior(t)
 // An off-duty doctor is visible among the passengers in the earlier recording.
 bust('06B',468+4*sin(t*3),354+4*cos(t*5),.75,-1,.03*sin(t*4))
 b('#0716245e',0,200,750,950)
 b(ink,559,90,22,910)
 b('#92b9ad',562,90,5,910)
 b(ink,-40,41,640,159);b('#304350',-40,50,640,143);b('#101925',37,65,466,115)
 txt('สถานีต่อไป   /   NEXT STATION',269,101,19,sea)
 if(u>14.8){txt('บางจาก',211,156,45,'#ffcc5d');txt('E10',395,153,39,cream)}
 else for(let j=0;j<7;j++)b('#fbb14b',115+j*48+18*sin(3*u),134,22,4)
 enter(196+11*sin(t*4),473+5*sin(5*t),-.09+.025*sin(5*t))
 bust('05A',-30,-100,1.67,1,.03*sin(3*u))
 let hand=123-146*reach
 line(ink,110,136,99,245,238,184,hand)
 line('#c88641',86,136,99,245,238,184,hand)
 line('#ead59b',80,129,93,197,177)
 enter(169,hand,-.16+.1*sin(t*4),1.14);radio(t)
 for(let j=0;j<4;j++)box(11,18*j-9,61-j*3,17,6,'#ef9850');exit()
 exit();exit()
 b('#041022cc',38,135,236,46);disk(58,158,7,fire);txt('คลิปก่อนถึงอโศก',77,166,22,paper,'left')
 if(u<11)for(let j=0;j<34;j++)b(sea,62+j*12,599,6,-(6+28*Math.abs(sin(t*10+j)*sin(j*3+t))))
 for(let j=0;j<240;j++)b('#08162927',0,j*4,540,1)
}
function route(t){
 let stops=['บางจาก','อ่อนนุช','พระโขนง','เอกมัย','ทองหล่อ','พร้อมพงษ์','อโศก']
 let times=[116.05,116.79,117.42,118.89,119.35,120.66]
 let at=times.filter(v=>t>=v).length
 c.drawImage(asok,0,0,540,960)
 b('#051522d9',0,0,540,960)
 for(let j=-5;j<10;j++){
  let x=(t*6)%46
  line('#6eb4c017',2,j*73+x,0,j*73+x-204,960)
  line('#6eb4c017',2,0,j*83,540,j*83+119)
 }
 txt('สายสุขุมวิท',52,155,33,paper,'left')
 txt('มุ่งหน้า คูคต',468,151,20,sea,'right')
 line('#374554',9,128,206,128,595)
 let q=0
 for(let i=0;i<6;i++)q+=e(t,times[i]-.17,times[i]+.17)
 line(sea,9,128,206,128,206+65*Math.max(0,q-1))
 for(let j=0;j<7;j++){
  let done=j<at,now=j===at-1,y=206+j*65
  if(now)b('#13827b62',44,y-29,426,60)
  txt('E'+(10-j),78,y+8,18,done?sea:'#a2afb5')
  disk(128,y,16,ink);disk(128,y,11,j==6?fire:done?sea:'#788998');disk(128,y,6,ink)
  if(now){glow(128,y,38,38,'#59fae67f');txt('0'+at,438,y+11,28,sea)}
  txt(stops[j],163,y+11,now?34:28,j===6?'#ff8258':done?cream:'#a9b9c2','left')
 }
 if(t>=121.74)txt('พบเหตุ',422,604,19,'#ff976a')
 if(t>=123){
  enter(258,399,0,.9+.1*e(t,123,123.45))
  c.globalAlpha=e(t,123,123.4)
  b('#091220ef',-230,-225,460,428)
  b(fire,-230,-225,460,8);txt('ก่อนถึงอโศก',0,-141,32,paper)
  txt(String(Math.min(6,Math.floor((t-123)*2.5))),0,73,243,'#ffae42')
  txt('สถานี',0,162,62,paper);exit()
 }
 weather(t,true)
}
function news(t){
 if(t<95)feed(t)
 else if(t<113)recording(t)
 else route(t)
}
