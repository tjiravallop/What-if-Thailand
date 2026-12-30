const {compile,rows,N}=require('./stage.cjs')
const {createCanvas}=require('../setup.cjs')
const fs=require('node:fs'),assert=require('node:assert/strict')
const {once}=require('node:events'),{spawn}=require('node:child_process')
const folder=process.argv[2],canvas=createCanvas(960,540),g=canvas.getContext('2d'),img=createCanvas(768,768)
function writer(file){
 const ff=spawn('ffmpeg',['-loglevel','error','-n','-f','rawvideo','-pix_fmt','rgba','-s','960x540','-framerate','24','-i','-','-an','-c:v','libx264','-threads','2','-preset','veryfast','-crf','17','-pix_fmt','yuv420p','-movflags','+faststart',folder+'/'+file+'.mp4'],{stdio:['pipe','inherit','inherit']})
 const done=once(ff,'exit')
 return {async send(){if(!ff.stdin.write(Buffer.from(canvas.data())))await once(ff.stdin,'drain')},
 async finish(){ff.stdin.end();assert.equal((await done)[0],0)}}
}
function text(s,x,y,size=18,color='#d6f4f0'){g.fillStyle=color;g.font='bold '+size+'px DejaVu Sans';g.fillText(s,x,y)}
function rect(x,y,w,h,c){g.fillStyle=c;g.fillRect(x,y,w,h)}
const dist=(a,b)=>Math.hypot(...a.map((x,k)=>x-b[k]))
function render(scene,f,{people,anchor},slow){
 rect(0,0,960,540,'#102337');rect(0,75,960,370,'#e0e9ee');rect(0,360,960,109,'#bbcdd5')
 text(scene.id+'    /    '+scene.title,28,46,25)
 text('F'+String(f).padStart(3,'0')+'      '+(slow?'0.5x':'1x'),785,45)
 const xs=people.map(u=>u.at[0]+.46*u.at[2])
 const cx=(Math.max(...xs)+Math.min(...xs))/2
 const ppm=Math.min(178,830/(Math.max(...xs)-Math.min(...xs)+1.7))
 const project=([x,y,z])=>[480+ppm*(x+.46*z-cx),403+ppm*(.18*z-y)]
 g.save();g.beginPath();g.rect(0,75,960,394);g.clip()
 for(let i=-15;i<=15;i++){
  const [x,y]=project([i,0,0]);rect(x,y,1,10,'#637782')
 }
 for(const a of [...people].sort((a,b)=>a.at[2]-b.at[2])){
  const [x,y]=project(a.at),s=a.t.unit*ppm/1.6
  g.fillStyle='#40506244';g.beginPath();g.ellipse(x,y,ppm*.25,5,0,0,7);g.fill()
  WitMotion.paint(img.getContext('2d'),a.p,F3Wardrobe.expressions.includes(a.face)?a.face:undefined,a.origin)
  g.drawImage(img,x-384*s,y-620*s,768*s,768*s)
  text(a.actor,x-6,y+26,15,'#213648')
 }
 if(anchor){
  let target=anchor
  if(scene.id==='I07'){
   const a=people[f<50?0:1]
   target=a.point(a.p.arms[f<50?0:1].hand)
  }
  const [x,y]=project(target)
  g.fillStyle='#ffbe40';g.beginPath();g.arc(x,y,7,0,7);g.fill();g.strokeStyle='#452900';g.stroke()
 }
 g.restore()
 text(anchor?'CONTACT FIXTURE    /    reference only':'SIGNAL STUDIO     /     INTERACTION    01',28,506,16)
 rect(611,498,312,4,'#456178');rect(611,498,312*(f+1)/N,4,'#64e7bf')
}
F3Wardrobe.ready.then(async()=>{
 const report=[],events=[],props=[]
 const main=folder&&writer('Interaction_1x'),slow=folder&&writer('Contact_0.5x')
 for(const [idx,row] of rows.entries()){
  const scene=compile(row),{actors,id}=scene
  const qa={id,minDistance:100,slip:0,handError:0,lookError:0,locked:0,events:0,actors:actors.map(a=>[a.actor,a.pair,a.lag,a.emotion])}
  const snap=f=>scene.sample(f).people.map(a=>WitMotion.joints(a.p))
  const before=snap(33);snap(90);assert.deepEqual(before,snap(33))
  const last=[]
  for(const a of actors){
   for(const e of a.events){events.push({...e,frame:idx*N+e.frame,scene:id});qa.events++}
  }
  for(let f=0;f<N;f++){
   const state=scene.sample(f),{people,anchor}=state
   for(const [j,a] of people.entries()){
    const {t,p}=a,s=t.path[f],k=s.support
    assert(WitMotion.joints(p).flat().every(Number.isFinite))
    const feet=t.master?s.contacts:p.legs.flatMap(l=>[l.heel,l.toe]).map(v=>a.world(s.distance+(v[0]-a.origin)*a.sign*t.unit))
    if(k>=0){
     qa.locked++
     qa.slip=Math.max(qa.slip,dist(feet[k],last[j][k]))
    }
    last[j]=feet
    for(let m=0;m<j;m++)qa.minDistance=Math.min(qa.minDistance,dist(a.at,people[m].at))
    if(a.target!=null){
     const b=people[1-j],d=Math.atan2(b.at[0]-a.at[0],b.at[2]-a.at[2])
     qa.lookError=Math.max(qa.lookError,Math.abs(d-p.head)*180/Math.PI)
    }
    if(a.contact&&((id==='I07'&&f>=44&&f<=56)||(id==='I08'&&f>=32&&f<=36)))
     qa.handError=Math.max(qa.handError,dist(a.contact,anchor))
   }
   if(id==='I07')for(const [frame,type,actor] of [[8,'reach','A'],[26,'grasp','A'],[27,'hold','A'],[26,'reach','B'],[44,'grasp','B'],[50,'handoff','B'],[56,'release','A'],[57,'hold','B']]){
    if(f===frame)props.push({scene:id,frame,actor,type,prop:'fixture-01',attachment:actor==='A'?'R.hand':'L.hand',at_m:anchor,status:'FIXTURE'})
   }
   if(main){
    render(scene,f,state,false);await main.send()
    if(anchor&&f>=6&&f<82){render(scene,f,state,true);await slow.send();await slow.send()}
   }
  }
  console.log(id,qa.minDistance,qa.slip,qa.handError,qa.events)
  report.push(qa)
 }
 if(main){await main.finish();await slow.finish()}
 for(const [file,data] of Object.entries({qa:report,events:{fps:24,events:events.sort((a,b)=>a.frame-b.frame),hold_windows:[]},props})){
  if(folder)fs.writeFileSync(folder+'/'+file+'.json',JSON.stringify(data,null,2)+'\n')
  else assert.deepEqual(JSON.parse(JSON.stringify(data)),require('./'+file+'.json'))
 }
})
