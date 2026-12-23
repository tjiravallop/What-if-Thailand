// High-fidelity textured body & head skins for Character Sheet actors (01, 02, 03, 04, 05).
// Uses real painted artwork from creative/phase_05/cast_f3/lineup-a.png & expressions/
// (all 9 expressions + neutral in cast-heads.webp, clean articulated body sprites in cast-bodies.webp)
// anchored to F3Rig's exact IK joints & P2 Master Rig profiles (R01-R08) with exterior-only cyan rim lighting.
const castAtlas=typeof Image==='undefined'?null:new Image()
if(castAtlas)castAtlas.src='data:image/webp;base64,@castAtlas'
const castRects=@castRects
const bodyAtlas=typeof Image==='undefined'?null:new Image()
if(bodyAtlas)bodyAtlas.src='data:image/webp;base64,@bodyAtlas'
const bodyRects=@bodyRects
const zombieAtlas=typeof Image==='undefined'?null:new Image()
if(zombieAtlas)zombieAtlas.src='data:image/webp;base64,@zombieHeads'
const zombieRects=@zombieRects
const zombieBodyAtlas=typeof Image==='undefined'?null:new Image()
if(zombieBodyAtlas)zombieBodyAtlas.src='data:image/webp;base64,@zombieBodies'
const castReady=Promise.all([
 castAtlas?castAtlas.decode():Promise.resolve(),
 bodyAtlas?bodyAtlas.decode():Promise.resolve(),
 zombieAtlas?zombieAtlas.decode():Promise.resolve(),
 zombieBodyAtlas?zombieBodyAtlas.decode():Promise.resolve()
])

const characters=Object.freeze({
 '01':{
  id:'01',name:'สาวออฟฟิศ',role:'OFFICE WORKER',
  summary:'เชิ้ตครีมพับแขน • สายคล้องบัตรแดง • สแล็คเอวสูงเขียวเข้มเผยข้อเท้า • โลฟเฟอร์ดำ',
  variants:{A:'01A บ๊อบสั้น',B:'01B เกล้ามวย'},
  build:'slender',nativeProfile:'R02',
  skin:{near:'#fc9e3d',hi:'#ffce7a',sh:'#c65c24',far:'#c76c32',farSh:'#8a3c1f'},
  neckW:9.2,headOff:[0,-1],headRot:-0.02,elbowR:0,
  eye:{x:29,y:-8.5,w:15,h:7.5},
  rimShift:-4.4
 },
 '02':{
  id:'02',name:'ชายวัยทำงาน',role:'COMMUTER',
  summary:'โปโลเขียวเข้มขลิบครีม • เข็มขัดดำหัวเงิน • ชิโนกากี • ผ้าใบครีม',
  variants:{A:'02A ผมเสย',B:'02B ผมตั้งมีหนวดเครา'},
  build:'regular',nativeProfile:'R01',
  skin:{near:'#fb9b38',hi:'#ffcc76',sh:'#c25822',far:'#c46a30',farSh:'#863b1e'},
  neckW:11.0,headOff:[0,-2],headRot:-0.02,elbowR:10.0,
  eye:{x:29,y:-8.5,w:16,h:7.5},
  rimShift:-4.6
 },
 '03':{
  id:'03',name:'ชายสูงวัย',role:'SHOPKEEPER',
  summary:'เชิ้ตลายสก็อตแดงทับเสื้อกล้ามขาว • กางเกงสแล็คเทาเข้ม • รองเท้าแตะหนังน้ำตาล',
  variants:{A:'03A แว่นตาหนวดขาว',B:'03B ถอดแว่นผมเกรียน'},
  build:'regular',nativeProfile:'R05',
  skin:{near:'#f99838',hi:'#ffc672',sh:'#ba5420',far:'#c26830',farSh:'#843a1e'},
  neckW:10.4,headOff:[0,-2],headRot:-0.02,elbowR:9.5,
  eye:{x:28,y:-8.5,w:15,h:7.5},
  rimShift:-4.6
 },
 '04':{
  id:'04',name:'เด็กนักเรียน',role:'SCHOOLBOY',
  summary:'เชิ้ตขาวนักเรียน • เป้เหลือง • กางเกงขาสั้นเผยหัวเข่า • ถุงเท้าขาว • รองเท้านักเรียนดำ',
  variants:{A:'04A ผมยุ่ง',B:'04B แว่นกลมผมม้า'},
  build:'child',nativeProfile:'R04',
  skin:{near:'#fa9c3a',hi:'#ffcc78',sh:'#bc5620',far:'#c46a30',farSh:'#863c1e'},
  neckW:8.2,headOff:[0,-2],headRot:-0.02,elbowR:7.4,kneeR:9.2,helmetScale:0.90,
  eye:{x:27,y:-9.0,w:15,h:7.5},
  rimShift:-4.0
 },
 '05':{
  id:'05',name:'เจ้าหน้าที่ รปภ.',role:'TRANSIT SECURITY',
  summary:'เชิ้ตครีมอาร์มโล่ • เนกไท • เสื้อกั๊กสะท้อนแสง • วิทยุ • กางเกงกรมท่า • บู๊ทดำ',
  variants:{A:'05A หน้าเกลี้ยง',B:'05B หนวดเข้ม'},
  build:'sturdy',nativeProfile:'R06',
  skin:{near:'#fc9b37',hi:'#ffc872',sh:'#be5620',far:'#c0662e',farSh:'#82381c'},
  neckW:12.6,headOff:[1,-3],headRot:-0.02,elbowR:11.5,
  eye:{x:29,y:-8.5,w:16,h:7.5},
  rimShift:-4.8
 },
 hero:{
  id:'hero',name:'คนเสื้อส้ม (ต้นแบบเดิม)',role:'F3 BASELINE HERO',
  summary:'หุ่นต้นแบบ F3 เดิมสำหรับเทียบสัดส่วนและจังหวะข้อต่อ',
  variants:{A:'ต้นแบบ F3'},
  build:'regular',nativeProfile:'R01'
 }
})

