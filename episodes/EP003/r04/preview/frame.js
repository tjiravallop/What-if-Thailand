// All coordinates are in a 540 x 960 portrait layout.
let cast, cues, g
const C=(w=540,h=960)=>Object.assign(document.createElement('canvas'),{width:w,height:h})
const paper='#fff3d9',ink='#0b1c29',amber='#ffbf4b',aqua='#7de9d4',pics={}
async function setup(pairs,script){
 cast=pairs;cues=script
 await document.fonts.load('bold 28px "Noto Sans Thai"')
}
function box(x,y,w,h,col,r=0){g.fillStyle=col;g.beginPath();g.roundRect(x,y,w,h,r);g.fill()}
function type(t,x,y,s=27,col=paper,max=480,align='center'){
 g.textAlign=align;g.font='bold '+s+'px "Noto Sans Thai",sans-serif';g.fillStyle=col;g.fillText(t,x,y,max)
}
const teal='#346672',red='#f0553e'
const path='/creative/environments/handoff/'
async function loadPlates(){
 const src={night:path+'sky_parallax/Backdrop_BKK_TrafficBokeh_RainyNight.png',
  train:'/episodes/EP001/v1.4/g4/shots/SC08_SH02/far.webp',
  badge:'/episodes/EP002/r03/g2/frames/36.jpg',
  lamp:path+'props_library/EP002_Furniture_Props/furn_floor_lamp_amber.png',
  cabinet:path+'props_library/EP002_Furniture_Props/furn_pajim_cabinet_teapot.png',
  cart:path+'props_library/prop_f01_pallet_boxes.png',near:path+'T47/near.png'}
 for(let i of [47,48,26,28])src[i]=path+'T'+i+'/far.png'
 await Promise.all(Object.keys(src).map(async k=>{let im=pics[k]=new Image();im.src=src[k];await im.decode()}))
}
function seg(x,y,X,Y,c=ink,w=5){g.beginPath();g.moveTo(x,y);g.lineTo(X,Y);g.strokeStyle=c;g.lineWidth=w;g.stroke()}
function el(x,y,w,h,c,rot=0){g.beginPath();g.ellipse(x,y,w,h,rot,0,7);g.fillStyle=c;g.fill()}
function poly(c,...p){g.beginPath();for(let j=0;j<p.length;j+=2)g.lineTo(p[j],p[j+1]);g.closePath();g.fillStyle=c;g.fill()}
function grad(y,Y,c,d){let s=g.createLinearGradient(0,y,0,Y);s.addColorStop(0,c);s.addColorStop(1,d);return s}
function light(x,y,r,c='#ffba51'){let h=g.createRadialGradient(x,y,0,x,y,r);h.addColorStop(0,c+'8c');h.addColorStop(1,c+'00');box(x-r,y-r,r*2,r*2,h)}
function slab(x,y,w,h,c,r=0,b=5){box(x-b,y-b,w+b*2,h+b*2,ink,r+b);box(x,y,w,h,c,r)}
function at(x,y,angle,size,fn){g.save();g.translate(x,y);g.rotate(angle);g.scale(size,size);fn();g.restore()}
function img(k,x=0,y=0,w=540,h=960){g.drawImage(pics[k],x,y,w,h)}
function actor(id,x,y,z=2,angle=315,move='freeze',face='worry',phase=.32,feet=false){
 const f=F3Scenes.sample(move,phase,cast[id],{face})
 const v=F3Scenes.project(f,angle).list[0]
 const ox=feet?x:x-z*(v.origin[0]+v.p.face[0]),oy=feet?y:y-z*(v.origin[1]+v.p.face[1])
 at(ox,oy,0,z,()=>{
  F3Scenes.action(g,f,angle)
  if(id==='WORK' && move==='scroll'){
   const {origin:o,p}=v, {hand}=p.arms[0]
   at(o[0]+hand[0],o[1]+hand[1]-11*p.limbWidth,0,p.limbWidth,()=>{
    g.strokeStyle=active===28?red:active===35?'#122234':paper;g.lineWidth=2.2
    g.beginPath();g.roundRect(-6.5,-13,13,25,2);g.stroke()
   })
  }
  if(id==='G03'){
   const {sh,elbow}=v.p.arms[0]
   const {origin:o}=v
   const ax=o[0]+sh[0]*.57+elbow[0]*.43,ay=o[1]+sh[1]*.57+elbow[1]*.43
   if(![135,225].includes(angle))at(ax,ay,Math.atan2(sh[0]-elbow[0],elbow[1]-sh[1]),1,()=>{
    slab(-8,-5,16,10,paper,1,1);seg(-3,-4,2,4,'#baa880',1)})
   if([315,0,45,180,270].includes(angle)){
    let x0=o[0]+v.p.face[0],y0=o[1]+v.p.face[1]
    let s=angle===180?-1:1
    seg(x0-7*s,y0+29,x0+1*s,y0+44,ink,6)
    seg(x0-7*s,y0+29,x0+1*s,y0+44,amber,4)
   }
  }
 })
}
function fx(x,y,s=1){
 at(x,y,0,s,()=>{for(let d of [-1,1])for(let i=0;i<3;i++)seg(d*90,i*23-23,d*(126+i*6),i*35-35,amber,8)})
}
function factory(n=47,x=-130,y=0,z=1){
 img(n,x,y,800*z,960*z);box(0,0,540,960,'#05254024');light(88,144,200);light(450,530,250,'#58e4de')
}
function home(j=false){
 img(j?28:26,-145,0,800,960)
 if(!j){slab(43,288,392,330,'#173545',2);img('night',50,296,377,310);seg(238,292,238,612,ink,10);box(0,0,540,960,'#1e243f62');img('lamp',-100,85,310,660)}
 else img('cabinet',-54,308,313,443)
 light(60,260,397,'#ffa242')
}
function warehouse(){
 box(0,0,540,960,grad(0,960,'#123442','#4d7680'))
 img('night',0,0,540,410)
 box(0,0,540,390,'#05243399')
 poly('#132633',0,250,380,155,540,229,540,601,0,601)
 box(0,278,540,340,teal)
 for(let x=0;x<555;x+=22)seg(x,278,x,620,'#234758',4)
 slab(55,335,302,281,ink,0,10);img(48,55,335,302,334)
 box(0,617,540,343,grad(617,960,'#456773','#122232'))
 for(let x=-1300;x<1800;x+=310)seg(203,617,x,970,'#1a3543',3)
 for(let x of [48,448]){slab(x-40,257,80,11,paper,2);light(x,273,150)}
 slab(350,409,200,218,'#2d5563')
 box(364,431,162,111,'#dab475');seg(445,430,445,540,ink,7)
}
function rail(x,y,w,h){
 box(x-4,y,w+8,h,ink);box(x,y,w,h,grad(y,y+h,'#749ba0','#355769'))
 box(x+4,y,w*.18,h,'#a7bec0');box(x+w*.68,y,w*.32,h,'#192d3b')
}
function bars(xs,mid=547){
 for(let x of xs)rail(x,0,21,960)
 slab(-10,mid,560,40,'#315364');seg(0,mid+3,540,mid+3,'#a2bbbc',4)
}
function lock(x,y,k=1){
 at(x,y,.035,k,()=>{
  for(let j=-9;j<=9;j++){
   g.beginPath();g.ellipse(j*34,-12-j*j*.9,24,j%2?6:14,0,0,7)
   g.strokeStyle=ink;g.lineWidth=14;g.stroke();g.strokeStyle='#b2c2c0';g.lineWidth=6;g.stroke()
  }
  for(let [w,c] of [[29,ink],[16,'#d2d8cb']]){
   g.beginPath();g.arc(0,4,33,Math.PI,Math.PI*2);g.lineTo(33,55);g.moveTo(-33,4);g.lineTo(-33,55)
   g.lineWidth=w;g.strokeStyle=c;g.stroke()
  }
  slab(-60,34,120,85,amber,8,7);box(-54,92,108,21,'#cd7727',3);el(0,67,11,11,ink);box(-5,69,10,21,ink)
 })
}
function label(t,y=135){slab(42,y-39,415,59,'#0c2434',9,2);type(t,249,y,29,amber,392)}
function bus(){
 img('night',0,0,540,875)
 poly('#2b3e4f',0,0,540,0,540,280,380,367,160,367,0,280)
 for(let j=0;j<4;j++){let y=95+j*65;box(151+j*19,y,238-j*38,11,paper,6)}
 slab(124,342,300,320,teal)
 slab(150,370,240,135,'#173447');img('night',157,375,228,121)
 for(let x of [35,486])rail(x,0,18,875)
 box(0,657,540,303,'#172938')
}
function seat(x,y,w=235,patch=false){
 at(x,y,0,w/235,()=>{
  slab(0,0,235,340,'#216674',36,9)
  slab(20,22,195,127,'#48808a',26,4)
  for(let j=0;j<4;j++)seg(44+j*48,180,44+j*48,302,'#163745',4)
  if(patch)at(140,70,-.2,1,()=>{box(-30,-20,60,40,'#dda552',2);for(let a=-20;a<=20;a+=10)seg(a,-24,a,-16,ink,3)})
 })
}
function floorHatch(){
 box(0,0,540,960,grad(0,960,'#385064','#11202c'))
 for(let x=-130;x<700;x+=32)seg(x,0,x-90,960,'#223646',5)
 for(let y of [80,495,860])seg(0,y,540,y-55,ink,9)
 at(248,548,-.125,1,()=>{
  slab(-186,-142,388,303,'#5d7780',11,10)
  slab(-170,-126,356,270,'#3d5560',6,3)
  for(let i=-1;i<=1;i+=2)for(let j=-1;j<=1;j+=2){el(151*i,111*j,7,7,'#a6bdb9');seg(151*i-4,111*j,151*i+4,111*j,ink,3)}
  slab(-54,-20,108,44,ink,6,4);box(-43,-14,86,10,'#c3cebd',4)
 })
}
function table(y=565){
 poly(ink,-10,y+50,550,y-10,550,970,-10,970)
 poly(grad(y,y+335,'#d4e4d7','#527885'),-10,y+59,550,y,550,970,-10,970)
 for(let j=0;j<3;j++)seg(0,y+213+j*7,540,y+133+j*7,j===1?'#d3dfca':'#31505c',3)
}
function phone(x,y,z=1,angle=0,color=paper,bg='#132b39',content=()=>{}){
 at(x,y,angle,z,()=>{
  box(-168,-293,358,625,'#03172377',46)
  slab(-177,-307,354,614,color,39,8)
  box(-162,-292,324,584,ink,30);box(-151,-267,302,534,bg,21)
  box(-43,-283,86,7,'#819196',4);box(-47,275,94,6,paper,3)
  content()
 })
}
function bubble(t,y,fg=ink,bg='#a6e8d4'){
 box(-134,y-39,268,63,bg,12);type(t,0,y,25,fg,245)
}
function call(name){
 el(0,-106,57,57,teal);el(0,-122,19,19,paper);el(0,-80,32,18,paper)
 type(name,0,10,42);type('สายเรียกเข้า',0,55,22,aqua)
 for(let d of [-1,1]){el(d*78,174,37,37,d>0?'#39c788':red);type(d>0?'รับ':'ตัด',d*78,181,23)}
}
function conveyor(y){
 at(255,y,-.08,1,()=>{
  slab(-344,-97,711,232,'#294651',6,8)
  for(let x=-315;x<382;x+=52){
   slab(x,-82,46,177,'#91b7bc',12,3)
   box(x+8,-70,9,141,'#cde2d8',4);el(x+22,87,20,9,'#4b6976')
  }
  box(-345,96,710,19,'#527b82')
  for(let x=-315;x<382;x+=52)el(x+22,112,7,7,ink)
 })
}
let redCaller='แม่'
function carton(x,y,z,angle=0,mode=0){
 at(x,y,angle,z,()=>{
  el(0,94,172,35,'#07151e79')
  slab(-161,-141,322,242,'#885333',3,6)
  box(-150,-132,300,214,grad(-132,82,'#543226','#ac693f'))
  poly('#c98648',-154,-132,-94,-89,-94,77,-154,71)
  poly('#b36a37',154,-132,94,-89,94,77,154,71)
  if(mode){
   phone(6,-51,.29,-1.5,red,mode===2?'#2fa59c':'#112a36',()=>{
    if(mode===2)at(0,0,1.5,1,()=>{type(redCaller,redCaller==='แม่'?-40:0,37,104,ink,redCaller==='แม่'?480:315);if(redCaller==='แม่')el(120,4,41,41,'#94f1b7')})
   })
   if(mode===2){fx(3,-60,1.69)}
  }
  slab(-160,-8,320,129,'#db9957',2)
  poly('#edb976',-155,-4,156,-4,133,20,-128,20)
  box(-44,-5,76,122,'#f1ca8b');box(84,49,52,33,paper)
  for(let j=0;j<6;j++)seg(91+j*7,56,91+j*7,75,ink,3)
 })
}
function loading(open=true){
 factory(48,-150)
 slab(-6,150,283,605,open?'#091926':'#36616a',1,12)
 if(!open)for(let k=174;k<=732;k+=26)seg(0,k,275,k,ink,4)
 else{box(2,185,231,524,'#163443');poly('#466273',0,696,175,696,272,766,0,766)}
 rail(270,120,19,651)
 for(let i=0;i<10;i++)poly(amber,269,145+i*59,293,163+i*59,293,192+i*59,269,174+i*59)
 slab(16,83,234,68,'#153440',5,5);type('ห้องโหลดของ',132,128,28)
}
function opening(x=12){
 slab(x,20,150,510,'#244554',2,7)
 for(let j=0;j<11;j++)seg(x,35+j*37,x+150,35+j*37,'#142b3b',5)
 box(x,396,150,19,paper)
 box(x,419,150,165,'#071924')
}
function floorBox(stuck,release=false){
 factory(stuck?48:47,-165)
 if(!stuck){
  actor('LINE',383,288,3.26,315,'freeze')
  slab(-12,691,564,283,'#173646',4);rail(28,738,24,220);rail(460,738,24,220)
 }
 opening(1);conveyor(614)
 carton(release?244:286,585,1.13,release?-.05:-.145,stuck?1:0)
 rail(-4,0,28,579);rail(114,50,39,458);box(114,382,40,27,paper)
}
function wave(x,y){for(let k=0;k<20;k++){let h=9+Math.abs(Math.sin(k*.46)*28);box(x+10*k,y-h/2,5,h,aqua,2)}}
function split(x,y,w,h,fn){g.save();g.beginPath();g.rect(x,y,w,h);g.clip();fn();g.restore()}

