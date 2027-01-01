// Screen-space readcheck adapted from Explainer Video 204b6be (MIT, see LICENSE).
// Works on Canvas coordinates without loading another copy of Three.js.
globalThis.WitReadcheck = (() => {
  const area = b => Math.max(0,b.x1-b.x0)*Math.max(0,b.y1-b.y0)
  const clip = (a,b) => ({
    x0:Math.max(a.x0,b.x0),y0:Math.max(a.y0,b.y0),
    x1:Math.min(a.x1,b.x1),y1:Math.min(a.y1,b.y1)
  })
  function transform(m,box){
    const xs=[],ys=[]
    for(const x of [box.x0,box.x1])for(const y of [box.y0,box.y1]){
      xs.push(m.a*x+m.c*y+m.e)
      ys.push(m.b*x+m.d*y+m.f)
    }
    return {x0:Math.min(...xs),x1:Math.max(...xs),y0:Math.min(...ys),y1:Math.max(...ys)}
  }
  function inspect(texts,obstacles,width,height){
    const issues=[]
    const pad=14*width/1080
    const frame={x0:0,y0:0,x1:width,y1:height}
    const visible=texts.filter(t=>t.alpha>=.45 && area(clip(t,frame))>0)
    for(const [i,a] of visible.entries()){
      if(a.x0<pad||a.y0<pad||a.x1>width-pad||a.y1>height-pad)
        issues.push(['edge',a.text])
      if(a.alpha<.55)continue
      for(const b of visible.slice(i+1)){
        if(b.alpha<.55||a.role==='stamp'||b.role==='stamp')continue
        if(area(clip(a,b))>.32*Math.min(area(a),area(b)))issues.push(['collision',a.text+' / '+b.text])
      }
      for(const b of obstacles){
        if(b.avoid===false||b.alpha<.25)continue
        if(area(clip(a,b))>.25*area(a))issues.push(['obstacle',a.text+' / '+b.label])
      }
    }
    return {issues,visible:visible.length}
  }
  function collect(){
    const texts=[], obstacles=[]
    let screen=null
    return {
      texts,obstacles,
      phone(m){screen=m.translate(-132,-250).scale(264/560,495/1050)},
      text(c,str,x,y){
        const t=c.measureText(str)
        let box=transform(c.getTransform(),{x0:x-t.actualBoundingBoxLeft,x1:x+t.actualBoundingBoxRight,
          y0:y-t.actualBoundingBoxAscent,y1:y+t.actualBoundingBoxDescent})
        if(screen){
          const crop=clip(box,{x0:0,y0:0,x1:560,y1:1050})
          if(!area(crop))return
          box=transform(screen,crop)
        }
        if(area(box))texts.push({...box,text:str,alpha:c.globalAlpha})
      },
      thumb(m){
        // Central strip inside the rounded thumb, split to avoid a large diagonal AABB.
        for(let y=-8;y<272;y+=20)
          obstacles.push({...transform(m,{x0:-21,x1:24,y0:y,y1:y+20}),label:'thumb'})
      }
    }
  }
  return {inspect,collect,transform}
})()
