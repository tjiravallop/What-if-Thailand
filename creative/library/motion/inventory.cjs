// Read-only numerical sampling. No renderer, stage edits or generated animations.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict')
const root=path.resolve(__dirname,'../../..')
const rig='creative/pose_rig/', out=process.env.F3||root+'/'+rig+'output'
const read=p=>fs.readFileSync(root+'/'+p,'utf8')
const json=p=>JSON.parse(read(p))
global.F3Rig=require(out+'/f3-rig.js')
global.F3Wardrobe=require(out+'/f3-wardrobe.js')
require(out+'/f3-scenes.js')
const core='.agents/skills/wit-stage-onescene/engine/toon_3d_core.js'
const angle='.agents/skills/wit-production/scripts/angle.js'
require(root+'/'+core)
assert(fs.readFileSync(out+'/f3-scenes.js','utf8').includes(read(angle)))
const rows=[], add=r=>{assert(!rows.some(x=>x.id===r.id),r.id);rows.push(r);return r}
const native=new Map(), actions={...F3Rig.actions,...F3Rig.zombieActions}
const demo='creative/stage_onescene_demo/'
const human='W05/T05', undead='02/Z02'
const finite=a=>assert(a.length>=2&&a.every(Number.isFinite))
function joints(p){
 for(const v of [p.hip,p.neck,...p.legs.flatMap(l=>[l.knee,l.foot]),...p.arms.flatMap(l=>[l.hand,l.elbow])])finite(v)
}
let samples=0,projected=0
for(const zombie of [false,true]){
 const pairs=(zombie?F3Wardrobe.undead:F3Wardrobe.pairs).map(p=>p.outfit+'/'+p.head)
 for(const motion of P9.motions){
  if(!zombie&&['stagger','chase','lunge'].includes(motion))continue
  const points=[{frame:0,at:[0,0,0],motion,u0:0},{frame:24,at:[0,0,1],motion,u1:1,u:1}]
  const keys=new Set()
  for(const pair of pairs)for(const [frame,view] of [[0,0],[9,90],[24,180]]){
   const st=OneSceneCore.evalActorPath(points,frame,24)
   const p=P9.pose({pair,zombie,angle:view,turn:0,motion:st.motion,phase:0},frame/24,st.u)
   assert.equal(st.motion,motion);assert.equal(p.z,zombie);joints(p);samples++
   keys.add(p.key)
  }
  assert.equal(keys.size,1)
  const [master]=keys
  const overlay=['look','lookBack'].includes(motion)
  const id=overlay?'view.'+(zombie?'z.':'h.')+motion:F3Scenes.master[master]
  const v=native.get(id)||{tokens:[],master,zombie}
  v.tokens.push(motion)
  native.set(id,v)
 }
}
function attach(row,b){
 const {master,zombie,tokens}=b
 const pair=zombie?undead:human,loop=!!actions[master].loop
 Object.assign(row,{status:'READY',controls:loop?'loop':'once',master,seconds:actions[master].seconds,
   oneScene:{type:'p9',pair,zombie,motion:tokens[0],aliases:tokens.slice(1)},source:angle,
   rigTest:'waypoint+pose'})
}
for(const shot of F3Scenes.shots){
 const {id,label,group,seconds,pair}=shot
 const master=Object.keys(F3Scenes.master).find(k=>F3Scenes.master[k]===id)
 const zombie=[12,18].includes(group)
 const cast=F3Scenes.sample(id,.5).cast.map(x=>x.rig.outfit+'/'+x.rig.head)
 for(const testPair of new Set([pair,zombie?undead:human])){
  for(const [u,a] of [[0,0],[.5,90],[1,180]]){
   const f=F3Scenes.sample(id,u,testPair)
   for(const {p} of F3Scenes.project(f,a).list)joints(p)
   projected++
  }
 }
 const row=add({id,label,group:'R'+group,domain:zombie?'zombie':'human',status:'ADAPT',
  controls:cast.length>1?'ensemble':'scene',source:rig+'p9/scenes/'+(master?'catalog':'actions')+'.js',
  scene:{seconds,pair,cast,angle:shot.angle},rigTest:'sample+project'})
 if(master)row.master=master
 if(Object.hasOwn(F3Motion.names,master)){
  row.r8=master
  for(const a of [0,45,90,135,180,225,270,315])joints(F3Motion.pose({motion:master,angle:a,pair:human},.5))
 }
 if(native.has(id))attach(row,native.get(id))
}
for(const [id,b] of native)if(id.startsWith('view.')){
 const label=b.tokens[0]==='lookBack'?'วิ่งเหลียวหลัง':b.zombie?'กระตุกพร้อมเหลียวมอง':'ยืนเหลียวมองข้าง'
 attach(add({id,label,domain:b.zombie?'zombie':'human',group:'P9'}),b)
}
console.error({samples,projected,ready:native.size})
function checkSide(m){
 for(const pt of [m.hip,m.neck,...m.arm.map(l=>l.wrist),...m.leg.map(l=>l.ankle)])finite([pt.x,pt.y])
}
function side(id,label,spec,source){
 const seq=F3Rig.sequence(spec)
 for(const u of [0,.5,1])checkSide(seq.sample(seq.duration*u).m)
 add({id,label,group:'P4',domain:'human',status:'ADAPT',controls:'sequence',source:rig+source,rigTest:'sequence'})
}
const keys={stop:'หยุดเดิน',startle:'สะดุ้ง',retreat:'ถอยกลัว',brace:'ตั้งหลักยัน',trip:'สะดุด',catch:'ก้าวรับตัว',balance:'คืนสมดุล',kneel:'ย่อเข่าทรุด',sit:'นั่งงอเข่า'}
for(const [motion,label] of Object.entries(keys))
 side('p4.'+motion,label,{duration:1,timeline:[{time:0,motion}]},'sequence.js')
