// F3 P0 | T09. One canvas per movable element in screen registration.
const W=1080,H=1920, ink='#17172d'
function canvas(w=W,h=H){return Object.assign(document.createElement('canvas'),{width:w,height:h})}
let plates, layers, g, meta
async function loadT09(urls){
 plates=urls.map(src=>Object.assign(new Image(),{src}))
 await Promise.all([F3Rig.ready,F3Wardrobe.ready,...plates.map(p=>p.decode())])
}
function layer(name){
 const c=canvas()
 layers[name]=c
 g=c.getContext('2d')
 g.lineJoin='round'
}
function path(color,d,stroke=0){
 const p=new Path2D(d)
 g.fillStyle=color;g.fill(p)
 if(stroke){g.strokeStyle=ink;g.lineWidth=stroke;g.stroke(p)}
}
const cast={G01:'26/26A',G03:'W16/T16',Z01:'02/Z02',FAH:'09/09A',TON:'02/02A',DAN:'W09/T09',G02:'W08/T08',YUM:'W05/T05',passenger:'13/13A'}
function actor(id,u,v,s,pose='idleBreath',emotion='worry',flip=false,t=.38,arms={},part='all'){
 if((id==='G01'||id==='Z01')&&part==='all'){
  for(const split of ['back','front'])actor(id,u,v,s,pose,emotion,flip,t,arms,split)
  return
 }
 const b=F3Wardrobe.bind(...cast[id].split('/')),m=b.sample(pose,t)
 const k=flip?-s:s,x=u-k*m.ear.x,y=v-s*m.ear.y
 // R02: plant the leading feet without moving the torso or changing bone lengths.
 const stance=id==='G03'&&pose==='waveCall' ? [-6,-44] :
              id==='G01'&&pose==='guard'&&emotion==='worry' ? [12,-88] : null
 if(stance)m.leg.forEach((l,j)=>{
  const dist=(a,b)=>Math.hypot(a.x-b.x,a.y-b.y)
  const thigh=dist(l.hip,l.knee),shin=dist(l.knee,l.ankle)
  const dx=stance[j]-l.ankle.x
  for(const joint of [l.ankle,l.toe,l.heel])joint.x+=dx
  const d=dist(l.hip,l.ankle),along=(thigh**2-shin**2+d**2)/(2*d)
  const off=Math.sqrt(thigh**2-along**2)
  if(!Number.isFinite(off))throw Error('Foot target out of reach')
  const a=(l.ankle.x-l.hip.x)/d,b=(l.ankle.y-l.hip.y)/d
  l.knee={x:l.hip.x+a*along+b*off,y:l.hip.y+b*along-a*off}
 })
 const pt=a=>[Math.round(x+k*a.x),Math.round(y+s*a.y)]
 for(const [i,[ex,ey,wx,wy,hand]] of Object.entries(arms)){
  const a=m.arm[i]
  if((id==='G01' && !(pose==='idleBreath' && i==='1'))||id==='TON'){a.fist=false;a.palm=b.sample('waveCall',.4).arm[i].palm}
  if(id==='G03'&&i==='0'){a.fist=true;delete a.palm}
  a.elbow={x:(ex-x)/k,y:(ey-y)/s}
  a.wrist={x:(wx-x)/k,y:(wy-y)/s}
  a.hand=hand??Math.atan2((wy-ey)/s,(wx-ex)/k)-Math.PI/2
 }
 if(id==='Z01'&&pose==='zBiteLunge'){
  m.arm[0].fist=true
  delete m.arm[0].palm
 }
 layer(id+(part==='all'?'':'_'+part))
 b.draw(g,m,id==='Z01'?'infected':emotion,{x,y,scale:s,flip,shadow:false,layer:part})
 meta.actors[id]={...(stance?{legs:m.leg.map(l=>[pt(l.hip),pt(l.knee),pt(l.ankle)])}:{}),pair:cast[id],pose,t,emotion:id==='Z01'?'infected':emotion,flip,x,y,scale:s,arms:m.arm.map(a=>[pt(a.shoulder),pt(a.elbow),pt(a.wrist),a.hand])}
}
function compose(i){
 layers={};meta={actors:{}}
 const [z,cx,cy]=[[1.65,859,875],[2.16,950,875],[1.68,770,880]][i]
 meta.camera={zoom:z,center:[cx,cy]}
 function plate(name,index,a=0,w=1600){
  layer(name)
  g.drawImage(plates[index],a,0,w,H,540+(a-cx)*z,960-cy*z,w*z,H*z)
 }
 plate('far',0)
 if(i!==1)plate('mid',1) // SH01 tight crop excludes every T09 mid pixel.
 if(i===0){
  actor('G02',780,772,2.76,'idleBreath','worry',true)
  actor('G03',518,694,3.05,'waveCall','fear',true,.4,{0:[348,808,348,605,3.14],1:[508,1045,448,1230]})
  point()
  actor('Z01',808,902,3.18,'zIdleHunch','infected',true)
  actor('G01',201,763,3.15,'guard','worry',false,.38,{0:[448,1079,703,1138],1:[225,1180,320,1402]})
 }else if(i===1){
  actor('FAH',485,643,3.15,'guard','fear',false,.38,{0:[566,963,624,787],1:[445,995,414,1118]})
  phone()
  actor('G01',126,755,4.03,'guard','shock',false,.38,{0:[359,1070,646,1025],1:[125,1210,235,1500]})
  actor('Z01',693,875,4.03,'zBiteLunge','infected',true,.47,{0:[678,1270,463,1086],1:[750,1305,559,1128]})
 }else{
  actor('G03',685,686,2.95,'idleBreath','fear',true)
  actor('DAN',134,702,2.99,'idleBreath','shock')
  bag()
  actor('TON',398,820,3.16,'hurtStagger','shock',false,.4,{0:[566,1138,629,956],1:[532,1179,655,1096]})
  actor('G01',800,801,3.14,'idleBreath','fear',false,.38,{0:[784,1215,944,1080],1:[985,1205,884,1148]},'back')
  actor('G01',800,801,3.14,'idleBreath','fear',false,.38,{0:[784,1215,944,1080],1:[985,1205,884,1148]},'front')
 }
 plate('pole',2,1000,600);plate('rail',2,0,1000)
 if(i===1){
  layer('Z01_grip')
  path('#82783f','M496 1083L453 1102 418 1086 397 1032 414 1008 426 1007 437 994 451 997 472 990 491 1004 490 1034 518 1056Z',9)
  path('#bab16a','M411 1026L429 1012 447 1050 434 1059Z M438 1005L451 1003 463 1039 455 1044Z M463 1001L478 1006 483 1034 473 1035Z')
  shoulder()
 }
 if(i===2)grip()
 if(i!==1){
  layer('commuter')
  path('#282440','M-20 1190 L81 1270 154 1382 178 1720 247 1922H-20Z',11)
  path('#46416a','M0 1220 L73 1278 148 1381 67 1353 25 1529Z')
  path('#4dc6bf','M0 1210 L75 1270 148 1383 58 1286Z')
 }
 light()
 tooth()
 if(i===1){
  const alpha=(x,y)=>layers.foreground_shoulder.getContext("2d").getImageData(x,y,1,1).data[3]
  meta.probes={mouth:[581,1029],eye:[593,940]}
  if(!alpha(...meta.probes.mouth)||alpha(...meta.probes.eye))throw Error("Occlusion check")
 }
 meta.layers=Object.keys(layers)
 return meta
}
function phoneShoulder(){
 const overlay=canvas(),prev=g
 g=overlay.getContext('2d')
 g.lineJoin='round'
 shoulder(true)
 g=prev
 return overlay
}
function encode(name){
 if(name==='phoneShoulder')return phoneShoulder().toDataURL().split(',')[1]
 if(layers[name])return layers[name].toDataURL().split(',')[1]
 const c=canvas(),ctx=c.getContext('2d')
 for(const [id,l] of Object.entries(layers)){
  if(name.startsWith('pov') && id.startsWith('FAH'))continue
  ctx.save()
  if(name.startsWith('pov')){
   // Separate 2.5D sightline preview from the same side of the aisle.
   const dx=({far:-54,mid:-38,pole:-106,rail:-106,foreground_shoulder:-42})[id]??0
   ctx.translate(dx-48,-96);ctx.scale(1.15,1.15)
  }
  if(name.startsWith('pov') && id==='foreground_shoulder'){
   ctx.drawImage(phoneShoulder(),0,0)
  }else ctx.drawImage(l,0,0)
  ctx.restore()
 }
 if(name==='small'||name==='povSmall'){
  const sm=canvas(360,640),a=sm.getContext('2d');a.imageSmoothingQuality='high';a.drawImage(c,0,0,360,640)
  return sm.toDataURL('image/jpeg',.94).split(',')[1]
 }
 return c.toDataURL('image/jpeg',.96).split(',')[1]
}
function phone(){
 layer('FAH_phone')
 path(ink,'M571 638L670 631 682 802 579 811Z',9)
 path('#496381','M578 646L663 639 676 793 587 802Z')
 path('#31405b','M578 646L663 639 585 778Z')
 path(ink,'M585 652H623V695H588Z')
 path('#56dcd5','M594 659H607V672H594Z')
 path('#ffbb6a','M570 757L579 750 601 790 592 823 573 812Z',6)
}
function bag(){
 layer('DAN_bag')
 path('#322338','M32 851 Q89 772 180 875 L308 1040 275 1075 153 919 39 906Z',10)
 path('#ce6f35','M34 863 Q88 796 168 888 L298 1053 282 1063 143 910Z')
 path('#442d3c','M133 1049 L199 984 356 956 434 1033 468 1340 230 1397 164 1353Z',12)
 path('#b95930','M136 1048 L208 989 349 966 393 1017 318 1056 350 1347 230 1380 171 1344Z')
 path('#f49f43','M140 1048 L206 984 355 962 337 994 201 1010 171 1059Z')
 path('#75363b','M144 1065L278 1061 312 1381 169 1345Z')
 path('#e98539','M148 1140L276 1141 308 1290 167 1286Z',9)
 path('#ffbc53','M143 1130L268 1128 274 1179 154 1193Z',7)
 path(ink,'M199 1160L237 1157 243 1214 207 1215Z')
 path('#a9d4c7','M206 1180H233V1202H209Z')
 path('#201d31','M212 1001L238 991 252 1119 222 1120Z')
}
function shoulder(pov=false){
 if(!pov)layer('foreground_shoulder')
 g.translate(-14,0)
 path('#242741',pov?'M1090 790 L994 881 813 925 Q626 924 544 1061 Q480 1270 602 1930H1100Z':'M1090 790 L994 881 813 925 Q626 924 544 1061 L399 1446 329 1930H1100Z',14)
 path('#3e4a68',pov?'M1080 817 L993 890 823 930 Q618 946 557 1061 Q520 1210 560 1406 L650 1204 669 1092 778 1109 1080 1334Z':'M1080 817 L993 890 823 930 Q618 946 557 1061 L426 1406 587 1204 669 1092 778 1109 1080 1334Z')
 path('#67718a','M562 1056 Q647 932 836 931 L1008 881 938 938 734 991 705 1059 681 1011Z')
 path('#64d6d1','M555 1065 Q611 941 812 917 L995 875 955 899 732 950 628 992Z')
 path('#141930',pov?'M565 1410 L700 1140 628 1538 804 1264 717 1741 609 1780Z':'M480 1394 L646 1140 524 1538 753 1264 552 1741 406 1813Z')
 path('#19192a','M896 901L965 875 1080 1300 1080 1550Z')
}
function light(){
 layer('atmosphere')
 const v=g.createLinearGradient(0,0,0,H)
 for(const [t,c] of [[0,'#11214363'],[.32,'#377c8500'],[.62,'#41174400'],[1,'#0c162d9e']])v.addColorStop(t,c)
 g.fillStyle=v;g.fillRect(0,0,W,H)
 const a=g.createRadialGradient(0,560,0,0,560,560)
 a.addColorStop(0,'#ffad5350');a.addColorStop(1,'#ffa84a00')
 g.fillStyle=a;g.fillRect(0,0,W,H)
}
function grip(){
 layer('G01_right_grip')
 path('#cc713c','M984 1180L938 1189 904 1178 872 1147 904 1111 941 1133Z',8)
 path('#ed9150','M912 1140L878 1168 847 1158 823 1137 825 1124 839 1120 840 1110 853 1103 860 1090 884 1080 916 1093 934 1111Z',8)
 path('#944630','M846 1120L878 1147 864 1144Z M858 1105L894 1137 878 1131Z M874 1092L903 1123 889 1117Z')
 path('#ffbe68','M869 1093L885 1087 906 1096 886 1096Z')
}
function point(){
 layer('G03_point')
 path('#9e5b36','M317 602 L294 571 226 520 Q215 505 237 503 L314 539 351 515 385 538 390 568 379 605 347 616Z',8)
 path('#502636','M309 548L336 566 325 538Z M333 533L356 558 349 530Z M354 529L377 551 371 535Z')
 path('#f8ac62','M235 511L319 549 300 547Z')
}
// A fixed grain tile stays registered when the clothing and props move.
function tooth(){
 const c=canvas(192,192),t=c.getContext('2d'),d=t.createImageData(192,192)
 let seed=1709
 for(let j=0;j<d.data.length;j+=4){
  seed=(1664525*seed+1013904223)>>>0
  d.data.set((seed&65536)?[255,225,167,seed>>>28]:[21,16,50,seed>>>28],j)
 }
 t.putImageData(d,0,0)
 g.fillStyle=g.createPattern(c,'repeat');g.fillRect(0,0,W,H)
}
