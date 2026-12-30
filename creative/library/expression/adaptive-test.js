globalThis.testFX=()=>{
 const A=AdaptiveFX,W=432,H=768,scene={actor:'hero',width:W,height:H,safe:{x:20,y:20,w:392,h:708}}
 const q={...demo.cue(2),fxDuration:16,fxMode:'manual',emotionFX:[{enabled:true,name:'sweatDrop'}]}
 const track=(x=216,y=190,yaw=0)=>Array.from({length:36},(_,f)=>({
   yaw,id:'T05',front:yaw===0,box:{x,y,r:60},body:{x:x-87,y:y+60,w:174,h:370},
   transform:new DOMMatrix().translate(x-56+Math.sin(f),y-56).scale(.5)
 }))
 const path=track(),plan=(k,ctx=scene,ts=path)=>A.compile({...q,fxPlacement:k},ctx,ts)
 const checks=[]
 function expect(ok,name){if(!ok)throw Error(name);checks.push(name)}
 for(const k of A.placements)expect(plan(k).length===(k==='None'?0:1),k)
 const manual=plan('Beside Head')
 expect(!A.compile({...q,fxMode:'off'},scene,path).length,'off')
 expect(!A.compile({...q,fxMode:'auto',intensity:100},{...scene,readable:true},path).length,'readable high intensity')
 expect(!A.compile({...q,fxMode:'auto',actingStyle:'Suspense'},scene,path).length,'suspense small')
 expect(!plan('Eye',scene,track(216,190,45)).length,'no projected eye on oblique view')
 expect(plan('Beside Head',scene,track(216,190,315))[0].samples[0].x<216,'mirrored anchor')
 expect(plan('Beside Head',scene,track(334))[0].samples[0].x<334,'safe fallback')
 expect(!plan('Screen Space',{...scene,screen:[200,620],blocked:[{x:0,y:600,w:432,h:90}]}).length,'subtitle')
 const table={}
 A.reserve(manual,table)
 const second=plan('Beside Head',{...scene,actor:'other',reserved:table},track(340))
 expect(second.length&&second[0].samples.every((s,i)=>!A.hit(s.bounds,manual[0].samples[i].bounds)),'two actors avoid FX overlap')
 const blocked=track()
 blocked[15].blocked=[{x:0,y:0,w:W,h:H}]
 expect(!plan('Above Head',scene,blocked).length,'one occluded frame suppresses whole cue')
 expect(!A.compile({...q,startFrame:36},scene,path,manual).length,'cooldown')
 expect(A.compile({...q,startFrame:64},scene,path,manual).length,'cooldown boundary')
 const cv=document.createElement('canvas');cv.width=W;cv.height=H
 const c=cv.getContext('2d')
 const snap=(p,f,layer)=>{c.clearRect(0,0,W,H);A.paint(c,p,f,layer);return cv.toDataURL()}
 const empty=snap([],0),back=plan('Behind Character')
 expect(snap(back,15)===empty&&snap(back,15,'behind')!==empty,'separate background pass')
 const ref=snap(manual,15)
 snap(manual,22);snap(manual,8)
 expect(ref!==empty&&ref===snap(manual,15)&&snap(manual,24)===empty,'seek and lifetime')
 const rows=[]
 for(let j=0;j<18;j++){
  const r=phase2.start(j)
  expect(r.panels[0].length===0&&r.panels[1].length===1&&r.panels[2].length===1,'ABCD '+j)
  rows.push(r)
 }
 return {checks,rows}
}
