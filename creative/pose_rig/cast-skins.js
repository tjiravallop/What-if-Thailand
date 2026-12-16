// High-fidelity textured body & head skins for Character Sheet actors (01, 02, 05).
// Uses real painted artwork extracted directly from creative/phase_05/cast_f3/lineup-a.png
// (heads + expressions in cast-heads.webp, articulated body parts in cast-bodies.webp)
// anchored to F3Rig's exact IK joints (hip, knee, ankle, shoulder, elbow, wrist, neck, ear).
const castAtlas=typeof Image==='undefined'?null:new Image()
if(castAtlas)castAtlas.src='data:image/webp;base64,@castAtlas'
const castRects=@castRects
const bodyAtlas=typeof Image==='undefined'?null:new Image()
if(bodyAtlas)bodyAtlas.src='data:image/webp;base64,@bodyAtlas'
const bodyRects=@bodyRects
const castReady=Promise.all([
 castAtlas?castAtlas.decode():Promise.resolve(),
 bodyAtlas?bodyAtlas.decode():Promise.resolve()
])

const characters=Object.freeze({
 '01':{
  id:'01',name:'สาวออฟฟิศ',role:'OFFICE WORKER',
  summary:'เชิ้ตครีมพับแขน • สายคล้องบัตรแดง • กางเกงเอวสูงเขียวเข้ม • โลฟเฟอร์ดำ (ชิ้นส่วนจากชีตจริง)',
  variants:{A:'01A บ๊อบสั้น',B:'01B เกล้ามวย'},
  build:'slender',
  skin:{near:'#f89b3b',hi:'#ffc86d',sh:'#c75e25',far:'#c76c32',farSh:'#8b3d20'},
  neckW:11.0,headOff:[0,1],headRot:-0.02,
  eye:{x:29,y:-8.5,w:15,h:7.5},
  rimOffset:[-5,0]
 },
 '02':{
  id:'02',name:'ชายวัยทำงาน',role:'COMMUTER',
  summary:'โปโลเขียวเข้มขลิบครีม • เข็มขัดดำ • ชิโนกากี • ผ้าใบครีม (ชิ้นส่วนจากชีตจริง)',
  variants:{A:'02A ผมเสย',B:'02B ผมตั้งมีหนวดเครา'},
  build:'regular',
  skin:{near:'#f89a38',hi:'#ffc86d',sh:'#c55c24',far:'#c46b31',farSh:'#883c1f'},
  neckW:13.4,headOff:[0,1],headRot:-0.02,
  eye:{x:29,y:-8.5,w:16,h:7.5},
  rimOffset:[-5.5,0]
 },
 '05':{
  id:'05',name:'เจ้าหน้าที่ รปภ.',role:'TRANSIT SECURITY',
  summary:'เชิ้ตครีมอาร์มแขน • เสื้อกั๊กสะท้อนแสง • วิทยุ • กางเกงกรมท่า • บู๊ทดำ (ชิ้นส่วนจากชีตจริง)',
  variants:{A:'05A หน้าเกลี้ยง',B:'05B หนวดเข้ม'},
  build:'sturdy',
  skin:{near:'#f59633',hi:'#ffc266',sh:'#c05a21',far:'#be662f',farSh:'#83381d'},
  neckW:14.6,headOff:[0,2],headRot:-0.02,
  eye:{x:29,y:-8.5,w:16,h:7.5},
  rimOffset:[-6,0]
 },
 hero:{
  id:'hero',name:'คนเสื้อส้ม (ต้นแบบเดิม)',role:'F3 BASELINE HERO',
  summary:'หุ่นต้นแบบ F3 เดิมสำหรับเทียบสัดส่วนและจังหวะข้อต่อ',
  variants:{A:'ต้นแบบ F3'},
  build:'regular'
 }
})

const castExpressions=Object.freeze([
 {id:'auto',label:'อัตโนมัติตามท่า'},
 {id:'neutral',label:'ปกติ (จากชีต)'},
 {id:'shock',label:'ตกใจ'},
 {id:'fear',label:'กลัว'},
 {id:'anger',label:'โกรธ'},
 {id:'worry',label:'กังวล'},
 {id:'cry',label:'ร้องไห้'}
])

