const {chromium}=require('playwright')
const path=require('node:path'),fs=require('node:fs')
const output=path.join(__dirname,'../../output')
;(async()=>{
 const b=await chromium.launch({executablePath:process.env.CHROMIUM||'/usr/bin/chromium',args:['--disable-gpu']})
 try{
  const p=await b.newPage()
  p.on('pageerror',e=>{throw e})
  for(const file of ['f3-rig.js','f3-wardrobe.js'])await p.addScriptTag({path:path.join(output,file)})
  await p.addScriptTag({path:path.join(__dirname,'hands.js')})
  await p.evaluate('F3Wardrobe.ready')
  console.log(await p.evaluate(()=>{
   const c=document.createElement('canvas'),g=c.getContext('2d',{willReadFrequently:true})
   c.width=300;c.height=360
   const H=F3Hands,W=F3Wardrobe
   const actors=[...W.pairs,...W.undead]
   let calls=0
   function check(run,pose){
    const spec={pose,view:H.views[calls%8]}
    const renderer=H.renderer({near:spec,far:spec})
    const seen=new Set()
    g.clearRect(0,0,c.width,c.height)
    run({x:150,y:350,scale:.55,shadow:false,handRenderer(ctx,arm,near,skin,width){
     if(ctx===g)seen.add(near)
     return renderer(ctx,arm,near,skin,width)
    }})
    if(seen.size!==2)throw Error('Missing hand '+calls+' '+pose)
    calls++
   }
   for(const pose of H.poses){
    const m=F3Rig.sample('idleBreath',0)
    check(opts=>F3Rig.draw(g,m,opts),pose)
   }
   for(const [i,{outfit,head}] of actors.entries()){
    const actor=W.bind(outfit,head),z=actor.zombie
    const m=actor.sample(z?'zIdleHunch':'idleBreath',0)
    check(opts=>actor.draw(g,m,z?'infected':'worry',opts),H.poses[i%H.poses.length])
   }
   return [calls+' draws with two wrist callbacks',actors.length+' cast pairs']
  }))
  await p.goto('about:blank')
  await p.setContent(fs.readFileSync(path.join(output,'P9-R6.1/review.html'),'utf8'))
  await p.evaluate('F3Wardrobe.ready')
  console.log(await p.evaluate(()=>{
   let n=0
   for(const [i,pair] of pairs.entries()){
    $('who').selectedIndex=i;setActor()
    for(const [j,yaw] of lib.views.entries())for(const h of ['left','right'])for(const name of lib.poses){
     angles[j].click();$(h).click();$(name).click()
     if(view!==yaw||pose!==name||side!==h||pairMode)throw Error('Wrong preview')
     const a={angle:yaw,motion:'idle',pair},sg=h==='left'?1:-1
     const before=rig.pose(a).arms.find(l=>l.s===sg)
     const after=rig.pose({...a,gestures:{[h]:name}}).arms.find(l=>l.s===sg)
     const len=(arm,k)=>Math.hypot(arm.elbow[0]-arm[k][0],arm.elbow[1]-arm[k][1])
     for(const k of ['sh','hand'])if(Math.abs(len(before,k)-len(after,k))>1e-6)throw Error('Bone length')
     n++
    }
   }
   $('link').click()
   if(!pairMode)throw Error('Pair preview')
   return n+' study poses with fixed bone lengths'
  }))
 }finally{await b.close()}
})()
