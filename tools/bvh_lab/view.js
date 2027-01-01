const canvas=document.createElement('canvas')
canvas.width=1080;canvas.height=656
const g=canvas.getContext('2d')
const rig=F3Wardrobe.bind('02','02A')
function drawPilot(points,frame,count,startX){
 const label=(text,x,y,size,color='#e7edf6')=>{
  g.font='600 '+size+'px sans-serif';g.fillStyle=color;g.fillText(text,x,y)
 }
 g.fillStyle='#101720';g.fillRect(0,0,1080,656)
 label('WHAT IF THAILAND    /    MOTION LAB',32,42,21,'#fbc562')
 label('CMU 02_01   •   24 FPS   /   F'+String(frame).padStart(2,'0'),735,42,18)
 for(const [j,angle,title] of [[0,65,'BVH   /   SOURCE'],[1,65,'RIG F   /   65°'],[2,0,'RIG F   /   FRONT']]){
  const yaw=angle*Math.PI/180,c=Math.cos(yaw),s=Math.sin(yaw)
  const project=([x,y,z])=>[x*c+z*s,-y,z*c-x*s]
  const diff=(a,b)=>a.map((x,i)=>x-b[i])
  const delta=(a,b)=>project(diff(points[b],points[a]))
  const x=j*356+12
  g.fillStyle='#1b2633';g.fillRect(x,72,344,510)
  label(title,x+24,108,18,'#a8bccd')
  g.save();g.translate(x+172,544);g.scale(1.42,1.42)
  g.fillStyle='#0d1421';g.beginPath();g.ellipse(0,6,88,9,0,0,2*Math.PI);g.fill()
  const sides=['Right','Left']
  if(!j){
   g.lineCap='round'
   for(const side of sides){
    for(const chain of [['Hips',side+'UpLeg',side+'Leg',side+'Foot',side+'ToeBase'],['Neck',side+'Arm',side+'ForeArm',side+'Hand'],['Hips','Neck','Head']]){
     g.strokeStyle=chain[1]==='Neck'?'#ffffff':side==='Left'?'#64e4d3':'#ffbf63'
     g.lineWidth=3;g.beginPath()
     for(const k of chain){
      const [a,b]=delta('Hips',k),u=a*7.4,v=b*7.4-123
      g.lineTo(u,v);g.fillStyle=g.strokeStyle;g.fillRect(u-3,v-3,6,6)
     }
     g.stroke()
    }
   }
  }else{
   // A single static rig sample supplies the proportions; no native walking cycle.
   const p=F3Motion.project(angle,'idleBreath',0,rig,rig.sample('idleBreath',0),{elevation:0})
   function drive(l,keys,bones){
    const lengths=keys.slice(1).map((k,i)=>Math.hypot(...diff(l[k],l[keys[i]])))
    lengths.forEach((length,i)=>{
     const axis=diff(points[bones[i+1]],points[bones[i]])
     // The F3 hip span is narrower relative to shoe width than CMU.
     // Damp cross-body swing before normalization; retain depth and stride.
     if(keys[0]==='h')axis[0]*=.42
     const v=project(axis),norm=Math.hypot(...v)
     if(!(norm>0&&length>0))throw Error('Zero segment')
     const end=l[keys[i+1]]
     v.forEach((d,k)=>end[k]=l[keys[i]][k]+length*d/norm)
     if(Math.abs(Math.hypot(...diff(end,l[keys[i]]))-length)>1e-6)throw Error('Bone drift')
    })
   }
   sides.forEach((side,i)=>{
    const arm=p.arms[i],leg=p.legs[i]
    drive(arm,['sh','elbow','hand'],['Arm','ForeArm','Hand'].map(k=>side+k))
    drive(leg,['h','knee','foot','toe'],['UpLeg','Leg','Foot','ToeBase'].map(k=>side+k))
    const v=diff(leg.toe,leg.foot)
    leg.heel=leg.foot.map((x,k)=>x-.32*v[k])
    const toe=delta(side+'Foot',side+'ToeBase')
    p.m.leg[i].angle=Math.atan2(toe[1],Math.hypot(toe[0],toe[2]))-.23
   })
   const floor=Math.max(...p.legs.map(l=>l.foot[1]))
   const sway=points.Hips[0]-startX
   g.translate(4*c*sway,-floor-7)
   g.rotate(.025*(points.Neck[0]-points.Hips[0])*c)
   P9.drawPart(g,{angle,pair:'02/02A',face:'worry',motion:'idleBreath'},p,'motion')
  }
  g.restore()
 }
 g.fillStyle='#344256';g.fillRect(32,609,1016,4)
 g.fillStyle='#ffca66';g.fillRect(32,609,1016*(frame+1)/count,4)
 label('INTERNAL REVIEW     /     IN-PLACE WALK',32,640,14,'#a8bccd')
 return canvas.toDataURL('image/png').split(',')[1]
}
