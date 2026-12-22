const {spawn}=require('node:child_process'),{once}=require('node:events'),fs=require('node:fs'),path=require('node:path')
const prepare=require('./browser.cjs')
prepare(async(p,out)=>{
 await p.evaluate(()=>{play=false})
 const eight=process.argv.includes('--eight')
 const shots=await p.evaluate(eight=>Object.keys(F3Motion.names).flatMap((motion,i)=>{
  const pair=eight?['07/07A','01/01A','04/04B','20/20A','03/03A'][i]:'07/07A'
  const duration=F3Motion.seconds({pair,motion})
  return (eight?[false]:[false,true]).map(slow=>{
   const cycles=motion==='walk'?(slow?2:4):1
   const frames=Math.round(duration*cycles*24*(slow?2:1))
   return {pair,motion,slow,cycles,frames,hold:motion==='walk'?0:14}
  })
 }),eight)
 await p.evaluate(eight=>{
  window.studio=document.createElement('canvas');studio.width=eight?1080:1600;studio.height=eight?1920:900
 },eight)
 const dest=path.join(out,eight?'P9-R8-eight.mp4':'P9-R8.mp4')
 const ff=spawn('ffmpeg',['-v','error','-y','-f','image2pipe','-c:v','mjpeg','-framerate','24','-i','-','-an','-c:v','libx264','-threads','4','-preset','veryfast','-crf','16','-pix_fmt','yuv420p','-movflags','+faststart',dest],{stdio:['pipe','ignore','inherit']})
 const finish=once(ff,'exit')
 let total=0
 try{
 for(const shot of shots){
  const {pair,motion,slow,cycles,frames,hold}=shot
  const still=Math.round(({walk:.04,jump:.52,roll:.38,faceDown:.65,faceUp:.63})[motion]*frames)
  for(let j=0;j<frames+hold;j++){
   const u=Math.min(cycles,j*cycles/(hold?frames-1:frames))
   const buf=Buffer.from(await p.evaluate(([pair,motion,u,slow])=>{
    const g=studio.getContext('2d')
    if(studio.width===1080){
     g.fillStyle='#103137';g.fillRect(0,0,1080,1920)
     g.font='bold 42px system-ui';g.textAlign='left';g.fillStyle='#ffca70'
     g.fillText('R8    /    '+F3Motion.names[motion],30,71)
     g.font='bold 32px system-ui';g.textAlign='right';g.fillStyle='#a6e0ce'
     g.fillText(pair+'   •   24 FPS',1050,70)
     for(const [i,angle] of F3Motion.views.entries())
      R8Stage.panel(g,{pair,motion,angle},u,12+531*(i%2),108+451*Math.floor(i/2),525,445,i%2?'#f4ead4':'#fff6e3',angle+'°',true)
    }else R8Stage.frame(g,pair,motion,u,slow)
    return studio.toDataURL('image/jpeg',.95).split(',')[1]
   },[pair,motion,u,slow]),'base64')
   if(!slow&&j===still)fs.writeFileSync(path.join(out,motion+(eight?'-eight':'')+'.jpg'),buf)
   if(!ff.stdin.write(buf))await once(ff.stdin,'drain')
   total++
  }
  console.log(motion,slow?'0.5x':'1x',total)
 }
 }finally{ff.stdin.end()}
 if((await finish)[0]!==0)throw Error('Video encode failed')
 console.log('frames',total)
})
