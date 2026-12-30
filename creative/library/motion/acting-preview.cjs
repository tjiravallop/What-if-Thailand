const {createCanvas}=require('./setup.cjs')
const {compile,recipes,pairs}=require('./acting-qa.cjs')
const {spawn}=require('node:child_process'),{once}=require('node:events')
const W=1080,H=608,canvas=createCanvas(W,H),g=canvas.getContext('2d')
const mint='#76efca',navy='#102232',paper='#f4f8fb',out=process.argv[2]
const titles=['Stop & orient','Startle & retreat','Look back & run','Brake & recover','Scan & decide','Guard & flee','Retrieve a phone','Wait & depart']
function rect(x,y,w,h,c){g.fillStyle=c;g.fillRect(x,y,w,h)}
function text(s,x,y,size,c=paper,bold=false){
 g.fillStyle=c;g.font=(bold?'bold ':'')+size+'px "DejaVu Sans"';g.fillText(s,x,y)
}
function writer(tag){
 const ff=spawn('ffmpeg',['-loglevel','error','-n','-f','rawvideo','-pix_fmt','rgba','-s',W+'x'+H,'-framerate','24','-i','-','-an','-c:v','libx264','-threads','2','-preset','veryfast','-crf','17','-pix_fmt','yuv420p','-movflags','+faststart',out+'/Acting_'+tag+'.mp4'],{stdio:['pipe','inherit','inherit']})
 const done=once(ff,'exit')
 return {async frame(){if(!ff.stdin.write(Buffer.from(canvas.data())))await once(ff.stdin,'drain')},
  async finish(){ff.stdin.end();if((await done)[0])throw Error(tag)}}
}
F3Wardrobe.ready.then(async()=>{
 const normal=writer('1x'),slow=writer('transitions_0.5x')
 let start=0
 for(const [n,r] of recipes.entries()){
  console.log(r.id,start)
  const cast=pairs.map(pair=>({pair,t:compile(r,pair,start),img:createCanvas(768,768)}))
  const {ranges,end}=cast[0].t
  for(let f=start;f<end;f++){
   rect(0,0,W,H,navy)
   text('SIGNAL   /   MOTION     +     ACTING                                      PHASE   01       /       INTERNAL',24,28,14,mint,true)
   text(r.id+'    '+titles[n],24,72,30,paper,true)
   text('F'+String(f).padStart(4,'0'),920,72,22)
   for(const [k,{pair,t,img}] of cast.entries()){
    const left=24+348*k,cx=left+168,base=461,ppm=182
    const x=t.path[f-start].distance
    g.save();g.beginPath();g.rect(left,96,336,411);g.clip()
    rect(left,96,336,411,'#e6ecf0')
    rect(left,base,336,46,'#cedce1')
    for(let j=-3;j<=3;j++){
     const u=Math.round(cx+(j*.5-x%.5)*ppm)
     rect(u,96,1,365,'#ccd8df');rect(u,base,2,9,'#587381')
    }
    rect(left,base,336,2,'#567282')
    t.draw(img.getContext('2d'),f,90)
    const scale=t.unit*ppm/1.6
    g.drawImage(img,cx-384*scale,base-620*scale,768*scale,768*scale)
    text(pair,left+14,493,16,navy,true)
    text(x.toFixed(2)+' m',left+241,493,16,navy)
    g.restore()
   }
   ranges.forEach(({first,action,id,end},j)=>{
    const x=24+j*348,w=336/(end-first),active=f>=first&&f<end
    rect(x,532,336,5,'#334f64')
    rect(x,532,Math.max(0,Math.min(336,(f-first+1)*w)),5,mint)
    if(action>first)rect(x,532,(action-first)*w,5,'#f9b667')
    text(id+(r.beats[j].overlay?' + '+r.beats[j].overlay:''),x,571,19,active?mint:paper,active)
    if(active&&f<action)text('BLEND',x+268,570,13,'#f9b667',true)
   })
   text('1x     /     24 FPS',872,28,15,mint,true)
   await normal.frame()
   if(ranges.slice(1).some(b=>f>=b.first-9&&f<b.action+10)){
    rect(815,0,265,38,navy);text('0.5x    /    TRANSITION',841,28,16,'#f9b667',true)
    await slow.frame();await slow.frame()
   }
  }
  start=end
 }
 await Promise.all([normal.finish(),slow.finish()])
})
