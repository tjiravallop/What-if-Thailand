// R02 compositing order. All plates are registered at 1:1 in the main camera.
async function pilotStage({stacks,assets}) {
  const width=1080,height=1920
  const surface=()=>{
    const c=document.createElement('canvas')
    c.width=width; c.height=height
    return c.getContext('2d',{willReadFrequently:true})
  }
  const output=surface(),layer=surface(),mask=surface()
  const sample=pilotMotion(F3Wardrobe,stacks), images={}
  await Promise.all([F3Wardrobe.ready,...Object.entries(assets).map(async ([id,data])=>{
    const im=new Image()
    im.src='data:image/png;base64,'+data
    await im.decode()
    images[id]=im
  })])
  // First opaque row at each x. Follow the eye, holding the lower edge of the
  // shoulder at the bottom so no gaps open when the head moves.
  const contour={}
  for(const id of ['1/foreground_shoulder','pov']) {
    if(!images[id])continue
    mask.clearRect(0,0,width,height)
    mask.drawImage(images[id],0,0)
    const a=mask.getImageData(0,0,width,height).data
    contour[id]=Array.from({length:width},(_,x)=>{
      let y=0
      while(y<height && a[(y*width+x)*4+3]<128)y++
      return y
    })
  }
  const pixel=(g,[x,y])=>g.getImageData(Math.round(x),Math.round(y),1,1).data[3]
  const alpha=(x,y,w,h)=>layer.getImageData(x,y,w,h).data
  function overlap(a,b) {
    let n=0
    for(let i=3;i<a.length;i+=4)if(a[i]>127 && b[i]>127)n++
    return n
  }
  return function draw({frame,pov=false,preview=false}) {
    const {actors,props,stack,shot,qc}=sample(frame)
    const contact=shot===1, after=shot===2
    if(pov && !contact)throw Error('POV is only registered for SC06_SH01')
    const lens=p=>pov?[1.15*p[0]-48,1.15*p[1]-96]:p
    const mouth=contact&&lens(qc.mouth), eye=contact&&lens(qc.eye)
    let arm,bag,zombie,legs
    output.clearRect(0,0,width,height)
    for(const id of stack.layers) {
      if(pov && id.startsWith('FAH'))continue
      const [name,pass='all']=id.split('_')
      const actor=actors[name], p=props[id]
      const key=pov && id==='foreground_shoulder'?'pov':shot+'/'+id
      layer.clearRect(0,0,width,height)
      layer.save()
      if(pov) {
        const delta=({far:-54,mid:-38,pole:-106,rail:-106,foreground_shoulder:-42})[id]??0
        layer.translate(delta-48,-96)
        layer.scale(1.15,1.15)
      }
      if(actor && !p) {
        const {rig,m,expression,c}=actor
        rig.draw(layer,m,expression,{x:c.x,y:c.y,scale:c.scale,flip:c.flip,layer:pass,shadow:false})
      } else {
        if(p) {
          layer.translate(...p.to); layer.rotate(p.r); layer.translate(-p.from[0],-p.from[1])
          layer.globalAlpha=p.opacity
        }
        if(id==='foreground_shoulder') {
          const x=pov?qc.eye[0]+42/1.15:qc.eye[0]
          const top=contour[key][Math.round(x)]
          const scale=(height-qc.eye[1]-(pov?20:34))/(height-top)
          layer.translate(0,height*(1-scale)); layer.scale(1,scale)
          qc.shoulderScale=scale
        }
        layer.drawImage(images[key],0,0)
      }
      layer.restore()
      // Test visible matte intersections after all transforms, before source-over.
      if(shot===0) {
        if(id==='G03')legs=alpha(0,1540,780,380)
        if(id==='G01_back')qc.legOverlap=overlap(legs,alpha(0,1540,780,380))
        if(id==='Z01_back')zombie=alpha(370,880,710,540)
        if(id==='Z01_front') {
          const near=alpha(370,880,710,540)
          for(let i=3;i<near.length;i+=4)zombie[i]=Math.max(zombie[i],near[i])
        }
        if(id==='G01_front')qc.support=overlap(zombie,alpha(370,880,710,540))
      }
      if(contact) {
        if(id==='G01_front') {
          arm=alpha(100,770,850,650)
          qc.jawOnSleeve=pixel(layer,mouth)
        }
        if(id==='Z01_grip')qc.grip=overlap(arm,alpha(100,770,850,650))
        if(id==='foreground_shoulder') {
          qc.cover=pixel(layer,mouth)
          qc.eyeCover=pixel(layer,eye)
        }
        if(id==='Z01_back')qc.eyeOnHead=pixel(layer,eye)
        if(['pole','rail','Z01_grip','Z01_front'].includes(id))
          qc.eyeOther=Math.max(qc.eyeOther||0,pixel(layer,eye))
      }
      if(after) {
        if(id==='DAN_bag')bag=alpha(120,970,430,440)
        if(id==='TON')qc.bag=overlap(bag,alpha(120,970,430,440))
        if(id==='G01_front')arm=alpha(480,870,600,560)
        if(id==='G01_right_grip')qc.clasp=overlap(arm,alpha(480,870,600,560))
      }
      output.drawImage(layer.canvas,0,0)
    }
    const data=preview?output.canvas.toDataURL('image/jpeg',.92):output.canvas.toDataURL()
    return {qc,data:data.split(',')[1]}
  }
}
