const fs=require('node:fs'),path=require('node:path'),{chromium}=require('playwright')
const base=path.resolve(__dirname,'../..'),out=path.join(base,'output/P9-R9-R16')
const prepare=async fn=>{
 fs.mkdirSync(out,{recursive:true})
 for(const f of ['output/f3-rig.js','output/f3-wardrobe.js','../../.agents/skills/wit-production/scripts/angle.js','p9/hands/hands.js','p9/motion/motion.js',...['catalog.js','actions.js','drawing.js','props.js','stage.js','viewer.html'].map(f=>'p9/scenes/'+f)]){
  fs.copyFileSync(path.join(base,f),path.join(out,path.basename(f)))
 }
 const b=await chromium.launch({executablePath:process.env.CHROME||process.env.CHROMIUM||require('node:child_process').execSync('command -v chromium || true').toString().trim()||undefined,args:['--disable-gpu']})
 try{
  const p=await b.newPage({viewport:{width:420,height:880}})
  p.on('pageerror',e=>{throw e})
  await p.route('http://localhost/**',r=>r.fulfill({path:path.join(out,path.basename(r.request().url()))}))
  await p.goto('http://localhost/viewer.html#render')
  await p.evaluate('F3Wardrobe.ready')
  await fn(p,out)
 }finally{await b.close()}
}
module.exports=prepare
