// Test the exported pack, with an optional earlier P9 script for pixel regression.
const {chromium}=require('playwright')
const fs=require('node:fs'),path=require('node:path')
const out=path.resolve(__dirname,'../../output/P9-R7')
;(async()=>{
 const b=await chromium.launch({executablePath:process.env.CHROMIUM||'/usr/bin/chromium',args:['--disable-gpu']})
 try{
 const p=await b.newPage({viewport:{width:390,height:834}})
 p.on('pageerror',e=>{throw e})
 await p.route('http://localhost/**',r=>r.fulfill({path:path.join(out,path.basename(r.request().url()))}))
 await p.goto('http://localhost/review.html')
 await p.evaluate('F3Wardrobe.ready')
 await p.selectOption('#pair','07/07B')
 await p.selectOption('#left','grip')
 await p.getByRole('button',{name:'315°',exact:true}).click()
 await p.screenshot({path:path.join(out,'mobile.png')})
 const download=p.waitForEvent('download')
 await p.click('#save')
 const saved=await download
 const signature=fs.readFileSync(await saved.path())
 if(!saved.suggestedFilename().includes('315-grip')||signature.toString('ascii',1,4)!=='PNG')throw Error('Export')
 if(process.env.P9_BASE)await p.addScriptTag({content:fs.readFileSync(process.env.P9_BASE,'utf8').replace('globalThis.P9=','globalThis.beforeP9=')})
 if(process.env.BODY_BASE)await p.addScriptTag({content:fs.readFileSync(process.env.BODY_BASE,'utf8').replace('function bodyStudy(','function beforeStudy(')})
 console.log(await p.evaluate(()=>{
  const c=document.createElement('canvas')
  c.width=240;c.height=315
  const g=c.getContext('2d',{willReadFrequently:true})
  if(document.documentElement.scrollWidth>innerWidth||catalog.length!==290||yaw!==315)throw Error('Viewer controls')
  function sample(fn,a){
   g.clearRect(0,0,c.width,c.height)
   g.save();g.translate(c.width/2,c.height-19);fn(g,a,0,0);g.restore()
   const pixels=new Uint32Array(g.getImageData(0,0,c.width,c.height).data.buffer)
   if(!pixels.some(Boolean))throw Error('Empty '+a.pair)
   for(let i=0;i<c.width;i++)if(pixels[i]||pixels[pixels.length-i-1])throw Error('Vertical overflow '+a.pair)
   for(let j=0;j<pixels.length;j+=c.width)if(pixels[j]||pixels[j+c.width-1])throw Error('Horizontal overflow '+a.pair)
   return pixels
  }
  function same(x,y,a){
   if(x.some((v,i)=>v!==y[i]))throw Error('Changed '+JSON.stringify(a))
  }
  const original=(globalThis.beforeStudy||bodyStudy)(false,{frontShoulders:true,handLibrary:H})
  let total=0,baseline=0,study=0
  for(const [i,{outfit,head}] of catalog.entries()){
   const pair=outfit+'/'+head
   for(const [j,angle] of H.views.entries()){
    const a={pair,angle,motion:'idle'}
    const raster=sample(rig.draw,a)
    if(['01A','02A','03A','04A'].includes(head)){
     same(raster,sample(original.draw,a),a);study++
    }
    const name=H.poses[(i+j)%7]
    const raised={...a,gestures:{[i%2?'left':'right']:name},handle:true}
    const pose=rig.pose(raised)
    for(const v of [pose.neck,pose.hip,pose.face,...pose.arms.flatMap(a=>[a.elbow,a.hand,a.sh])])
     if(v.length!==3||!v.every(Number.isFinite))throw Error('Invalid joint '+pair)
    sample(rig.draw,raised)
    total++
   }
  }
  if(globalThis.beforeP9){
   c.width=620;c.height=440
   for(const pair of ['01/01A','07/07B','10/10B','28/28A','23/Z23','W01/T01'])
    for(const angle of H.views)for(const motion of ['idle','run','stop','walk','turn']){
     const a={pair,angle,motion}
     const render=lib=>ctx=>lib.draw(ctx,a,.22,.3)
     same(sample(render(P9),a),sample(render(beforeP9),a),a);baseline++
    }
  }
  return {standing:total,gestures:total,study,baseline}
 }))
 }finally{await b.close()}
})()
