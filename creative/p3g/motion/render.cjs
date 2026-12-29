const {board,balance,upper,skirt}=require('./polish.cjs'),boarding=[]
const {feet,solve,px,py,floor}=require('./steps.cjs'),trace=[]
const {c,g,fs}=require('./probe.cjs'),{sample}=require('./route.cjs')
const {spawn}=require('child_process'),{once}=require('events')
const rad=Math.PI/180, mix=(a,b,t)=>a+(b-a)*t
const ramp=(f,a,b)=>Math.min(1,Math.max(0,(f-a)/(b-a)))
const ease=(f,a,b)=>{let t=ramp(f,a,b);return t*t*(3-2*t)}
const box=(x,y,w,h,col)=>{g.fillStyle=col;g.fillRect(x,y,w,h)}
const line=(x,y,u,v,w,col)=>{g.beginPath();g.moveTo(x,y);g.lineTo(u,v);g.lineWidth=w;g.strokeStyle=col;g.stroke()}
function label(s,x,y,size=16,col='#fff'){g.font='bold '+size+'px sans-serif';g.fillStyle=col;g.fillText(s,x,y)}
const ink='#152638',light='#edf4f6',rail='#526e7e',blue='#51baff',skin='#ffb988'
function actor(x,y,k,angle,motion,t,edit,pair='W05/T05'){
 const a={pair,angle,motion,turn:0},p=P9.pose(a,t,t)
 if(edit)edit(p,a)
 if(pair==='W05/T05')p.drawSkirt=skirt
 g.save();g.translate(x,y);g.scale(k,k)
 p.front=Math.cos(p.yaw)>=0
 // Smooth the existing P9 rear / three-quarter portrait switch only.
 if(pair==='W05/T05' && k===2.6 && p.head<162*rad && p.head>153*rad){
   const alpha=ease(p.head/rad,153,162)
   const yaw=p.head
   p.head=153*rad
   P9.drawPart(g,a,p,null)
   p.head=162*rad
   g.globalAlpha=alpha
   P9.drawPart(g,a,p,'head')
   p.head=yaw
 }else P9.drawPart(g,a,p,null)
 g.restore()
}
function route(f){
 const [,x,y,z,h,s,look,support]=sample(f),car=f>=1164
 let X=px(z),Y=py(y),K=.60
 if(!car){
  box(0,318,640,42,rail)
  for(let i=0;i<7;i++){
   const edge=px(8.24+.28*i)-12.6,top=py(floor(i))
   box(edge,top,26,318-top,rail);box(edge,top,25.2,2,light)
  }
  box(134,318,180,2,light)
  line(303,229,498,119,6,light)
  box(110,48,163,36,ink);label('KHEHA  E4 → E5',116,72)
  label('STREET',18,310,14,ink)
  actor(52,318,.50,72,'fall',ease(f,1074,1100),null,'02/02A')
  actor(101,318,.47,155,'idle',0,p=>{
   for(const a of p.arms){let v=ease(f,1084,1104);a.hand[0]-=a.s*54*v;a.hand[1]-=64*v;a.elbow[0]-=a.s*26*v;a.elbow[1]-=27*v}
  },'03/03A')
 }else{
  X=320+z*90;Y=327-47*(x-.72);K=.95-(x-.72)*.18
  box(0,36,640,240,rail);box(130,42,380,224,'#c3d3d7')
  box(130,291,380,4,ink);box(130,285,380,4,'#e6b85a')
  box(145,73,113,36,ink);label('E4 ASOK',155,96)
  const door=194*ease(f,1201,1223)
  for(const left of [true,false]){
   const u=left?126+door-180:514-door
   box(u,42,180,251,light);box(u+15,60,150,120,'#90aab2')
   box(u+2,42,3,251,ink)
  }
  box(0,35,128,231,rail);box(512,35,128,231,rail)
  label('E4 → E5',278,60,17,ink)
 }
 const foot=car?board(f,X):feet(f)
 foot.root=X
 const [shift,drop]=balance(f,foot,car)
 X+=shift;Y+=drop
 const motion='idle',time=0
 const offset=car?90:-90
 // Fit the pelvis to both reachable ankle positions before solving either leg.
 const preview=P9.pose({pair:'W05/T05',motion:'idle',angle:h+offset},0,0)
 const limits=preview.legs.map(leg=>{
   const target=leg.s===foot.side?foot.fixed:foot.swing
   const [cx,cy]=solve(preview,leg,target,X,Y,K)
   const dx=leg.foot[0]-leg.h[0]
   return K*(leg.foot[1]-leg.h[1]-Math.sqrt(120**2-dx*dx))
 })
 Y+=Math.log(1+Math.exp(limits[0])+Math.exp(limits[1]))
 actor(X,Y,K,s+offset,motion,time,(p,a)=>{
   // Witness strip behind the projected right shoulder. Check for exposed proxy colour.
   const sh=p.arms.find(a=>a.s===-1).sh
   const u=Math.round(X+K*mix(p.neck[0],sh[0],.60)),v=Math.round(Y+K*(sh[1]+5))
   box(u-1,v,3,8,'#ff00ff')
   const legs=P9.pose({...a,angle:h+offset},time,time)
   p.legs=legs.legs;p.hip=legs.hip;p.head=(look+offset)*rad
   upper(p,f,foot,car)
   const legPose={yaw:legs.yaw,m:p.m}
   const {fixed,swing,side,i}=foot
   for(const leg of p.legs){
     const planted=leg.s===side
     const [cx,cy,d]=solve(legPose,leg,planted?fixed:swing,X,Y,K)
     ;(car?boarding:trace).push([f,i,leg.s,planted,cx,cy,d,leg.knee[0]*K+X,leg.knee[1]*K+Y])
   }
 })
 const rgba=g.getImageData(0,0,640,360).data
 for(let i=0;i<rgba.length;i+=4)if(rgba[i]>240&&rgba[i+1]<16&&rgba[i+2]>240)throw Error('strap leak F'+f)
 label('G03   '+support+'    /    HIP '+Math.round(h)+'    SHOULDER '+Math.round(s),12,348,14,car?ink:light)
}
function reveal(f,chinOverride){
 const close=f<3072
 if(close){
  const t=ease(f,2903,2922),pull=ease(f,2922,2926),hit=ease(f,2926,2940)
  // Front diagnostic cropped below face. Anatomical left is +X in this view.
  let button
  actor(346,894,4,0,'idle',0,p=>{
   // W05 third front button is (1,44) in P9's 80-unit torso.
   const t3=44/80
   button=[346+4*(mix(p.neck[0],p.hip[0],t3)+p.m.profileSpec.torsoWidth),
           894+4*mix(p.neck[1],p.hip[1],t3)]
   const l=p.arms.find(a=>a.s===1)
   // P9 projected coordinates are half rig units. Art-local right is -screen X.
   const unit=.00338*2
   const delta=(a,b)=>a.map((x,i)=>x-b[i])
   const norm=a=>Math.hypot(...a)
   const A=norm(delta(l.elbow,l.sh)),B=norm(delta(l.hand,l.elbow))
   const target=[-mix(.165,.110,pull)/unit,-mix(1.240,1.265,pull)/unit,mix(.020,.095,pull)/unit]
   target[0]+= .034/unit;target[1]+= .032/unit // wrist to palm offset for this view
   const hand=l.hand.map((x,i)=>mix(x,target[i],t))
   hand[2]+=17*Math.sin(Math.PI*t)
   const diff=delta(hand,l.sh),d=norm(diff)
   const dir=diff.map(x=>x/d),along=(d*d+A*A-B*B)/(2*d)
   const pole=[0,1,.25],dot=dir[1]+.25*dir[2]
   const side=pole.map((x,i)=>x-dot*dir[i])
   if(f>=2922&&[2922,2926,2940].includes(f))console.log(f,'reach',d*unit,'length',(A+B)*unit)
   if(d>A+B+1e-6||d<Math.abs(A-B))throw Error('reach F'+f)
   l.elbow=l.sh.map((x,i)=>x+dir[i]*along+side[i]*Math.sqrt(Math.max(0,A*A-along*along))/norm(side))
   l.hand=hand
  })
  box(0,36,640,72,rail)
  if(f>=2922){
   const u=346-4*mix(.165,.110,pull)/.00676,v=894-4*mix(1.240,1.265,pull)/.00676
   if(pull){line(u,v,u+32*pull,v+17,3,ink);line(u,v,u+23*pull,v+26,2,ink)}
   const swing=f<2952?0:f<2963?ease(f,2952,2962)*24:f<2974?24-36*ease(f,2962,2973):-12+12*ease(f,2973,2994)
   const bx=mix(254,button[0]-7,ramp(f,2926,2940)**1.5),by=mix(180,button[1],hit)
   line(u,v,bx,by,5,ink)
   if(f===2940)console.log('button 3',button,'clip edge',bx+7,by)
   box(bx-7,by-8,14,16,light)
   const cx=254+swing
   line(bx,by+8,cx,by+22,4,ink)
   box(cx-20,by+22,40,60,rail)
  }
 }else{
  const yaw=chinOverride??(f>=3192?require('./v4.cjs').chin(Math.min(f,3238)):180-32*ramp(f,3131,3191))
  actor(320,736,2.6,180,'idle',0,p=>{
    p.head=yaw*rad;p.face[0]+=12*Math.sin(yaw*rad)
    const l=p.arms.find(a=>a.s===1),u=1-ease(f,3072,3090)
    l.hand[0]+=35*u;l.hand[1]-=49*u;l.elbow[1]-=18*u
  })
  line(357,257,354,283,4,ink)
  box(337,283,34,26,rail)
  box(349,267,13,7,'#F2C92E')
  box(371,36,48,324,rail)
  box(385,36,4,324,light)
  box(0,320,640,40,ink);label('HERO   /   LOCKED ROOT',16,347)
 }
}
async function clip(name,lo,hi,fn){
 if(process.argv[3]&&!process.argv.slice(3).includes(name))return
 const out=process.argv[2],path=out+'/'+name
 const enc=spawn('ffmpeg',['-v','error','-n','-f','rawvideo','-pix_fmt','rgba','-s','640x360','-r','24','-i','-','-an','-c:v','libx264','-threads','2','-crf','17','-pix_fmt','yuv420p',path+'.mp4'],{stdio:['pipe','ignore','inherit']})
 const done=once(enc,'exit')
 for(let f=lo;f<hi;f++){
  box(0,0,640,360,'#b2c3cb');fn(f)
  box(0,0,640,36,ink);label(name+'    /    F'+f,14,24);label('MOTION   •   PROXY',440,24,15,'#93e6fb')
  if(f===3239)box(0,0,640,360,'black')
  if([1125,1126,1127,1128,1129,1135,1142,1223,2922,2926,2939,2940].includes(f))fs.writeFileSync(out+'/F'+f+'.png',c.toBuffer('image/png'))
  if(!enc.stdin.write(Buffer.from(c.data())))await once(enc.stdin,'drain')
 }
 enc.stdin.end();if((await done)[0])throw Error(name)
}
module.exports={reveal}
if(require.main===module)F3Wardrobe.ready.then(async()=>{
 await clip('S19-21',1032,1224,route)
 if(boarding.length)fs.writeFileSync(process.argv[2]+'/board.json',JSON.stringify(boarding))
 if(trace.length)fs.writeFileSync(process.argv[2]+'/soles.json',JSON.stringify(trace))
 await clip('S45-46',2892,3024,reveal)
 await clip('S48-49',3072,3240,reveal)
 await clip('S01-05',0,216,require('./opening.cjs')({actor,box,line,label,ink,light,rail,skin,ease,mix,g}))
})
