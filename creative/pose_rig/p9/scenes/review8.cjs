// Contact sheets at the master key and a real-time, eight-camera drink review.
const fs=require('node:fs'),path=require('node:path'),{spawn}=require('node:child_process'),{once}=require('node:events')
require('./browser.cjs')(async(page,out)=>{
 const dir=path.join(out,'angles')
 fs.mkdirSync(dir,{recursive:true})
 const keys=await page.evaluate(()=>{
  const S=F3Scenes,c=document.createElement('canvas'),g=c.getContext('2d')
  c.width=1600;c.height=1000
  globalThis.sheet=(id,t,title)=>{
   const f=S.sample(id,t)
   g.fillStyle='#102e33';g.fillRect(0,0,c.width,c.height)
   g.fillStyle='#ffcc74';g.font='bold 33px sans-serif';g.textAlign='left'
   g.fillText('F3    /    '+title,22,49)
   g.fillStyle='#fef4de';g.textAlign='right'
   g.fillText(f.shot.label,1570,49,840)
   F3Motion.views.forEach((v,i)=>{
    const x=10+i%4*397,y=78+Math.floor(i/4)*458
    S.panel(g,f,v,x,y,388,449,'plain')
   })
   return c.toDataURL('image/jpeg',.94).split(',')[1]
  }
  return Object.entries(S.master).map(([key,id])=>[key,id,(F3Rig.actions[key]||F3Rig.zombieActions[key]).mark??.5])
 })
 const frame=async(id,t,title)=>Buffer.from(await page.evaluate(args=>sheet(...args),[id,t,title]),'base64')
 const ff=spawn('ffmpeg',['-y','-v','error','-framerate','24','-f','image2pipe','-c:v','mjpeg','-i','-','-an','-pix_fmt','yuv420p','-c:v','libx264','-preset','veryfast','-crf','16','-movflags','+faststart',path.join(out,'drink.mp4')],{stdio:['pipe','ignore','inherit']})
 const done=once(ff,'exit')
 try{
  const n=await page.evaluate(()=>F3Scenes.index.eatDrink.frames)
  for(let i=0;i<n;i++){
   const jpg=await frame('eatDrink',i/(n-1),'R11    /    eatDrink')
   if(i===Math.floor(n/2))fs.writeFileSync(path.join(out,'drink.jpg'),jpg)
   if(!ff.stdin.write(jpg))await once(ff.stdin,'drain')
  }
 }finally{ff.stdin.end()}
 if((await done)[0])throw Error('encode failed')
 for(const [i,[key,id,t]] of keys.entries()){
  const label=String(i+1).padStart(2,'0')+'    /    '+key
  fs.writeFileSync(path.join(dir,key+'.jpg'),await frame(id,t,label))
 }
 fs.writeFileSync(path.join(out,'masters.json'),JSON.stringify(keys,null,2))
 console.log(keys.length,'sheets')
})