function createCastRenderer(ctx,m,opts,helpers){
 const {charId,variant='A',expression='auto',helmet=true}=opts
 const spec=characters[charId]
 if(!spec||charId==='hero')return null
 const {black,paper,rim,enter,exit,p,ellipse,line,from,fingers}=helpers
 const {sin,cos,hypot}=Math
 const sk=spec.skin
 const slim=spec.build==='slender',sturdy=spec.build==='sturdy'

 function pickExpr(){
  if(expression&&expression!=='auto')return expression
  if(m.shock>0.35)return 'shock'
  if(m.partner&&m.fall>0.08&&!m.closed)return 'fear'
  if(['kick','knee','batter','guard'].includes(m.id)&&m.u>0.25&&m.u<0.82)return 'anger'
  return 'neutral'
 }

 // Draw a painted sprite aligned cleanly from joint A to joint D along the bone axis.
 function drawBone(key,a,d){
  const r=bodyRects[key]
  if(!bodyAtlas?.naturalWidth||!r)return
  const dist=hypot(d.x-a.x,d.y-a.y)
  const sy=dist/r.len,sx=r.wScale
  const dx=-r.px*sx,dy=-r.py*sy,dw=r.w*sx,dh=r.h*sy
  from(a,d)
  ctx.imageSmoothingQuality='high'
  ctx.drawImage(bodyAtlas,r.x,r.y,r.w,r.h,dx,dy,dw,dh)
  exit()
 }

 // Articulated leg: draw shoe behind shin so trouser cuffs drape naturally over loafers/sneakers/boots!
 function leg(l,near){
  const suf=near?'_near':'_far'
  // Side-profile shoe anchored to exact ankle pivot (sole flush at y=+19, heel=-18, toe=+45)
  const sr=bodyRects[charId+'_shoe'+suf]
  if(bodyAtlas?.naturalWidth&&sr){
   enter(l.ankle.x,l.ankle.y,l.angle)
   ctx.imageSmoothingQuality='high'
   ctx.drawImage(bodyAtlas,sr.x,sr.y,sr.w,sr.h,-sr.ax*sr.scale,-sr.ay*sr.scale,sr.w*sr.scale,sr.h*sr.scale)
   exit()
  }
  drawBone(charId+'_thigh'+suf,l.hip,l.knee)
  drawBone(charId+'_shin'+suf,l.knee,l.ankle)
 }

 // Articulated arm: real painted sleeve/upper arm + seamless textured forearm + F3 articulated hand.
 function arm(l,near){
  const suf=near?'_near':'_far'
  const skin=near?sk.near:sk.far
  if(charId==='01'){
   drawBone(charId+'_fore'+suf,l.elbow,l.wrist)
   drawBone(charId+'_upper'+suf,l.shoulder,l.elbow)
  }else{
   drawBone(charId+'_upper'+suf,l.shoulder,l.elbow)
   drawBone(charId+'_fore'+suf,l.elbow,l.wrist)
  }
  // Articulated hand (preserves exact wrist anchor, palm press/spread/chair/squat fingers, and fists!)
  enter(l.wrist.x,l.wrist.y,l.hand)
  const hs=slim?0.88:sturdy?1.04:1
  if(hs!==1)ctx.scale(hs,hs)
  if(m.id==='ride'||l.fist){
   p(black,'M-11 -7L12 -6 19 1 20 12 8 18 -7 15 -14 8Z')
   p(skin,'M-8 -4L9 -3 15 2 16 10 7 14 -6 12 -11 7Z')
   for(let j=0;j<3;j++)line('#892d16',1.7,-4+j*6,4,-3+j*6,12)
  }else if(l.palm){
   fingers(l,near,skin)
  }else{
   p(black,'M-8 -6L9 -5 10 11 7 33 2 38 -6 35 -10 14Z')
   p(skin,'M-6 -4L6 -3 7 12 4 32 -4 32 -7 9Z')
  }
  exit()
 }

 // Articulated neck linking collar socket smoothly under jaw/ear without poking past the nape.
 function neckLink(){
  const collarBase={x:m.hip.x+144*sin(m.lean),y:m.hip.y-144*cos(m.lean)}
  const jawTarget={x:m.ear.x+9*cos(m.tilt)-3*sin(m.tilt),y:m.ear.y+9*sin(m.tilt)+3*cos(m.tilt)}
  const len=hypot(jawTarget.x-collarBase.x,jawTarget.y-collarBase.y)
  const w=spec.neckW,topW=w-2.2
  from(collarBase,jawTarget)
  p(black,`M${-w-2.5} -4H${w+2.5}L${topW+2.2} ${len+2}H${-topW-2.2}Z`)
  p(sk.near,`M${-w} -3H${w}L${topW} ${len+1}H${-topW}Z`)
  p(sk.sh,`M${-topW} ${len*0.34}L${topW-1} ${len*0.52} ${topW} ${len+1} ${-topW} ${len+1}Z`)
  p(black,`M${-topW-1} ${len*0.42}L${topW*0.18} ${len*0.64} ${-topW} ${len+1}Z`)
  exit()
 }

 // Textured pelvis socket matching each character's real trouser fabric grain.
 function pelvis(){
  const r=bodyRects[charId+'_pelvis']
  if(!bodyAtlas?.naturalWidth||!r)return
  enter(m.hip.x,m.hip.y,m.lean*0.6)
  ctx.imageSmoothingQuality='high'
  ctx.drawImage(bodyAtlas,r.x,r.y,r.w,r.h,-r.cx*r.scale,-r.cy*r.scale,r.w*r.scale,r.h*r.scale)
  exit()
 }

 // Real painted head from Character Sheet atlas + dynamic expression + helmet clip.
 function head(){
  const expr=pickExpr()
  const key=charId+variant+'_'+expr
  const meta=castRects[key]||castRects[charId+'A_neutral']
  enter(m.ear.x,m.ear.y,m.tilt+spec.headRot)
  enter(spec.headOff[0],spec.headOff[1])
  if(m.id==='ride'&&helmet){
   ctx.clip(new Path2D('M-18 -9L30 -18 46 -12 48 14 52 44 -18 44Z'))
  }
  if(castAtlas?.naturalWidth&&meta){
   const sw=meta.w*meta.scale,sh=meta.h*meta.scale
   ctx.imageSmoothingQuality='high'
   ctx.drawImage(castAtlas,meta.x,meta.y,meta.w,meta.h,-meta.earX*meta.scale,-meta.earY*meta.scale,sw,sh)
  }
  if(m.closed){
   ctx.globalAlpha*=m.closed
   const e=spec.eye
   p(sk.near,`M${e.x-e.w/2} ${e.y-e.h/2}H${e.x+e.w/2}V${e.y+e.h/2}H${e.x-e.w/2}Z`)
   line(black,2.4,e.x-e.w*0.42,e.y,e.x,e.y+2.2,e.x+e.w*0.42,e.y+0.4)
  }
  exit()
  if(m.id==='ride'&&helmet){
   enter(0,0,0,0.358)
   ctx.translate(-378,-154)
   p(black,'M300 200Q234 78 356 27Q473 -18 529 113L512 139 455 110 407 137 414 228 350 238Z')
   p('#173d50','M302 191Q251 76 378 32Q479 18 510 107L452 90 389 123 394 209 346 221Z')
   p(rim,'M291 175Q239 41 398 24Q270 69 291 175Z')
   p(paper,'M302 105L417 48 493 87 420 70Z')
   p('#ec4817','M308 119L419 80 496 100 421 92Z')
   line(black,11,395,203,446,249,465,245)
   ellipse(black,373,167,33);ellipse('#416879',373,167,24);ellipse(black,373,167,9)
   exit()
  }
  exit()
 }

 // Real painted torso sprite extracted directly from lineup-a.png (with contour-baked cyan rim).
 function torso(){
  neckLink()
  const r=bodyRects[charId+'_torso']
  if(bodyAtlas?.naturalWidth&&r){
   enter(m.hip.x,m.hip.y,m.lean)
   if((m.id==='faceUp'||m.supine)&&m.lean<-0.9)ctx.scale(1-0.12*helpers.step(0.65,0.83,m.fall??m.u),1)
   const dx=-r.hipX*r.scaleX,dy=-r.hipY*r.scaleY,dw=r.w*r.scaleX,dh=r.h*r.scaleY
   ctx.imageSmoothingQuality='high'
   ctx.drawImage(bodyAtlas,r.x,r.y,r.w,r.h,dx,dy,dw,dh)
   exit()
  }
  head()
 }

 return {leg,arm,pelvis,torso}
}

function drawCastRef(ctx,charId,x,y,maxW,maxH){
 const meta=castRects[charId+'_ref']
 if(!castAtlas?.naturalWidth||!meta)return false
 const k=Math.min(maxW/meta.w,maxH/meta.h)
 const w=meta.w*k,h=meta.h*k
 ctx.imageSmoothingQuality='high'
 ctx.drawImage(castAtlas,meta.x,meta.y,meta.w,meta.h,x+(maxW-w)/2,y+(maxH-h)/2,w,h)
 return true
}

function drawCastHead(ctx,charId,variant='A',expr='neutral',x=0,y=0,size=80){
 const meta=castRects[charId+variant+'_'+expr]||castRects[charId+'A_neutral']
 if(!castAtlas?.naturalWidth||!meta)return false
 const k=Math.min((size-8)/meta.w,(size-8)/meta.h)
 const w=meta.w*k,h=meta.h*k
 ctx.imageSmoothingQuality='high'
 ctx.drawImage(castAtlas,meta.x,meta.y,meta.w,meta.h,x+(size-w)/2,y+(size-h)/2,w,h)
 return true
}
