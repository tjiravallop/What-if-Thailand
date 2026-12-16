// Compile the audited R2 overlay and versioned scene graphs into a clean, portable pack.
const fs = require('node:fs'), path = require('node:path'), assert = require('node:assert/strict')
const {createCanvas,loadImage,Path2D} = require('@napi-rs/canvas')
process.chdir(__dirname)
const work='output/F3_B01_R3/work'
const json=f=>JSON.parse(fs.readFileSync(f,'utf8'))
const write=(f,obj)=>fs.writeFileSync(f,JSON.stringify(obj,null,2)+'\n')
const layer=(w=1600,h=1920)=>createCanvas(w,h).getContext('2d')
const save=(f,c)=>fs.writeFileSync(f,c.canvas.toBuffer('image/png'))
const cut=(c,d,fill)=>{c.fillStyle=fill;c.fill(new Path2D(d))}
const notes={
 T09:'เส้นทางจากจุดกลางไปด้านหน้าไม่วกกลับหาเสา แยกเสาและราวบนในตัวดูงาน',
 T10:'เก็บป้ายเปล่าและเสาเป็นตัวเลือก ซ่อนทั้งคู่ ย้ายรถให้พ้นขอบและรักษาช่องคนเดิน',
 T11:'จอดหัวเรือด้านข้างปลายท่า เว้นแนวน้ำใต้เสา แยกเงาสัมผัสและหน้ากากท่า',
 T12:'ใช้รถมุมสูงเดิม เก็บรถสำรองหมายเลข 17 นอกชุดแสดงผล ย้ายป้ายพ้นแนวเดิน แยกระยะรถในชุดขนส่ง และเผื่อขอบคนใกล้',
 T13:'แยกป้ายร้านแสงทองให้เคลื่อนตามตึก วาดรถเข็นใหม่ด้วยแสงร้านและเงาสัมผัส'
}
async function assemble(p,props,name){
 const c=layer()
 for(const v of Object.values(props)){
  if(v.layer!==name||v.defaultVisible===false)continue
  const img=await loadImage(p+'/props/'+v.file)
  c.drawImage(img,v.x,v.y,v.width??img.width,v.height??img.height)
 }
 save(p+'/'+name+'.png',c)
}
async function bts(p,s,m){
 // Use the clear vertical gap between the handle group and the pole junction.
 const original=await loadImage(p+'/near.png')
 const pole=layer(),rail=layer()
 pole.drawImage(original,0,0);pole.clearRect(0,0,1000,1920)
 rail.drawImage(original,0,0);rail.clearRect(1000,0,600,1920)
 save(p+'/pole_layer.png',pole);save(p+'/rail_layer.png',rail)
 s.anchor='Door and seat reference, apparent 170 cm. Entry shifted downstage to keep the aisle clear. Middle height remains 618 px.'
 s.depthQA={poleBaseY:1595,nearSplit:['pole_layer.png','rail_layer.png'],order:'Draw pole behind people past its base. Rail always in front. These layers replace near.png together.'}
 m.pole.sceneLayer='../pole_layer.png'
 s.marks=[[1260,745,404,725,750],[1426,710,618,675,722],[1728,625,883,395,645]]
 s.walkQA=[s.marks[0],s.marks[1],[1555,674,731,552,680],[1630,652,797,493,660],s.marks[2]]
}
async function queue(p,s,m){
 const v=m.props
 for(const key of ['queue_sign','roadside_pole'])v[key].defaultVisible=false
 for(const [k,dx] of [['scooter_teal',-28],['scooter_maroon',-35]]){
  v[k].x+=dx;v[k].foot[0]+=dx
 }
 m.notes='Keep sign and post in reserve. Static parked scooters only. Bench and helmet stay paired.'
 s.marks=[[1250,690,181,630,733],[1500,675,446,530,780],[1790,610,754,290,850]]
 s.walkQA=[s.marks[0],[1356,690,293,620,735],...s.marks.slice(1)]
 await assemble(p,v,'mid');await assemble(p,v,'near')
}
async function pier(p,s,m){
 // Quay boundary in full 1600 px stage coordinates. The bow ends before the dock.
 const ring=m.props.lifebuoy
 ring.x-=35;ring.y-=25;ring.foot=[ring.foot[0]-35,ring.foot[1]-25]
 await assemble(p,m.props,'mid')
 s.marks[0]=[1085,981,197,951,1000]
 s.walkQA=[s.marks[0],[1210,947,329,921,965],...s.marks.slice(1)]
 const x=-1088,y=1044
 const boat=await loadImage(p+'/props/canal_boat.png')
 const hull=layer();hull.drawImage(boat,x,y)
 const mask=layer()
 mask.fillStyle='white';mask.fillRect(0,0,1600,1920)
 cut(mask,'M0 1725 L348 1508 L870 1196 H1600 V1920 H0Z M528 1154 L887 1064 V1220 H528Z M562 1210 H642 V1306 H562Z M674 1210 H738 V1261 H674Z','#000')
 // The foreground is solid to the right of the mooring zone. Keep the static mask local.
 mask.fillStyle='black';mask.fillRect(528,0,1072,1920)
 save(p+'/props/dock_occlusion_mask.png',mask)
 const pixels=hull.getImageData(0,0,1600,1920).data
 const shadow=layer()
 // Accumulate contact shadow and small horizontal reflections along the actual waterline.
 for(let i=0;i<528;i++){
  let j=1710
  while(j>1030&&pixels[4*(1600*j+i)+3]<90)j--
  if(j<=1030)continue
  const len=23+5*Math.sin(i/12)+2*Math.cos(i/4)
  const g=shadow.createLinearGradient(0,j-4,0,j+len)
  g.addColorStop(0,'rgba(10,27,46,.77)');g.addColorStop(1,'rgba(27,54,80,0)')
  shadow.fillStyle=g;shadow.fillRect(i,j-4,1,len+4)
  if(i%23===0){
   shadow.fillStyle=i%38?'#ffab7066':'#90bac97a'
   shadow.fillRect(i-3,j+5+6*Math.sin(i),12+7*Math.cos(i),1.2)
  }
 }
 const coverage=mask.getImageData(0,0,1600,1920).data
 for(const [name,c] of [['boat_contact',shadow],['boat_optional',hull]]){
  if(c===hull){
   hull.globalCompositeOperation='destination-over'
   hull.drawImage(shadow.canvas,0,0)
  }
  const pix=c.getImageData(0,0,1600,1920)
  for(let k=3;k<pix.data.length;k+=4)pix.data[k]=Math.round(pix.data[k]*coverage[k-3]/255)
  c.putImageData(pix,0,0);save(p+'/'+name+'.png',c)
 }
 Object.assign(s.optionalBoat,{placement:[x,y],contact:'boat_contact.png',mode:'Static berth only. Contact included in boat_optional.png. Mask scoped to this berth.'})
 Object.assign(m.props.canal_boat,{x,y,foot:[192,1544],notes:'Static side berth only. Draw boat_optional once at travel 24. Do not reuse this mask for moving boats.'})
}
async function traffic(p,s,m){
 Object.assign(m.props.direction_sign,{x:1202,y:988,width:94,height:109,foot:[1250,1090]})
 await assemble(p,m.props,'mid')
 const labels=['ผสม','ขนส่งสาธารณะ','ผสม A','ผสม B','ผสม C']
 let i=0
 for(const [k,preset] of Object.entries(m.trafficPresets)){
  preset.label=labels[i++]
  const inst=preset.instances
  preset.reserve={vehicle_17:inst.vehicle_17};delete inst.vehicle_17
  if(k==='public_transport'){inst.vehicle_02.y-=16;inst.vehicle_02.foot[1]-=16}
  const c=layer()
  for(const v of Object.values(inst).sort((a,b)=>a.foot[1]-b.foot[1])){
   assert.equal(v.view,'elevated front')
   c.drawImage(await loadImage(p+'/props/'+v.file),v.x,v.y)
  }
  save(p+'/'+preset.file,c)
 }
 m.props.vehicle_17.layer='reserve'
 m.notes='80 active placements across five alternatives. Slot 17 reserved. EV keys are legacy names for mixed traffic. Select only one preset.'
 fs.copyFileSync(p+'/traffic_mixed.png',p+'/traffic_optional.png')
 s.marks[2]=[1720,976,244,960,985];s.walkQA=s.marks
 s.locationStatus='Illustrative intersection. Exact Asok skywalk alignment not verified.'
}
async function market(p,s,m){
 const v=m.props
 s.marks[0]=[1160,723,205,693,740]
 s.marks[1]=[1480,646,550,510,665]
 s.walkQA=[s.marks[0],[1320,683,378,614,688],s.marks[1],[1600,604,680,430,645],s.marks[2]]
 fs.copyFileSync('cart.svg',p+'/props/cart_v05.svg')
 const c=layer(560,492)
 c.save();c.translate(280,443);c.scale(1,.139)
 const shade=c.createRadialGradient(0,0,8,0,0,271)
 shade.addColorStop(0,'#291934bf');shade.addColorStop(.64,'#331f3465');shade.addColorStop(1,'#32213b00')
 c.fillStyle=shade;c.fillRect(-278,-278,556,556);c.restore()
 c.drawImage(await loadImage(fs.readFileSync('cart.svg')),0,0)
 save(p+'/props/cart_v05.png',c)
 Object.assign(v.food_cart,{file:'cart_v05.png',source:'cart_v05.svg',x:1033,art:'Fictional stall, painted metal and tungsten light'})
 Object.assign(v.fictional_shop_name,{x:323,layer:'facade',travel:s.travel[0],defaultVisible:true})
 s.facade={file:'facade.png',travel:s.travel[0],defaultVisible:true,order:'above far and below mid'}
 await assemble(p,v,'facade');await assemble(p,v,'mid')
}
async function main(){
 for(const [id,fn] of Object.entries({T09:bts,T10:queue,T11:pier,T12:traffic,T13:market})){
  const p=work+'/'+id
  fs.mkdirSync(p,{recursive:true})
  fs.cpSync('../work/'+id,p,{recursive:true,filter:f=>!f.includes('/QA/')||/\/(native_far|approved_prop_design|STYLE_\d+)\.png$/.test(f)})
  fs.cpSync('r2/'+id,p,{recursive:true})
  const s=json(p+'/scene.json'),m=json(p+'/props/manifest.json')
  fs.copyFileSync(p+'/scene.json',p+'/references/round2_scene.json')
  s.version+=1;s.changes=notes[id];s.reviewStatus='DRAFT_ONLY · R3'
  await fn(p,s,m)
  // Side-view stride test. Depth marks are independent of the lateral ground track.
  const [y,h,from,to]={
    T09:[1728,883,438,642],T10:[1356,293,620,735],
    T11:[1560,701,520,777],T12:[1390,165,919,994],T13:[1520,593,466,657]
  }[id]
  s.strideQA={y,h,from,to}
  s.previousVersion=s.version-1
  write(p+'/scene.json',s);write(p+'/props/manifest.json',m)
  console.log(id,s.version)
 }
}
main().catch(e=>{console.error(e);process.exitCode=1})
