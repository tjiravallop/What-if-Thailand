const {pairs,recipes,measure}=require('../acting-qa.cjs')
const {createCanvas}=require('../setup.cjs')
require('./body.js')
const catalog=require('./catalog.json'),assert=require('node:assert/strict')
const fs=require('node:fs'),{spawn}=require('node:child_process'),{once}=require('node:events')
function cue(emotion,n=54,intensity=92){
 const onsetFrames=['Surprise','Shock'].includes(emotion)?4:Math.min(10,Math.floor(n/3))
 const releaseFrames=Math.min(8,Math.floor(n/4))
 return {emotion,intensity,actingStyle:'Cinematic',bodyAction:catalog[emotion][0],gazeTarget:null,
 onsetFrames,holdFrames:n-onsetFrames-releaseFrames,releaseFrames}
}
const idle='f3.idleBreath'
const still=n=>({beats:[0,1,2].map(i=>({id:idle,duration:i===2?n-2*Math.floor(n/3):Math.floor(n/3),anticipation:0,recovery:0}))})
const gallery='Confused Determined Sad Happy Suspicious Shock Neutral Fear Embarrassed Angry Exhausted Surprise'.split(' ').map(e=>[still(54),[cue(e)]])
const walk='Sad Neutral Angry Exhausted Suspicious Fear'.split(' ').map(e=>{
 const run=e==='Fear'
 return [{beats:[0,1,2].map(()=>({id:run?'f3.run':'f3.walk',duration:run?16:23,anticipation:0,recovery:0}))},[cue(e,run?48:69,86)]]
})
const transitions=[
 [{beats:[{id:idle,duration:60},{id:idle,duration:40,anticipation:0},{id:'flee',duration:52,anticipation:10}]},
 [cue('Neutral',22),cue('Suspicious',34),cue('Surprise',18),cue('Fear',36),cue('Fear',52,32)]],
 [still(132),[cue('Neutral',23),cue('Angry',34,44),cue('Angry',43),cue('Neutral',32)]],
 [{...recipes[3],beats:[...recipes[3].beats.slice(0,2),{id:'pant',duration:90,anticipation:12,recovery:0}]},
 [cue('Neutral',36),cue('Determined',32,25),cue('Exhausted',36,45),cue('Suspicious',32),cue('Shock',34)]]
]
const sets={Gallery:gallery,Stride:walk,Sequence:transitions}
function config(pair,[recipe,cues]){
 return {pair,height:1.68,motionTrack:{start:0,at:[0,0,0],yaw:90,acting:{recipe},body:{catalog,cues,blind:true}}}
}
module.exports={sets,config}
if(require.main===module)F3Wardrobe.ready.then(async()=>{
 const dir=process.argv[2],qa=[],key=[]
 const img=createCanvas(768,768),canvas=createCanvas(720,540),g=canvas.getContext('2d')
 for(const [name,list] of Object.entries(sets)){
  let frame=0
  const ff=dir&&spawn('ffmpeg',['-loglevel','error','-n','-f','rawvideo','-pix_fmt','rgba','-s','720x540','-framerate','24','-i','-','-an','-c:v','libx264','-threads','2','-preset','veryfast','-crf','17','-pix_fmt','yuv420p','-movflags','+faststart',dir+'/'+name+'.mp4'],{stdio:['pipe','inherit','inherit']})
  const done=ff&&once(ff,'exit')
  for(const [j,item] of list.entries()){
   const pair=pairs[j%3],cfg=config(pair,item),t=WitMotion.compile(cfg)
   console.log(name,j+1,pair,t.end)
   key.push([name,j+1,pair,frame,frame+t.end-1,item[1].map(c=>c.emotion+' '+c.intensity).join(' > ')])
   const report=measure(t)
   const points=i=>WitMotion.joints(t.pose(i).p)
   const mid=Math.floor(t.end/2),before=points(mid)
   points(t.end-1);assert.deepEqual(before,points(mid))
   const {body,...base}=cfg.motionTrack
   const raw=WitMotion.compile({...cfg,motionTrack:base})
   assert.deepEqual(t.waypoints,raw.waypoints)
   qa.push({name,number:j+1,pair,...report})
   if(ff)for(let i=0;i<t.end;i++){
    const base=455,k=t.unit*216/1.6
    g.fillStyle='#e2e9ee';g.fillRect(0,0,720,540)
    g.fillStyle='#c1d0d7';g.fillRect(0,base,720,85)
    g.fillStyle='#80959f';g.fillRect(0,base,720,2)
    for(let m=-4;m<=4;m++)g.fillRect(Math.round(360+216*(m*.5-t.path[i].distance%.5)),base,2,15)
    t.draw(img.getContext('2d'),i,90)
    g.drawImage(img,360-384*k,base-620*k,768*k,768*k)
    g.font='bold 26px DejaVu Sans';g.fillStyle='#344d62';g.fillText(String(j+1).padStart(2,'0'),36,53)
    g.fillRect(36,503,648*(i+1)/t.end,3)
    if(!ff.stdin.write(Buffer.from(canvas.data())))await once(ff.stdin,'drain')
   }
   frame+=t.end
  }
  if(ff){ff.stdin.end();assert.equal((await done)[0],0)}
 }
 if(dir){
  fs.writeFileSync(dir+'/Answer_Key.csv','clip,number,pair,start,end,emotion intensity\n'+key.map(row=>row.join(',')).join('\n')+'\n')
  fs.writeFileSync(dir+'/qa.json',JSON.stringify(qa,null,2)+'\n')
 }else assert.deepEqual(qa,require('./qa.json'))
})