const zombieCharacters=Object.freeze({
 Z01:{
  id:'Z01',baseChar:'01',name:'สาวออฟฟิศซอมบี้',role:'INFECTED OFFICE',
  summary:'เชิ้ตครีมเปื้อนขาด • สายคล้องบัตร • สแล็คฉีก • ผิวเขียวมะกอกซีด (จาก infected-01)',
  nativeProfile:'R08',baseProfile:'R02'
 },
 Z02:{
  id:'Z02',baseChar:'02',name:'ชายวัยทำงานซอมบี้',role:'INFECTED COMMUTER',
  summary:'โปโลเขียวเข้มขาดชาย • ชิโนกากี • ผิวเขียวมะกอกซีด (จาก infected-01)',
  nativeProfile:'R08',baseProfile:'R01'
 },
 Z03:{
  id:'Z03',baseChar:'03',name:'ชายสูงวัยซอมบี้',role:'INFECTED SHOPKEEPER',
  summary:'เชิ้ตสก็อตแดงขาด • สแล็คเทาขาด • แตะหนังน้ำตาล (จาก infected-01)',
  nativeProfile:'R08',baseProfile:'R05'
 },
 Z04:{
  id:'Z04',baseChar:'04',name:'เด็กนักเรียนซอมบี้',role:'INFECTED SCHOOLBOY',
  summary:'เชิ้ตขาวขาดเปื้อนเลือด • เป้เหลือง • ขาสั้นกรมท่า (จาก infected-01)',
  nativeProfile:'R08',baseProfile:'R04'
 },
 Z05:{
  id:'Z05',baseChar:'05',name:'รปภ. ซอมบี้',role:'INFECTED SECURITY',
  summary:'หมวกแก๊ป รปภ. • เสื้อกั๊กสะท้อนแสงขาด • บู๊ทดำ (จาก infected-01)',
  nativeProfile:'R08',baseProfile:'R06'
 },
 zbase:{
  id:'zbase',baseChar:'hero',name:'ซอมบี้ต้นแบบ F3',role:'F3 INFECTED BASELINE',
  summary:'ซอมบี้ต้นแบบ F3 จาก infected.png (เทียบสัดส่วนโครง R08)',
  nativeProfile:'R08',baseProfile:'R01'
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
 const {charId,variant='A',expression='auto',helmet=true,infectedCast=false,rimColor='#14c2c4',rimStrength=1}=opts
 const wardrobe=opts.wardrobe
 const spec=wardrobe?.spec||characters[charId]
 if(!spec||charId==='hero')return null
 const {black,paper,rim,enter,exit,p,ellipse,line,from,fingers}=helpers
 const {sin,cos,atan2,hypot,PI}=Math
 const sk=infectedCast?{near:'#c2a556',hi:'#d2b768',sh:'#7d6d3b',far:'#8c7d48',farSh:'#544a2b'}:spec.skin
 const bAtlas=infectedCast?zombieBodyAtlas:bodyAtlas
 const slim=spec.build==='slender',sturdy=spec.build==='sturdy'
 const pMap=typeof profiles!=='undefined'?profiles:null
 const nativeP=pMap?pMap[spec.nativeProfile||'R01']:null
 const curP=m.profileSpec||nativeP
 const wRel=(curP&&nativeP)?curP.limbWidth/nativeP.limbWidth:1
 const tWRel=(curP&&nativeP)?curP.torsoWidth/nativeP.torsoWidth:1
 const tHRel=(curP&&nativeP)?curP.bones.collar/nativeP.bones.collar:1
 const pelvRel=(curP&&nativeP)?curP.hipRadius/nativeP.hipRadius:1
 const shoeXRel=(curP&&nativeP)?(curP.foot.heel+curP.foot.toe)/(nativeP.foot.heel+nativeP.foot.toe):1
 const shoeYRel=(curP&&nativeP)?curP.foot.height/nativeP.foot.height:1
 const headRel=(curP&&nativeP)?curP.headScale/nativeP.headScale:1

 function pickExpr(){
  if(expression&&expression!=='auto')return expression
  if(m.shock>0.35||(m.id==='hurtStagger'&&m.u<0.55)||(m.id==='shotKnockback'&&m.u<0.65))return 'shock'
  if((m.partner&&m.fall>0.08&&!m.closed)||m.id==='runPanic')return 'fear'
  if(['kick','knee','batter','roll','land','brake'].includes(m.id)&&m.u>0.24&&m.u<0.82)return 'strain'
  if(['pushForce','pantExhaust','walkHeavy','vaultOver','getUp','slideDash','ladderClimb','bellyCrawl','diveDodge'].includes(m.id)&&(m.id==='pantExhaust'||m.id==='bellyCrawl'||m.id==='ladderClimb'||(m.u>0.12&&m.u<0.85)))return 'strain'
  if(['guard','martialStance','punchCombo','uppercut','roundKick','lowSweep','flyKick','flyKnee','axeKick','heavyCleave','spearThrust','spearThrow','swordSlash','knifeStab','pistolAim','pistolCrouch','pistolWalk','rifleFire','proneSnipe','rpgFire','bowShoot','grenadeThrow'].includes(m.id)&&(['martialStance','pistolWalk'].includes(m.id)||(m.u>0.15&&m.u<0.88)))return 'anger'
  if(['stealthWalk','crawlLow','walkSlow','slopeWalk'].includes(m.id))return 'worry'
  if(m.id==='waveCall')return 'happy'
  return 'neutral'
 }

 // Draw a painted sprite aligned cleanly from joint A to joint D along the bone axis on target context g.
 function drawBoneOn(g,key,a,d){
  const r=bodyRects[key]
  if(!bAtlas?.naturalWidth||!r)return
  const dist=hypot(d.x-a.x,d.y-a.y)
  const sy=dist/r.len,sx=r.wScale*wRel
  const dx=-r.px*sx,dy=-r.py*sy,dw=r.w*sx,dh=r.h*sy
  g.save()
  g.translate(a.x,a.y)
  g.rotate(atan2(a.x-d.x,d.y-a.y))
  g.imageSmoothingQuality='high'
  g.drawImage(bAtlas,r.x,r.y,r.w,r.h,dx,dy,dw,dh)
  g.restore()
 }

 function drawShoeOn(g,l,near){
  const sr=bodyRects[charId+'_shoe'+(near?'_near':'_far')]
  if(!bAtlas?.naturalWidth||!sr)return
  const sx=sr.scale*shoeXRel,sy=sr.scale*shoeYRel
  g.save()
  g.translate(l.ankle.x,l.ankle.y)
  g.rotate(l.angle)
  g.imageSmoothingQuality='high'
  g.drawImage(bAtlas,sr.x,sr.y,sr.w,sr.h,-sr.ax*sx,-sr.ay*sy,sr.w*sx,sr.h*sy)
  g.restore()
 }

 // Articulated leg:
 // - 01 / 03: thigh -> shin -> footwear (cropped ankle cuffs & open leather sandals wrap ankle cleanly)
 // - 04: bare-knee exterior ink + borderless skin blend + white ribbed sock -> black school shoe on top
 // - 02 / 05: shoe first -> thigh -> shin (trouser cuff drapes cleanly over sneaker collar / boot shaft!)
 function legOn(g,l,near){
  if(wardrobe?.custom)return wardrobe.leg(g,m,l,near,sk)
  const suf=near?'_near':'_far'
  const skin=near?sk.near:sk.far
  if(charId==='04'){
   const kr=(spec.kneeR||9.2)*wRel
   if(kr>0){
    g.fillStyle=black
    g.beginPath();g.ellipse(l.knee.x,l.knee.y,kr+2.0,kr+2.0,0,0,PI*2);g.fill()
   }
   drawBoneOn(g,charId+'_thigh'+suf,l.hip,l.knee)
   if(kr>0){
    g.fillStyle=skin
    g.beginPath();g.ellipse(l.knee.x,l.knee.y,kr-0.2,kr-0.2,0,0,PI*2);g.fill()
   }
   drawBoneOn(g,charId+'_shin'+suf,l.knee,l.ankle)
   drawShoeOn(g,l,near)
  }else if(charId==='01'||charId==='03'){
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
  if(helpers.handRenderer?.(g,l,near,skin,17*(m.profileSpec?.limbWidth??1)))return
  const hs=m.bones?Math.max(0.72,Math.min(1.12,m.bones.fore/78)):(slim?0.86:sturdy?1.05:0.98)
  g.save()
  g.translate(l.wrist.x,l.wrist.y)
  g.rotate(l.hand)
  if(l.palm&&useRealFingers&&g===ctx){
   if(!l.palm.scale&&hs!==1)g.scale(hs,hs)
   fingers(l,near,skin)
  }else{
   if(hs!==1)g.scale(hs,hs)
   if(m.id==='ride'||l.fist){
    g.fillStyle=black;g.fill(new Path2D('M-11 -7L12 -6 19 1 20 12 8 18 -7 15 -14 8Z'))
    g.fillStyle=skin;g.fill(new Path2D('M-8 -4L9 -3 15 2 16 10 7 14 -6 12 -11 7Z'))
    g.strokeStyle='#892d16';g.lineWidth=1.7
    for(let j=0;j<3;j++){g.beginPath();g.moveTo(-4+j*6,4);g.lineTo(-3+j*6,12);g.stroke()}
   }else if(l.palm){
    // Simple palm silhouette for offscreen rim pass (fast, exact wrist coverage)
    g.fillStyle=skin;g.beginPath();g.ellipse(0,12,11,16,0,0,PI*2);g.fill()
   }else{
    g.fillStyle=black;g.fill(new Path2D('M-8 -6L9 -5 10 11 7 33 2 38 -6 35 -10 14Z'))
    g.fillStyle=skin;g.fill(new Path2D('M-6 -4L6 -3 7 12 4 32 -4 32 -7 9Z'))
   }
  }
  g.restore()
 }

 // Articulated arm: seamless bare elbow blend for 02/03/04/05, rolled cuff covering elbow for 01, borderless wrist join!
 function armOn(g,l,near,useRealFingers){
  if(wardrobe?.custom){wardrobe.arm(g,m,l,near,sk);handOn(g,l,near,useRealFingers);return}
  const suf=near?'_near':'_far'
  const skin=near?sk.near:sk.far
  const er=(spec.elbowR||0)*wRel
  if(charId==='01'){
   drawBoneOn(g,charId+'_fore'+suf,l.elbow,l.wrist)
   drawBoneOn(g,charId+'_upper'+suf,l.shoulder,l.elbow)
  }else{
   // Exterior dark ink outline behind bare elbow so 90-150° bends never break the outer silhouette,
   // followed by borderless skin blend cap between upper & forearm so interior stays seamless!
   if(er>0){
    g.fillStyle=black
    g.beginPath();g.ellipse(l.elbow.x,l.elbow.y,er+2.1,er+2.1,0,0,PI*2);g.fill()
   }
   drawBoneOn(g,charId+'_upper'+suf,l.shoulder,l.elbow)
   if(er>0){
    g.fillStyle=skin
    g.beginPath();g.ellipse(l.elbow.x,l.elbow.y,er-0.2,er-0.2,0,0,PI*2);g.fill()
   }
   drawBoneOn(g,charId+'_fore'+suf,l.elbow,l.wrist)
  }
  handOn(g,l,near,useRealFingers)
 }

 // Clean anatomical neck linking collar socket smoothly into jaw without harsh black blotches.
 function neckOn(g){
  const neckAnchor=(m.bones?m.bones.collar:163)*(142/163)
  const collarBase={x:m.hip.x+neckAnchor*sin(m.lean),y:m.hip.y-neckAnchor*cos(m.lean)}
  // Keep the neck inside the jaw when a P5 portrait turns independently.
  const jawX=wardrobe?8*(m.look??1)*(m.face<0?-1:1):8
  const jawTarget={x:m.ear.x+jawX*cos(m.tilt)-3*sin(m.tilt),y:m.ear.y+jawX*sin(m.tilt)+3*cos(m.tilt)}
  const len=hypot(jawTarget.x-collarBase.x,jawTarget.y-collarBase.y)
  const w=spec.neckW*wRel,topW=w-1.8*wRel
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
  if(wardrobe?.custom)return wardrobe.pelvis(g,m)
  const r=bodyRects[charId+'_pelvis']
  if(!bAtlas?.naturalWidth||!r)return
  const ps=r.scale*pelvRel
  g.save()
  g.translate(m.hip.x,m.hip.y)
  g.rotate(m.lean*0.55)
  g.imageSmoothingQuality='high'
  g.drawImage(bAtlas,r.x,r.y,r.w,r.h,-r.cx*ps,-r.cy*ps,r.w*ps,r.h*ps)
  g.restore()
 }

 function torsoBodyOn(g){
  neckOn(g)
  if(wardrobe?.custom)return wardrobe.torso(g,m)
  const r=bodyRects[charId+'_torso']
  if(!bAtlas?.naturalWidth||!r)return
  g.save()
  g.translate(m.hip.x,m.hip.y)
  g.rotate(m.lean)
  if((m.id==='faceUp'||m.supine)&&m.lean<-0.9)g.scale(1-0.12*helpers.step(0.65,0.83,m.fall??m.u),1)
  const sx=r.scaleX*tWRel,sy=r.scaleY*tHRel
  const dx=-r.hipX*sx,dy=-r.hipY*sy,dw=r.w*sx,dh=r.h*sy
  g.imageSmoothingQuality='high'
  g.drawImage(bAtlas,r.x,r.y,r.w,r.h,dx,dy,dw,dh)
  g.restore()
 }

 function headOn(g,withDecor){
  if(wardrobe?.head)return wardrobe.head(g,m)
  const expr=pickExpr()
  const key=charId+variant+'_'+expr
  const hAtlas=infectedCast?zombieAtlas:castAtlas
  const meta=infectedCast?zombieRects['Z'+charId+'_head']:(castRects[key]||castRects[charId+'A_neutral'])
  const fSign=(m.face!==undefined&&m.face<0)?-1:1
  const fW=m.face!==undefined?(0.44+0.56*Math.abs(m.face)):1
  const isNape=m.look!==undefined&&Math.abs(m.look)<0.36
  const lSign=(m.look!==undefined&&m.look<0)?-1:1
  const relX=m.look!==undefined?(lSign*fSign*(0.56+0.44*Math.abs(m.look))/fW):1
  g.save()
  g.translate(m.ear.x,m.ear.y)
  g.rotate(m.tilt+spec.headRot)
  if(isNape){
   g.save()
   g.scale((0.88/fW)*headRel,headRel)
   const hairTone=charId==='03'?(variant==='A'?'#cfd5dc':sk.near):'#151b28'
   const crownTone=charId==='03'&&variant==='B'?sk.sh:'#263046'
   if(charId==='05'){
    g.fillStyle=black;g.fill(new Path2D('M-24 14Q-27 -6 -25 -22Q-12 -38 14 -37Q29 -24 26 -4Q27 12 18 19Q0 23 -24 14Z'))
    g.fillStyle='#1d2e3d';g.fill(new Path2D('M-22 -12Q-18 -34 0 -34Q18 -34 23 -12L21 -6Q0 -10 -21 -6Z'))
    g.fillStyle='#fff0c3';g.fill(new Path2D('M-21 -10Q0 -13 21 -10L20 -5Q0 -8 -20 -5Z'))
    g.fillStyle=hairTone;g.fill(new Path2D('M-20 -4Q0 -7 20 -4Q21 11 14 16Q0 19 -16 14Q-21 8 -20 -4Z'))
   }else if(charId==='01'&&variant==='A'){
    g.fillStyle=black;g.fill(new Path2D('M-28 24Q-30 -6 -22 -28Q-8 -40 12 -36Q28 -24 29 6Q30 22 25 27Q0 21 -28 24Z'))
    g.fillStyle=hairTone;g.fill(new Path2D('M-24 20Q-26 -6 -19 -25Q-6 -36 10 -32Q23 -21 25 6Q25 18 21 22Q0 16 -24 20Z'))
    g.fillStyle=paper;g.fill(new Path2D('M-15 -22Q-2 -31 12 -20Q0 -25 -10 -15Z'))
   }else{
    const skull='M-24 8Q-28 -16 -17 -32Q0 -42 18 -31Q28 -16 24 8Q18 21 0 22Q-18 21 -24 8Z'
    const inner='M-20 6Q-24 -14 -14 -28Q0 -37 15 -27Q24 -14 20 6Q14 17 0 18Q-15 17 -20 6Z'
    g.fillStyle=black;g.fill(new Path2D(skull))
    g.fillStyle=hairTone;g.fill(new Path2D(inner))
    if(charId==='04'){
     g.fillStyle=black;g.fill(new Path2D('M-24 -6L-32 -13 -21 -18Z M23 -8L31 -15 20 -20Z M-8 -33L-11 -42 0 -36 9 -42 11 -32Z'))
     g.fillStyle=hairTone;g.fill(new Path2D('M-22 -8L-28 -13 -19 -17Z M21 -10L27 -15 19 -18Z'))
    }
    if(charId==='01'&&variant==='B'){
     g.fillStyle=black;g.beginPath();g.ellipse(0,-27,13,10,0,0,PI*2);g.fill()
     g.fillStyle=hairTone;g.beginPath();g.ellipse(0,-27,9.5,7,0,0,PI*2);g.fill()
    }else if(charId==='03'&&variant==='B'){
     g.fillStyle='#d4d9de';g.fill(new Path2D('M-21 -1Q-21 12 -12 17Q0 20 12 17Q21 12 21 -1Q13 5 0 6Q-13 5 -21 -1Z'))
     g.fillStyle=sk.hi;g.fill(new Path2D('M-11 -26Q0 -34 11 -24Q2 -28 -8 -22Z'))
    }else{
     g.fillStyle=crownTone;g.fill(new Path2D('M-13 -22Q0 -31 13 -19Q2 -24 -7 -14Z'))
     if(charId!=='03'){g.fillStyle=paper;g.fill(new Path2D('M-14 -18Q-1 -27 11 -16Q1 -21 -6 -12Z'))}
    }
   }
   g.restore()
   g.restore()
   return
  }
  g.save()
  if(relX!==1)g.scale(relX,1)
  if(infectedCast&&meta){
   drawZombieProfile(g,'Z'+charId,curP.headScale*2)
   g.restore()
   g.restore()
   return
  }
  g.translate(spec.headOff[0]*headRel,spec.headOff[1]*headRel)
  if(m.id==='ride'&&helmet){
   const k=headRel*(spec.helmetScale||1)
   g.clip(new Path2D(`M${-18*k} ${-9*k}L${30*k} ${-18*k} ${46*k} ${-12*k} ${48*k} ${14*k} ${52*k} ${44*k} ${-18*k} ${44*k}Z`))
  }
  if(hAtlas?.naturalWidth&&meta){
   const sc=meta.scale*headRel
   const sw=meta.w*sc,sh=meta.h*sc
   g.imageSmoothingQuality='high'
   g.drawImage(hAtlas,meta.x,meta.y,meta.w,meta.h,-meta.earX*sc,-meta.earY*sc,sw,sh)
  }
  if(withDecor&&!infectedCast&&m.closed){
   g.globalAlpha*=m.closed
   if(headRel!==1)g.scale(headRel,headRel)
   const e=spec.eye
   g.fillStyle=sk.near;g.fill(new Path2D(`M${e.x-e.w/2} ${e.y-e.h/2}H${e.x+e.w/2}V${e.y+e.h/2}H${e.x-e.w/2}Z`))
   g.strokeStyle=black;g.lineWidth=2.4;g.beginPath();g.moveTo(e.x-e.w*0.42,e.y);g.lineTo(e.x,e.y+2.2);g.lineTo(e.x+e.w*0.42,e.y+0.4);g.stroke()
  }
  g.restore()
  if(m.id==='ride'&&helmet){
   const hs=0.358*headRel*(spec.helmetScale||1)
   g.save();g.scale(hs,hs);g.translate(-378,-154)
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
  if(!bAtlas?.naturalWidth||rimStrength<=0)return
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
  x0=Math.floor(x0-96);y0=Math.floor(y0-110)
  x1=Math.ceil(x1+96);y1=Math.ceil(Math.min(10,y1+44))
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
  og.fillStyle=rimColor||'#14c2c4'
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

  ctx.save()
  ctx.globalAlpha*=Math.min(1,Math.max(0,rimStrength))
  ctx.imageSmoothingQuality='high'
  ctx.drawImage(out,x0,y0,bw,bh)
  ctx.restore()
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

function drawZombieRef(ctx,zid,x,y,maxW,maxH){
 const meta=zombieRects[zid+'_ref']
 if(!zombieAtlas?.naturalWidth||!meta)return false
 const k=Math.min(maxW/meta.w,maxH/meta.h)
 const w=meta.w*k,h=meta.h*k
 ctx.imageSmoothingQuality='high'
 ctx.drawImage(zombieAtlas,meta.x,meta.y,meta.w,meta.h,x+(maxW-w)/2,y+(maxH-h)/2,w,h)
 return true
}

// The first five crops have different transparent margins. Fit their ink to
// the 45-degree keys in P9 units, around the ear, with the jaw at y=15.
// This is separate from drawZombieHead, which fits a square thumbnail.
const infectedFit={Z01:[46,47],Z02:[50,45],Z03:[50,47],Z04:[49,44],Z05:[47,45]}
function drawZombieProfile(ctx,id,scale=1){
 const m=zombieRects[id+'_head']
 if(!m||!zombieAtlas?.naturalWidth)return false
 const [w,h]=infectedFit[id]
 ctx.imageSmoothingQuality='high'
 ctx.drawImage(zombieAtlas,m.x,m.y,m.w,m.h,
  -w*scale*m.earX/m.w,(15-h)*scale,w*scale,h*scale)
 return true
}

function drawZombieHead(ctx,zid,x=0,y=0,size=80){
 const meta=zombieRects[zid+'_head']
 if(!zombieAtlas?.naturalWidth||!meta)return false
 const k=Math.min((size-8)/meta.w,(size-8)/meta.h)
 const w=meta.w*k,h=meta.h*k
 ctx.imageSmoothingQuality='high'
 ctx.drawImage(zombieAtlas,meta.x,meta.y,meta.w,meta.h,x+(size-w)/2,y+(size-h)/2,w,h)
 return true
}
