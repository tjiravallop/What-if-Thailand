// Calibrate against the actual wardrobe's wrist track. Phase zero means
// right knee forward, so the right wrist must be at its rear excursion.
const offsets=new Map()
function wristOffset(key){
 if(!offsets.has(key)){
  let x=0,y=0
  for(let i=0;i<64;i++){
   const u=i/64,m=rig.sample(key,u),a=u*2*Math.PI
   const gap=m.arm[1].wrist.x-m.arm[0].wrist.x
   x+=gap*Math.cos(a);y+=gap*Math.sin(a)
  }
  if(!(Math.hypot(x,y)>1))throw Error('Missing F3 wrist cycle')
  offsets.set(key,Math.atan2(y,x)/(2*Math.PI))
 }
 return offsets.get(key)
}
function applyNativeArms(p,angle,{key,phase,weight}){
 const u=(phase+wristOffset(key)+10)%1
 const native=F3Motion.project(angle,key,u,rig,rig.sample(key,u),{cycles:0,elevation:0})
 for(const [i,a] of native.arms.entries()){
  const dst=p.arms[i]
  for(const joint of ['sh','elbow','hand']){
   for(let k=0;k<3;k++){
    const target=p.neck[k]+a[joint][k]-native.neck[k]
    const rest=dst[joint][k]
    const value=rest+(target-rest)*weight
    if(!Number.isFinite(value))throw Error('Invalid F3 arm')
    a[joint][k]=value
   }
  }
  if(angle===0)a.layer=1000
  // Keep P9's captured arms array, including its original sleeve routing.
  p.arms[i]=a
 }
 return native.palm
}
