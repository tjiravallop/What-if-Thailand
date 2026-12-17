// EP001 shot keys. Camera coordinates in 1080 x 1920, feet in F3 world space.
window.frame=async function(i,k,r,assets,poster){
 const c=document.querySelector('canvas'),g=c.getContext('2d'),ink='#102538',sun='#ffcc59',mint='#71efcf'
 const box=(x,y,w,h,color,b=0)=>{g.fillStyle=color;g.beginPath();g.roundRect(x,y,w,h,b);g.fill()}
 function text(s,x,y,size=48,color='white',max=900){
  g.font='bold '+size+'px F3';g.fillStyle=color;g.textAlign='center';g.fillText(s,x,y,max)
 }
 function badge(s,y=329){box(135,y-66,810,96,ink,24);text(s,540,y,50,mint,758)}
 function disk(x,y,r,col){g.fillStyle=col;g.beginPath();g.arc(x,y,r,0,7);g.fill()}
 const names=['02/02A','26/26A','02/Z02','W08/T08','W16/T16','09/09A','W09/T09','W05/T05','05/05A','05/05B','01/01B','13/13A']
 function actor(n,x,y,s,pose='idleBreath',emotion='worry',flip=false,t=.38,prop=''){
  const b=F3Wardrobe.bind(...names[n].split('/')),m=b.sample(pose,t)
  b.draw(g,m,n===2?'infected':emotion,{x,y,scale:s,flip,shadow:true})
  function pos(a){return [x+(flip?-1:1)*s*a.x,y+s*a.y]}
  const [u,v]=pos(m.arm[0].wrist)
  if(prop==='phone'){box(u-12*s,v-47*s,28*s,54*s,ink,6*s);disk(u,v-39*s,3*s,mint)}
  if(prop==='wrap'){
   const e=m.arm[1].elbow,w=m.arm[1].wrist
   const [a,h]=pos(e),[d,l]=pos(w)
   g.save();g.translate((a+d)/2,(h+l)/2);g.rotate(Math.atan2(l-h,d-a))
   box(-24*s,-18*s,48*s,36*s,'#bacbcc',5*s)
   for(let j=-21;j<22;j+=11)box(j*s,-17*s,9*s,34*s,'#fff6de',2*s)
   g.restore()
  }
 }
 function crowd(y,s,panic=false){
  ;[7,11,6,5,10].forEach((n,j)=>actor(n,70+j*245,y+(j%2)*60,s,panic?'runPanic':'idleBreath',panic?'fear':'worry',!panic&&j%2,(j*.19+.24+k*.3)%1))
 }
 function phone(title,lines){
  box(138,421,804,883,ink,65);box(159,447,762,825,'#dfebeb',51)
  box(159,447,762,161,'#1c666a',41);text(title,540,553,55,'white',688)
  lines.forEach((s,j)=>{box(j%2?303:198,675+174*j,582,126,j%2?'#91dfb4':'white',35);text(s,j%2?594:489,755+174*j,46,ink,546)})
 }
 function train(open){
  box(-20,390,1140,991,'#e4eced');box(0,550,1080,440,'#294359')
  box(0,1060,1080,94,'#267595');box(0,1154,1080,33,'#d45737')
  box(179,444,722,937,ink,32)
  for(let j of [-1,1]){
   let x=540+j*open-(j<0?350:0)
   box(x,458,345,908,'#a4bcc6',16);box(x+32,552,281,436,'#213d52',25)
  }
  box(0,1390,1080,530,'#81929f');box(0,1420,1080,29,sun)
 }
 box(0,0,1080,1920,ink)
 let bg=r.bg_plan.split('-')[0]
 if(bg==='END'){box(0,0,1080,1920,'#050a10');text('EP002',540,836,56,mint);text('แชร์ก่อน วิ่งทีหลัง',540,988,84);return}
 if(bg==='OFFICE'){
  box(0,0,1080,1920,'#586e82')
  for(let j=0;j<4;j++){box(j*280,120,254,722,'#ffbf87');box(j*280,530+j*32,254,400,'#244353')}
  box(0,975,1080,840,'#2b4054');box(110,614,506,341,ink,23);text('ข่าวด่วน',363,734,52,sun);text('พบผู้มีอาการผิดปกติ',363,819,40,'white',476)
 }else if(bg==='E5'){
  box(0,0,1080,1920,'#344e61');train(i>=27?350:0)
 }else{
  bg=({T18:'T09',SARDINE:'T09','CAR':'T17',CHAT:'T09'})[bg]||bg
  for(let [layer,url] of Object.entries(assets[bg])){
   if(layer==='pole'||layer==='extra'&&i<3)continue
   let im=new Image();im.src=url;await im.decode()
   let s=Math.max(1080/im.width,1920/im.height)
   g.drawImage(im,(1080-im.width*s)/2,0,im.width*s,im.height*s)
  }
  box(0,0,1080,1920,i<3?'#0e21366a':'#091c3828')
 }
 if(i<3){actor(2,[300,550,790][i]+60*k,1510,1.69,'zWalkDrag','fear',false,.22+k*.42)
  if(i===1){box(40,1190,385,228,ink,46);box(76,1220,317,95,'#65939e',30);box(67,1340,77,33,k?sun:'#c47e4b');box(411,1241,132,170,ink,21)};if(i===0){text('เรื่องสมมติ',540,325,45,sun);badge('ขบวนที่พาเชื้อไปด้วย',436)}
  else badge('วันที่ 7   •   สุขุมวิท')
 }else if(i<6){
  if(i===3)badge('วันที่ 1   •   ศุกร์ 07:00 น.')
  if(i===4)actor(11,390,1730,2.36,'ride')
  if(i===5){box(150+k*130,905,574,245,'#e1e9ed',35);box(459+k*130,930,224,95,ink,15);box(208+k*130,1015,105,33,'#be483e');box(244+k*130,979,33,105,'#be483e');for(let x of [268,604])disk(x+k*130,1152,63,ink);box(320+k*130,868,130,37,k?'#ff6540':'#4dbdff',10)}
 }else if(i<=8){
  if(i===6||i===8&&k)actor(0,i===6?759:491,2020,i===6?2.53:3.25,i===6?'walk':'guard',i===8&&k?'anger':'happy',i===6)
  if(i===7||i===8&&!k)phone('หัวหน้า',['ฝากแก้งานนิดนึงนะ',...(i===8?['ได้ครับ']:[])])
 }else if(i<=11){
  crowd(1350,1.59);actor(2,659,1500,1.75,'zIdleHunch')
  actor(6,184,1640,2.04);actor(7,931,1640,2.04,'idleBreath','worry',true)
  actor(0,466,i===11?2290:1830,i===11?4.2:2.32,i===9?'walk':'idleBreath',i===11?'strain':'worry')
  if(i===10)badge('ขบวนไปพร้อมพงษ์');if(i===9)badge('อโศก   •   17:45 น.',459)
  if(i===11&&k===1){
   box(0,0,1080,1920,'#122e42e8');box(97,609,886,606,'#d0e1df',139);box(126,638,828,548,'#24656a',120)
   g.save();g.translate(511,908);g.rotate(-.14)
   g.fillStyle=sun;g.beginPath();g.moveTo(139,0);g.lineTo(334,-113);g.lineTo(310,125);g.fill()
   g.beginPath();g.ellipse(0,0,231,117,0,0,7);g.fill();disk(-126,-17,25,ink);disk(-134,-24,8,'white')
   g.strokeStyle=ink;g.lineWidth=9;g.beginPath();g.arc(-165,16,42,.2,1.7);g.stroke();g.restore()
   text('พื้นที่ส่วนตัว',540,520,62,sun)
  }
 }else if(i<20){
  crowd(1340,1.44)
  if(i===12){actor(2,724,1540,1.96,'zIdleHunch');actor(6,310,1650,2.16,'idleBreath','worry');actor(0,51,1880,2.65)}
  else if(i===16||i===17){actor(6,965,1670,2.05,'idleBreath','shock',true);actor(i===16?0:11,k?402:180,2020,3.21,k?'hurtStagger':'guard','shock',false,k?.24:.4)}
  else{
   let contact=[15,18,19].includes(i)
   actor(2,contact?(i===19?921:1120):1050,contact?(i===19?1840:1990):1830,2.93,contact?'zBiteLunge':'zIdleHunch','fear',true,contact?(k?.13:.47):.21)
   actor(i===13||i===18?3:i===19?4:1,contact?(k?369:118):167,1830,2.8,contact&&k?'hurtStagger':'guard',contact?'fear':'worry',false,contact&&k?.25:.37)
   if(i===13)actor(5,110,1980,2.56,'guard','worry',false,.31,'phone')
   if(contact){box(498,0,86,1920,'#436277');box(507,0,21,1920,'#bdd4d5');if(!k)text('!',540,642,145,sun);badge(['กัดที่แขนซ้าย','', '', 'กัดที่หลังมือขวา','กัดที่ต้นแขนขวา'][i-15])}
  }
 }else if(i===20){
  box(112,383,856,945,ink,85);box(161,434,758,846,'#466576',57)
  for(let j=0;j<12;j++)disk(302+j%4*154,884+Math.floor(j/4)*139,60,'#ccdfda')
  disk(540,667,83,'#ee784f');text('Z',540,688,70,ink);box(311,395,458,43,sun);badge('ประตูยังปิดอยู่')
 }else if(i<=24){
  crowd(1270,1.41,i>21)
  actor(6,143,1720,2.02,i===21?'idleBreath':'runPanic','fear',false,.2+.45*k)
  actor(11,856,1880,2.53,i===22?'runPanic':'waveCall','shock',i!==22,.38+.28*k)
  if(i===24){box(0,0,1080,1920,'#0b2435ac');badge('สถานีต่อไป   •   พร้อมพงษ์',909)};if(i>=23)badge('E4  อโศก   →   E5  พร้อมพงษ์',343)
 }else if(i<=30){
  if(i===25)crowd(1590,1.96)
  if(i===26){actor(0,545,1530,1.98,'waveCall','fear');box(221,550,648,440,'#5fc5ed35');box(526,452,27,929,ink);actor(6,188,1970,2.71,'guard','shock')}
  if(i===27||i===28){actor(2,540,1325,1.5,'zIdleHunch');actor(7,754,1570,2,'runPanic','fear',false,.28+.39*k);actor(6,351,1770,2.48,i===28?'koCollapse':'runPanic','shock',true,i===28?.76:.21+.4*k)}
  if(i===29){actor(8,318,1740,2.52,'waveCall');actor(9,858,1670,2.28,'guard','worry',true,.36,'phone')}
  if(i===30){actor(3,209,1610,2.13,'wrist','strain');actor(4,795,1610,2.13,'guard','worry',true);actor(1,443,1990,2.52,'idleBreath','worry',false,.3,'wrap')}
  badge('E5   พร้อมพงษ์   •   17:50 น.')
 }else if(i>=32&&i<=34){
  box(0,0,1080,1920,'#11233dca')
  if(i===32){let im=new Image();im.src=poster;await im.decode();box(217,275,646,1070,ink,52);g.drawImage(im,255,307,570,1013);badge('ฟ้าใส   •   ส่งวิดีโอแล้ว');disk(540,841,80,'#15293ac9');text('▶',540,866,67)}
  else{phone(i===33?'ส่งต่อวิดีโอ':'ป้าจิ๋ม  •  ผู้ดูแลกลุ่ม',i===33?['เพื่อน','ออฟฟิศ',...(k?['ครอบครัว']:[])]:['หมู่บ้านของเรา',k?'ส่งแล้ว':'ส่งวิดีโอ'])}
 }else{
  crowd(1250,1.28)
  actor(1,486, i===36?2370:1800,i===36?4.17:2.63,i===31?'guard':'walk','worry',false,k?.63:.21,i===31?'phone':'wrap')
 }
}
