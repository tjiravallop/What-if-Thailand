const {execFileSync,spawn}=require('node:child_process'),{once}=require('node:events')
const {compile,rows}=require('../interaction/stage.cjs')
const {createCanvas}=require('../setup.cjs'),assert=require('node:assert/strict'),fs=require('node:fs')
const ref='bf933d10d6be79015e929349938c0cee16d5a561:creative/library/assets/attachment/'
const read=name=>execFileSync('git',['show',ref+name],{encoding:'utf8'})
// Use the pinned library in an isolated context, without checking out 02's branch.
const context={}
require('node:vm').runInNewContext(read('attachment.js'),context)
const A=context.PropAttachment
assert(JSON.parse(read('catalog.json')).props.some(x=>x.id==='phone'))
const mix=A.mix,d=A.distance,s=A.smooth
function solve(a,target,w){
 const {sh,elbow,hand}=a.p.arms[0],L=d(sh,elbow),R=d(elbow,hand),u=a.t.unit
 const v=[a.origin+(target[0]-a.at[0])/u,-target[1]/u,(target[2]-a.at[2])/u]
 const r=d(sh,v)
 if(r>L+R||r<=Math.abs(L-R))throw Error('Outside reach')
 const axis=v.map((x,k)=>(x-sh[k])/r),q=(L*L-R*R+r*r)/(2*r)
 const side=axis.map((x,k)=>+(k===1)-axis[1]*x)
 for(let k=0;k<3;k++){
  const e=sh[k]+q*axis[k]+side[k]*Math.sqrt(L*L-q*q)/Math.hypot(...side)
  elbow[k]+=w*(e-elbow[k]);hand[k]+=w*(v[k]-hand[k])
 }
}
const states=[{frame:0,state:'placed',anchor:'world'},{frame:20,state:'pickup',anchor:'rightHand'},{frame:21,state:'held',anchor:'rightHand'}]
function sample(scene,j,f){
 const {people,anchor}=scene.sample(f),[a,b]=people
 const get=(person,key)=>person.point(A.anchors(person.p)[key])
 let owner=null,phone=null,error=null
 if(j===0){
  // Both poses in A's local coordinates for the existing transfer resolver.
  const hand=get(b,'leftHand'),u=a.t.unit
  const mapped=[a.origin+(hand[0]-a.at[0])/u,-hand[1]/u,(hand[2]-a.at[2])/u]
  const pose={...a.p,arms:[a.p.arms[0],{hand:mapped}]}
  const r=A.resolve([{frame:0,state:'held',anchor:'rightHand'},{frame:44,state:'transfer',anchor:'rightHand',to:'leftHand',duration:12},{frame:56,state:'held',anchor:'leftHand'}],f,pose,null,1)
  phone=a.point(r.pos);owner=r.owner==='rightHand'?'A':'B'
  if(f>=44&&f<=56)error=d(get(a,'rightHand'),hand)
 }else if(j===1){
  if(f>=32&&f<=36)error=d(get(a,'rightHand'),get(b,'rightShoulder'))
 }else{
  const start=[.29,1.02,.1],finish=[.38,1.13,.09]
  const target=mix(start,finish,s((f-27)/35))
  target[1]+=.19*Math.sin(Math.PI*s((f-23)/39))
  if(j===2){
   solve(a,target,s(f/20)*(1-s((f-68)/22)))
   const u=a.t.unit
   const world=[a.origin+(start[0]-a.at[0])/u,-start[1]/u,(start[2]-a.at[2])/u]
   const r=f>=68?A.resolve([states[0]],f,a.p,[a.origin+(finish[0]-a.at[0])/u,-finish[1]/u,(finish[2]-a.at[2])/u]):A.resolve(states,f,a.p,world,1)
   phone=a.point(r.pos);owner=r.owner==='world'?'world':'A'
   if(f===20||f===68)error=d(get(a,'rightHand'),f===20?start:finish)
  }else{
   phone=finish;owner='world'
   solve(a,finish,s((f-8)/24)*(1-s((f-45)/24)))
   if(f>=32&&f<=45)error=d(get(a,'rightHand'),finish)
  }
 }
 return {people,phone,owner,error}
}
F3Wardrobe.ready.then(async()=>{
 const dir=process.argv[2],qa=[],events=[]
 const img=createCanvas(768,768),canvas=createCanvas(800,500),g=canvas.getContext('2d')
 const ff=dir&&spawn('ffmpeg',['-loglevel','error','-n','-f','rawvideo','-pix_fmt','rgba','-s','800x500','-framerate','12','-i','-','-r','24','-c:v','libx264','-threads','2','-pix_fmt','yuv420p',dir+'/Prop_0.5x.mp4'],{stdio:['pipe','inherit','inherit']})
 const done=ff&&once(ff,'exit')
 for(const [j,title] of ['Give & receive','Shoulder tap','Pick up & place','Reach & touch'].entries()){
  const raw=compile(rows[j===1?7:6],17,A)
  const scene=j<2?raw:{sample(f){
   const a=compileSingle.sample(f).people[0]
   a.at=[0,0,0];a.point=v=>[(v[0]-a.origin)*a.t.unit,-v[1]*a.t.unit,v[2]*a.t.unit]
   return {people:[a]}
  }}
  const compileSingle=compile(rows[9])
  let last,max=0,count=0,travel=0
  for(let f=0;f<96;f++){
   const {people,phone,owner,error}=sample(scene,j,f)
   if(error!=null){count++;max=Math.max(max,error)}
   if(phone){
    if(last)travel=Math.max(travel,d(phone,last))
    last=phone
    events.push({shot:j,frame:f,owner,at_m:phone})
   }
   if(!ff)continue
   g.fillStyle='#e2edf1';g.fillRect(0,0,800,500);g.fillStyle='#bfd1d9';g.fillRect(0,435,800,65)
   g.fillStyle='#112b42';g.fillRect(0,0,800,54);g.fillStyle='white';g.font='bold 19px DejaVu Sans'
   g.fillText(title+'     /     '+(owner||'contact'),26,35);g.fillText('F'+f+'    0.5x',635,35)
   const cx=j<2?400:355,ppm=212
   for(const a of people){
    const k=a.t.unit*ppm/1.6
    if(owner===a.actor){
     const prev=a.p.palm
     a.p.palm=(c,sign,skin)=>{
      const i=sign===1?1:0
      if(i!==+(owner==='B'))return prev(c,sign,skin)
      const [x,y]=a.p.arms[i].hand,w=a.p.limbWidth
      const opts={x,y,width:6.4*w,view:i?270:90,angle:0,side:i?'left':'right',skin}
      F3Hands.draw(c,'grip',{...opts,layer:'base'})
      F3Scenes.art.phone(c,x,y-7*w,0,w*.84)
      F3Hands.draw(c,'grip',{...opts,layer:'cover'})
     }
    }
    WitMotion.paint(img.getContext('2d'),a.p,a.face,a.origin)
    g.drawImage(img,cx+a.at[0]*ppm-384*k,435-620*k,768*k,768*k)
   }
   if(owner==='world'){
    const a=people[0],w=a.p.limbWidth
    g.save();g.translate(cx+phone[0]*ppm,435-phone[1]*ppm);g.scale(a.t.unit*ppm,a.t.unit*ppm)
    F3Scenes.art.phone(g,0,-7*w,0,w*.84);g.restore()
   }
   if(!ff.stdin.write(Buffer.from(canvas.data())))await once(ff.stdin,'drain')
  }
  assert(count&&max<.001&&travel<.1)
  qa.push({title,count,max,travel})
 }
 if(ff){ff.stdin.end();assert.equal((await done)[0],0);fs.writeFileSync(dir+'/anchors.json',JSON.stringify({qa,events},null,2))}
 console.log(qa)
})