for(const [key,spec] of Object.entries(json(rig+'p4.json')))
 side('seq.'+key,{escape:'ถือมือถือ เหลียว ปล่อยแล้วหนี',fall:'ชะงัก ถอย วิ่งล้ม นั่งแล้วลุก',carry:'ถือกระเป๋า โบก วิ่งแล้วเบรก'}[key],spec,'p4.json')
const p6Path=path.resolve(out,'../p6.js')
assert.equal(fs.readFileSync(p6Path,'utf8'),read(rig+'p6.js'))
const p6=require(p6Path)
assert.deepEqual(p6.scenes,json(rig+'p6_scenes.json'))
for(const [key,s] of Object.entries(p6.scenes)){
 const seq=p6.build(key)
 for(const u of [0,.5,1])for(const a of seq.sample(seq.duration*u).cast)checkSide(a.m)
 add({id:'p6.'+key,label:s.title,group:'P6',domain:s.actors.some(a=>a.pair.includes('/Z'))?'mixed':'human',
 status:'ADAPT',controls:'blocking',source:rig+'p6.js',cast:s.actors.map(a=>a.pair),seconds:s.duration,rigTest:'p6.build'})
}
for(const [group,source,entries] of require('./recipes.json')){
 for(const [key,label,domain='human',controls='shot'] of entries){
  add({id:group+'.'+key,label,group,domain,status:'ADAPT',controls,source,rigTest:'source only'})
 }
}
// P6 requests are search links, not a second copy of a motion.
const candidates={
 27:'g.brake',33:'p4.stop',36:'view.h.look',37:'scroll',38:'call',41:'p4.startle',42:'freeze',
 43:'p4.retreat',45:'head',46:'shake',47:'sob',48:'kneel',49:'laugh',50:'shrug',53:'pant',
 56:'view.h.lookBack',57:'p6.C',58:'riseBack',59:'riseFront',60:'crawlLow',64:'peekCorner',
 66:'p6.C',71:'point',73:'p6.B1',75:'giveItem',76:'giveItem',77:'openDoor',80:'pull',81:'support',
 98:'zDeathForward zRiseUnnatural'
}
const missing=[39,40,44,51,52,54,55,78,82,83,84,85]
const requests=json(rig+'p6_catalog.json').map(({code,label,domain,src,scene,range,status})=>{
 const n=Number(code.slice(1))
 const ids=missing.includes(n)?[add({id:'gap.'+code,label,domain,group:'P6-gap',status:'MISSING',
  controls:'none',source:rig+'p6_catalog.json',rigTest:'no dedicated key'}).id]:
  (candidates[n]?.split(' ')||src).map(k=>F3Scenes.master[k]||k)
 if(scene&&!ids.includes('p6.'+scene))ids.push('p6.'+scene)
 for(const k of ids)assert(rows.some(x=>x.id===k),code+' '+k)
 return {code,label,ids,prior:status,...(scene?{scene,range}:{})}
})
require('./adapter.js')
for(const id of WitMotion.ids){
 const row=rows.find(r=>r.id===id)
 assert(row?.scene && row.status==='ADAPT' && row.domain==='human')
 Object.assign(row,{status:'READY',controls:'adapter',
  adapter:{script:'creative/library/motion/adapter.js',entry:'WitMotion.init',clip:id,
   frames:F3Scenes.index[id].frames,fps:24},rigTest:'see phase2-qa.json'})
}
const controls={
 adapter:['frames ต่อท่า + blend ก่อนเข้า','ระยะตามก้าว พื้นราบ ไม่มีอิสระยืดระยะ','yaw คงแกนเริ่ม ท่าหันภายในคงเดิม','pair คนเท่านั้น ตรวจจุดสัมผัสเมื่อเปลี่ยนสัดส่วน'],
 loop:['คาบ Rig ตามเวลาโลก t ปรับ phase เริ่มได้','at แยกจากก้าว ตรวจเท้า','yaw หรือ autoYaw','pair ในประเภทเดียวกัน'],
 once:['ปรับช่วงเฟรม u0→u1','at แยกจากท่า','yaw หรือ autoYaw','pair ในประเภทเดียวกัน'],
 scene:['ปรับ u 0–1 ใน sample','แยก root ก่อนวางโลก','project ตามมุมมอง','pair ชนิดเดิม ตรวจมือและอุปกรณ์'],
 ensemble:['ปรับ u พร้อมกัน','จัดระยะคู่และจุดจับใหม่','project ทั้งกลุ่ม','pair และ pair2 ตามบท ตรวจสัมผัส'],
 sequence:['time/blend/cycles','advance และ root','ด้านข้าง ตรวจมือเมื่อเปลี่ยนทิศ','เปลี่ยน profile และผูกชุดใหม่'],
 blocking:['ปรับคิวท้องถิ่น','วางจุดสัมผัสใหม่','แปลงแกนฉาก 2D','build(id,{pair}) คนแรก ตรวจคู่'],
 shot:['ผูกคิวช็อต ต้องปรับเวลา','แก้ตำแหน่งและสัมผัส','ผูกมุมเดิม','ปรับตามสัดส่วนใหม่'],
 world:['กำหนด frame ใน waypoints','strideM จาก Rig คน','yaw และ faceTarget','คน walk หรือ run วัด stride ใหม่'],
 legacy:['แก้เวลาเดโม','พิกัดจอเดิม','มุมเดิม','ต้องแปลง Rig'],
 none:['ไม่มี','ไม่มี','ไม่มี','ไม่มี']
}
for(const r of rows){
 assert(controls[r.controls])
 if(!r.source.includes(':'))assert(fs.existsSync(root+'/'+r.source),r.source)
}
const count=Object.fromEntries(['READY','ADAPT','MISSING'].map(k=>[k,rows.filter(r=>r.status===k).length]))
assert.equal(rows.filter(r=>r.master&&!r.id.startsWith('view.')).length,96)
assert.equal(rows.filter(r=>r.scene).length,157)
assert.equal(requests.length,75)
const data={base:'d705c8713d874f913227e7f69e756fe8d9564a7e',core,count,samples,projected,
 controls:Object.fromEntries(Object.entries(controls).map(([k,[speed,distance,direction,character]])=>[k,{speed,distance,direction,character}])),
 motions:rows,requests}
console.log(JSON.stringify(data,null,2))
