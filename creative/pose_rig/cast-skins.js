// Modular anatomical body & head skins for Character Sheet actors (01, 02, 05).
// Uses F3Rig's exact IK joint coordinates (hip, knee, ankle, shoulder, elbow, wrist, neck, ear)
// so all 25 actions preserve rigid bone lengths, floor/prop contacts, and paired attack alignments.
const castAtlas=typeof Image==='undefined'?null:new Image()
if(castAtlas)castAtlas.src='data:image/webp;base64,@castAtlas'
const castRects=@castRects
const castReady=castAtlas?castAtlas.decode():Promise.resolve()

const characters=Object.freeze({
 '01':{
  id:'01',name:'สาวออฟฟิศ',role:'OFFICE WORKER',
  summary:'เชิ้ตครีมพับแขน • สายคล้องบัตรแดง • กางเกงเอวสูงเขียวเข้ม • โลฟเฟอร์ดำ',
  variants:{A:'01A บ๊อบสั้น',B:'01B เกล้ามวย'},
  build:'slender',
  skin:{near:'#f89b3b',hi:'#ffc86d',sh:'#c75e25',far:'#c76c32',farSh:'#8b3d20'},
  neckW:11.2,headOff:[0,1],headRot:-0.02,
  eye:{x:29,y:-8.5,w:15,h:7.5}
 },
 '02':{
  id:'02',name:'ชายวัยทำงาน',role:'COMMUTER',
  summary:'โปโลเขียวเข้มขลิบครีม • เข็มขัดดำ • ชิโนกากี • ผ้าใบครีม',
  variants:{A:'02A ผมเสย',B:'02B ผมตั้งมีหนวดเครา'},
  build:'regular',
  skin:{near:'#f89a38',hi:'#ffc86d',sh:'#c55c24',far:'#c46b31',farSh:'#883c1f'},
  neckW:13.6,headOff:[0,1],headRot:-0.02,
  eye:{x:29,y:-8.5,w:16,h:7.5}
 },
 '05':{
  id:'05',name:'เจ้าหน้าที่ รปภ.',role:'TRANSIT SECURITY',
  summary:'เชิ้ตครีมอาร์มแขน • เสื้อกั๊กสะท้อนแสง • วิทยุ • กางเกงกรมท่า • บู๊ทดำ',
  variants:{A:'05A หน้าเกลี้ยง',B:'05B หนวดเข้ม'},
  build:'sturdy',
  skin:{near:'#f59633',hi:'#ffc266',sh:'#c05a21',far:'#be662f',farSh:'#83381d'},
  neckW:14.8,headOff:[0,2],headRot:-0.02,
  eye:{x:29,y:-8.5,w:16,h:7.5}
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
 const {black,paper,rim,enter,exit,p,b,grad,ellipse,line,from,fingers}=helpers
 const {sin,cos,atan2,PI,max,min}=Math
 const sk=spec.skin
 const slim=spec.build==='slender',sturdy=spec.build==='sturdy'

 function pickExpr(){
  if(expression&&expression!=='auto')return expression
  if(m.shock>0.35)return 'shock'
  if(m.partner&&m.fall>0.08&&!m.closed)return 'fear'
  if(['kick','knee','batter','guard'].includes(m.id)&&m.u>0.25&&m.u<0.82)return 'anger'
  return 'neutral'
 }

 // Anatomical leg with distinct thigh contour, seamless knee cap, calf taper, and tailored shoe.
 function leg(l,near){
  if(charId==='01'){
   const base=near?'#214949':'#153034',hi=near?'#3a7270':'#23484c',sh=near?'#11272b':'#0b191d'
   // Thigh (high-waisted tailored slim trousers)
   from(l.hip,l.knee)
   if(near)p(rim,'M-19 -11L-23 18 -17 108 -11 124 -4 18Z')
   p(black,'M-17 -14L11 -16 19 18 18 64 14 126 1 136 -15 127 -20 38Z')
   p(base,'M-14 -10L9 -12 15 17 10 121 -12 123 -16 52Z')
   p(hi,'M-4 -8L10 12 4 114 -3 55Z')
   p(sh,'M-15 24L8 19 -12 68Z M10 56L-9 112 12 88Z')
   exit()
   // Shin + knee joint cap + tailored cropped cuff showing slender ankle
   from(l.knee,l.ankle)
   ellipse(black,0,0,16);ellipse(base,0,0,12.5)
   if(near)p(rim,'M-15 6L-20 40 -14 109 -9 109 -12 38Z')
   p(black,'M-14 -5L11 -7 16 26 11 112 -12 112 -17 34Z')
   p(base,'M-11 -3L8 -4 12 26 8 108 -9 108 -13 36Z')
   p(hi,'M-3 4L9 22 4 104 -3 52Z')
   p(sh,'M-12 20L7 12 -10 72Z M8 62L-8 106 9 94Z')
   // Exposed warm ankle below cropped hem
   p(black,'M-9 109H9L8 124H-8Z')
   p(near?sk.near:sk.far,'M-6 110H6L5 123H-5Z')
   exit()
   // Black penny loafer (sole flush at y=19, heel=-18, toe=45)
   enter(l.ankle.x,l.ankle.y,l.angle)
   p(black,'M-16 -4L8 -4 18 3 41 6 45 16 44 19H-18V7Z')
   // Slight instep skin visible at loafer opening
   p(near?sk.near:sk.far,'M-9 -4L8 -4 14 2 2 4 -9 1Z')
   // Glossy black loafer body + vamp strap + low heel
   p(near?'#20242d':'#161920','M-14 0L-6 2 8 3 20 3 39 8 42 15H-15Z')
   p(near?'#566070':'#343b47','M15 4L28 6 24 10 13 8Z M30 8L40 10 38 13 28 11Z')
   b(black,-17,15,61,4)
   b(near?'#3c4352':'#242933',-15,15,18,2)
   exit()
  }else if(charId==='02'){
   const base=near?'#bc8e58':'#8c663e',hi=near?'#e2ba84':'#a67f53',sh=near?'#7a5330':'#563921'
   // Thigh (pleated khaki chinos)
   from(l.hip,l.knee)
   if(near)p(rim,'M-21 -12L-26 20 -20 109 -12 126 -3 16Z')
   p(black,'M-19 -15L13 -18 23 18 22 66 17 129 2 141 -18 132 -23 40Z')
   p(base,'M-16 -11L10 -14 19 16 12 124 -14 127 -19 56Z')
   p(hi,'M-2 -10L14 14 7 116 -4 52Z')
   p(sh,'M-17 28L12 18 -13 78Z M13 58L-10 118 15 92Z')
   p(black,'M-14 38L18 31 0 40 -9 64Z M13 68L-7 112 15 94Z')
   exit()
   // Shin + knee cap (chinos hem down to ankle)
   from(l.knee,l.ankle)
   ellipse(black,0,0,18.5);ellipse(base,0,0,14.5)
   if(near)p(rim,'M-18 8L-23 38 -15 114 -10 114 -14 38Z')
   p(black,'M-16 -7L13 -9 20 26 14 118 -15 118 -13 94 -20 34Z')
   p(base,'M-13 -4L10 -5 15 26 10 114 -12 114 -10 94 -16 37Z')
   p(hi,'M-3 4L11 22 6 108 -3 56Z')
   p(sh,'M-14 18L9 4 -12 72Z M10 74L-10 112 11 102Z')
   p(black,'M-14 109L12 103 0 112 11 114Z')
   exit()
   // Cream/white athletic sneaker (sole flush at y=19, heel=-18, toe=45)
   enter(l.ankle.x,l.ankle.y,l.angle)
   p(black,'M-17 -8L11 -8 24 0 42 5 45 19H-18V6Z')
   p(near?'#f4ddae':'#bfa780','M-14 -5H9L23 2 40 7 41 14H-15Z')
   p(near?'#fff6de':'#d9c5a2','M-12 -4L6 -3 19 4 36 8 15 7 -12 2Z')
   p(near?'#c4a67d':'#8d7557','M-13 4L4 5 11 12 -14 12Z M11 4L24 6 16 11Z')
   line(black,2,11,-2,16,1);line(black,2,16,1,21,3);line(black,2,21,3,26,5)
   b(near?'#fff4d8':'#bfb094',-16,13,59,4)
   b(black,-17,17,61,2)
   exit()
  }else{
   // 05 Security Guard: dark navy uniform trousers + heavy lace-up black combat boots
   const base=near?'#2f3342':'#20232f',hi=near?'#4e5569':'#323747',sh=near?'#181a24':'#10121a'
   from(l.hip,l.knee)
   if(near)p(rim,'M-22 -12L-28 20 -21 110 -12 128 -2 16Z')
   p(black,'M-20 -15L14 -19 25 19 23 68 18 131 2 143 -19 133 -25 40Z')
   p(base,'M-17 -11L11 -14 20 16 13 125 -15 128 -20 56Z')
   p(hi,'M-3 -10L15 14 7 118 -4 52Z')
   p(sh,'M-18 28L13 18 -14 82Z M14 60L-11 118 16 94Z')
   p(black,'M-15 39L20 31 1 40 -9 66Z')
   exit()
   // Shin + tall combat boot cuff wrapping lower shin
   from(l.knee,l.ankle)
   ellipse(black,0,0,19.5);ellipse(base,0,0,15.5)
   if(near)p(rim,'M-19 8L-24 38 -17 98 -11 98 -15 38Z')
   p(black,'M-17 -7L14 -10 21 26 16 96 -16 96 -21 34Z')
   p(base,'M-14 -4L10 -5 16 26 12 92 -13 92 -17 37Z')
   p(hi,'M-3 4L12 22 7 88 -3 52Z')
   p(sh,'M-15 20L10 6 -13 68Z')
   // Upper boot shaft (y = 88..122)
   p(black,'M-15 88H14L13 124H-14Z')
   p(near?'#232732':'#161922','M-12 91H11L10 122H-11Z')
   p(near?'#4d5566':'#2d323e','M2 93H9L8 120H1Z')
   line(near?'#7b8494':'#474e5c',2.2,6,97,11,97);line(near?'#7b8494':'#474e5c',2.2,6,105,11,105);line(near?'#7b8494':'#474e5c',2.2,6,113,11,113)
   exit()
   // Heavy black tactical combat boot (sole flush at y=19, heel=-18, toe=45)
   enter(l.ankle.x,l.ankle.y,l.angle)
   p(black,'M-17 -12L12 -12 24 -1 42 3 45 19H-18V4Z')
   p(near?'#232732':'#161922','M-14 -9H10L23 2 40 6 41 13H-15Z')
   p(near?'#535c6e':'#313744','M22 4L38 7 37 11 22 9Z M-12 -5L0 -4 -6 7 -13 6Z')
   line(near?'#8690a0':'#4b5362',2,10,-4,16,-1);line(near?'#8690a0':'#4b5362',2,14,0,20,3)
   // Heavy lugged sole
   b(black,-18,13,63,6)
   b(near?'#3c4250':'#232732',-16,14,59,2)
   exit()
  }
 }

 // Anatomical arm with character-specific sleeves, seamless elbow joint, watch, and articulated hand.
 function arm(l,near){
  const skin=near?sk.near:sk.far,skinSh=near?sk.sh:sk.farSh
  if(charId==='01'){
   // Rolled-up cream blouse sleeve covering upper arm down to elbow cuff
   const sl=near?'#f5d7a3':'#c5ab82',slHi=near?'#fff3d2':'#d9c39e',slSh=near?'#c29869':'#8f7252'
   from(l.shoulder,l.elbow)
   if(near)p(rim,'M-13 -14L-21 -3 -18 46 -21 68 -12 84Z')
   p(black,'M-17 -5L-5 -16 11 -12 17 10 15 56 18 74 13 88 -14 88 -18 70 -15 44Z')
   p(sl,'M-14 -3L-4 -13 9 -9 14 11 12 54 14 74 -12 78 -14 48Z')
   p(slHi,'M-12 0L-4 -10 -10 26Z M-11 62L9 58 -9 74Z')
   p(slSh,'M10 4L-6 32 11 24 8 52 -8 64 12 58Z')
   exit()
   // Elbow cuff + slender bare forearm + slim black-gold wristwatch
   from(l.elbow,l.wrist)
   ellipse(black,0,0,15);ellipse(sl,0,0,12)
   // Smooth rolled blouse cuff wrapping over the elbow bend
   p(black,'M-14 2L13 0 14 16 -13 18Z')
   p(sl,'M-12 -1L11 -2 11 13 -10 15Z')
   p(slSh,'M-10 8L10 6 10 13 -10 15Z')
   // Slender bare forearm
   p(black,'M-11 15L10 14 8 80 -8 80Z')
   p(skin,'M-8 16L8 15 6 77 -6 77Z')
   p(skinSh,'M-8 17L7 16 -7 24Z M7 18L2 74 6 68Z')
   if(near){b(black,-8,56,16,7);b('#f5c962',-5,57.5,6,4)}
   exit()
  }else if(charId==='02'){
   // Dark forest-teal short sleeve with cream trim stripe + bare muscular lower bicep & forearm
   const sl=near?'#214445':'#162f31',slHi=near?'#396c6c':'#234648',slSh=near?'#112428':'#0b181b'
   from(l.shoulder,l.elbow)
   if(near)p(rim,'M-15 -16L-25 -5 -22 38 -23 58 -14 64Z')
   // Bare lower bicep first
   p(black,'M-15 44L14 42 13 86 -13 86Z')
   p(skin,'M-12 46L11 45 10 84 -10 84Z')
   p(skinSh,'M-11 47L11 46 -10 56Z M10 50L4 82 10 76Z')
   // Short sleeve upper half
   p(black,'M-21 -6L-6 -19 14 -14 21 9 19 54 -19 58 -22 34Z')
   p(sl,'M-18 -4L-5 -15 11 -11 17 10 15 49 -16 53 -18 34Z')
   p(slHi,'M-15 0L-6 -12 -12 24Z')
   p(slSh,'M13 2L-8 28 14 20 11 44 -10 49 14 45Z')
   // Signature cream sleeve cuff stripe
   p(near?'#f4e1b8':'#bfb090','M-17 44L16 40 16 46 -17 50Z')
   exit()
   // Seamless bare elbow (skin ellipse drawn over forearm top seam so no ink cuts across arm!)
   from(l.elbow,l.wrist)
   ellipse(black,0,0,14.5)
   p(black,'M-14 0L14 0 15 12 10 81 -10 81 -14 14Z')
   p(skin,'M-11 -1L11 -1 11 11 7 77 -7 76 -11 12Z')
   ellipse(skin,0,0,11.5)
   p(skinSh,'M9 7L3 73 8 67Z')
   line(skinSh,2,2,2,9,5)
   if(near){b(black,-10,55,20,9);b('#e8e0cc',-7,57,7,5)}
   exit()
  }else{
   // 05 Security Guard: cream short uniform sleeve + dark navy shield patch + sturdy forearm
   const sl=near?'#f3d9b1':'#c4aa85',slHi=near?'#fff3d8':'#dbc4a0',slSh=near?'#be9e75':'#8c7252'
   from(l.shoulder,l.elbow)
   if(near)p(rim,'M-16 -16L-27 -5 -24 40 -25 58 -15 65Z')
   // Bare sturdy lower bicep
   p(black,'M-16 46L15 44 14 86 -14 86Z')
   p(skin,'M-13 48L12 47 11 84 -11 84Z')
   p(skinSh,'M-12 49L12 48 -11 58Z M11 52L5 82 11 76Z')
   // Cream short uniform sleeve
   p(black,'M-23 -6L-7 -20 15 -14 22 10 20 56 -20 60 -24 36Z')
   p(sl,'M-19 -4L-6 -16 12 -11 18 11 16 51 -17 55 -20 35Z')
   p(slHi,'M-16 0L-7 -12 -13 24Z')
   p(slSh,'M14 2L-8 28 15 22 12 46 -11 51 15 47Z')
   // Dark uniform cuff trim + navy shield patch on near arm
   p('#2a2e3b','M-18 48L17 44 17 50 -18 54Z')
   if(near){
    p(paper,'M-8 10H9L10 26 1 36 -9 26Z')
    p('#272b38','M-6 12H7L8 25 1 33 -7 25Z')
   }
   exit()
   // Seamless sturdy bare elbow & forearm
   from(l.elbow,l.wrist)
   ellipse(black,0,0,15.5)
   p(black,'M-15 0L15 0 16 12 11 81 -11 81 -15 14Z')
   p(skin,'M-12 -1L12 -1 12 11 8 77 -8 76 -12 12Z')
   ellipse(skin,0,0,12.5)
   p(skinSh,'M10 7L4 73 9 67Z')
   line(skinSh,2,2,2,10,5)
   exit()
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
  const len=Math.hypot(jawTarget.x-collarBase.x,jawTarget.y-collarBase.y)
  const w=spec.neckW,topW=w-2.2
  from(collarBase,jawTarget)
  // Note: because jawTarget is above collarBase (~180° rotation), local -X is front/chin and +X is back/nape.
  p(black,`M${-w-2.5} -4H${w+2.5}L${topW+2.2} ${len+2}H${-topW-2.2}Z`)
  p(sk.near,`M${-w} -3H${w}L${topW} ${len+1}H${-topW}Z`)
  // Crisp jaw cast shadow directly under the chin (front/-X side)
  p(sk.sh,`M${-topW} ${len*0.34}L${topW-1} ${len*0.52} ${topW} ${len+1} ${-topW} ${len+1}Z`)
  p(black,`M${-topW-1} ${len*0.42}L${topW*0.18} ${len*0.64} ${-topW} ${len+1}Z`)
  exit()
 }

 // Character-specific pelvis bridge so hip rotation never opens a gap between torso and thighs.
 function pelvis(){
  const col=charId==='01'?'#214949':charId==='02'?'#bc8e58':'#2f3342'
  enter(m.hip.x,m.hip.y,m.lean*0.6)
  const rx=slim?25:sturdy?31:29,ry=slim?21:23
  ellipse(black,0,0,rx+3,ry+3)
  ellipse(col,0,0,rx,ry)
  exit()
 }

 // Character-specific head from extracted Character Sheet atlas + dynamic expression + helmet clip.
 function head(){
  const expr=pickExpr()
  const key=charId+variant+'_'+expr
  const meta=castRects[key]||castRects[charId+'A_neutral']
  enter(m.ear.x,m.ear.y,m.tilt+spec.headRot)
  enter(spec.headOff[0],spec.headOff[1])
  if(m.id==='ride'&&helmet){
   // Clip hair/cap neatly inside the motorcycle helmet shell while keeping cheek, jaw and ear visible.
   ctx.clip(new Path2D('M-18 -9L30 -18 46 -12 48 14 52 44 -18 44Z'))
  }
  if(castAtlas?.naturalWidth&&meta){
   const sw=meta.w*meta.scale,sh=meta.h*meta.scale
   ctx.imageSmoothingQuality='high'
   ctx.drawImage(castAtlas,meta.x,meta.y,meta.w,meta.h,-meta.earX*meta.scale,-meta.earY*meta.scale,sw,sh)
  }
  if(m.closed){
   // Soft skin-toned closed eyelid aligned to each character's eye band
   ctx.globalAlpha*=m.closed
   const e=spec.eye
   p(sk.near,`M${e.x-e.w/2} ${e.y-e.h/2}H${e.x+e.w/2}V${e.y+e.h/2}H${e.x-e.w/2}Z`)
   line(black,2.4,e.x-e.w*0.42,e.y,e.x,e.y+2.2,e.x+e.w*0.42,e.y+0.4)
  }
  exit()
  if(m.id==='ride'&&helmet){
   // Match exact F3 motorcycle helmet geometry from draw.js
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

 // Character-specific torso with collar, blouse/shirt/vest details, and dynamic gravity lanyard.
 function torso(){
  // Draw articulated neck first (behind shirt collar lapels & behind head jawline)
  neckLink()
  enter(m.hip.x,m.hip.y,m.lean)
  if((m.id==='faceUp'||m.supine)&&m.lean<-0.9)ctx.scale(1-0.12*helpers.step(0.65,0.83,m.fall??m.u),1)

  if(charId==='01'){
   // Office Worker: crisp cream button-down blouse + high-waist dark teal waistband + gravity lanyard
   p(rim,'M-29 -138L-40 -114 -31 -40 -34 -8 -23 -8Z')
   p(black,'M-27 -142L-8 -154 18 -147 34 -120 27 -52 29 -12 14 7 -31 1 -26 -48 -35 -114Z')
   // Clean cream blouse upper body (warm tan cel folds matching lineup-a.png)
   p(grad(-28,-54,28,-122,'#dec092','#f5d7a3','#fff3d4'),'M-24 -138L-7 -149 16 -143 30 -119 23 -50 24 -26 -24 -26 -23 -52 -31 -111Z')
   p('#c99f6f','M-26 -112L10 -76 -18 -58 -24 -86Z M-22 -44L14 -68 2 -36 22 -42 19 -28 -22 -28Z')
   p('#a3784d','M-24 -36L16 -36 18 -28 -23 -28Z')
   // High-waist dark-teal trouser waistband tucked cleanly at y=-29..+4
   p('#214949','M-25 -29H25L26 -10 12 3 -27 -3Z')
   p('#11272b','M-25 -20H25L25 -10 12 3 -27 -3Z')
   p(black,'M-27 -30H27V-26H-27Z')
   // Subtle V-neck skin & crisp blouse collar lapels
   p(sk.near,'M-4 -149L12 -145 14 -122 2 -128Z')
   p(black,'M-21 -148L-6 -154 6 -128 -11 -131Z M10 -127L16 -149 23 -138Z')
   p('#fff1cf','M-18 -145L-7 -150 3 -132 -9 -134Z M12 -131L17 -145 21 -138Z')
   // Gravity-reactive red lanyard & black ID badge
   enter(7,-136,max(-0.5,min(0.55,-m.lean*0.58)))
   line(black,6.5,-9,-6,3,36);line('#c9402e',3.5,-9,-6,3,36)
   line(black,5.5,7,-4,4,36);line('#e0543f',2.8,7,-4,4,36)
   b(black,-4,34,16,22);b('#2a2f3a',-2,36,12,18);b('#606b7a',-1,38,10,5);b('#e8dfc8',2,32,4,4)
   exit()
  }else if(charId==='02'){
   // Commuter: dark forest-teal polo + cream pocket bar + leather belt + khaki waist
   p(rim,'M-33 -139L-46 -119 -36 -42 -39 -9 -27 -9Z')
   p(black,'M-31 -142L-9 -156 22 -148 39 -122 32 -48 36 -10 16 8 -36 0 -31 -46 -42 -116Z')
   // Dark teal polo shirt
   p(grad(-32,-54,32,-124,'#142c2f','#214445','#36696a'),'M-28 -138L-8 -151 19 -144 35 -120 28 -48 31 -18 -31 -18 -28 -52 -38 -111Z')
   p('#112428','M-28 -122L22 -68 28 -52 -18 -88Z M-24 -34L20 -70 4 -34 29 -42 26 -20 -29 -20Z')
   p(black,'M-33 -100L25 -44 28 -32 -36 -82Z')
   // Cream horizontal chest pocket trim bar
   p(black,'M6 -108H27V-98H6Z');p('#f4e1b8','M8 -106H25V-101H8Z')
   // Belt + silver buckle + khaki waistband below
   p('#bc8e58','M-32 -12H33L31 -8 14 4 -33 -3Z')
   p(black,'M-33 -22H33V-9H-33Z')
   p('#2d313a','M-30 -19H30V-12H-30Z')
   p(black,'M10 -22H26V-9H10Z');p('#e2dcc8','M12 -20H24V-11H12Z');p('#262a33','M15 -18H21V-13H15Z')
   // Open polo collar + skin V-neck
   p(sk.near,'M-4 -151L14 -146 16 -120 2 -128Z')
   p(black,'M-24 -149L-8 -155 8 -126 -11 -132Z M11 -128L19 -150 28 -139Z')
   p('#2a5557','M-21 -146L-9 -151 4 -131 -9 -135Z M13 -132L19 -146 25 -139Z')
  }else{
   // 05 Security Guard: cream dress shirt + black tie + dark navy tactical vest + reflective stripes + radio
   p(rim,'M-38 -142L-49 -118 -40 -42 -42 -8 -30 -8Z')
   p(black,'M-36 -146L-10 -159 24 -150 42 -121 37 -48 40 -8 18 9 -40 1 -35 -48 -46 -114Z')
   // Dark navy tactical vest base
   p(grad(-36,-50,36,-126,'#1a1d27','#2f3342','#464d60'),'M-33 -142L-9 -153 21 -145 38 -120 33 -48 35 -18 -35 -18 -31 -52 -42 -111Z')
   // Cream uniform shirt V-opening + black necktie
   p('#f3d9b1','M-8 -153L20 -146 18 -110 0 -116Z')
   p(black,'M1 -146L11 -145 14 -112 6 -108 1 -115Z')
   p('#252936','M4 -144L9 -143 11 -114 6 -112Z')
   // Shirt collar lapels
   p(black,'M-20 -152L-6 -157 6 -136 -11 -139Z M11 -136L20 -152 29 -142Z')
   p('#fff2d6','M-17 -149L-7 -153 3 -139 -9 -141Z M13 -139L20 -149 26 -142Z')
   // Crisp dual horizontal reflective stripes across vest
   for(const y of [-96,-60]){
    b(black,-35,y-2,70,15)
    b('#d5c49c',-33,y,66,11)
    b('#fff3d4',-28,y,50,7)
   }
   // Vest shading folds & tactical shoulder epaulette
   p('#151722','M-39 -112L18 -72 -24 -36 22 -24 -34 -20Z')
   p(black,'M-32 -147L-10 -154 -6 -142 -29 -135Z')
   p('#f3d9b1','M-28 -144L-14 -149 -12 -145 -26 -140Z')
   // Tactical utility belt + buckle + dark navy pants waist
   p('#2f3342','M-36 -11H36L34 -7 16 5 -36 -2Z')
   b(black,-38,-22,76,14)
   b('#242834',-35,-19,70,8)
   b('#b3a88a',11,-20,16,10);b('#1d202b',15,-18,8,6)
   // Belt-mounted walkie-talkie radio tucked neatly on hip
   b(black,-22,-60,3.5,20)
   p(black,'M-30 -42H-10L-8 -10H-29Z')
   p('#343948','M-27 -39H-13L-11 -13H-26Z')
   b('#5c6476',-25,-36,11,5)
   b('#181b24',-25,-28,10,2);b('#181b24',-25,-23,10,2);b('#181b24',-25,-18,10,2)
  }
  exit()
  // Draw character sheet head on top of articulated neck & collar!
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

