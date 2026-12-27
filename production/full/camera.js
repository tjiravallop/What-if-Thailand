// All translations in 1080 x 1920 screen pixels. The 260px margins belong to
// the original 1600px plate, not to the visible phone crop.
function composeCamera(camera,u,frame,scene) {
  const ease = t => camera.ease==='linear'?t:smoothstep(t)
  let a=camera,b=camera,t=ease(u)
  if(camera.keys){
    const keys=camera.keys
    const n=keys.findIndex(k=>k.at>=u)
    a=keys[Math.max(0,n-1)]; b=keys[n]
    t=a===b?0:ease((u-a.at)/(b.at-a.at))
  }
  const value=(name,def)=>lerp(a[name]??camera[name+'_from']??def,b[name]??camera[name+'_to']??def,t)
  let zoom=Math.max(1,value('zoom',1)),pan=clamp(value('pan',0),-1,1)
  let shake=camera.shake_px??(camera.kind==='handheld'?4:0)
  let x=value('x',0)+Math.sin(frame*2.7)*shake
  let y=value('y',0)+Math.cos(frame*3.1)*shake*.6
  if(!camera.keys && camera.kind==='reveal'){
    const progress=smoothstep(clamp((u-.12)/.74,0,1))
    pan=lerp(camera.pan_from??-1,camera.pan_to??1,progress)
  }
  if(camera.kind==='occlusion_cut'){
    // Pass an opaque foreground strip over the cut. The following shot can open on it.
    const phase=camera.edge==='in'?u:1-u
    const progress=smoothstep(clamp(phase/(camera.span||.15),0,1))
    var wipe=(camera.edge==='in'?-1:1)*progress*1220
  }
  if(camera.kind==='whip')pan=lerp(camera.pan_from,camera.pan_to,smoothstep(clamp((u-.34)/.32,0,1)))
  if(camera.kind==='handheld')zoom=Math.max(1.04,zoom)
  // Camera follows the actor's world-space path. Only crop within available overscan.
  if(camera.kind==='tracking' && camera.target){
    const dx=camera.target.x+camera.target.vx*frame/24-540
    pan=clamp(dx/Math.max(1,scene.travel[0]),-1,1)
    x=dx-pan*scene.travel[0]
  }
  const mx=540*(1-1/zoom),my=960*(1-1/zoom)
  return {pan,zoom,wipe,x:clamp(x,-mx,mx),y:clamp(y,-my,my)}
}
function drawPlate(ctx,img,layout,index,view) {
  if(!img)return
  const w=img.naturalWidth*1920/img.naturalHeight
  const d=clamp(view.pan*layout.travel[index],-(w-1080)/2,(w-1080)/2)
  ctx.drawImage(img,(1080-w)/2-d,0,w,1920)
}
