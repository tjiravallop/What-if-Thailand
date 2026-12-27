const $=id=>document.getElementById(id),screenCanvas=$('shot')
function surface(w=1600,h=1920){
 let el=document.createElement('canvas');el.width=w;el.height=h;return el
}
const buffer=surface(),paper=surface(480,480)
begin(buffer);c.translate(260,0)
begin(paper)
const tex=c.createImageData(480,480)
for(let i=0;i<tex.data.length;i+=4){
 tex.data[i]=tex.data[i+1]=tex.data[i+2]=rnd(i)>.55?245:15
 tex.data[i+3]=rnd(i+101)*27
}
c.putImageData(tex,0,0)
function finish(){
 c.fillStyle=c.createPattern(paper,'repeat');c.fillRect(-260,0,1600,1920)
 rect(grad(-70,0,1150,0,'#070f2938','#17203500','#17203500','#070f2938'),-260,0,1600,1920)
 rect(fade(0,1920,'#0006192a','#00061900','#00061900','#00061932'),-260,0,1600,1920)
}
function wipe(t){
 const delta=t-cfg.link.cut
 const dt=(delta<0?delta*0.64:delta)/cfg.link.wipeDuration
 if(abs(dt)>.5)return
 const x=540-dt*2480
 ctx(x,0)
 rect(ink,-672,0,1344,1920)
 for(let k of [-1,1]){
  ctx(0,0,k,1)
  rect(grad(580,0,696,0,ink,'#426171','#19293b','#f7ac56','#12162e00'),580,0,116,1920)
  rect('#56747c',499,0,16,1920);end()
 }
 end()
}
function render(index,f,layers={far:true,mid:true,person:true,near:true},canvas=screenCanvas,still=false){
 begin(canvas);c.clearRect(0,0,canvas.width,canvas.height)
 ctx((canvas.width-1080)/2,0)
 const t=f/cfg.fps,link=index===3,inside=index===2||link&&t<6
 const mode={...layers,pose:F3Rig.sample('run',(t/period)%1),flip:index===1}
 if(inside)train(t,mode,link)
 else{
  const dir=mode.flip?-1:1
  const u=link?t-cfg.link.cut:t
  const a=cfg.T15
  const distance=speed*u*a.actorScale
  const lead=still?0:(link?120* smooth(u/.55):80)
  mode.x=540-dir*lead
  // Move the scene and the root by the same lead to preserve world-space foot lock.
  const camera=dir*(distance+lead)
  platform(camera,mode,still?0:speed*a.actorScale*a.shutter/cfg.fps)
 }
 if(link&&layers.near)wipe(t)
 if(layers.far)finish()
 end()
}
// Static pan uses the exported layers; review is entirely offline.
const studies=/*STILLS*/[]
const loaded=studies.flatMap(s=>Object.keys(s.images).map(k=>{
 let im=new Image();im.src=s.images[k];s.images[k]=im;return im.decode()
}))
function inspectStudy(i,f,mode){
 const {images,marks,travel}=studies[i]
 const pan=(f-72)/72
 begin(screenCanvas);c.clearRect(0,0,1080,1920)
 for(let [j,name] of ['far','mid','near'].entries()){
  if(j===2&&mode.person){
   const [y,x,height]=marks[1]
   F3Rig.draw(c,F3Rig.sample('walk',.1),{x:x-pan*travel[0],y,scale:height/500})
  }
  if(mode[name])c.drawImage(images[name],-260-pan*travel[j],0)
 }
}
let frame=0,index=0,playing=false,start=0,animation=0
const toggles=[...document.querySelectorAll('input[type=checkbox]')]
const buttons=[...document.querySelectorAll('nav button')]
function update(){
 const total=index>=4?145:(index===3?2:1)*cfg.fps*cfg.seconds
 frame=(frame+total)%total
 $('bar').max=total-1;$('bar').value=frame
 $('count').textContent=(frame/cfg.fps).toFixed(2)+' s   ·   '+(frame+1)+' / '+total
 const visible=Object.fromEntries(toggles.map(x=>[x.id,x.checked]))
 if(index>=4){
  $('count').textContent='PAN   '+round(100*(frame-72)/72)+' %'
  inspectStudy(index-4,frame,visible)
 }else render(index,frame,visible)
}
function tick(now){
 if(!playing)return
 const elapsed=max(0,floor((now-start)*cfg.fps/1000))
 const f=index>=4?144-abs(elapsed%288-144):elapsed%((index===3?2:1)*cfg.fps*cfg.seconds)
 if(f!==frame){frame=f;update()}
 animation=requestAnimationFrame(tick)
}
function stop(){cancelAnimationFrame(animation);playing=false;$('play').textContent='▶ เล่น'}
function step(delta){stop();frame+=delta;update()}
$('play').onclick=()=>{
 if(playing)return stop()
 playing=true;start=performance.now()-frame*1000/cfg.fps;$('play').textContent='Ⅱ หยุด';animation=requestAnimationFrame(tick)
}
$('prev').onclick=()=>step(-1);$('next').onclick=()=>step(1)
$('bar').oninput=e=>{stop();frame=+e.target.value;update()}
for(let b of toggles)b.onchange=update
buttons.forEach((b,i)=>b.onclick=()=>{
 stop();index=i;frame=i>=4?72:0;buttons.forEach(v=>v.setAttribute('aria-pressed',v===b));update()
})
document.onkeydown=e=>{
 if(e.target.tagName==='INPUT'||e.target.tagName==='BUTTON')return
 if(e.key==='ArrowLeft')step(-1)
 if(e.key==='ArrowRight')step(1)
 if(e.key===' '){e.preventDefault();$('play').click()}
}
if(!studies.length)buttons.slice(4).forEach(b=>b.hidden=true)
window.ready=Promise.all([...loaded,F3Rig.ready,document.fonts.load('700 78px F3')]).then(()=>buttons[0].click())
