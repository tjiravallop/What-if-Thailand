// Metres, Y up. Names L/R always refer to a passenger looking towards +X.
;(function(root) {
  const pitch=4.8, bays=[-pitch,0,pitch], seats=[-2.4,2.4]
  const doors={
    train:{x:1.43,thickness:.045,h:2.05,sweep:[1.37,1.48]},
    barrier:{x:1.65,thickness:.06,h:1.45,sweep:[1.62,1.68]}
  }
  function fraction(track,f) {
    if(!track) return 0
    const i=track.findIndex(k=>k.f>f)
    if(i<0) return track.at(-1).open
    const a=track[i-1],b=track[i],t=(f-a.f)/(b.f-a.f)
    return a.open+(b.open-a.open)*t*t*(3-2*t)
  }
  function panels(tracks,f) {
    return Object.entries(doors).flatMap(([name,d])=>[-1,1].map(side=>{
      const id=name+(side<0?'L':'R'), open=fraction(tracks?.[id],f)
      return {...d,id,side,open,z:side*(.375+.75*open)}
    }))
  }
  // Conservative swept capsule against closed boxes. Test the whole segment
  // between samples, including a thin pole crossed in a single frame.
  function hits(a,b,lo,hi) {
    let begin=0,end=1
    for(let i=0;i<3;i++) {
      const v=b[i]-a[i]
      if(!v) {
        if(a[i]<lo[i]||a[i]>hi[i]) return false
      } else {
        const t=(lo[i]-a[i])/v,u=(hi[i]-a[i])/v
        begin=Math.max(begin,Math.min(t,u))
        end=Math.min(end,Math.max(t,u))
        if(begin>end) return false
      }
    }
    return true
  }
  function obstacles() {
    const boxes=[]
    function box(id,x,y,z,w,h,d) {
      boxes.push([id,x-w/2,x+w/2,y-h/2,y+h/2,z-d/2,z+d/2])
    }
    box('roof',0,2.37,0,2.8,.1,14.4)
    box('canopy',3.88,3.65,0,4.8,.1,14.4)
    for(const x of [2.75,5.45]) box('lamp',x,3.34,0,.28,.1,14.4)
    for(const z of bays) box('station sign',4.65,2.67,z,.1,.46,1.9)
    box('rail edge',6.25,.55,0,.06,1.1,14.4)
    box('left wall',-1.45,1.16,0,.1,2.32,14.4)
    for(const s of [-1,1]) {
      box('lamp',s*.72,2.27,0,.26,.08,14.4)
      box('wall',1.44,1.16,s*3.975,.12,2.32,6.45)
      box('barrier frame',1.68,.74,s*3.975,.14,1.45,6.45)
      box('overhead rail',s*.62,2.08,0,.04,.04,14.4)
      for(const z of seats) {
        box('bench',s*1.145,.225,z,.49,.45,1.84)
        box('backrest',s*1.34,.66,z,.10,.44,1.84)
        for(const end of [-1,1]) box('bench end',s*1.154,.43,z+end,.44,.78,.045)
        for(const end of [-1,1]) box('pole',s*.83,1.16,z+end,.04,2.32,.04)
        for(const dz of [-.69,-.23,.23,.69]) box('grip',s*.62,1.9,z+dz,.04,.36,.14)
      }
    }
    box('door header',1.43,2.185,0,.1,.27,1.5)
    for(const z of seats) box('column',4.65,1.8,z,.42,3.6,.42)
    for(const z of bays) for(const s of [-1,1]) {
      box('opposite jamb',-1.365,1.025,z+s*.80,.07,2.05,.1)
      box('opposite handrail',-1.28,1.025,z+s*.85,.035,2.05,.035)
      box('lintel',s*1.28,2.02,z,.04,.05,1.72)
      box('jamb',1.365,1.025,z+s*.80,.07,2.05,.1)
      box('handrail',1.28,1.025,z+s*.85,.035,2.05,.035)
      box('pillar',1.65,.76,z+s*.83,.14,1.52,.16)
    }
    return boxes
  }
  const solids=obstacles()
  const radius=a=>(a.radius??.26)+(a.luggage??0)
  function check(shot,states,f,eye,priorEye=eye,hidden,staticOnly=false) {
    const now=panels(shot.stage.doors,f), last=panels(shot.stage.doors,Math.max(f-1,0))
    const prev=states[Math.max(f-1,0)]
    function fail(id,reason) {throw Error(shot.id+' f'+f+' '+id+' / '+reason)}
    function sweep(id,a,b,r,h,cam=false) {
      const pad=cam?r:0
      function intersects(x0,x1,y0,y1,z0,z1) {
        return hits(a,b,[x0-r,y0-h-pad,z0-r],[x1+r,y1+pad,z1+r])
      }
      if(b[1]+pad>(b[0]<1.48?2.32:3.6)) fail(id,'above roof')
      if(Math.abs(b[2])+r>=7.2||b[0]-r<=-1.4||b[0]+r>=6.28||b[1]<pad)
        fail(id,'outside set')
      for(const [label,...bounds] of solids) if(intersects(...bounds)) fail(id,label)
      if(staticOnly) return
      for(const [i,d] of now.entries()) {
        const old=last[i], [xmin,xmax]=d.sweep
        if(d.open!==old.open && intersects(xmin,xmax,0,d.h,-1.5,1.5))
          fail(id,d.id+' sweep')
        if(intersects(d.x-d.thickness/2,d.x+d.thickness/2,0,d.h,
          Math.min(old.z,d.z)-.375,Math.max(old.z,d.z)+.375)) fail(id,d.id)
      }
      if(!cam&&intersects(1.37,1.68,0,2.05,-.75,.75)&&
        [...now,...last].some(p=>p.open<1)) fail(id,'both doors must be ready')
    }
    if(eye) sweep('camera',priorEye,eye,.18,0,true)
    states[f].forEach(({id,at,feet},i)=>{
      const a=shot.actors[i],r=radius(a)
      sweep(id,prev[i].at,at,r,a.height)
      for(const foot of feet??[]) if(foot.planted&&foot.at[0]>1.40&&foot.at[0]<1.48)
        fail(id,'support in gap')
      if(eye&&hidden!==id) {
        if(hits(priorEye.map((v,k)=>v-prev[i].at[k]),eye.map((v,k)=>v-at[k]),
          [-r-.05,-.05,-r-.05],[r+.05,a.height+.05,r+.05])) fail(id,'camera near clip')
      }
      for(let j=0;j<i;j++) {
        const diff=(x,y)=>[x[0]-y[0],x[2]-y[2]]
        const p=diff(prev[i].at,prev[j].at),q=diff(at,states[f][j].at)
        const dx=q[0]-p[0],dz=q[1]-p[1]
        const t=Math.max(0,Math.min(1,-(p[0]*dx+p[1]*dz)/(dx*dx+dz*dz||1)))
        if(Math.hypot(p[0]+dx*t,p[1]+dz*t)<r+radius(shot.actors[j])) fail(id,'actor '+shot.actors[j].id)
      }
    })
  }
  const api={pitch,bays,seats,doors,panels,check}
  if(typeof module==='object') module.exports=api
  else root.F3BtsLayout=api
})(globalThis)
