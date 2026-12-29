// Run after the checks. Composite the exact OneScene standee textures on a moving metre grid.
const {T,createCanvas}=require('./setup.cjs')
const {actor,pairs,clips}=require('./test.cjs')
const {spawn}=require('node:child_process'),{once}=require('node:events')
const W=960,H=540,canvas=createCanvas(W,H),g=canvas.getContext('2d')
const navy='#102438',mint='#75edd2',white='#f1fbff'
function rect(x,y,w,h,color){g.fillStyle=color;g.fillRect(x,y,w,h)}
function text(s,x,y,k,c=white,bold=false){
 g.fillStyle=c;g.font=(bold?'bold ':'')+k+'px "DejaVu Sans"';g.fillText(s,x,y)
}
F3Wardrobe.ready.then(async()=>{
 const world=new T.Scene()
 const {facade,payload}=WitMotion.prepare({scene:{actors:pairs.map(actor)}})
 const cast=payload.scene.actors.map(cfg=>({cfg,stand:facade.bindActor(T,world,cfg)}))
 const total=cast[0].cfg.waypoints.length
 const ranges=[]
 let end=0
 for(const clip of clips){
  const first=end,action=first+clip.blend
  end=action+F3Scenes.index[clip.id].frames
  ranges.push({...clip,first,action,end})
 }
 const ff=spawn('ffmpeg',['-loglevel','error','-n','-f','rawvideo','-pix_fmt','rgba','-s',W+'x'+H,'-framerate','24','-i','-','-an','-c:v','libx264','-threads','3','-crf','18','-pix_fmt','yuv420p','-movflags','+faststart',process.argv[2]],{stdio:['pipe','inherit','inherit']})
 const done=once(ff,'exit')
 for(let f=0;f<total;f++){
  const idx=ranges.findIndex(r=>r.end>f),r=ranges[idx]
  rect(0,0,W,H,navy)
  text('SIGNAL  /  MOTION LIBRARY     02',26,26,13,mint,true)
  text(r.id.toUpperCase(),24,68,36,white,true)
  text(f<r.action?'BLEND  /  08':'P9    /    SIDE VIEW',350,64,15,mint,true)
  text('F '+String(f).padStart(3,'0')+'    /    24 FPS',778,62,15)
  for(const [i,{cfg,stand}] of cast.entries()){
   const st=OneSceneCore.evalActorPath(cfg.waypoints,f,24),x=st.at[0]
   stand.update(f,[x,1,5],st)
   const left=16+i*311,cx=left+152,ground=399,ppm=136
   g.save();g.beginPath();g.rect(left,86,304,374);g.clip()
   rect(left,86,304,374,'#dee9ec')
   rect(left,ground,304,68,'#bfd2d9')
   for(let j=-3;j<=3;j++){
    const dx=cx+(.5*j-(x%0.5))*ppm
    rect(dx,86,1,315,'#ccdce0');rect(dx,ground,2,10,'#637e89')
   }
   rect(left,ground,304,2,'#597884')
   g.fillStyle='#17394c38';g.beginPath();g.ellipse(cx,ground,38,5,0,0,Math.PI*2);g.fill()
   const img=stand.mat.map.image,geo=stand.mesh.geometry
   geo.computeBoundingBox()
   const h=geo.parameters.height*ppm
   g.drawImage(img,cx-h/2,ground-h/2-geo.boundingBox.max.y*ppm,h,h)
   text(cfg.pair,left+14,444,16,navy,true)
   text(x.toFixed(2)+' m',left+204,444,14,navy)
   g.restore()
  }
  ranges.forEach((a,i)=>{
   const x=16+i*116.6
   rect(x,480,111,4,i<idx?mint:'#365067')
   if(i===idx)rect(x,480,111*(f-a.first+1)/(a.end-a.first),4,mint)
   text(a.id,x,511,16,i===idx?mint:white,i===idx)
  })
  if(!ff.stdin.write(Buffer.from(canvas.data())))await once(ff.stdin,'drain')
 }
 ff.stdin.end()
 if((await done)[0])throw Error('encoder failed')
})
