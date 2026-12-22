const fs=require('node:fs'),path=require('node:path'),{spawn}=require('node:child_process'),{once}=require('node:events')
const prepare=require('./browser.cjs')
const selection=process.argv.slice(2).map(Number)
prepare(async(p,out)=>{
 const shots=await p.evaluate(()=>{
  globalThis.canvasMP=document.createElement('canvas');canvasMP.width=900;canvasMP.height=1600
  return F3Scenes.shots
 })
 for(const group of selection.length?selection:[9,10,11,12,13,14,15,16]){
  const dest=path.join(out,'R'+group+'.mp4')
  const ff=spawn('ffmpeg',['-y','-loglevel','error','-f','image2pipe','-c:v','mjpeg','-framerate','24','-i','-','-an','-c:v','libx264','-threads','3','-preset','veryfast','-crf','16','-pix_fmt','yuv420p','-movflags','+faststart',dest],{stdio:['pipe','ignore','inherit']})
  const done=once(ff,'exit')
  let total=0
  try{
   for(const {id,frames} of shots.filter(x=>x.group===group)){
    for(let i=0;i<frames;i++){
     const data=await p.evaluate(([id,u])=>{
      F3Scenes.page(canvasMP.getContext('2d'),F3Scenes.sample(id,u))
      return canvasMP.toDataURL('image/jpeg',.94).split(',')[1]
     },[id,i/(frames-1)])
     const buffer=Buffer.from(data,'base64')
     if(i===Math.floor(frames*.55))fs.writeFileSync(path.join(out,id+'.jpg'),buffer)
     if(!ff.stdin.write(buffer))await once(ff.stdin,'drain')
     total++
    }
    console.log(group,id,total)
   }
  }finally{ff.stdin.end()}
  if((await done)[0]!==0)throw Error('ffmpeg failed: '+dest)
 }
})
