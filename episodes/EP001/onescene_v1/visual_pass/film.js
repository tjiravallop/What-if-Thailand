const cv=document.querySelector('canvas'),c=cv.getContext('2d',{alpha:false}),im={},rigs={}
const {sin,cos,PI}=Math,ink='#141727',cream='#fff3cd',lime='#b7e660',skin='#ecae71'
async function init(images){
 await Promise.all([F3Rig.ready,F3Wardrobe.ready,...Object.entries(images).map(([k,url])=>{let i=im[k]=new Image();i.src=url;return i.decode()})])
}
const box=(x,y,w,h,color,r=0)=>{c.fillStyle=color;c.beginPath();c.roundRect(x,y,w,h,r);c.fill()}
function line(x,y,X,Y,col,w){c.beginPath();c.moveTo(x,y);c.lineTo(X,Y);c.lineWidth=w;c.lineCap='round';c.strokeStyle=col;c.stroke()}
function dot(x,y,r,col,h=r){c.fillStyle=col;c.beginPath();c.ellipse(x,y,r,h,0,0,7);c.fill()}
function txt(str,x,y,size,col=cream){c.font='bold '+size+'px "Noto Sans Thai"';c.fillStyle=col;c.textAlign='center';c.fillText(str,x,y)}
function at(x,y,a,k,fn){c.save();c.translate(x,y);c.rotate(a);c.scale(k,k);fn();c.restore()}
function pic(id,x,y,w,h=w*im[id].height/im[id].width){c.drawImage(im[id],x-w/2,y-h/2,w,h)}
let f,t,n,q
function scene(id,x=0,z=1){pic(id,270+x,480,880*z,1056*z);box(-70,-70,680,1100,'#14213722')}
function rain(){for(let i=0;i<100;i++){let y=(i*71+f*(15+i%10))%1150-110,x=(i*151-y*.19)%820-90;line(x,y,x-4,y+23,'#e5f7ff55',1+i%2)}}
function actor(id,x,y,k,a=0,key='idleBreath',u=f/58,face='worry',edit=null,roll=0){
 let pair=id==='z'?['05','Z05']:[id,id[0]=='W'?'T'+id.slice(1):id+'A']
 let rig=rigs[id]??=F3Wardrobe.bind(...pair)
 u-=Math.floor(u)
 let m=rig.sample(key,u),p=F3Motion.project(a,key,u,rig,m,{elevation:.09})
 dot(x,y,50*k,'#0b12284d',9*k)
 if(edit)edit(p)
 at(x,y,roll,k,()=>P9.drawPart(c,{angle:a,face:id==='z'?'infected':face,pair:pair.join('/'),motion:key},p,'motion'))
 return p
}
function arm(p,i,x,y,b=0){let l=p.arms[i]; l.hand[0]=x;l.hand[1]=y;l.elbow[0]=(l.sh[0]+x)/2+b;l.elbow[1]=(l.sh[1]+y)/2+24;l.layer=999}
function finger(x,y,a=0,k=1){at(x,y,a,k,()=>{
 for(let [w,col] of [[52,ink],[45,'#b76744'],[37,skin]]){line(0,0,4,116,col,w);line(5,113,47,248,col,w*2.4);line(30,105,55,167,col,w);line(61,120,85,181,col,w);line(91,139,107,188,col,w*.9)}
 dot(0,5,13,'#f7c598',18);line(-11,47,9,44,'#ae623f',2)
})}
function radio(x,y,w,a=0){at(x,y,a,1,()=>pic('front',0,0,w))}
function phone(x,y,w,id,a=0){at(x,y,a,w/300,()=>{box(-161,-279,322,568,'#0c1222',27);box(-157,-277,314,560,'#738197',24);box(-155,-275,310,556,ink,24);pic(id,0,0,298,534)
 if(id==='phone_feed_1809_warning'){
 c.save();c.beginPath();c.rect(-123,-4,246,125);c.clip()
 c.drawImage(im.replay,0,175,540,275,-123,-4,246,125);c.restore()
 }})}
