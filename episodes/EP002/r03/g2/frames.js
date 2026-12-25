// G2 layout keys only. Actor art is sampled by cast.py with EP001 wardrobe locks.
async function frame(n){
 const c=document.createElement('canvas');c.width=540;c.height=960
 const g=c.getContext('2d'),images={}
 const ink='#0b1c29',gold='#ffcb56',mint='#74e3c5',white='#fff6df'
 const names=['orange','grey','blue','nurse','rear','seat','shift','other','helper','cab','driver','run']
 const sources=Object.fromEntries(names.map(k=>[k,'cache/'+k+'.png']))
 for(let k of ['31','37','47','44'])sources['T'+k]='../../../../creative/environments/handoff/T'+k+'/far.png'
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
 function label(s,y=110){box(45,y-45,450,62,ink+'ec',12);text(s,y,28,gold)}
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
  if(k==='rear'){wrap(310,321,-.15,35);line(280,244,259,281,gold,12)}
  if(k==='orange')wrap(302,354,-.2,37)
  if(k==='grey')wrap(178,394,.56,34)
  if(k==='seat')wrap(346,426,-.82,36)
  g.restore()
 }
 function cab(eyes){
  plate('T31');box(0,0,540,960,'#15254066')
  g.save();g.filter='brightness(26%)';clip(0,0,430,960)
  im('cab',-230,-210,1320,1878);g.restore();g.restore()
  box(0,660,540,390,'#111a27',75)
  if(eyes){disc(73,451,6,white);disc(114,450,6,white)}
 }
 function fingers(x,y,wound=false){
  g.save();g.translate(x,y);g.rotate(-.21)
  box(-68,-18,137,89,'#241e29',30);box(-63,-14,127,78,'#af7452',28)
  for(let i=0;i<4;i++){box(i*32-65,12,37,88-i*7,ink,17);box(i*32-61,15,29,81-i*7,'#d59765',14)}
  if(wound)wrap(1,9,0,143)
  g.restore()
 }
 function mirror(){
  im(20);box(28,220,484,290,ink,50);clip(40,233,460,264,42)
  g.save();g.translate(105,6);g.scale(.82,.82);cab(false);g.restore();g.restore()
  fingers(350,496);box(58,818,424,72,ink,8);text('ใครนั่งอยู่ข้างหลัง?',866,33,gold)
 }
 function clipPhone(offset){
  im(2);box(0,0,540,960,'#00101fcc')
  box(27,89,486,752,ink,46);clip(45,152,450,617,16)
  im('old2450',-5,70,560,996);box(0,100,540,750,'#0d2335ae')
  actor('orange',-111,246,531);actor('grey',74,235,551);actor('blue',192,217,561)
  box(387+offset,191,188,660,'#562f24',78);box(393+offset,197,182,667,'#dc9261',75)
  box(428+offset,230,65,95,'#f3be8f',31)
  g.restore();text('17:50     /     พร้อมพงษ์',135,26,white)
  box(69,794,389,5,'#577076');box(69,794,201-offset*.15,5,mint)
  if(n===7){ring(156,410,62);ring(330,406,61)}
 }
 function ticket(id,x,y,angle){
  g.save();g.translate(x,y);g.rotate(angle);box(-108,-73,216,146,ink,6);box(-104,-69,208,138,white,4)
  text('คิวตรวจ',-27,22,ink,0);text(id,49,79,ink,0);g.restore()
 }
 function badge(x,y,z){
  g.save();g.translate(x,y);g.scale(z,z);g.rotate(-.16)
  line(0,0,-84,-252,ink,19);line(0,0,73,-260,ink,19);line(-45,-135,-28,-84,gold,28)
  box(-81,0,162,110,ink,10);box(-74,6,148,97,white,7);box(-74,6,148,22,'#048687')
  for(let i=0;i<17;i++)box(-59+i*7,48,2+i%4,35,ink)
  g.restore()
 }
 function ward(){plate('T37');box(0,0,540,960,'#06293738')}
 function charm(x,y){line(x,y-95,x,y,ink,6);for(let j=0;j<12;j++)disc(x+16*Math.cos(j*.524),y+21*Math.sin(j*.524),7,white);disc(x,y+26,10,gold)}
 box(0,0,540,960)
 switch(n){
 case 1:mirror();break
 case 2:im(0);label('WHAT IF THAILAND');text('ถ้าเกิด…',224,58);break
 case 3:zoom(0,271,516,1.25);box(40,96,460,190,ink,20);text('EP.02   /   เรื่องสมมติ',150,26,mint);text('แชร์ก่อน วิ่งทีหลัง',214,46,gold);text('ก่อนหน้านั้น   •   17:55',257,24);break
 case 4:zoom('old2450',270,356,1.45);label('พร้อมพงษ์   /   17:50');break
 case 5:
  for(let i=0;i<3;i++){clip(0,60+280*i,540,270);im(2);box(0,0,540,960,'#0a1e29ad');actor(names[i],-113,280*i-333,797);text('0'+(i+1),164+i*280,49,gold,69);g.restore()}break
 case 6:case 7:clipPhone(0);break
 case 8:im(4);charm(104,488);break
 case 9:zoom(31,165,569,1.8);charm(167,334);label('17:55    /    ส่งรถ 18:00',729);break
 case 10:im(4);clip(52,78,436,288,22);im(6,0,-134);g.restore();fingers(130,579,true);break
 case 11:clip(0,0,540,465);zoom('old1601',251,473,1.7);g.restore();clip(0,475,540,485);zoom(31,183,473,2);fingers(286,676,true);g.restore();break
 case 12:zoom(31,169,551,1.8);charm(165,318);actor('grey',156,178,580);label('18:01    /    สุขุมวิท');break
 case 13:im(9);break
 case 14:case 15:case 38:
  im(n===38?27:n===14?9:4);box(0,0,540,960,ink+'da');label(n===38?'22:45   /   กลุ่มกะดึก':'กลุ่มหมู่บ้าน   •   เรื่องสมมติ',190)
  if(n===38){box(47,300,439,153,white,21);text('พี่ ๆ ใครล็อก',363,37,ink);text('ประตูโรงงาน?',419,41,ink);text('•   •   •',542,42,mint)}
  else{box(42,294,456,105,white,18);text('รีบกลับก่อนเขาปิดทางด่วน',359,32,ink);line(168,370,226,370,'#df5736',5)
    box(93,479,410,102,mint,20);text('ปิดทางด่วนแล้ว!',545,39,ink,298);if(n===15)arrow(320,680,188,769)}
  break
 case 16:im(0);for(let x of [98,283,432])arrow(x,760,94,502);break
 case 17:zoom(0,255,700,1.7);box(118,375,300,304,ink,36);box(125,384,286,289,white,28);box(149,422,238,74,ink,14);box(180,362,87,31,'#e44935',8);box(267,362,85,31,'#32b4d7',8);box(245,517,44,123,'#da4632');box(206,558,122,43,'#da4632');break
 case 18:plate('T31');wrap(243,759,-.24,133);arrow(251,547,246,693);break
 case 19:plate('T44');label('18:45    /    โรงพยาบาล');actor('orange',-102,299,452);ticket('085',373,672,.14);break
 case 20:ward();actor('nurse',201,315,404);actor('rear',-65,316,406);box(270,702,290,188,'#1c4256');box(260,680,300,29,'#719798');label('รอตรวจ   /   2 ชั่วโมง',220);break
 case 21:case 22:ward();actor('rear',n===21?-205:-317,-498,1090);if(n===21)badge(376,656,.81);else arrow(382,579,137,600);break
 case 23:ward();actor('seat',-228,-117,908);ticket('085',387,683,.18);break
 case 24:ward();box(118,613,308,347,'#133945',21);box(99,605,349,56,ink,18);ticket('084',294,424,.37);arrow(254,510,254,583);break
 case 25:im(19);charm(250,345);break
 case 26:cab(false);fingers(279,660);break
 case 27:cab(true);fingers(279,660);break
 case 28:zoom(23,266,284,1.69);label('[ติ๊ด!]',733);break
 case 29:zoom(24,359,510,1.57);box(377,95,93,244,ink,18);for(let j=0;j<3;j++)disc(423,144+72*j,29,j===2?'#58f392':'#283748');break
 case 30:zoom(24,359,510,1.57);actor('run',25,395,221);actor('driver',-80,384,451);arrow(270,566,316,432);break
 case 31:ward();box(344,80,199,614,'#315560');for(let i=0;i<6;i++)box(345+35*i,95,15,589,'#49737a');box(65,540,259,153,ink,10);box(65,687,280,40,'#627d89');for(let x of [75,314])box(x,726,13,180,ink);ticket('085',301,812,-.12);break
 case 32:clipPhone(32);label('ย้อน 1 เฟรม',730);break
 case 33:g.save();g.translate(263,472);g.scale(3.8,3.8);g.translate(-451,-572);clipPhone(115);g.restore();ring(273,395,123,gold,6);label('17:50   /   ย้อน 2 เฟรม');break
 case 34:ward();actor('blue',-182,12,911);badge(383,666,.8);break
 case 35:plate('T47');actor('rear',-22,139,589);label('สมุทรปราการ   /   22:30');break
 case 36:plate('T47');im('scanner',39,99,485,647);badge(229,606,1.1);break
 case 37:plate('T47');actor('rear',49,262,335);actor('helper',46,242,544);actor('other',96,278,700);break
 case 39:im(28);break
 }
 return c.toDataURL('image/jpeg',.91).split(',')[1]
}
