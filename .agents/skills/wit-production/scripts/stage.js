async ({shot, images, width}) => {
  const canvas=document.createElement('canvas')
  canvas.width=width
  canvas.height=width*16/9
  const ctx=canvas.getContext('2d',{alpha:false})
  await F3Wardrobe.ready
  const pics={}
  for(const [key,url] of Object.entries(images)){
    const img=new Image()
    img.src=url
    await img.decode()
    pics[key]=img
  }
  const actors=shot.actors.map(a=>a.rig==='p9'?a:({...a,rig:F3Wardrobe.bind(...a.pair.split('/'))}))
  window.frameAt=f=>{
    const u=f/(shot.frames-1), smooth=u*u*(3-2*u)
    const interp=([a,b])=>a+(b-a)*smooth
    const [fx,fy]=shot.focus||[540,960],z=interp(shot.zoom||[1,1])
    ctx.setTransform(width/1080,0,0,width/1080,0,0)
    ctx.fillStyle='#111526'
    ctx.fillRect(0,0,1080,1920)
    ctx.translate(fx,fy);ctx.scale(z,z);ctx.translate(-fx,-fy)
    const cam=actors.find(a=>a.rig==='p9' && a.camera && a.camera!=='fixed')
    if(cam){
      const bob=cam.motion==="run"||cam.motion==="sprint"||cam.motion==="chase"?0:5*Math.sin(f*.86), k=cam.camera==='side'?1.14:1.05+(cam.camera==='front'?1-u:u)*.095
      ctx.translate(540-(cam.camera==='side'?120*(u-.5):0),860+bob);ctx.scale(k,k);ctx.translate(-540,-860)
    }
    const img=pics[shot.bg]
    ctx.drawImage(img,interp(shot.pan||[0,0]),0,img.width*1920/img.height,1920)
    for(const a of actors){
      if(a.rig==='p9'){
        const t=f/24, b=P9.camera(a,u)
        ctx.save();ctx.translate(b.x,b.y);ctx.scale(b.scale,b.scale)
        if(a.camera==='pov'){
          for(const s of [-1,1]){ctx.fillStyle='#191826';ctx.beginPath();ctx.ellipse(160*s,50+35*s*Math.sin(t*10),28,78,s*.4,0,7);ctx.fill()}
        }else P9.draw(ctx,a,t,u)
        ctx.restore();continue
      }
      const action=(a.rig.zombie?F3Rig.zombieActions:F3Rig.actions)[a.motion]
      if(!action)throw Error(a.motion)
      const travel=(a.cycles??(action.loop?shot.frames/24/action.seconds:1))*(action.loop?f/shot.frames:u)
      const phase=(a.phase||0)+travel
      const m=a.rig.sample(a.motion,action.loop?phase%1:Math.min(1,phase))
      const dx=a.dx===undefined?(a.flip?-1:1)*(m.cycleTravel||0)*a.scale*travel:a.dx*u
      a.rig.draw(ctx,m,a.face,{x:a.x+dx,y:a.y+(a.dy||0)*u,scale:a.scale,flip:!!a.flip,shadow:false})
    }
    if(shot.front)ctx.drawImage(pics[shot.front],0,0,1080,1920)
    return canvas.toDataURL('image/png').split(',')[1]
  }
}