function frame(i){
 f=i;let s=sample(f);n=+s.shotId.slice(1);t=s.phase;q=s.channels
 c.resetTransform();box(0,0,540,960,ink)
 let dx=sin(f*.1)*3,dy=cos(f*.14)*3
 at(270+dx,480+dy,.006*sin(f*.1),1.025+.045*t,()=>{
 c.translate(-270,-480)
 if(n<=5)openScene()
 else rest()
 })
 let v=c.createRadialGradient(270,420,145,270,440,580);v.addColorStop(0,'#08132900');v.addColorStop(1,'#050f225e');box(0,0,540,960,v)
 return cv.toDataURL('image/jpeg',.94).split(',')[1]
}
function grab(t){
 scene(15,110,1.24)
 actor('26',380,1240,4,315,'idleBreath',.3+t*.3,'fear',p=>arm(p,1,-32,-115,21))
 actor('z',105-42*(1-t),1200,3.9,45,'zWalkLurch',.23,'infected',p=>arm(p,0,30+15*t,-109,-8))
}
function openScene(){
 if(n==1){
 let j=q.cameraStagger
 at(270+35*j,480+40*j,-.13*j,1.11,()=>{
 c.translate(-270,-480);scene(15,-172)
 actor('26',361,704,1.55,315,'pickupLow',.28+t*.2)
 actor('z',-85+260*t,720,1.84,45,'zWalkLurch',t)
 for(let h=0;h<4;h++){
 let u=(t*.96+h*.25)%1
 actor(['07','01','03','13'][h],250+(h%2?-1:1)*(55+420*u*u),706+530*u,1.15+3*u*u,0,'runPanic',t*3+h*.26,'fear')
 }
 line(-30,900,222,580,ink,30);line(-30,900,222,580,'#b4c8d0',20);line(-30,895,222,575,'white',4)
 finger(65-160*(1-q.railGrip),760+115*(1-q.railGrip),-.67,1.2);rain()
 })
 box(36,69,268,51,'#101522cc',9);dot(57,93,6,'#fe5142');txt('อโศก  17:50  •  เหตุการณ์สมมติ',185,102,17)
 }else if(n==2){
 let r=sample(f).source
 if(r)grab(sample(r.frame).channels.guardGrip)
 else if(f<62)at(270,480,-.23*sin(t*4),1.28,()=>{c.translate(-270,-480);grab(1)})
 else{grab(.8);pic('phone_feed_1750_asok_overlay',270,480,540,960);finger(435-272*q.scrubBack,776,.18)}
 }else if(n==3){
 scene(15,50);actor('z',340,1320,5,0,'zWalkLurch',.48+t*.18);radio(225+61*t,285+355*q.radioFall**2,164,t*1.9);pic('phone_feed_1750_asok_overlay',270,480,540,960)
 }else if(n===4){
 scene(17,-45);actor('02',267,1920,7,0,'idleBreath',t*.5,'worry',p=>{p.face[1]+=5-9*q.lookMap;p.headRoll=.07-.17*q.lookMap;arm(p,0,-12,-153,-24)})
 backPhone(186,734+50*q.lookMap,-.09);finger(288,716+55*q.scroll,.06,.92)
 }else{scene(17);pic('sign_route_strip_e4_e5_overhead',531,347,1390);finger(277+4*sin(f*.15),450,.16,2.1)}
}
function backPhone(x,y,a){at(x,y,a,1,()=>{box(-103,-189,206,378,'#8fa7af',25);box(-100,-185,199,372,'#1d293e',23);box(-89,-172,91,93,'#405067',16);for(let [a,b] of [[-65,-146],[-65,-106],[-26,-126]]){dot(a,b,18,ink);dot(a,b,11,'#324159');dot(a-3,b-4,4,'#9aaac2')}})}
function rest(){
 if(n<19)street()
 else later()
}
function skewer(x,y,a,count=3){
 at(x,y,a,1,()=>{line(0,40,0,-144,'#78432c',8);line(0,40,0,-144,'#f6c582',4)
 for(let j=0;j<count;j++){let h=-44-39*j;dot(0,h,21,ink);dot(0,h,19,'#bc5826');dot(-3,h-4,15,'#f3a74d');dot(-8,h-11,5,'#ffd995');line(-14,h+1,11,h-6,'#99421b',4)}
 })
}
function street(){
 if(n<=8){
 scene(19,-40*t,1.09)
 pic('bus',585,423,1290)
 box(352,261,163,320,ink,6);box(364,275,118,295,'#4b3d42')
 for(let i=0;i<3;i++)box(357,522+i*24,144,9,'#ecb771')
 line(478,280,478,568,'#bbb8b3',9)
 if(n===8){
 box(-50,-70,660,396,'#354055')
 for(let j=0;j<7;j++){
 let x=(j*188+t*798)%1316-323
 box(x,48,183,191,'#dbdacf');box(x+13,61,158,98,'#36435a',8)
 box(x,176,183,34,'#994333')
 }
 box(-50,235,680,87,'#353747');box(-50,253,680,7,'#bcb39e')
 box(415,265,49,271,'#343949')

 let g=c.createRadialGradient(620-810*t,190,5,620-810*t,190,231);g.addColorStop(0,'#fff7bc');g.addColorStop(1,'#ffe2a300');box(0,0,540,313,g)
 }
 let take=q.receiveSkewer||0,back=n===7?Math.min(1,t*1.3):0
 let rx=n===6?435-78*Math.min(1,t*3):350+107*back
 if(n!==8){
 actor('01',rx,790-back*210,1.9-back*.66,n===7&&t>.36?135:315,n===6&&t>.34?'idleBreath':'walk',t*1.6,'worry',p=>{if(back<.58)arm(p,0,-40,-124-45*take,-7)})
 let x=rx-76
 if(back<.66)skewer(x,n===6?552-88*take:510-95*back,-.24,n===7?1:3)
 if(n===7)box(356,261,150*q.foldDoor,319,'#8d3331')
 }
 actor('08',96,826,2.17,45,'idleBreath',t,'worry',p=>{arm(p,0,72-22*take,-128,8);p.headRoll=-.23*(q.lookTrain||0)})
 pic('cart',111,768,438)
 for(let i=0;i<4;i++)at(56+i*32,664,-.63+.56*(q.turnSkewer||0),.48,()=>skewer(0,0,0))
 for(let j=0;j<7;j++)dot(82+j*12+18*sin(t*6+j),619-(t*155+j*32)%170,20,'#fff7e519',48)
 }else if(n<=13){
 if(n===13){grab(q.guardGrip);radio(231,738+187*(1-q.radioGripL),86,.7+t*.23);return}
 scene(15,140,1.3)
 if(n===9){
 for(let j=0;j<6;j++){
 let a=q.backPressure
 actor(['13','03','07','01','08','02'][j],60+77*j+(j<3?52:-60)*a,618+43*j,1.23+.21*j,j>2?315:45,'walk',.4*t+j*.28,'fear',p=>p.headRoll=-a*.13)
 }
 }else if(n===10){
 box(50,64,452,684,'#162431',10);pic(17,276,367,425,589)
 for(let i of [-1,1]){let x=268+i*(110+182*Math.min(1,t*3));box(x-111,55,222,657,'#bbc6cd');box(x-93,125,186,299,'#24323f',24);box(x-110,540,220,89,'#3b5581')}
 let l=q.hipStumble,r=q.shoulderFollow
 actor('z',274-108*l,798+100*l,2.62+.8*l,0,'zWalkLurch',.18+t*.76,'infected',p=>{arm(p,0,-28,-128-10*q.beltContact,-27)},.34*r)
 radio(210-108*l+113*r,430+85*l+359*Math.max(0,t-.73)*4,65,r*.56)
 }else if(n===11){
 scene(15,160,1.9)
 for(let i=0;i<4;i++)line(-60,672+54*i,600,568+54*i,[ink,'#abb2b9','#eccc75',ink][i],41)
 let x=249+38*t,y=70+530*q.radioFall**2-49*Math.abs(sin(q.pinkTapeUp*PI))
 line(4,218,x-15,y+91,ink,6);radio(x,y,212,1.37*q.radioFall+.3*q.pinkTapeUp)
 }else{
 actor('02',277,2020,7.5,0,'idleBreath',t,'shock',p=>{p.face[1]+=6*q.chinDown;p.headRoll=.15*q.lookDown})
 backPhone(287,855-95*t,.05)
 actor('26',670-223*q.orangeIn,1600,5,315,'pickupLow',.34+.1*t)
 }
 }else{
 scene(19,67-86*t)
 if(n===15||n===18){
 for(let i=0;i<4;i++){
 let x=131+(i%2)*365-56*t,y=438+i*96
 pic(i%2?'pink':'taxi',x,y,457)
 if(n===15&&q.brakeLights>i*.23)dot(x-191,y+23,14,'#ff4f39')
 }
 actor('07',602-780*t,n===18?800:919,n===18?1.3:2.31,315,'runPanic',t*3.3,'fear')
 if(n===18){let l=q.routeStop;line(58,484,58+149*l,484,'#ff6745',10);dot(58+149*l,484,15,'#ffce77');if(l===1){line(182,457,230,508,'#ff6042',12);line(182,508,230,457,'#ff6042',12)}}
 }else{
 let d=q.duck||0,door=n===16?q.rightHandle:1-q.closeTaxi
 pic('taxi',280,634+9*(q.suspension||0),842)
 if(door>.1){box(126,486,182,242,'#181c28',18);box(122-105*door,484,113*door,244,'#238769',12);box(133-102*door,494,95*door,95,'#354455',9)}
 let X=n===16?50+t*169:222
 if(n===16||t<.57){
 actor('W08',X,830-d*94,2.17-.67*d,135,n===16?'walk':'pickupLow',n===16?t*1.3:.1+d*.31,'worry',p=>arm(p,0,31,-117,-15))
 box(X+51,555-13*d,36,33,'#f8e4be',9);line(X+54,565-13*d,X+82,574-13*d,'#b99e78',3)
 }
 if(n===16)actor('26',282+383*t,941,2.79,45,'walkHeavy',t*1.58,'strain',p=>arm(p,0,25,-175,-24))
 }
 rain()
 }
}
function hero(face,pitch,roll,scale=7,x=270){
 actor('02',x,350+scale*224,scale,0,'idleBreath',f/63,face,p=>{p.face[1]+=pitch;p.headRoll=roll})
}
function displayMap(){
 let count= n===35?q.station1:n===36?q.fingerStop:n===37?3+q.station4+q.station5:n===38?5:5+q.door6
 let y=n===38?895*q.lowerPhone:0
 scene(n===38?24:17)
 if(n===38)pic('sign_e5_phromphong',270,323,441)
 at(270,465+y,.021*sin(f*.12),1,()=>{
 box(-231,-451,462,905,'#8795a5',44);box(-225,-445,450,893,ink,40);box(-208,-424,416,853,'#1c293f',29)
 box(-45,-414,90,18,'#0d1422',15)
 txt('สายสุขุมวิท',0,-334,34);txt('BTS   /   SUKHUMVIT LINE',0,-301,16,'#99b5cc')
 line(-125,-227,-125,247,'#455571',9)
 line(-125,-227,-125,-227+95*Math.max(0,count-1),lime,9)
 ;['บางจาก','อ่อนนุช','พระโขนง','เอกมัย','ทองหล่อ','พร้อมพงษ์'].forEach((l,i)=>{
 let Y=-227+i*95,on=i+1<=count,col=on?lime:'#687a93'
 dot(-125,Y,25,col);txt(''+(i+1),-125,Y+9,23,ink);txt(l,-20,Y+9,24,on?cream:'#8e9bb1')
 box(84,Y-29,73,59,col,8);let open=on?12:0
 for(let d of [-1,1])box(109+d*(12+open),Y-22,23,45,ink,4)
 })
 txt(Math.floor(count)+' / 6',0,361,46,lime)
 if(n===36)finger(94,-202+95*(count-1),-.35,1.7)
 })
}
function later(){
 if([22,23,27,31].includes(n)){
 scene(n===22?17:19)
 let s=q.swipe??q.reversePost??q.shareReveal??q.volumeUp??0
 if(n===31){
 hero(q.jaw>.6?'shock':'worry',4,.035,8)
 backPhone(289,871-136*s,-.07)
 finger(390,788-101*s,-.2,.86)
 }else{
 let w=n===23?505:n===27?358:304
 let x=270+13*sin(t*3),y=493-47*s
 phone(x,y,w,n===27&&s>.46?'phone_feed_1733_clip_map':'phone_feed_1809_warning',-.045+.026*t)
 finger(356+40*cos(4*t),n===27?400+215*s:725-240*s,-.24,1.23)
 }
 }else if(n===24){
 scene(17);pic('sign_route_strip_e4_e5_overhead',476,306,1350)
 let x=64+165*q.greenE5
 dot(x,310,28,'#a8ef4255');dot(x,310,12,lime)
 if(q.bikeRoute){line(x,403,x,403+234*q.bikeRoute,lime,8);dot(x,425+232*q.bikeRoute,102,'#172437');pic('bike',x,416+232*q.bikeRoute,155)}
 }else if(n===25){
 scene(16,-65*t,1.06)
 pic('gate',250,612,383)
 let g=q.green?'#91ed71':'#ffc657'
 dot(255,320,56,ink,29);dot(255,320,48,g,20)
 at(353,494,-1.46*q.barrier,1,()=>{box(-5,-13,354,26,ink,10);box(0,-10,350,20,'#d6dce4',10)})
 at(349,70+236*q.tapCard,.17,1,()=>{box(-161,-28,221,98,ink,13);box(-155,-22,209,85,'#366582',9);txt('BTS',-94,35,23);line(-24,32,29,32,lime,9);finger(25,-14,-1.43,1.1)})
 }else if([26,28,33,39,44].includes(n)){
 scene(n===26?16:n===33?17:19,42*sin(t),1.26)
 let r=q.relax||0,sw=q.swallow||0,h=q.lookDown||0
 let emotion=n===26&&q.halfSmile>.63?'smirk':n===28&&q.browR>.55?'fear':n===39&&t>.23||h>.4?'shock':'worry'
 hero(emotion,r*2+sw*3+h*6,.072*sin(t*4)+.22*(q.earTilt||0),n===44?5.2:6+1.3*t,n===44?332:273)
 if(n===26)backPhone(120,1215-336*q.retrievePhone,.13)
 if(n===28)backPhone(147,785+87*q.brake,.12)
 if(n===44)actor('W05',32,1888-25*q.shoulderTwitch,6.4,180)
 if(n!==33&&n!==26)rain()
 }else if(n===29||n===32){
 scene(17,45,1.14)
 line(110,-10,110,970,ink,22);line(110,-10,110,970,'#a2b2bb',15);line(107,-10,107,970,'#f2f4db',4)
 actor('01',437,731,1.43,315,'idleBreath',t,'worry',p=>p.headRoll=-.17*(q.lookPA||0))
 let x=273+17*sin(f*.12),v=q.raiseRadio
 actor('05',x,1031,3.66,0,'idleBreath',f/52,'strain',p=>{arm(p,0,-25,-121-65*v,-21);arm(p,1,(110-x)/3.66,-145,5);p.headRoll=.12*sin(f*.12)})
 radio(x-80,571-229*v,103,-.23);box(35,78,197,47,'#121729ce',8);dot(58,101,6,'#fc443c');txt('17:33  •  ในขบวน',146,111,19)
 }else if(n===30){
 scene(17);actor('05',220,1840,6,0,'idleBreath',t,'strain')
 radio(271+q.tremble*8*sin(f),440,367,-.15);finger(416-23*q.PTT,483,.07,2.5)
 }else if(n===34){
 scene(17);box(-20,-50,580,500,'#455368');box(-15,25,570,399,'#c7ccbe')
 dot(270,201,149,ink);dot(270,201,138,'#697077')
 for(let i=-11;i<=11;i++)for(let j=-11;j<=11;j++)if(i*i+j*j<124)dot(270+11*i,201+11*j,3.5,ink)
 at(254,-8,-.91+1.92*q.strapPass,1,()=>{line(0,0,0,386,ink,28);line(0,0,0,386,'#a7aaa4',19);line(0,378,78,531,cream,23);line(0,378,-78,531,cream,23);line(-78,531,78,531,cream,23)})
 box(64,486,412,113,ink,14);txt('สถานีต่อไป   NEXT STATION',270,528,22);if(q.showStation)txt('E10   บางจาก',270,577,36,lime)
 }else if([35,36,37,38,40].includes(n))displayMap()
 else if(n>=41&&n<=43){
 scene(19,-70*t)
 pic('sign_e5_phromphong',244,147,274)
 let bike=n===41?0:n===42?t:1
 pic('bike',312+570*bike,607,304)
 for(let i=0;i<6;i++)actor(['13','01','03'][i%3],(i%2?1:-1)*(235-88*(q.mergeQueue||0))+274,553+i*31,1+i*.1,180,'walk',t+i*.19)
 let step=n===43?Math.min(t,.52):0
 actor('W05',303+99*step,843-77*step,2.1,180,n===43&&t<.48?'walk':'idleBreath',step*2+f/86)
 actor('02',149+(q.mergeQueue||0)*90+(q.frontSteps||0)*23+73*step,1036-98*step,2.55,135,n===41||n===43&&t<.59?'walk':'idleBreath',t*1.83)
 rain()
 }else throw Error('unknown shot '+n)
}
