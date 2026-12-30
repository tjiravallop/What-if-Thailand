const {layout,modes}=require('./flow.cjs'),{plan,draw}=require('./gait.cjs')
const {createCanvas}=require('../setup.cjs'),fs=require('node:fs')
const {spawn}=require('node:child_process'),{once}=require('node:events')
const dir=process.argv[2],canvas=createCanvas(960,540),g=canvas.getContext('2d'),img=createCanvas(768,768)
function rect(x,y,w,h,c){g.fillStyle=c;g.fillRect(x,y,w,h)}
function label(s,x,y,n=17,c='#e5eff4'){g.fillStyle=c;g.font='bold '+n+'px DejaVu Sans';g.fillText(s,x,y)}
const teal='#7cf2cf',navy='#122636'
async function video(name,shots){
 const ff=spawn('ffmpeg',['-loglevel','error','-n','-f','rawvideo','-pix_fmt','rgba','-s','960x540','-framerate','24','-i','-','-c:v','libx264','-crf','18','-preset','veryfast','-threads','2','-pix_fmt','yuv420p','-movflags','+faststart',dir+'/'+name+'.mp4'],{stdio:['pipe','inherit','inherit']})
 const done=once(ff,'exit')
 let base=0
 const events=[]
 for(const [mode,n,title] of shots){
  console.log(name,mode,n)
  const input=layout(mode,n),{tracks,history,events:list}=plan(input)
  events.push(...list.map(e=>({...e,frame:e.frame+base,scene:mode})))
  const spans=history.map(h=>{
   const xs=h.map(a=>a.x+.42*a.z)
   return [Math.min(...xs),Math.max(...xs)]
  })
  const ppm=Math.min(n<4?148:116,840/(Math.max(...spans.map(([a,b])=>b-a))+1.4))
  for(let f=0;f<history.length;f++){
   const people=history[f],cx=(spans[f][0]+spans[f][1])/2
   const sx=p=>480+(p.x+.42*p.z-cx)*ppm,sy=p=>318+.24*p.z*ppm
   rect(0,0,960,540,navy)
   label('MOTION   /   02      '+title,28,40,22);label(n+' ACTORS     •     F'+String(f).padStart(3,'0'),740,39,16,teal)
   rect(0,64,960,336,'#e6eef0');rect(0,290,960,110,'#c1d2d9')
   for(let i=-20;i<25;i++)rect(480+(i-cx)*ppm,317,1,14,'#6e8897')
   g.save();g.beginPath();g.rect(0,64,960,336);g.clip()
   for(const j of people.map((_,i)=>i).sort((a,b)=>people[a].z-people[b].z)){
    const a=people[j],t=tracks[j],k=t.unit*ppm/1.6,x=sx(a),y=sy(a)
    g.fillStyle='#112c4544';g.beginPath();g.ellipse(x,y,.25*ppm,4,0,0,7);g.fill()
    draw(t,f,img.getContext('2d'));g.drawImage(img,x-384*k,y-620*k,768*k,768*k)
   }
   g.restore()
   const scale=Math.min(18,ppm*.7)
   label('PLAN',20,427,13,teal)
   for(const [j,a] of [...people,...input.obstacles].entries()){
    const x=480+(a.x-cx)*scale,y=467+a.z*scale
    const color=a.id?(a.dx<0?'#ffbd75':teal):'#eb6f75'
    if(a.id){
     g.strokeStyle=color;g.beginPath()
     for(let i=Math.max(0,f-25);i<=f;i++){const p=history[i][j];g.lineTo(480+(p.x-cx)*scale,467+p.z*scale)}
     g.stroke()
    }
    g.fillStyle=color;g.beginPath();g.arc(x,y,Math.max(3,a.radius*scale),0,Math.PI*2);g.fill()
   }
   rect(0,536,960*(f+1)/144,4,teal)
   if(!ff.stdin.write(Buffer.from(canvas.data())))await once(ff.stdin,'drain')
  }
  base+=history.length
 }
 ff.stdin.end();if((await done)[0])throw Error(name)
 fs.writeFileSync(dir+'/'+name+'_events.json',JSON.stringify({fps:24,events,hold_windows:[]},null,2))
}
F3Wardrobe.ready.then(async()=>{
 await video('Avoidance',modes.slice(0,7).map((m,i)=>[m,[2,2,2,1,2,2,5][i],['Passing','Overtaking','Yield & resume','Obstacle detour','Crossing','Sudden stop','Narrow corridor'][i]]))
 await video('Crowd',modes.slice(7).map((m,i)=>[m,[5,10,10,5,10,20][i],['Walk','Opposing traffic','Queue','Wait & resume','Obstacle','Panic'][i]]))
})
