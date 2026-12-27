// R05 contact sheet. Shared 540×960 stage primitives and original R04 remain in frame.js.
redCaller='แม่เพื่อน'
const motionLog=[]
const navy='#23314a'
sheetBrand='ถ้าเกิดว่า…    /    EP003    +    R05'
function player(id,x,y,k,view,motion,t=.35,face='worry',opts={}){
 const infected=motion.startsWith('z')
 const f=F3Scenes.sample(infected?'freeze':motion,t,cast[id],{face})
 const a=f.cast[0]
 if(infected){
  // Sample R08 directly on the cast's body proportions. Keep T16's portrait,
  // W16's outfit and the Master Rig's axial zombie projection / claw hands.
  const baseProfile=a.rig.options.profile
  if(id!=='G03'||baseProfile!=='R02')throw Error('Check G03 continuity')
  f.shot=F3Scenes.index['f3.'+motion]
  a.rig={...a.rig,zombie:true}
  a.m=F3Rig.sampleZombie(motion,t,{profile:'R08',baseProfile})
  a.key=motion;a.hands=['claw','claw'];a.targets=[];a.look=0;a.angle=0
 }
 if(opts.look!==undefined)a.look=opts.look
 const {p}=F3Scenes.project(f,view).list[0]
 if(infected){
  p.z=false // Human T16 art at every yaw. Never substitute an unrelated Z head.
  p.skin='#a96139'
 }
 if(opts.yaw!==undefined)p.head=opts.yaw*Math.PI/180
 if(opts.tilt!==undefined){p.headRoll=opts.tilt;p.zHeadRoll=opts.tilt}
 if(infected&&face==='shock'&&view===0){
  const draw=p.paint
  p.paint=(ctx,parts)=>draw(ctx,{...parts,portrait(){
   ctx.save();parts.portrait();ctx.restore()
   at(...p.face.slice(0,2),p.m.tilt||0,p.zHeadScale||1,()=>{
    for(const x of [-6.4,6.4]){
     el(x,-.8,4.83,4.48,'#392131')
     el(x,-.8,4.1,3.9,'#dae8b7')
    }
   })
  }})
 }
 // A separate mock-up may audition head art without registering a new P5 pair.
 if(opts.tryHead && opts.comparison){
  p.rig={...p.rig,head:opts.tryHead}
  p.skin='#ffb461'
 }
 const anchor=opts.feet?[0,Math.max(...p.legs.flatMap(l=>[l.heel[1],l.toe[1]]))]:p.face
 const ox=x-anchor[0]*k,oy=y-anchor[1]*k
 const xy=([u,v])=>[ox+k*u,oy+k*v]
 const original=p.palm
 const hands={}
 if(id==='MATE')for(const leg of p.legs)leg.layer=-1000
 if(opts.pose)opts.pose(p,hands,a)
 p.palm=(ctx,s,c)=>{
  const i=s>0?1:0
  if(!hands[i])return original(ctx,s,c)
  const l=p.arms[i]
  at(...l.hand.slice(0,2),0,1,()=>hands[i](c,l))
 }
 at(ox,oy,0,k,()=>{
  if(infected)g.filter='saturate(.68) brightness(.91)'
  if(opts.shadow)g.filter='brightness(.21) saturate(.5)'
  if(id==='G03'&&!opts.original)dressWorker(p,active!==4,!!opts.tryHead)
  P9.drawPart(g,{face,fallbackSide:false},p,'motion')
  if(opts.original){
   const [nx,ny]=p.neck
   seg(nx-8,ny+11,nx-3,ny+29,amber,4)
   const {sh,elbow}=p.arms[0]
   at((sh[0]+elbow[0])/2,(sh[1]+elbow[1])/2,Math.atan2(sh[0]-elbow[0],elbow[1]-sh[1]),1,()=>slab(-8,-6,16,12,paper,1,1))
  }
 })
 if(!opts.comparison)motionLog.push({cue:cues[active-1].cue,actor:id,pair:cast[id],motion,master:a.m.id||a.key,view,phase:t})
 return {wrists:p.arms.map(l=>xy(l.hand)),face:xy(p.face),feet:p.legs.map(l=>xy(l.foot)),p}
}
// Wrist pins are local offsets from the face. Elbows keep the anatomical side.
function pin05(p,i,ex,ey,hx,hy){
 const l=p.arms[i], [x,y]=p.face
 l.elbow[0]=x+ex;l.elbow[1]=y+ey;l.hand[0]=x+hx;l.hand[1]=y+hy
 l.layer=p.face[2]+30
}
function hush(p,h){
 pin05(p,0,-27,58,-3,29)
 h[0]=c=>{
  slab(-5,-11,11,13,c,3,1)
  seg(2,-6,2,-20,ink,4.8);seg(2,-6,2,-20,c,3.1)
  for(let j=0;j<3;j++)seg(-5,-8+3*j,-1,-8+3*j,'#9a542b',.7)
 }
}
function handset(color,near=false,left=false){
 return (p,h,a)=>{
  a.phone=null
  const side=left?-1:1,i=left?1:0
  pin05(p,i,-23*side,59,side*(near?26:17),near?31:39)
  h[i]=c=>at(0,0,side*(near?-.27:-.14),1,()=>{
   g.scale(side,1)
   el(1,-4,6,7,c)
   slab(-6,-23,13,24,color,2,1.3)
   slab(-4,-21,5,7,navy,1,.65);el(-1.5,-19,1.2,1.2,'#a4c8c9')
   for(let i=0;i<3;i++){
    seg(-7,i*3-10,-2,i*3-11,ink,3.9);seg(-7,i*3-10,-2,i*3-11,c,2.6)
   }
  })
 }
}
function key05(x,y,ang=.25,k=1){
 at(x,y,ang,k,()=>{
  seg(0,9,0,65,ink,16);seg(0,10,0,65,amber,9)
  seg(0,49,12,49,ink,11);seg(0,49,12,49,amber,6)
  seg(0,64,15,64,ink,11);seg(0,64,15,64,amber,6)
  el(0,0,20,20,ink);el(0,0,16,16,amber);el(0,0,9,9,ink)
 })
}
function steel(x,y,w,h){
 slab(x,y,w,h,teal,3,5);box(x+3,y+2,w-6,6,'#9cc2bb')
}
function shade05(){
 box(0,0,540,160,grad(0,160,'#06142294','#07142600'))
 box(0,800,540,160,grad(800,960,'#07142600','#06142280'))
 if(active!==40)type('เหตุการณ์สมมติ',30,54,21,paper,290,'left')
}
// Isolated casting study. Does not change cast[] or the episode motion log.
function wardrobeBoard(){
 const c=C(1540,851);g=c.getContext('2d');g.lineJoin=g.lineCap='round'
 box(0,0,c.width,c.height,'#0a1928')
 type('EP003   /   G03     •     ถ้าเกิดว่า…',55,66,28,aqua,875,'left')
 type('สาวเสื้อฟ้า  •  เปรียบเทียบชุดและใบหน้า',55,140,49,paper,1380,'left')
 const before=active
 active=9
 const tests=['T16','T16','01B']
 for(let i=0;i<tests.length;i++){
  const x=52+i*487,y=187
  const test=i===2?'หัว 01B':'W16/T16',opt={comparison:true,tryHead:i===2?tests[i]:null,original:i===0}
  split(x,y,459,461,()=>{
   box(x,y,459,461,grad(y,y+461,i===1?'#29636a':'#264358','#122837'))
   player('G03',x+111,y+148,3.54,0,'freeze',.25,'worry',opt)
   player('G03',x+333,y+148,3.54,45,'freeze',.25,'worry',opt)
  })
  box(x,y+461,459,81,i===1?'#0e595b':'#142c3d')
  type(test,x+18,y+513,26,amber,165,'left')
  type(['ชุดเดิม','คนเดิม • ชุดโรงงาน'][i]||'ทดลองเปลี่ยนหน้า',x+438,y+513,26,paper,255,'right')
 }
 active=before
 type('R05 ใช้ W16/T16 คนเดิม  •  แบบทดลองแยกจากภาพทั้ง 40 คิว  •  ยังไม่เปลี่ยน EP001–002',54,800,23,aqua,1430,'left')
 return c.toDataURL('image/jpeg',.96)
}
function rearPhone(x,y,k,ang){
 at(x,y,ang,k,()=>{
  slab(-157,-82,314,164,paper,19,7)
  slab(-139,-67,61,62,navy,11,3)
  for(const j of [-50,-23])el(-119,j,10,10,'#7c9796')
  el(-95,-34,6,6,paper)
 })
}
function walkie(c){
 slab(-7,-24,17,28,'#203950',2,1.2)
 seg(6,-24,6,-34,ink,2.7);box(-5,-21,12,6,aqua,1)
 for(let i=0;i<3;i++){seg(-6,-3*i,-1,-3*i,ink,4);seg(-6,-3*i,-1,-3*i,c,2.7)}
}
function gate(){
 warehouse();light(402,305,269,'#61dddd')
}
function vehicleMirror(){
 slab(61,95,418,150,navy,31,8)
 split(72,105,395,130,()=>{
  box(70,103,399,132,teal);rail(82,98,15,167)
  player('BUS',253,172,5.7,0,'freeze',.36,'shock',{tilt:-.09})
 })
}
function scene05(n){
 active=n
 const canvas=C();g=canvas.getContext('2d');g.lineJoin=g.lineCap='round'
 box(0,0,540,960,ink)
 switch(n){
 case 1:{
  gate()
  player('G03',410,222,3.52,315,'zWalkLurch',.28,'worry',{shadow:true})
  player('GUARD',177,325,4.65,45,'freeze',.22,'fear',{pose(p,h){
   pin05(p,0,-30,73,10,65)
   h[0]=c=>F3Hands.draw(g,'grip',{skin:c,width:8,side:'right',view:45,angle:.85})
  }})
  bars([17,305,502],536);lock(282,535,1.38)
  key05(237,631,.33,1.13)
  for(let i=0;i<3;i++){
   const j=608+i*13
   seg(207,j,237,j-5,ink,17);seg(207,j,237,j-5,'#31384f',12)
  }
  light(305,633,115);break
 }
 case 2:
  factory(47,-119)
  player('LINE',423,663,1.98,225,'stop',.46,'worry',{feet:true})
  player('MATE',243,729,2.4,135,'retreat',.4,'fear',{feet:true})
  player('WORK',69,820,3.03,45,'retreat',.66,'fear',{feet:true})
  conveyor(410)
  box(0,0,540,565,grad(0,565,'#071523fc','#03182941'))
  type('ถ้าเกิดว่า…',270,231,87,amber)
  type('ซอมบี้ระบาดในประเทศไทย',270,299,36,paper,482)
  break
 case 3:
  factory();player('LINE',443,330,2.52,0,'freeze',.35,'worry',{pose:hush})
  player('MATE',91,437,2.48,45,'sneak',.39,'fear')
  player('WORK',257,327,4.56,0,'freeze',.22,'shock',{pose:hush})
  table(637);rearPhone(296,755,.58,-.18)
  label('สมุทรปราการ • วันที่ 1 • 22:45')
  box(0,842,540,118,ink+'df');type('คืนที่ไม่มีใครหลับ',270,911,41,paper,485)
  break
 case 4:
  img('t17',-52,0,800,960);img('straps',-52,0,800,960)
  seg(444,0,444,230,ink,16);seg(444,0,444,230,'#cbb395',9)
  for(const [w,col] of [[22,ink],[13,amber]]){
   seg(444,218,394,302,col,w);seg(444,218,496,302,col,w);seg(394,302,496,302,col,w)
  }
  player('G03',258,431,4.35,45,'rail',.52,'worry',{pose(p,h,a){
   pin05(p,0,31,12,40,-25);a.hands[0]='grip'
  }})
  label('ย้อน  •  อโศก  17:45');break
 case 5:
  img('badge')
  // Keep the existing SH36 badge art and pinch the exposed lower edge.
  at(302,561,-.24,1,()=>{
   seg(-332,93,-78,15,ink,86);seg(-332,93,-78,15,'#99522e',75)
   seg(-194,54,-150,40,paper,83);seg(-205,25,-184,90,'#c9af87',3)
   el(-69,19,55,36,ink);el(-69,19,49,31,'#ac5e35')
   for(let i=0;i<3;i++){
    seg(-61,32+6*i,-12,31+10*i,ink,18);seg(-61,32+6*i,-12,31+10*i,'#ac5e35',12)
   }
   seg(-81,10,-35,-22,ink,34);seg(-81,10,-35,-22,'#c47a48',26)
  })
  label('โรงงาน  •  22:30');break
 case 6:
  home(true);player('JIM',332,376,4,315,'scroll',.4,'worry')
  slab(24,599,492,165,paper,21);type('พี่ ๆ ใครล็อก',270,662,38,ink);type('ประตูโรงงาน?',268,715,38,ink)
  slab(62,790,106,50,teal,22);type('• • •',114,823,23)
  label('22:45   /   กลุ่มกะดึก');break
 case 7:
  gate();player('GUARD',260,370,3.94,0,'wave',.41,'fear',{pose(p,h){
   pin05(p,1,32,66,23,34);h[1]=walkie
  }})
  bars([25,489],673);lock(343,686,.87);break
 case 8:
  bus();player('RUN',313,415,2.94,315,'stop',.27,'shock')
  seat(-65,573,267,true);seat(421,630,252)
  vehicleMirror();break
 case 9:
  gate();split(367,435,159,101,()=>player('GUARD',482,466,1.47,135,'retreat',.26,'fear'))
  player('G03',184,320,4.14,45,'zWalkReach',.35,'anger')
  // Cloud the pupils, keeping the original T16 brow, braids and silhouette.
  el(230,334,14,7,'#e0efc2',.64);el(256,357,5,6,'#e0efc2',.55)
  bars([12,331,504],686);lock(275,706,.86)
  poly('#ffdb9029',406,66,540,65,228,961,0,961);light(466,418,136)
  break
 case 10:
  gate();player('G03',394,369,2.25,135,'zAlertTurn',.13,'worry')
  bars([18,155,292,502],531)
  at(-74,396,-.09,1,()=>{
   slab(0,0,357,372,'#bd9259',20,9);slab(18,25,317,125,'#163442',8)
   slab(235,193,85,119,'#fe533b',8);box(240,238,77,37,paper)
   box(0,308,361,34,'#293e49');light(267,245,152);box(28,366,79,72,ink,13)
  })
  poly('#f9c57372',199,645,249,645,520,960,342,960);break
 case 11:
  railClose(0);break
 case 12:{
  factory(47,-279,-50,1.47)
  player('G03',120,295,2.92,45,'zWalkLurch',.33,'worry')
  el(135,303,10,6,'#dae8b7',.55);el(159,320,4,5,'#dae8b7',.48)
  player('MATE',419,346,3.34,315,'stop',.44,'fear',{pose(p,h,a){
   pin05(p,1,0,62,-34,76);a.hands[1]='open'
  }})
  const x=261,y=616
  at(x,y,-.12,1,()=>{
   slab(-302,16,417,375,teal,13,9);slab(-105,-15,215,148,amber,11)
   el(0,62,73,66,ink);el(0,49,67,60,'#9c3431');el(0,32,65,54,red)
   type('STOP',0,63,23)
  })
  F3Hands.draw(g,'open',{x:306,y:595,width:28,skin:'#f6b475',side:'left',view:180,angle:-2.13})
  break
 }
 case 13:
  factory();player('LINE',61,352,1.85,45,'stop',.27,'worry')
  player('WORK',208,394,2.98,45,'freeze',.2,'fear')
  player('G03',416,337,2.66,0,'zIdleTwitch',.62,'shock')
  table(569);rearPhone(271,720,.66,.09);fx(270,720,1.48);break
 case 14:
  factory(48,-280)
  player('G03',137,340,3.34,45,'zAlertTurn',.06,'worry',{tilt:.48,yaw:45})
  el(151,355,10,5.4,'#dae8b7',.84);el(166,383,4,5,'#dae8b7',.49)
  player('WORK',401,317,3.99,315,'whip',.11,'fear',{tilt:-.47,yaw:315})
  table(564);rearPhone(276,654,.43,-.15);fx(274,652,.9)
  box(0,0,540,162,'#122835');box(0,728,540,239,'#122835')
  seg(0,728,540,728,'#8c6440',18);seg(0,159,540,159,'#bc915f',19)
  break
 case 15:
  factory();player('G03',431,337,3.13,315,'zIdleHunch',.56,'worry')
  el(413,333,10,6,'#dae8b7');el(382,331,4,5,'#dae8b7')
  table(565);phone(206,546,.93,-.17,paper,'#143244',()=>call('แม่'));break
 case 16:
  factory();box(0,0,540,960,'#0523317d')
  phone(262,478,1.24,-.04,paper,'#274354',()=>{
   type('แม่',0,-196,37);seg(-134,-165,134,-165,teal,4)
   bubble('แม่ หนูยังอยู่ข้างใน',-60);bubble('อย่าโทร',33,paper,teal);type('กำลังส่ง…',62,100,20,amber)
   seg(-135,158,135,158,teal,3);type('ข้อความ',-86,201,20,'#8aa6ac')
  });break
 case 17:
  split(0,0,540,471,()=>{
   factory();player('WORK',115,208,3.42,45,'scroll',.45,'fear',{pose:handset(paper)})
   slab(207,123,315,74,'#b9eddc',14);type('แม่ หนูยังอยู่ข้างใน',365,171,27,ink)
   slab(279,220,243,75,ink,14);type('อย่าโทร',398,269,31);type('กำลังส่ง…',452,331,22,amber)
  })
  split(0,480,540,480,()=>{
   home();player('HOME',394,673,3.81,315,'freeze',.4,'fear',{pose:handset('#dc945c',false,true)})
   slab(22,535,263,115,paper,12);type('แม่ หนูยังอยู่',154,584,29,ink);type('ข้างใน',154,622,29,ink)
  });break
 case 18:
  home();player('HOME',213,326,5.03,45,'freeze',.32,'fear',{pose:handset('#dc945c',true)})
  recording('บ้านเรา',639);break
 case 19:
  home();phone(269,464,1.18,.08,'#e9a352','#264957',()=>{
   type('บ้านเรา',0,-200,33);wave(-110,-128);type('น้าอ้อย',-91,-56,22,amber)
   bubble('เดี๋ยวโทร',5,paper,teal);type('ลุงชัย',-96,83,22,amber);bubble('เดี๋ยวโทร',141,paper,teal)
  });break
 case 20:
  factory(48,-160);table(526)
  player('WORK',386,272,3.8,315,'sneak',.37,'fear',{tilt:-.32})
  phone(180,582,.81,.13,paper,'#122f3c',()=>call('ลุงชัย'))
  closeHand(156,750,-.08,.99);break
 case 21:
  factory();table(245);phone(177,516,.6,-.37,paper,'#193342',()=>{
   el(0,-11,45,45,teal);seg(-48,-58,48,37,red,16);type('ปิดเสียง',0,106,37)
  })
  at(290,532,.1,1,()=>{
   slab(0,0,319,229,'#c6d5cc',25,9);slab(14,18,293,189,'#688b91',22)
   el(129,91,99,56,paper);el(66,134,34,24,ink,-.4);el(66,132,31,21,'#e1e5d8',-.4)
   seg(86,127,265,29,ink,21);seg(86,127,265,29,'#d3e9e4',13)
  });fx(328,483,.85);break
 case 22:
  factory(47,-327,-719,2)
  player('G03',268,704,5.18,45,'zWalkDrag',.58,'worry',{feet:true})
  phone(205,770,.37,-1.33);fx(204,773,1.48);break
 case 23:
  factory(48,-108)
  steel(-7,106,125,676);steel(409,99,146,708)
  slab(-4,136,162,53,navy,4);type('ห้องโหลดของ',76,169,20)
  player('G03',264,689,1.87,0,'zIdleTwitch',.62,'shock',{feet:true})
  phone(245,726,.135,1.18);fx(243,725,.52)
  player('LINE',507,551,3.12,225,'retreat',.48,'fear')
  player('WORK',18,617,3.18,135,'sneak',.26,'fear')
  break
 case 24:
  factory();opening(-47);rail(64,85,39,450);box(64,375,40,31,paper)
  player('MATE',210,521,2.13,45,'sneak',.31,'worry')
  player('LINE',416,332,3.47,270,'point',.32,'worry')
  conveyor(813);carton(142,750,.8,-.08);break
 case 25:
  factory();player('MATE',130,285,3.67,45,'shake',.36,'fear')
  phone(350,571,.85,.125,red,'#204351',()=>{
   type('เสียงเรียกเข้า',0,-135,32)
   el(0,-35,46,51,amber);box(-57,-25,114,39,amber);el(0,21,12,12,amber)
   box(-121,96,242,14,aqua,8);el(116,103,23,23,paper);type('100%',0,178,33)
  });break
 case 26:
  dock(true);player('G03',469,714,1.96,270,'zIdleHunch',.51,'worry',{feet:true})
  el(340,336,5,3,'#dae8b7',-.5);phone(397,751,.14,1.31);carton(177,591,.47,-.025);break
 case 27:
  factory(48);phone(287,464,1.12,.085,red,'#173644',()=>{
   type('แม่เพื่อน',0,-202,34);bubble('ขอบใจที่ไปส่งน้อง',-62);bubble('นะลูก',18)
   el(0,190,47,47,red);box(-10,157,20,40,paper,12);seg(-18,195,18,195,paper,6);seg(0,195,0,215,paper,6)
  });break
 case 28:
  factory(47,-200);player('MATE',451,360,2.31,315,'pant',.24,'fear')
  player('WORK',191,282,4.56,45,'freeze',.2,'worry',{pose:handset(red,true)})
  carton(253,911,1.26,-.045);recording('แม่เพื่อน',550);break
 case 29:
  split(0,0,540,369,()=>{
   home();player('HOME',419,202,3.39,315,'scroll',.31,'fear')
   slab(16,87,284,248,'#203d4b',18);type('เพื่อนลูก',109,136,31,aqua);wave(51,185)
   slab(29,220,261,92,paper,12);type('ลูก',70,252,22,teal);type('อย่าโทร',161,290,34,ink)
  })
  split(0,380,540,580,()=>railClose(1));break
 case 30:
  split(0,0,540,369,()=>{
   home();phone(223,424,.99,0,'#dc945c','#173441',()=>{
    type('เพื่อนลูก',-43,-198,31);el(102,-207,34,34,'#38c782')
    g.beginPath();g.arc(107,-213,17,1.33,3.3);g.strokeStyle=paper;g.lineWidth=8;g.stroke()
    wave(-104,-101)
   });closeHand(380,247,.1,.99)
  })
  split(0,380,540,580,()=>railClose(2));break
 case 31:
  dock(true)
  player('G03',328,700,1.88,270,'zWalkLurch',.41,'worry',{feet:true})
  el(201,352,5,3,'#dae8b7',-.52);phone(437,763,.15,1.31)
  // Close insert from the receiving side, looking along the very same rollers.
  split(0,644,540,316,()=>{
   box(0,644,540,317,'#123441');conveyor(882)
   carton(214,823,1.12,-.03,2);steel(4,724,38,213)
  })
  seg(0,644,540,644,ink,9);break
 case 32:{
  dock(false)
  phone(431,760,.14,1.31)
  steel(216,382,76,95);seg(250,396,250,463,'#d9e4dc',15)
  player('MATE',390,351,2.56,270,'freeze',.31,'worry',{pose(p,h,a){
   pin05(p,1,-16,50,-48,33);a.hands[1]='grip'
  }})
  break
 }
 case 33:
  factory(48,-226);steel(-55,107,112,853)
  player('LINE',341,558,.91,180,'flee',.2,'fear',{feet:true})
  player('WORK',167,743,1.53,180,'flee',.27,'fear',{feet:true})
  player('MATE',383,937,2.15,180,'flee',.67,'fear',{feet:true})
  break
 case 34:{
  gate()
  player('MATE',301,585,1.14,0,'flee',.42,'fear',{feet:true})
  player('WORK',219,716,1.54,0,'flee',.37,'fear',{feet:true})
  player('LINE',313,903,2.01,0,'flee',.59,'fear',{feet:true})
  for(let x of [3,61,120,160])rail(x,0,15,960)
  slab(0,452,174,25,teal);split(0,0,176,960,()=>lock(68,474,.72))
  poly('#316577',453,165,540,86,540,928,453,803)
  for(let x of [460,501,535])rail(x,96,15,776)
  steel(444,463,101,35)
  player('GUARD',416,373,1.93,315,'freeze',.24,'fear',{pose(p,h,a){
   pin05(p,1,29,54,42,69);a.hands[1]='grip'
  }})
  steel(490,423,16,175)
  key05(498,535,.17,.74);seg(488,508,510,509,ink,17);seg(488,507,510,507,'#515276',12)
  break
 }
 case 35:
  gate();player('GUARD',87,366,2.99,45,'pant',.35,'worry')
  player('WORK',365,305,3.96,315,'freeze',.44,'worry',{pose:handset(navy,false,true)})
  slab(35,678,469,128,paper,17);type('แม่ หนูออกมาแล้ว',268,737,33,ink);type('ยืมมือถือพี่ยาม',269,778,32,ink);break
 case 36:
  home();player('HOME',207,274,4.55,45,'scroll',.26,'happy',{pose:handset('#dc945c')})
  slab(56,587,428,202,'#153543',25);type('บันทึกผู้ติดต่อ',269,643,24,aqua);type('ลูก อีกเบอร์',269,719,46,paper)
  seg(109,746,421,746,aqua,4);break
 case 37:
  bus();seat(311,492,251,true)
  player('BUS',161,379,4.36,45,'drive',.47,'worry',{pose(p,h){
   h[0]=h[1]=c=>el(0,0,5,5,c)
  }})
  g.beginPath();g.ellipse(395,689,161,110,-.22,0,Math.PI*2)
  g.lineWidth=24;g.strokeStyle=ink;g.stroke()
  seg(265,745,506,713,ink,21);seg(393,726,423,945,navy,40);el(399,728,42,36,ink)
  for(const [x,y] of [[302,612],[454,580]]){
   el(x,y,23,20,ink);el(x,y,20,17,'#e9934b')
   for(let j=0;j<4;j++){seg(x-15+j*9,y-11,x-11+j*9,y+9,ink,12);seg(x-15+j*9,y-11,x-11+j*9,y+9,'#f5ab61',8)}
  }
  break
 case 38:
  floorHatch();player('RUN',372,381,3.88,270,'retreat',.23,'fear',{feet:true})
  at(97,612,-.15,1,()=>{type('ก๊อก',38,14,45,amber);type('ก๊อก',167,85,44,paper)})
  fx(278,533,1.1);break
 case 39:
  bus()
  at(262,829,-.06,.56,()=>{slab(-175,-99,350,198,'#44616b',12);slab(-53,-25,106,50,ink,9);box(-40,-16,80,10,paper,3)})
  player('RUN',350,790,2.24,270,'pant',.55,'fear',{feet:true,tilt:-.82,yaw:270})
  seat(-157,544,304,true);seat(445,626,245);vehicleMirror();break
 case 40:
  box(0,0,540,960,'#040d14');seg(216,361,324,361,amber,5)
  type('EP004',270,455,68,amber);type('รถรับส่ง',270,550,63);break
 default:throw Error('Unknown cue '+n)
 }
 shade05()
 return canvas
}
async function load05(){
 await loadPlates()
 for(const [key,file] of [['t17','far'],['straps','near']]){
  const im=pics[key]=new Image();im.src=path+'T17/'+file+'.png';await im.decode()
 }
}
async function render05(){
 await load05()
 for(let n=1;n<=40;n++)thumbs.push(scene05(n))
}
function recording(name,y){
 slab(48,y,444,104,'#143344',29);type(name,151,y+37,25,aqua,168)
 el(93,y+72,14,14,red);wave(138,y+70);type('0:03',417,y+78,23)
}
// The parcel opening is always to the left of the full-height sliding door.
function dock(open){
 factory(48,-162)
 slab(-12,139,391,593,'#21434c',1,8)
 slab(188,209,176,513,open?'#0a1c26':'#43707a',1,6)
 if(open){
  box(195,217,139,421,'#163442')
  poly('#4a7076',195,624,333,624,364,721,194,721)
 }else for(let i=224;i<720;i+=26)seg(193,i,358,i,ink,4)
 rail(359,176,19,553)
 for(let y=185;y<696;y+=54)poly(amber,359,y,381,y+13,381,y+34,359,y+21)
 slab(91,115,240,65,navy,9);type('ห้องโหลดของ',211,159,29)
 slab(11,431,140,193,ink,4,7)
 for(let x=17;x<149;x+=25)rail(x,420,10,46)
 box(6,459,149,18,paper)
 if(!open){box(23,502,103,53,'#2da297',7);light(72,532,57,'#5ae7c4')}
 split(0,560,251,239,()=>conveyor(676));steel(4,765,38,205);steel(224,765,27,205);steel(242,579,15,200)
}
function railClose(mode){
 factory(48,-165)
 if(mode!==1)player('LINE',mode?544:456,mode?338:335,mode?3.27:2.88,315,'sneak',.27,'worry',{pose(p,h,a){
  pin05(p,1,mode?-8:17,mode?46:47,mode?-40:1,mode?63:63)
  a.hands[1]='open'
 }})
 steel(-2,67,151,401)
 for(let j=0;j<10;j++)seg(0,90+j*37,148,90+j*37,'#142b3b',6)
 box(0,462,137,192,'#051724')
 box(0,438,151,25,paper)
 slab(-12,736,564,273,'#173646',4);rail(28,738,24,220);rail(460,738,24,220)
 conveyor(638)
 const moved=mode===2
 carton(moved?239:291,593,1.02,moved?-.045:-.125,mode?1:0)
 if(mode===1)fx(146,461,.57)
 else{
  // Near forearm passes in front of the rim. The hand touches only the outer corner.
  const ex=moved?518:505,ey=moved?488:470,wx=moved?425:470,wy=moved?543:515
  seg(ex,ey,wx,wy,ink,43);seg(ex,ey,wx,wy,'#f5a653',35)
  F3Hands.draw(g,'open',{x:wx,y:wy,width:18,angle:-2.04,view:180,side:'left',skin:'#ffaf59'})
 }

}
