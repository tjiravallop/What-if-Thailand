// Half-speed comparison of the front, rear and profile views.
const path=require('node:path'),{spawn}=require('node:child_process'),{once}=require('node:events')
require('./browser.cjs')(async(page,out)=>{
 const keys=await page.evaluate(()=>{
  const S=F3Scenes,c=document.createElement('canvas'),g=c.getContext('2d')
  c.width=1280;c.height=560
  globalThis.sheet=(id,t,title)=>{
   const f=S.sample(id,t)
   g.fillStyle='#102e33';g.fillRect(0,0,c.width,c.height)
   g.fillStyle='#ffcc74';g.font='bold 30px sans-serif'
   g.fillText('F3    /    '+title,20,46)
   g.fillStyle='#fef4de';g.fillText('0.5x',1170,46)
   ;[0,180,90].forEach((v,i)=>S.panel(g,f,v,10+423*i,68,414,476,'plain'))
   g.fillStyle='#ffcc74';g.fillRect(0,554,c.width*t,6)
   return c.toDataURL('image/jpeg',.94).split(',')[1]
  }
  return ['feedBack','dash','duck','ladderClimb','pickupLow','squat'].map(k=>[k,S.index[S.master[k]].frames])
 })
 const frame=async(id,t,title)=>Buffer.from(await page.evaluate(args=>sheet(...args),[id,t,title]),'base64')
 const ff=spawn('ffmpeg',['-y','-v','error','-framerate','12','-f','image2pipe','-c:v','mjpeg','-i','-','-r','24','-an','-pix_fmt','yuv420p','-c:v','libx264','-preset','veryfast','-crf','16','-movflags','+faststart',path.join(out,'low.mp4')],{stdio:['pipe','ignore','inherit']})
 const done=once(ff,'exit')
 try{
  for(const [id,n] of keys)for(let i=0;i<n;i++){
   const jpg=await frame(id,i/(n-1),id)
   if(!ff.stdin.write(jpg))await once(ff.stdin,'drain')
  }
 }finally{ff.stdin.end()}
 if((await done)[0])throw Error('encode failed')
})
