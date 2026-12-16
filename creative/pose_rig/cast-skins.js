// High-fidelity textured body & head skins for Character Sheet actors (01, 02, 05).
// Uses real painted artwork from creative/phase_05/cast_f3/lineup-a.png & expressions/
// (all 9 expressions + neutral in cast-heads.webp, clean articulated body sprites in cast-bodies.webp)
// anchored to F3Rig's exact IK joints with unified exterior-only silhouette cyan rim lighting.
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
  summary:'เชิ้ตครีมพับแขน • สายคล้องบัตรแดง • สแล็คเอวสูงเขียวเข้มเผยข้อเท้า • โลฟเฟอร์ดำ',
  variants:{A:'01A บ๊อบสั้น',B:'01B เกล้ามวย'},
  build:'slender',
  skin:{near:'#fc9e3d',hi:'#ffce7a',sh:'#c65c24',far:'#c76c32',farSh:'#8a3c1f'},
  neckW:9.2,headOff:[0,-1],headRot:-0.02,elbowR:0,
  eye:{x:29,y:-8.5,w:15,h:7.5},
  rimShift:-4.4
 },
 '02':{
  id:'02',name:'ชายวัยทำงาน',role:'COMMUTER',
  summary:'โปโลเขียวเข้มขลิบครีม • เข็มขัดดำหัวเงิน • ชิโนกากี • ผ้าใบครีม',
  variants:{A:'02A ผมเสย',B:'02B ผมตั้งมีหนวดเครา'},
  build:'regular',
  skin:{near:'#fb9b38',hi:'#ffcc76',sh:'#c25822',far:'#c46a30',farSh:'#863b1e'},
  neckW:11.0,headOff:[0,-2],headRot:-0.02,elbowR:10.0,
  eye:{x:29,y:-8.5,w:16,h:7.5},
  rimShift:-4.6
 },
 '05':{
  id:'05',name:'เจ้าหน้าที่ รปภ.',role:'TRANSIT SECURITY',
  summary:'เชิ้ตครีมอาร์มโล่ • เนกไท • เสื้อกั๊กสะท้อนแสง • วิทยุ • กางเกงกรมท่า • บู๊ทดำ',
  variants:{A:'05A หน้าเกลี้ยง',B:'05B หนวดเข้ม'},
  build:'sturdy',
  skin:{near:'#fc9b37',hi:'#ffc872',sh:'#be5620',far:'#c0662e',farSh:'#82381c'},
  neckW:12.6,headOff:[1,-3],headRot:-0.02,elbowR:11.5,
  eye:{x:29,y:-8.5,w:16,h:7.5},
  rimShift:-4.8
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
 {id:'cry',label:'ร้องไห้'},
 {id:'smirk',label:'ยิ้มเจ้าเล่ห์'},
 {id:'happy',label:'ยิ้มมีความสุข'},
 {id:'laugh',label:'หัวเราะ'},
 {id:'strain',label:'ฝืนกลั้น'}
])

// Shared offscreen buffers for exterior-only silhouette F3 cyan rim (zero interior cyan slashes!).
let _rimSil=null,_rimOut=null
function getRimBuffers(w,h){
 if(typeof document==='undefined')return null
 if(!_rimSil){
  _rimSil=document.createElement('canvas')
  _rimOut=document.createElement('canvas')
 }
 if(_rimSil.width!==w||_rimSil.height!==h){
  _rimSil.width=_rimOut.width=w
  _rimSil.height=_rimOut.height=h
 }
 return [_rimSil,_rimOut]
}

