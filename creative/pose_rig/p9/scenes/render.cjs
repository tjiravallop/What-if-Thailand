const fs=require('node:fs'),path=require('node:path'),{spawn}=require('node:child_process'),{once}=require('node:events')
const prepare=require('./browser.cjs')
// Separate output names keep the rear audit beside the standard clips.
const rear=process.argv.includes('--rear')
const selection=process.argv.slice(2).filter(a=>a!=='--rear').map(Number)
prepare(async(p,out)=>{
 const shots=await p.evaluate(()=>{
  globalThis.canvasMP=document.createElement('canvas');canvasMP.width=900;canvasMP.height=1600
  return F3Scenes.shots
 })
 for(const group of selection.length?selection:[9,10,11,12,13,14,15,16,17,18]){
  const suffix=rear?'-180':''
  const dest=path.join(out,'R'+group+suffix+'.mp4')
  const ff=spawn('ffmpeg',['-y','-loglevel','error','-f','image2pipe','-c:v','mjpeg','-framerate','24','-i','-','-an','-c:v','libx264','-threads','3','-preset','veryfast','-crf','16','-pix_fmt','yuv420p','-movflags','+faststart',dest],{stdio:['pipe','ignore','inherit']})
  const done=once(ff,'exit')
  let total=0
  try{
   for(const {id,frames} of shots.filter(x=>x.group===group)){
    for(let i=0;i<frames;i++){
     const data=await p.evaluate(([id,u,rear])=>{
      F3Scenes.page(canvasMP.getContext('2d'),F3Scenes.sample(id,u),rear?180:undefined)
      return canvasMP.toDataURL('image/jpeg',.94).split(',')[1]
     },[id,i/(frames-1),rear])
     const buffer=Buffer.from(data,'base64')
     if(i===Math.floor(frames*.55))fs.writeFileSync(path.join(out,id+suffix+'.jpg'),buffer)
     if(!ff.stdin.write(buffer))await once(ff.stdin,'drain')
     total++
    }
    console.log(group,id,total)
   }
  }finally{ff.stdin.end()}
  if((await done)[0]!==0)throw Error('ffmpeg failed: '+dest)
 }
})
