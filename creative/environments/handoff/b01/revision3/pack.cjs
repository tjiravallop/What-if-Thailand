const fs=require('node:fs'), {createCanvas,loadImage}=require('@napi-rs/canvas')
const crypto=require('node:crypto')
process.chdir(__dirname)
const out='output/F3_B01_R3', read=f=>fs.readFileSync(f,'utf8')
const pool={},scenes=[]
async function asset(f,opaque=false){
 let b=fs.readFileSync(f)
 const key=crypto.createHash('sha256').update(b).digest('hex')
 if(!pool[key]){
  if(opaque){
   const img=await loadImage(b), c=createCanvas(1600,1920)
   c.getContext('2d').drawImage(img,0,0)
   b=c.toBuffer('image/webp',92)
  }
  pool[key]='data:image/'+(opaque?'webp':'png')+';base64,'+b.toString('base64')
 }
 return key
}
async function main(){
 const titles=['ในรถ BTS','คิววินพร้อมพงษ์','ท่าเรืออโศก','อโศกมุมสูง','เยาวราช']
 for(const id of ['T09','T10','T11','T12','T13']){
  const pair=[]
  for(const next of [false,true]){
   const file=n=>next?out+'/work/'+id+'/'+n:
    (fs.existsSync('r2/'+id+'/'+n)?'r2/':'../work/')+id+'/'+n
   const s=JSON.parse(read(file('scene.json')))
   const layers=['far','mid','near']
   if(s.depthQA?.nearSplit)layers.push('pole_layer','rail_layer')
   if(s.facade)layers.push('facade')
   if(s.optionalBoat)layers.push('boat_optional')
   if(s.trafficPresets)layers.push(...Object.values(s.trafficPresets).map(n=>n.slice(0,-4)))
   s.pic={}
   for(const n of layers)s.pic[n]=await asset(file(n+'.png'),n==='far')
   pair.push(s)
  }
  scenes.push({title:titles.shift(),pair})
 }
 const data={scenes,pool,hero:await asset('../../../bangkok/cast.png')}
 const html=read('viewer.html').replace('/*RIG*/',()=>read('../../../../pose_rig/output/f3-rig.js'))
 .replace('/*DATA*/',()=>JSON.stringify(data).replaceAll('<','\\u003c'))
 fs.writeFileSync(out+'/F3_B01_R3.html',html)
}
main().catch(e=>{console.error(e);process.exitCode=1})