function createCastRenderer(ctx,m,opts,helpers){
 const {charId,variant='A',expression='auto',helmet=true}=opts
 const spec=characters[charId]
 if(!spec||charId==='hero')return null
 const {black,paper,rim,enter,exit,p,ellipse,line,from,fingers}=helpers
 const {sin,cos,atan2,hypot,PI}=Math
 const sk=spec.skin
 const slim=spec.build==='slender',sturdy=spec.build==='sturdy'

 function pickExpr(){
  if(expression&&expression!=='auto')return expression
  if(m.shock>0.35)return 'shock'
  if(m.partner&&m.fall>0.08&&!m.closed)return 'fear'
  if(['kick','knee','batter','roll','land'].includes(m.id)&&m.u>0.28&&m.u<0.82)return 'strain'
  if(m.id==='guard'&&m.u>0.25&&m.u<0.85)return 'anger'
  return 'neutral'
 }

 // Draw a painted sprite aligned cleanly from joint A to joint D along the bone axis on target context g.
 function drawBoneOn(g,key,a,d){
  const r=bodyRects[key]
  if(!bodyAtlas?.naturalWidth||!r)return
  const dist=hypot(d.x-a.x,d.y-a.y)
  const sy=dist/r.len,sx=r.wScale
  const dx=-r.px*sx,dy=-r.py*sy,dw=r.w*sx,dh=r.h*sy
  g.save()
  g.translate(a.x,a.y)
  g.rotate(atan2(a.x-d.x,d.y-a.y))
  g.imageSmoothingQuality='high'
  g.drawImage(bodyAtlas,r.x,r.y,r.w,r.h,dx,dy,dw,dh)
  g.restore()
 }

 function drawShoeOn(g,l,near){
  const sr=bodyRects[charId+'_shoe'+(near?'_near':'_far')]
  if(!bodyAtlas?.naturalWidth||!sr)return
  g.save()
  g.translate(l.ankle.x,l.ankle.y)
  g.rotate(l.angle)
  g.imageSmoothingQuality='high'
  g.drawImage(bodyAtlas,sr.x,sr.y,sr.w,sr.h,-sr.ax*sr.scale,-sr.ay*sr.scale,sr.w*sr.scale,sr.h*sr.scale)
  g.restore()
 }

 // Articulated leg:
 // - 01: thigh -> shin (cropped cuff + articulated bare ankle) -> low-cut penny loafer on top!
 // - 02/05: shoe first -> thigh -> shin (trouser cuff drapes cleanly over sneaker collar / boot shaft!)
 function legOn(g,l,near){
  const suf=near?'_near':'_far'
  if(charId==='01'){
   drawBoneOn(g,charId+'_thigh'+suf,l.hip,l.knee)
   drawBoneOn(g,charId+'_shin'+suf,l.knee,l.ankle)
   drawShoeOn(g,l,near)
  }else{
   drawShoeOn(g,l,near)
   drawBoneOn(g,charId+'_thigh'+suf,l.hip,l.knee)
   drawBoneOn(g,charId+'_shin'+suf,l.knee,l.ankle)
  }
 }

 function handOn(g,l,near,useRealFingers){
  const skin=near?sk.near:sk.far
  const hs=slim?0.86:sturdy?1.05:0.98
  g.save()
  g.translate(l.wrist.x,l.wrist.y)
  g.rotate(l.hand)
  if(hs!==1)g.scale(hs,hs)
  if(m.id==='ride'||l.fist){
   g.fillStyle=black;g.fill(new Path2D('M-11 -7L12 -6 19 1 20 12 8 18 -7 15 -14 8Z'))
   g.fillStyle=skin;g.fill(new Path2D('M-8 -4L9 -3 15 2 16 10 7 14 -6 12 -11 7Z'))
   g.strokeStyle='#892d16';g.lineWidth=1.7
   for(let j=0;j<3;j++){g.beginPath();g.moveTo(-4+j*6,4);g.lineTo(-3+j*6,12);g.stroke()}
  }else if(l.palm&&useRealFingers&&g===ctx){
   fingers(l,near,skin)
  }else if(l.palm){
   // Simple palm silhouette for offscreen rim pass (fast, exact wrist coverage)
   g.fillStyle=skin;g.beginPath();g.ellipse(0,12,11,16,0,0,PI*2);g.fill()
  }else{
   g.fillStyle=black;g.fill(new Path2D('M-8 -6L9 -5 10 11 7 33 2 38 -6 35 -10 14Z'))
   g.fillStyle=skin;g.fill(new Path2D('M-6 -4L6 -3 7 12 4 32 -4 32 -7 9Z'))
  }
  g.restore()
 }

 // Articulated arm: seamless bare elbow blend for 02/05, rolled cuff covering elbow for 01, borderless wrist join!
 function armOn(g,l,near,useRealFingers){
  const suf=near?'_near':'_far'
  const skin=near?sk.near:sk.far
  if(charId==='01'){
   drawBoneOn(g,charId+'_fore'+suf,l.elbow,l.wrist)
   drawBoneOn(g,charId+'_upper'+suf,l.shoulder,l.elbow)
  }else{
   // Exterior dark ink outline behind bare elbow so 90-150° bends never break the outer silhouette,
   // followed by borderless skin blend cap between upper & forearm so interior stays seamless!
   if(spec.elbowR>0){
    g.fillStyle=black
    g.beginPath();g.ellipse(l.elbow.x,l.elbow.y,spec.elbowR+2.1,spec.elbowR+2.1,0,0,PI*2);g.fill()
   }
   drawBoneOn(g,charId+'_upper'+suf,l.shoulder,l.elbow)
   if(spec.elbowR>0){
    g.fillStyle=skin
    g.beginPath();g.ellipse(l.elbow.x,l.elbow.y,spec.elbowR-0.2,spec.elbowR-0.2,0,0,PI*2);g.fill()
   }
   drawBoneOn(g,charId+'_fore'+suf,l.elbow,l.wrist)
  }
  handOn(g,l,near,useRealFingers)
 }

 // Clean anatomical neck linking collar socket smoothly into jaw without harsh black blotches.
 function neckOn(g){
  const collarBase={x:m.hip.x+142*sin(m.lean),y:m.hip.y-142*cos(m.lean)}
  const jawTarget={x:m.ear.x+8*cos(m.tilt)-3*sin(m.tilt),y:m.ear.y+8*sin(m.tilt)+3*cos(m.tilt)}
  const len=hypot(jawTarget.x-collarBase.x,jawTarget.y-collarBase.y)
  const w=spec.neckW,topW=w-1.8
  g.save()
  g.translate(collarBase.x,collarBase.y)
  g.rotate(atan2(collarBase.x-jawTarget.x,jawTarget.y-collarBase.y))
  g.fillStyle=black;g.fill(new Path2D(`M${-w-2.4} -4H${w+2.4}L${topW+2.2} ${len+2}H${-topW-2.2}Z`))
  g.fillStyle=sk.near;g.fill(new Path2D(`M${-w} -3H${w}L${topW} ${len+1}H${-topW}Z`))
  // Subtle warm cel-shaded jaw shadow matching lineup-a.png
  g.fillStyle=sk.sh;g.fill(new Path2D(`M${-topW} ${len*0.44}L${topW} ${len*0.56} ${topW} ${len+1} ${-topW} ${len+1}Z`))
  g.restore()
 }

 function pelvisOn(g){
  const r=bodyRects[charId+'_pelvis']
  if(!bodyAtlas?.naturalWidth||!r)return
  g.save()
  g.translate(m.hip.x,m.hip.y)
  g.rotate(m.lean*0.55)
  g.imageSmoothingQuality='high'
  g.drawImage(bodyAtlas,r.x,r.y,r.w,r.h,-r.cx*r.scale,-r.cy*r.scale,r.w*r.scale,r.h*r.scale)
  g.restore()
 }

 function torsoBodyOn(g){
  neckOn(g)
  const r=bodyRects[charId+'_torso']
  if(!bodyAtlas?.naturalWidth||!r)return
  g.save()
  g.translate(m.hip.x,m.hip.y)
  g.rotate(m.lean)
  if((m.id==='faceUp'||m.supine)&&m.lean<-0.9)g.scale(1-0.12*helpers.step(0.65,0.83,m.fall??m.u),1)
  const dx=-r.hipX*r.scaleX,dy=-r.hipY*r.scaleY,dw=r.w*r.scaleX,dh=r.h*r.scaleY
  g.imageSmoothingQuality='high'
  g.drawImage(bodyAtlas,r.x,r.y,r.w,r.h,dx,dy,dw,dh)
  g.restore()
 }

 function headOn(g,withDecor){
  const expr=pickExpr()
  const key=charId+variant+'_'+expr
  const meta=castRects[key]||castRects[charId+'A_neutral']
  g.save()
  g.translate(m.ear.x,m.ear.y)
  g.rotate(m.tilt+spec.headRot)
  g.save()
  g.translate(spec.headOff[0],spec.headOff[1])
  if(m.id==='ride'&&helmet){
   g.clip(new Path2D('M-18 -9L30 -18 46 -12 48 14 52 44 -18 44Z'))
  }
  if(castAtlas?.naturalWidth&&meta){
   const sw=meta.w*meta.scale,sh=meta.h*meta.scale
   g.imageSmoothingQuality='high'
   g.drawImage(castAtlas,meta.x,meta.y,meta.w,meta.h,-meta.earX*meta.scale,-meta.earY*meta.scale,sw,sh)
  }
  if(withDecor&&m.closed){
   g.globalAlpha*=m.closed
   const e=spec.eye
   g.fillStyle=sk.near;g.fill(new Path2D(`M${e.x-e.w/2} ${e.y-e.h/2}H${e.x+e.w/2}V${e.y+e.h/2}H${e.x-e.w/2}Z`))
   g.strokeStyle=black;g.lineWidth=2.4;g.beginPath();g.moveTo(e.x-e.w*0.42,e.y);g.lineTo(e.x,e.y+2.2);g.lineTo(e.x+e.w*0.42,e.y+0.4);g.stroke()
  }
  g.restore()
  if(m.id==='ride'&&helmet){
   g.save();g.scale(0.358,0.358);g.translate(-378,-154)
   g.fillStyle=black;g.fill(new Path2D('M300 200Q234 78 356 27Q473 -18 529 113L512 139 455 110 407 137 414 228 350 238Z'))
   if(withDecor){
    g.fillStyle='#173d50';g.fill(new Path2D('M302 191Q251 76 378 32Q479 18 510 107L452 90 389 123 394 209 346 221Z'))
    g.fillStyle=rim;g.fill(new Path2D('M291 175Q239 41 398 24Q270 69 291 175Z'))
    g.fillStyle=paper;g.fill(new Path2D('M302 105L417 48 493 87 420 70Z'))
    g.fillStyle='#ec4817';g.fill(new Path2D('M308 119L419 80 496 100 421 92Z'))
    g.strokeStyle=black;g.lineWidth=11;g.beginPath();g.moveTo(395,203);g.lineTo(446,249);g.lineTo(465,245);g.stroke()
    g.fillStyle=black;g.beginPath();g.ellipse(373,167,33,33,0,0,PI*2);g.fill()
    g.fillStyle='#416879';g.beginPath();g.ellipse(373,167,24,24,0,0,PI*2);g.fill()
    g.fillStyle=black;g.beginPath();g.ellipse(373,167,9,9,0,0,PI*2);g.fill()
   }
   g.restore()
  }
  g.restore()
 }

 // Unified exterior-only silhouette F3 cyan rim pass!
 // Renders strictly outside the whole assembled character's back (-X) silhouette,
 // leaving ZERO cyan lines slicing across chests, shoulders, sleeves, or folded knees!
 function drawRim(subset='all'){
  if(!bodyAtlas?.naturalWidth)return
  const pts=[m.hip,m.neck,m.ear]
  for(const i of [0,1]){
   const l=m.leg[i],a=m.arm[i]
   pts.push(l.hip,l.knee,l.ankle,l.toe,l.heel,a.shoulder,a.elbow,a.wrist)
  }
  let x0=1e9,y0=1e9,x1=-1e9,y1=-1e9
  for(const q of pts){
   if(q.x<x0)x0=q.x;if(q.x>x1)x1=q.x
   if(q.y<y0)y0=q.y;if(q.y>y1)y1=q.y
  }
  x0=Math.floor(x0-92);y0=Math.floor(y0-96)
  x1=Math.ceil(x1+92);y1=Math.ceil(Math.min(10,y1+42))
  const bw=Math.max(32,x1-x0),bh=Math.max(32,y1-y0)
  const res=1.5
  const pw=Math.min(1200,Math.ceil(bw*res)),ph=Math.min(1200,Math.ceil(bh*res))
  const bufs=getRimBuffers(pw,ph)
  if(!bufs)return
  const [sil,out]=bufs
  const sg=sil.getContext('2d'),og=out.getContext('2d')
  sg.setTransform(1,0,0,1,0,0);sg.clearRect(0,0,pw,ph)
  sg.scale(pw/bw,ph/bh);sg.translate(-x0,-y0)
  sg.save();sg.beginPath();sg.rect(x0,y0,bw,Math.max(0,0-y0));sg.clip()
  if(subset!=='frontOnly'){
   legOn(sg,m.leg[1],false)
   armOn(sg,m.arm[1],false,false)
  }
  if(subset!=='backOnly'){
   pelvisOn(sg)
   torsoBodyOn(sg)
   legOn(sg,m.leg[0],true)
   armOn(sg,m.arm[0],true,false)
  }
  sg.restore()

  og.setTransform(1,0,0,1,0,0);og.clearRect(0,0,pw,ph)
  const sx=(spec.rimShift||-4.6)*(pw/bw)
  const sy=-0.5*(ph/bh)
  og.drawImage(sil,sx,sy)
  og.globalCompositeOperation='source-in'
  og.fillStyle='#14c2c4'
  og.fillRect(0,0,pw,ph)
  // Subtract unshifted body + head so rim NEVER enters interior limbs or doubles up on approved head rim!
  og.globalCompositeOperation='destination-out'
  og.drawImage(sil,0,0)
  og.save();og.scale(pw/bw,ph/bh);og.translate(-x0,-y0)
  if(subset==='frontOnly'){
   legOn(og,m.leg[1],false);armOn(og,m.arm[1],false,false)
  }
  headOn(og,false)
  og.restore()
  og.globalCompositeOperation='source-over'

  ctx.imageSmoothingQuality='high'
  ctx.drawImage(out,x0,y0,bw,bh)
 }

 return {
  leg:(l,near)=>legOn(ctx,l,near),
  arm:(l,near)=>armOn(ctx,l,near,true),
  pelvis:()=>pelvisOn(ctx),
  torso:()=>{torsoBodyOn(ctx);headOn(ctx,true)},
  drawRim
 }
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
