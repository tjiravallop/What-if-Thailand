// All screen coordinates use the master 1080x1920 viewport.
function check(ok,reason){
  if(!ok) throw Error(reason)
}
function inside(x,y,w,h,why){
  check(x>=w && x<=1080-w && y>=h && y<=1920-h,why)
}
function distance(a,b){return Math.hypot(a[0]-b[0],a[1]-b[1])}

function checkPlate(q,prev){
  const {id,f,i,cx,cy,unit:k}=q, tag=id+' f'+f+' actor '+i
  if(id==='HQ03'){
    if(f>=174&&f<=195)check(distance(q.tip,q.anchor)<1,tag+' button')
    check(q.paper===(f>=188),tag+' release')
    return
  }
  // Entrance crops the zombie by design, then the insert targets knees only.
  if(id==='HQ07'&&f<531){
    if(i===1)for(const knee of q.knees)inside(...knee,48,60,tag+' knee')
    return
  }
  if(i===0||id==='HQ04'||id==='HQ05'||(id==='HQ06'&&f>=462))
    inside(cx,cy,29*k,36*k,tag+' head')
  if(i===0&&(id==="HQ01"||id==="HQ06"))inside(...q.elbow,12*k,12*k,tag+" elbow")
  if(i===0&&((f>=398&&f<=420)||(f>=42&&f<72)))
    check(distance(q.wrist,q.grip)<1,tag+' chair')
  if(!prev||prev.id!==id||f===531)return
  if(id==='HQ04'||(i===0&&id==='HQ06')){
    for(let j=0;j<2;j++){
      const [x,y,lift]=q.feet[j], old=prev.feet[j]
      if(lift>.001||old[2]>.001)continue
      const delta=distance([(x-q.root[0])/k,(y-q.root[1])/k],
        [(old[0]-prev.root[0])/prev.unit,(old[1]-prev.root[1])/prev.unit])
      check(id==='HQ04'?distance(q.feet[j],old)<.1:delta<.1,tag+' slide')
    }
  }
}
function reject(fn,expected){
  try {fn()}catch(e){if(e.message.includes(expected))return;throw e}
  throw Error('Missed '+expected)
}
function auditF3(){
  const last={}, samples=[]
  for(let f=0;f<576;f++){
    if(f>=72&&f<144)continue
    paint(f,q=>{checkPlate(q,last[q.i]);last[q.i]=q;samples.push(q)})
  }
  const at=(f,i)=>samples.find(q=>q.f===f&&q.i===i)
  reject(()=>checkPlate({...at(188),tip:[0,0]}),'button')
  reject(()=>checkPlate({...at(400,0),wrist:[0,0]}),'chair')
  reject(()=>checkPlate({...at(539,0),cx:0}),'head')
  reject(()=>checkPlate({...at(245,2),feet:[[0,0,0]]},at(244,2)),'slide')
  const ref=()=>{paint(430);return canvas.toDataURL()}
  const first=ref();paint(575);check(first===ref(),'seek')
  return '504 F3 frames, 4 negative checks, reverse seek PASS'
}

// Check projected billboard joint chains in corridor metres, including
// intermediate points so long limbs cannot skip a narrow obstruction.
function inspectStage({f,head,pose,x,z,right,scale,ground}){
  const tag=head.actor+' @'+f
  check(head.x0>=0&&head.x1<=1080&&head.y0>=0&&head.y1<=1920,tag+' head')
  function chain(...joints){
    for(let i=1;i<joints.length;i++){
      const a=joints[i-1], b=joints[i]
      const steps=Math.max(1,Math.ceil(distance(a,b)*scale/.025))
      for(let n=0;n<=steps;n++){
        const d=(a[0]+(b[0]-a[0])*n/steps)*scale
        const h=ground-(a[1]+(b[1]-a[1])*n/steps)*scale
        const X=x+right.x*d, Z=z+right.z*d
        check(Math.abs(X)<2.64&&Z>-19.94&&Z<7.94,tag+' wall')
        check(h>1.04||X> -2.09||Z< -2.085||Z> -.195,tag+' seats')
      }
    }
  }
  for(const l of pose.legs)chain(l.h,l.knee,l.foot,l.toe)
  for(const a of pose.arms)chain(a.sh,a.elbow,a.hand,
    a.hand.map((v,i)=>v+.4*(v-a.elbow[i])))
}
