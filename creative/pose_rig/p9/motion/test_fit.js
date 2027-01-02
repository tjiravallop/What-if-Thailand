// Run after F3Wardrobe.ready with the production P9 and F3Motion scripts.
async ()=>{
 await F3Wardrobe.ready
 const ctx=document.createElement('canvas').getContext('2d')
 const heads=new Set(),cases=[...F3Wardrobe.pairs,...F3Wardrobe.undead]
 let poses=0
 for(const {outfit,head} of cases){
  const rig=F3Wardrobe.bind(outfit,head)
  heads.add(head)
  for(const key of rig.zombie?['zIdleHunch','zWalkDrag','zRunChase']:['idleBreath','walk','run']){
   const m=rig.sample(key,.16)
   for(let angle=0;angle<360;angle+=45){
    const p=F3Motion.project(angle,key,.16,rig,m,{elevation:.045})
    if(!p.arms.every(a=>[...a.sh,...a.elbow,...a.hand].every(Number.isFinite))||
       !/^#[0-9a-f]{6}$/.test(p.skin)||!p.upper||!p.lower||p.z!==rig.zombie)throw Error(head+' '+angle)
    const a={pair:outfit+'/'+head,angle,face:rig.zombie?'infected':'worry',motion:key}
    F3Motion.draw(ctx,a,.16,p)
    const fit=P9.fit
    try{
     P9.fit=p=>p
     const raw=F3Motion.project(angle,key,.16,rig,m,{elevation:.045,hasTargets:true})
     const before=JSON.stringify(raw.arms)
     fit(raw,true)
     if(before!==JSON.stringify(raw.arms))throw Error(head+' target moved')
    }finally{P9.fit=fit}
    poses++
   }
  }
 }
 return {pairs:cases.length,heads:heads.size,poses}
}