function closeHand(x,y,rot,sz=1){
 at(x,y,rot,sz,()=>{
  seg(400,0,80,0,ink,76);seg(400,0,80,0,'#e4aa73',66)
  seg(402,0,188,0,ink,90);seg(405,0,193,0,paper,80)
  el(58,1,64,43,ink);el(58,1,57,37,'#f3be83')
  for(let i=0;i<4;i++){
   let a=i*18-29,b=-(i===0?54:6-i*9)
   seg(45,a,b,a-5,ink,24);seg(44,a,b,a-5,'#f3be83',17)
  }
  seg(77,-24,32,-42,ink,27);seg(77,-24,32,-42,'#f3be83',20)
 })
}
let active=0
function shot(n){
 active=n
 const c=C();g=c.getContext('2d')
 g.lineJoin=g.lineCap='round';box(0,0,540,960,ink)
 switch(n){
 case 1:
  warehouse();actor('G03',377,305,3.12,0)
  actor('GUARD',176,328,4.42,45,'freeze','fear')
  bars([19,95,300,443,519],573);lock(227,575,1.34);light(180,580,115)
  break
 case 2:
  factory(47,-260,-53,1.4);actor('LINE',406,502,2.7);conveyor(736)
  box(0,0,540,960,'#00162745');type('WHAT IF',260,330,91,paper);type('THAILAND',260,400,75,amber)
  break
 case 3:
  factory();actor('LINE',412,315,2.25,315,'flinch','fear');actor('MATE',105,424,3.3,45,'flinch','shock')
  actor('WORK',260,375,4,0,'freeze','fear');table(660);phone(284,772,.33,1.26,paper)
  label('22:45   /   สมุทรปราการ');box(0,815,540,145,ink+'ed');type('คืนที่ไม่มีใครหลับ',270,895,46,paper,493)
  break
 case 4:
  img('train');actor('G03',255,354,5.45,45,'freeze','worry')
  label('ก่อนหน้านี้   /   อโศก');break
 case 5:img('badge');break
 case 6:
  home(true);actor('JIM',304,373,4.4,315,'scroll','worry')
  slab(21,611,493,149,paper,19);type('พี่ ๆ ใครล็อก',265,677,38,ink);type('ประตูโรงงาน?',265,724,38,ink)
  label('22:45   /   กลุ่มกะดึก');break
 case 7:
  warehouse();actor('GUARD',244,358,2.65,0,'wave','shock',.38)
  rail(0,0,32,960);rail(475,0,36,960);rail(86,0,14,820);rail(372,0,14,820);slab(10,572,520,31,teal);lock(370,574,.67)
  slab(-26,759,580,240,'#142e3e',38)
  at(137,771,-.12,1,()=>{slab(0,0,206,112,'#38526b',15);slab(15,17,134,42,'#7ff2c2',4);type('CH 04',82,47,24,ink);el(177,39,14,14,amber);for(let i=0;i<3;i++)seg(28,78+i*7,169,78+i*7,ink,3)})
  break
 case 8:
  bus();seat(-90,545,205);seat(445,533,210);actor('RUN',285,356,2.86,315,'freeze','shock')
  seat(-125,652,307,true);seat(399,646,300);break
 case 9:
  warehouse();actor('GUARD',500,379,1.7,45,'retreat','shock')
  actor('G03',233,325,4.7,0,'freeze','worry')
  bars([11,103,364,452,526],656);lock(312,673,.77)
  poly('#93eeee21',310,0,492,0,105,960,0,960);break
 case 10:
  warehouse();bars([201,272,343,414,485],483)
  at(-34,353,-.09,1,()=>{
   slab(0,0,341,366,'#bd9259',20,9);slab(18,25,300,122,'#163442',8)
   slab(226,193,85,119,'#fe533b',8);box(230,238,77,37,paper)
   box(0,308,341,34,'#293e49');light(267,245,152);box(28,366,79,72,ink,13)
  })
  poly('#f9c57372',198,736,273,730,434,960,301,960);break
 case 11:
  floorBox(false);closeHand(511,590,.1,1.08);break
 case 12:
  factory(47,-279,-50,1.47);actor('G03',299,374,4.4,315,'freeze','worry')
  at(0,572,-.16,1,()=>{
   slab(-35,0,387,458,teal,12,9)
   slab(75,55,195,183,amber,15)
   el(171,155,72,72,ink);el(171,145,62,62,'#932d33');el(171,130,62,62,red)
   type('STOP',171,144,28,paper)
  });closeHand(248,739,.48,1.04);break
 case 13:
  factory();actor('LINE',79,356,1.9,45);actor('WORK',221,350,3.12,45,'freeze','shock');actor('G03',430,321,2.65,315)
  table(528);phone(251,680,.37,-1.36);fx(249,686,1.56);break
 case 14:
  factory(48,-280);actor('G03',116,385,3,45);actor('WORK',398,339,4.1,315,'whip','fear')
  box(0,0,540,187,'#132730');box(0,706,540,257,'#192f36');seg(0,710,540,710,'#8c6440',18)
  seg(0,188,540,188,'#bc915f',19);break
 case 15:
  factory();actor('G03',393,305,3.55,315);table(524);phone(206,571,.91,-.17,paper,'#143244',()=>call('แม่'));break
 case 16:
  factory();box(0,0,540,960,'#0523317d')
  phone(244,464,1.17,-.05,paper,'#274354',()=>{
   type('แม่',0,-196,37);seg(-134,-165,134,-165,teal,4)
   bubble('แม่ หนูยังอยู่ข้างใน',-60);bubble('อย่าโทร',33,paper,teal);type('กำลังส่ง…',62,100,20,amber)
   wave(-97,215)
  });break
 case 17:
  split(0,0,540,470,()=>{factory();actor('WORK',197,201,3.4,45,'scroll','fear')
   slab(277,298,219,65,ink,14);type('อย่าโทร  • • •',385,341,26,amber)})
  split(0,479,540,481,()=>{home();actor('HOME',382,652,3.92,315,'scroll','fear')
   slab(26,534,251,103,paper,10);type('แม่ หนูยังอยู่',150,575,26,ink);type('ข้างใน',150,610,27,ink)})
  break
 case 18:
  home();actor('HOME',248,360,5,45,'call','worry')
  slab(66,656,405,87,'#173646',42);el(121,699,18,18,red);wave(178,699);type('0:03',419,706,21);break
 case 19:
  home();phone(269,468,1.16,.06,'#e9a352','#264957',()=>{
   type('บ้านเรา',0,-200,33);wave(-110,-128);type('น้าอ้อย',-91,-56,22,amber)
   bubble('เดี๋ยวโทร',5,paper,teal);type('ลุงชัย',-96,83,22,amber);bubble('เดี๋ยวโทร',141,paper,teal)
  });break
 case 20:
  factory(48,-160);actor('WORK',324,314,3.5,315,'freeze','fear')
  phone(177,575,.77,.15,paper,'#122f3c',()=>call('ลุงชัย'));closeHand(157,723,-.03,1.14);break
 case 21:
  factory();table(245);phone(177,516,.6,-.37,paper,'#193342',()=>{el(0,-11,45,45,teal);seg(-48,-58,48,37,red,16)})
  at(290,532,.1,1,()=>{
   slab(0,0,319,229,'#c6d5cc',25,9);slab(14,18,293,189,'#688b91',22)
   el(129,91,99,56,paper);el(66,134,34,24,ink,-.4);el(66,132,31,21,'#e1e5d8',-.4);seg(86,127,265,29,ink,21);seg(86,127,265,29,'#d3e9e4',13)
  });fx(328,483,.85);break
 case 22:
  factory(47,-327,-719,2);actor('G03',277,697,5.8,45,'freeze','worry',.3,true)
  phone(205,770,.37,-1.33);fx(204,773,1.48);break
 case 23:
  loading();actor('G03',299,357,1.9,0);phone(258,798,.19,1.18)
  actor('LINE',466,540,4,180);actor('WORK',114,587,4.3,180);break
 case 24:
  factory();opening(-47);rail(64,85,39,450);box(64,375,40,31,paper)
  actor('MATE',192,522,2.15,45);actor('LINE',416,332,3.47,270,'point','worry')
  conveyor(813);carton(142,750,.8,-.08);break
 case 25:
  factory();actor('MATE',135,308,3.3,45,'freeze','fear')
  phone(353,570,.86,.125,red,'#204351',()=>{
    type('เสียงเรียกเข้า',0,-135,32)
    el(0,-35,46,51,amber);box(-57,-25,114,39,amber,7);el(0,21,12,12,amber)
    box(-121,96,242,14,aqua,8);el(116,103,23,23,paper);type('100%',0,178,33)
  });break
 case 26:
  loading();actor('G03',365,370,1.8,315);conveyor(785);carton(215,745,1.13,-.08);break
 case 27:
  factory(48);phone(287,464,1.12,.085,red,'#173644',()=>{
   type('แม่เพื่อน',0,-202,34);bubble('ขอบใจที่ไปส่งน้อง',-62);bubble('นะลูก',18)
   el(0,190,47,47,red);box(-10,157,20,40,paper,12);seg(-18,195,18,195,paper,6);seg(0,195,0,215,paper,6)
  });break
 case 28:
  factory(47,-200);actor('MATE',443,379,2.7);actor('WORK',195,325,4.46,45,'scroll','worry')
  carton(238,936,1.02,-.09);slab(75,655,390,83,'#213845',42);el(126,696,21,21,red);wave(175,696);type('0:03',412,704,22);break
 case 29:floorBox(true);fx(210,413,.73);break
 case 30:
  split(0,0,540,461,()=>{
    home();actor('HOME',399,199,3.28,315,'scroll','fear')
    slab(20,138,262,182,'#173441',20);type('ลูก',73,191,29,amber)
    type('อย่าโทร',135,260,44);el(244,179,13,13,red)
  })
  split(0,471,540,490,()=>{floorBox(true,true);closeHand(470,590,.1,1.08)});break
 case 31:
  loading();actor('G03',280,292,2.45,270,'f3.walkHeavy','worry',.38)
  light(115,600,159,'#79ffe3');carton(139,669,.84,-.08,2);break
 case 32:
  loading(false);actor('MATE',408,389,2.84,270,'point','worry')
  slab(52,400,125,57,teal,8);seg(66,427,159,427,'#d9e4dc',15);break
 case 33:
  factory(48,-220);actor('LINE',337,560,.92,180,'flee','fear',.2,true)
  actor('WORK',180,745,1.56,180,'flee','fear',.22,true)
  actor('MATE',367,936,2.13,180,'flee','fear',.69,true)
  box(0,0,21,960,ink);break
 case 34:
  warehouse();actor('MATE',318,582,1.2,0,'flee','fear',.4,true)
  actor('WORK',274,723,1.6,0,'flee','fear',.35,true)
  actor('LINE',349,889,2.07,0,'flee','fear',.62,true)
  actor('GUARD',480,842,2,315,'wave','worry',.41,true)
  for(let x of [3,72,141,190])rail(x,0,18,960)
  slab(0,452,197,25,teal);split(0,0,201,960,()=>lock(63,474,.74));rail(505,56,30,895);break
 case 35:
  warehouse();actor('GUARD',86,370,3.1,45)
  actor('WORK',387,353,3.7,315,'scroll','worry')
  slab(35,678,469,128,paper,17);type('แม่ หนูออกมาแล้ว',268,737,33,ink);type('ยืมมือถือพี่ยาม',269,778,32,ink);break
 case 36:
  home();actor('HOME',252,287,4.8,45,'scroll','happy')
  slab(68,565,405,202,'#153543',25);type('บันทึกผู้ติดต่อ',269,621,24,aqua);type('ลูก อีกเบอร์',269,697,48,paper)
  seg(109,724,421,724,aqua,4);break
 case 37:
  bus();actor('BUS',128,383,4.55,45,'freeze','worry');seat(350,417,230,true)
  el(376,851,209,157,ink,-.23);el(373,855,181,130,'#45616c',-.23);seg(344,745,430,880,ink,40);break
 case 38:
  floorHatch();actor('RUN',372,385,4,270,'freeze','worry',.4,true)
  at(97,612,-.15,1,()=>{type('ก๊อก',38,14,45,amber);type('ก๊อก',167,85,44,paper)})
  fx(278,533,1.1);break
 case 39:
  bus();actor('RUN',258,484,3.5,315,'freeze','worry',.24)
  seat(-69,601,222,true);seat(345,637,265)
  slab(38,98,460,185,ink,35,9)
  split(48,109,442,162,()=>{box(48,109,442,162,teal);actor('BUS',249,179,5.2,0,'freeze','shock')});break
 case 40:
  box(0,0,540,960,'#040d14');seg(216,361,324,361,amber,5)
  type('EP004',270,455,68,amber);type('รถรับส่ง',270,550,63);break
 }
 box(0,0,540,163,grad(0,163,'#04142099','#05172700'))
 box(0,762,540,198,grad(762,962,'#05172700','#04142097'))
 if(n!==40)type('WHAT IF  •  เหตุการณ์สมมติ',32,51,18,paper,360,'left')
 return c
}
const thumbs=[]
async function render(){
 await loadPlates()
 for(let i=1;i<=40;i++)thumbs.push(shot(i))
}
const titles=['ล็อกจากด้านใน','ข้อโซ่ / รางส่งของ','กะดึกต้องเงียบ','ห้าชั่วโมงก่อน','แตะบัตรเข้างาน','ใครล็อกประตู','ยามสั่งถอย','คนบนรถรอลง','คนที่อยู่หลังยาม','รถถอยออก',
'มือที่แก้กล่อง','หยุดสายพาน','ทั้งไลน์เงียบ','สองคนหันตาม','สายแรกจากแม่','ส่งสองข้อความ','ถึงแค่ข้อความแรก','แม่ฝากญาติ','เดี๋ยวโทร','สายเข้าอีกแล้ว',
'โต๊ะสเตนเลส','เครื่องแรกตก','ปิดทางออก','ชี้ไปที่กล่อง','เร่งเสียงสุด','ช่องไปห้องโหลด','ถ้าดังเร็วไปล่ะ','ขอให้แม่โทรกลับ','กล่องคาช่อง','แตะมุมเดิม',
'ดังอีกฝั่ง','เลื่อนบานปิด','ตามหลัง 180°','เปิดทางคนเดิน','ยืมเครื่องยาม','ลูก อีกเบอร์','รถคันเดิม','เสียงใต้พื้น','มองกระจก','ตอนต่อไป']
let sheetBrand='WHAT IF THAILAND    /    EP003    +    R04'
function sheet(numbers,cols,w,section){
 const k=w/288,h=512,gap=16,l=44,t=165,rows=numbers.length/cols
 const W=l*2+cols*(288+gap)-gap,H=t+rows*598+54
 const c=C(Math.round(W*k),Math.round(H*k))
 g=c.getContext('2d');g.scale(k,k)
 g.imageSmoothingQuality='high';box(0,0,W,H,'#091724')
 box(l,37,7,85,amber)
 type(sheetBrand,l+24,60,19,aqua,680,'left')
 type('คืนที่ไม่มีใครหลับ',l+20,122,52,paper,650,'left')
 type(section,W-l,75,27,paper,530,'right')
 type('CONTACT SHEET     •     9 : 16     /     G1 PREVIEW',W-l,112,16,'#a8bcbf',502,'right')
 numbers.forEach((n,j)=>{
  let x=l+(j%cols)*(288+gap),y=t+Math.floor(j/cols)*598
  const r=cues[n-1]
  box(x,y,288,h+68,'#142939')
  g.drawImage(thumbs[n-1],x,y,288,h)
  box(x,y+h,288,3,(n>=27&&n<=31)?amber:'#386172')
  type(r.cue,x+11,y+h+29,19,amber,64,'left')
  type(r.tc,x+277,y+h+29,17,'#c1d4d9',150,'right')
  type(titles[n-1],x+11,y+h+56,21,paper,263,'left')
 })
 type('ภาพร่างประกอบบท   /   รั้ว • ห้องโหลด • รถรับส่ง • พร็อพ  ยังรอภาพจริง',l,H-36,18,'#a9c0c4',W*.71,'left')
 type('F3    /    24 FPS',W-l,H-36,17,aqua,260,'right')
 return c.toDataURL('image/jpeg',.95)
}
