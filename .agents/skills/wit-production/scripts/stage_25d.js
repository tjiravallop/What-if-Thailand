// Dedicated offline worker. All world lengths are metres. Never load in stage.js.
async ({shot, series, width}) => {
  const T = THREE, stage = shot.stage, height = width * 16 / 9
  const canvas = document.createElement('canvas')
  const gl = canvas.getContext('webgl2', {antialias:true, preserveDrawingBuffer:true})
  if (!gl) throw Error('stage_25d needs WebGL2')
  const ext = gl.getExtension('WEBGL_debug_renderer_info')
  const backend = ext && gl.getParameter(ext.UNMASKED_RENDERER_WEBGL)
  if (!/swiftshader/i.test(backend)) throw Error('Expected SwiftShader, got ' + backend)
  const renderer = new T.WebGLRenderer({canvas, context:gl})
  renderer.setSize(width, height, false)
  renderer.outputColorSpace = T.SRGBColorSpace
  renderer.toneMapping = T.NoToneMapping
  renderer.toneMappingExposure = 1
  const world = new T.Scene(), camera = new T.PerspectiveCamera(40, 9/16, .05, 100)
  const fog = stage.fog, ink = stage.style.ink
  world.background = new T.Color(fog.color)
  world.fog = new T.Fog(fog.color, fog.near, fog.far)
  const preset = F3Scenes.resolveColorPreset(stage.colorPreset || series.colorPreset || 'street_rush_hour')
  const output = document.createElement('canvas')
  output.width = width
  output.height = height
  const ctx = output.getContext('2d', {alpha:false, willReadFrequently:true})
  await F3Wardrobe.ready

  // THREE.Fog defaults to smoothstep. Use the specified linear view-depth ramp.
  function linearFog(shader) {
    shader.fragmentShader = shader.fragmentShader.replace('#include <fog_fragment>',
      T.ShaderChunk.fog_fragment.replace(/smoothstep\( fogNear, fogFar, vFogDepth \)/g,
        'clamp((vFogDepth-fogNear)/(fogFar-fogNear),0.0,1.0)'))
  }
  function material(opts, lines=false) {
    const m = lines ? new T.LineBasicMaterial(opts) : new T.MeshBasicMaterial(opts)
    m.onBeforeCompile = linearFog
    return m
  }
  const edge = material({color:ink}, true), paints = new Map()
  const cube = new T.BoxGeometry(), edges = new T.EdgesGeometry(cube)
  function block(x,y,z,w,h,d,color, outline=true) {
    if (!paints.has(color)) paints.set(color, material({color, polygonOffset:true,polygonOffsetFactor:1,polygonOffsetUnits:1}))
    const mesh = new T.Mesh(cube, paints.get(color))
    mesh.scale.set(w,h,d)
    mesh.position.set(x,y,z)
    if (outline) mesh.add(new T.LineSegments(edges,edge))
    world.add(mesh)
    return mesh
  }
  function label(x,y,z,w,h,turn,text,sub,base,accent) {
    const panel = document.createElement('canvas')
    panel.width = 1024
    panel.height = Math.round(1024*h/w)
    const g = panel.getContext('2d'), H = panel.height
    g.fillStyle = base
    g.fillRect(0,0,1024,H)
    g.fillStyle = accent
    g.fillRect(0,0,12,H)
    g.fillRect(46,H*.43,114,34)
    g.fillRect(86,H*.43-40,34,114)
    g.fillStyle = '#f5faf0'
    g.font = 'bold ' + Math.floor(H*.39) + 'px "Noto Sans Thai",sans-serif'
    g.fillText(text,203,H*.54,790)
    g.fillStyle = accent
    g.font = 'bold ' + Math.floor(H*.21) + 'px sans-serif'
    g.fillText(sub,207,H*.85,770)
    const map = new T.CanvasTexture(panel)
    map.colorSpace = T.SRGBColorSpace
    const sign = new T.Mesh(new T.PlaneGeometry(w,h),material({map}))
    sign.position.set(x,y,z)
    sign.rotation.y = turn
    world.add(sign)
  }
  function corridor() {
    const petrol='#275667', aqua='#73bab6', linen='#e6eae0', tile='#b4caca'
    block(0,-.065,-6,6,.12,28,tile,false)
    block(0,3.66,-6,6,.12,28,'#91acb0',false)
    block(0,1.8,-20.05,6,3.6,.1,petrol)
    for(let i=-4;i<=4;i++) block(i*.64,-.003,-6,.008,.002,28,'#8caaae',false)
    for(let z=6;z>-20;z-=1.6) {
      block(0,-.003,z,6,.002,.01,'#8caaae',false)
      block(0,3.59,z,6,.02,.025,petrol,false)
      block(0,3.55,z-.7,1.32,.09,.47,petrol)
      block(0,3.5,z-.7,1.22,.02,.39,'#fff8d6')
      block(0,-.002,z-.7,1.15,.002,.35,'#ccded7',false)
    }
    for(const side of [-1,1]) {
      const x = d => d*side
      block(x(3.08),1.8,-6,.16,3.6,28,linen)
      block(x(2.99),.62,-6,.04,1.24,28,aqua)
      block(x(2.97),.09,-6,.07,.18,28,petrol)
      block(x(2.97),3.32,-6,.07,.55,28,'#60939c')
      block(x(1.38),-.002,-6,.085,.003,28,petrol,false)
      block(x(1.48),-.002,-6,.022,.003,28,'#efab55',false)
      block(x(1.68),3.59,-6,.04,.02,28,petrol,false)
      for(let j=0;j<6;j++) {
        const z=3-j*4
        block(x(2.93),1.27,z,.14,2.54,1.68,petrol)
        for(const dir of [-1,1]) {
          block(x(2.83),1.22,z+dir*.39,.07,2.44,.77,'#5b939a')
          block(x(2.78),1.73,z+dir*.39,.04,.85,.46,'#bce2e2')
          block(x(2.74),1.06,z+dir*.12,.04,.35,.045,linen)
        }
        block(x(2.91),.96,z-2,.15,.11,2.3,'#eca55e')
        block(x(2.97),1.97,z-2,.08,1.06,1.7,petrol)
        for(let k=-1;k<=1;k++) block(x(2.92),1.97,z-2+k*.53,.035,.95,.5,'#c4e2dc')
        label(x(2.93),2.79,z,1.5,.34,-side*Math.PI/2,'ห้องตรวจ  '+(201+j),'EXAMINATION',petrol,'#ffce75')
      }
    }
    // Waiting chairs, directional signage and isolated amber emergency stripe.
    for(const z of [-1.75,-1.14,-.53]) {
      block(-2.43,.21,z,.15,.42,.12,petrol)
      block(-2.43,.46,z,.56,.09,.55,'#ec9950')
      block(-2.68,.72,z,.09,.52,.55,'#ffb65b')
    }
    for(const z of [-3.4,-11.4]) {
      for(const s of [-1,1]) block(s*.94,3.36,z,.03,.48,.03,ink)
      block(0,2.95,z,2.63,.61,.09,ink)
      label(0,2.95,z+.05,2.58,.565,0,'ห้องฉุกเฉิน     ↑','EMERGENCY   /   ER     02','#143a50','#ffbf60')
    }
  }
  const bts=stage.preset.startsWith('bts_')
  const art=bts&&stage.materials?await btsMaps(T,world,material,window.btsBundle):null
  const animate=bts?buildBtsStage({T,world,material,stage,library:window.btsLibrary,art}):null
  if(!bts) corridor()
  const options=bts && stage.visual
  if(options?.glb) {
    const {at,yaw}=options.glb
    const prop=OneSceneGLB.parseGLB(T,window.kettleData,{
      name:'thai_kettle',ink:false,normalizeHeightM:.26,colorOverride:'#c8d0d6',
      anchors:{spoutTip:[-.163,.169,0]}
    })
    prop.group.traverse(o=>{
      if(!o.isMesh) return
      const color=o.material.color
      o.material.dispose()
      o.material=material({color})
    })
    prop.group.position.set(...at)
    prop.group.rotation.y=T.MathUtils.degToRad(yaw)
    world.add(prop.group)
    prop.group.updateMatrixWorld(true)
    window.kettleProbe=prop
  }

  const W=1024, X=512, density=2.65
  const vec = (a,b,c) => new T.Vector3(a,b,c)
  function viewOf(yaw,dx,dz) {
    if (Math.hypot(dx,dz)<1e-6) throw Error('Undefined standee bearing')
    const bearing = Math.atan2(dx,dz)*180/Math.PI
    return 45*(Math.floor((yaw-bearing+742.5)/45)%8)
  }
  function angles(m) {
    const out={lean:m.lean||0, tilt:m.tilt||0}
    const angle=(a,b)=>Math.atan2(b.x-a.x,b.y-a.y)
    m.leg.forEach((l,i)=>{
      out['l'+i]=angle(l.hip,l.knee)
      out['k'+i]=angle(l.knee,l.ankle)-out['l'+i]
    })
    m.arm.forEach((a,i)=>{
      out['a'+i]=angle(a.shoulder,a.elbow)
      out['e'+i]=angle(a.elbow,a.wrist)-out['a'+i]
    })
    return out
  }
  // Preserve RGB in transparent texels. A round trip through putImageData would
  // premultiply back to zero, so upload straight ImageData to the CanvasTexture.
  function bleed(image) {
    const d=image.data
    let top=W,bottom=-1
    for(let i=3;i<d.length;i+=4) {
      if(!d[i]) continue
      const y=(i/4/W)|0
      if(y<top) top=y
      if(y>bottom) bottom=y
      if(d[i]<32) continue
      for(const j of [i-4,i+4,i-4*W,i+4*W]) {
        if(d[j]===0) {
          d[j-3]=d[i-3]; d[j-2]=d[i-2]; d[j-1]=d[i-1]
        }
      }
    }
    if(top<=0 || bottom>=W-1 || top>bottom) throw Error('P9 texture bounds')
    return {top,bottom}
  }
  // Project a world sole onto the vertical billboard along the actual eye ray.
  // Both the shadow and the shoe then land on the same pixel, even on a dolly.
  function gaitPose(attrs, state, view, f, eye, scale) {
    const a={...attrs,angle:view,cycles:0,phase:state.phase}
    const gait=P9.pose(a,0,0)
    const m=gait.m, k=state.rest
    if(k>0) {
      const idle=P9.pose({...a,motion:'idle',cycles:undefined,phase:0},f/24,0).m
      const mix=(o,b,keys)=>{
        for(const key of keys) o[key]+=(b[key]-o[key])*k
      }
      mix(m,idle,['lean','tilt'])
      for(const key of ['hip','neck','ear']) mix(m[key],idle[key],['x','y'])
      for(const [group,keys] of [['arm',['shoulder','elbow','wrist']],['leg',['hip','knee','ankle']]]) {
        m[group].forEach((limb,i)=>{
          for(const key of keys) mix(limb[key],idle[group][i][key],['x','y'])
        })
      }
    }
    const p=F3Motion.project(view,k===1?'idleBreath':gait.key,state.phase,gait.rig,m,{elevation:0})
    const [x,,z]=state.at, dx=eye[0]-x, dz=eye[2]-z, d=Math.hypot(dx,dz)
    p.legs.forEach((leg,i)=>{
      const foot=state.feet[i], [sx,sy,sz]=foot.at
      const across=((sx-x)*dz-(sz-z)*dx)/d
      const depth=((sx-x)*dx+(sz-z)*dz)/d
      // Very near POV cuts can place a shoe behind the lens. Limit the
      // correction there to keep the offscreen leg inside the texture.
      const ratio=d/Math.max(d-depth,d*.5)
      const tx=across*ratio/scale
      const ty=((eye[1]-sy)*ratio-eye[1])/scale-10.7*p.limbWidth
      const clamp=(n,r)=>Math.max(-r,Math.min(r,n))
      const deltaX=clamp(tx-leg.foot[0],46)
      const deltaY=clamp(Math.min(ty,54)-leg.foot[1],66)
      leg.foot[0]+=deltaX
      leg.foot[1]+=deltaY
      leg.knee[0]+=deltaX*.48
      leg.knee[1]+=deltaY*.48
      if(foot.planted) m.leg[i].angle=0
    })
    return p
  }
  function bindStandee(actor,frames) {
    const Y=actor.waypoints?816:920
    const src=document.createElement('canvas')
    src.width=src.height=W
    const g=src.getContext('2d',{alpha:true,willReadFrequently:true})
    const texture=new T.CanvasTexture(src)
    texture.colorSpace=T.SRGBColorSpace
    texture.generateMipmaps=false
    texture.minFilter=T.LinearFilter
    texture.premultiplyAlpha=false
    const stand=new T.Mesh(new T.PlaneGeometry(1,1),material({
      map:texture,transparent:true,alphaTest:.001,depthTest:true,depthWrite:false
    }))
    if(options?.cutout) {
      stand.material.alphaTest=.42
      stand.material.depthWrite=true
      stand.customDepthMaterial=new T.MeshDepthMaterial({
        depthPacking:T.RGBADepthPacking,map:texture,alphaTest:.42
      })
      stand.castShadow=true
    }
    world.add(stand)
    const shadows=[0,1].map(()=>{
      const e=new T.Mesh(new T.CircleGeometry(1,32),material({
        color:ink,transparent:true,opacity:art ? .60 : .38,depthWrite:false,polygonOffset:true,
        polygonOffsetFactor:-2,polygonOffsetUnits:-2
      }))
      e.rotation.x=-Math.PI/2
      e.renderOrder=-1
      world.add(e)
      return e
    })
    const attrs={...actor,phase:actor.phase0||0,turn:0}
    function paint(a,t,u,pose) {
      g.setTransform(1,0,0,1,0,0)
      g.clearRect(0,0,W,W)
      g.setTransform(density,0,0,density,X,Y)
      g.lineJoin=g.lineCap='round'
      if(pose) P9.drawPart(g,a,pose,'motion')
      else P9.draw(g,a,t,u)
      const image=g.getImageData(0,0,W,W)
      const bounds=bleed(image)
      texture.image=image
      texture.needsUpdate=true
      return bounds
    }
    const ref=paint({...attrs,motion:'idle',angle:0,phase:0},0,0)
    const metresPerPx=actor.height/(ref.bottom-ref.top+1)
    const scale=metresPerPx*density
    stand.scale.setScalar(metresPerPx*W)
    const path={...actor,motion:actor.waypoints?actor.motion:'idle'}
    if(actor.waypoints && !actor.strideM) {
      const rig=F3Wardrobe.bind(...actor.pair.split('/'))
      path.strideM=F3WorldMotion.strideFromRig(rig,actor.motion,scale*.5)
    }
    function poseAt(f,angle) {
      return P9.pose({...attrs,angle},f/24,f/(frames-1))
    }
    const planted=l=>Math.max(l.heel.y,l.toe.y)>-6
    function capture(f,eye,state,hidden) {
      stand.visible=!hidden
      if(hidden) {
        shadows.forEach(e=>e.visible=false)
        return {heads:[],poses:[],contacts:state.contacts}
      }
      const [x,,z]=state.at
      const dx=eye[0]-x,dz=eye[2]-z
      const view=viewOf(state.yaw,dx,dz)
      const moving=!!actor.waypoints
      const pose=moving?gaitPose(attrs,state,view,f,eye,scale):poseAt(f,view)
      const bounds=paint({...attrs,angle:view},f/24,f/(frames-1),moving?pose:null)
      const floor=pose.m.leg.some(planted)
      const anchor=!moving&&floor?bounds.bottom+1:Y
      stand.rotation.y=Math.atan2(dx,dz)
      stand.position.set(x,0,z)
      if(moving) {
        // A near foot projects below the root on a flat billboard. Shift the
        // plane along eye rays so the floor depth test cannot cut off toes.
        // Uniform scaling about the eye preserves every projected pixel.
        const below=Math.max(0,bounds.bottom+1-anchor)*metresPerPx
        const factor=eye[1]/(eye[1]+below)
        stand.position.lerp(vec(...eye),1-factor)
        stand.scale.setScalar(metresPerPx*W*factor)
      }
      const vertices=stand.geometry.attributes.position
      for(let i=0;i<4;i++) vertices.setY(i,anchor/W-(i>=2?1:0))
      vertices.needsUpdate=true
      stand.geometry.computeBoundingSphere()
      stand.updateMatrixWorld()
      const right=vec(Math.cos(stand.rotation.y),0,-Math.sin(stand.rotation.y))
      pose.legs.forEach((l,i)=>{
        const e=shadows[i]
        e.visible=moving?state.feet[i].planted:planted(pose.m.leg[i])
        if(!e.visible) return
        e.scale.set(art ? .155 : .12,art ? .08 : .065,1)
        e.rotation.order='YXZ'
        e.rotation.y=stand.rotation.y
        if(options?.footShadow) {
          // Project a shoe-sized ellipse along the actor's heading, at the solved contact.
          e.scale.set(.067,.137,1)
          e.rotation.y=T.MathUtils.degToRad(state.yaw)
          e.material.opacity=moving?.42:.36
        }
        if(moving) {
          e.position.set(...state.feet[i].at)
          return
        }
        // The painted far shoe can sit higher than its near counterpart. Cast
        // a ray through its visible sole rather than dropping both at the pivot.
        const centre=Math.round(X+l.foot[0]*density)
        const rgba=texture.image.data
        let sole=anchor-1
        while(sole>anchor-100 && rgba[4*(sole*W+centre)+3]<128) sole--
        const rise=sole>anchor-100 ? (anchor-1-sole)*metresPerPx : 0
        const point=vec(x,rise,z).addScaledVector(right,l.foot[0]*scale)
        if(eye[1]<=rise) throw Error('Camera below support point')
        e.position.copy(point).lerp(vec(...eye),-rise/(eye[1]-rise))
        e.position.y=0
      })
      const contacts=moving?state.contacts:[]
      if(!moving && floor && ['walk','run','sprint','chase'].includes(actor.motion)) {
        const prev=f?poseAt(f-1,view):null
        pose.m.leg.forEach((l,i)=>{
          if(planted(l)&&(!prev||!planted(prev.m.leg[i]))) contacts.push({frame:f,actor:actor.id,fx:'step'})
        })
      }
      const [cx,cy]=pose.face, hs=pose.m.headScale||1
      function project(i,j) {
        const p=vec(x,(anchor-Y)*metresPerPx-j*scale,z).addScaledVector(right,i*scale).project(camera)
        return [Math.round(540*(1+p.x)),Math.round(960*(1-p.y))]
      }
      const centre=project(cx,cy-8*hs)
      const corners=[-1,1].flatMap(s=>[-1,1].map(t=>project(cx+s*26*hs,cy-8*hs+t*30*hs)))
      const xs=corners.map(p=>p[0]),ys=corners.map(p=>p[1])
      const common={actor:actor.id,layer:'hero',sil:false,cx:centre[0],cy:centre[1]}
      const head={...common,x0:Math.min(...xs),x1:Math.max(...xs),y0:Math.min(...ys),y1:Math.max(...ys)}
      globalThis.inspectStage?.({f,head,pose,x,z,right,scale,ground:(anchor-Y)*metresPerPx})
      return {texture,anchorPx:[X,anchor],metresPerPx,view,heads:[head],
        poses:[{...common,angles:angles(pose.m)}],contacts}
    }
    return {path,capture,dispose(){stand.customDepthMaterial?.dispose();texture.dispose()}}
  }
  const actors=shot.actors.map(a=>bindStandee(a,shot.frames))
  const sample=F3WorldMotion.compile({frames:shot.frames,actors:actors.map(a=>a.path)})
  const states=Array.from({length:shot.frames},(_,f)=>
    sample(f).map((a,i)=>({...a,height:shot.actors[i].height})))
  const plan=Array.isArray(stage.camera)?null:
    F3CameraMotion.compile({frames:shot.frames,camera:stage.camera},f=>states[f])
  function cameraAt(f) {
    if(plan) {
      const {key,effects,hideActor}=plan(f)
      camera.position.set(...key.eye)
      camera.fov=key.fovY
      camera.lookAt(...key.target)
      // Rotate in 3D before rasterisation: no cropped corners or second zoom.
      camera.rotateZ(effects.rollDeg*Math.PI/180)
      camera.updateProjectionMatrix()
      camera.updateMatrixWorld()
      return {eye:key.eye,hideActor}
    }
    const keys=stage.camera
    let i=1
    while(keys[i].f<f) i++
    const a=keys[i-1],b=keys[i],v=(f-a.f)/(b.f-a.f)
    const k=a.ease==='linear'?v:v*v*(3-2*v)
    const interp=name=>vec(...a[name]).lerp(vec(...b[name]),k)
    const eye=interp('eye'),target=interp('target'),t=f/24
    const strength={steady:0,fps:.024,'3ps':.012}[stage.shake||'steady']
    eye.x+=strength*Math.sin(t*7)
    eye.y+=strength*Math.sin(t*11)
    target.x+=strength*.4*Math.sin(t*5)
    if(eye.y<=0||Math.hypot(eye.x-target.x,eye.z-target.z)<1e-6) throw Error('Degenerate camera at '+f)
    camera.fov=a.fovY+(b.fovY-a.fovY)*k
    camera.position.copy(eye)
    camera.lookAt(target)
    camera.updateProjectionMatrix()
    camera.updateMatrixWorld()
    return {eye:eye.toArray()}
  }
  let priorEye
  const priorView=new Map()
  for(let f=0;f<shot.frames;f++) {
    const {eye,hideActor}=cameraAt(f)
    if(bts) F3BtsLayout.check(shot,states,f,eye,priorEye,hideActor)
    priorEye=eye
    for(const a of states[f]) if(a.id!==hideActor) {
      const v=viewOf(a.yaw,eye[0]-a.at[0],eye[2]-a.at[2])
      const change=Math.abs(v-(priorView.get(a.id)??v))
      if(bts && Math.min(change,360-change)>45) throw Error(shot.id+' P9 view jump '+a.id+' f'+f)
      priorView.set(a.id,v)
    }
  }
  window.frameAt=f=>{
    const {eye,hideActor}=cameraAt(f)
    animate?.(f)
    const samples=actors.map((a,i)=>a.capture(f,eye,states[f][i],a.path.id===hideActor))
    renderer.render(world,camera)
    if(bts) window.btsDrawCalls=renderer.info.render.calls
    if(gl.isContextLost()||gl.getError()!==gl.NO_ERROR) throw Error('WebGL failed at frame '+f)
    ctx.drawImage(canvas,0,0)
    F3Scenes.applyColorPreset(ctx,preset,width,height)
    if(options?.post) {
      const shade=ctx.createRadialGradient(width/2,height/2,width*.42,width/2,height/2,height*.6)
      shade.addColorStop(0,'rgba(0,0,0,0)')
      shade.addColorStop(1,'rgba(0,0,0,.14)')
      ctx.fillStyle=shade
      ctx.fillRect(0,0,width,height)
    }
    window.inspectBts?.({world,camera,backend,f})
    return {png:output.toDataURL('image/png').split(',')[1],contacts:samples.flatMap(a=>a.contacts),
      qa:{heads:samples.flatMap(a=>a.heads),poses:samples.flatMap(a=>a.poses)}}
  }
  window.addEventListener('pagehide',()=>{
    actors.forEach(a=>a.dispose())
    world.traverse(o=>{o.geometry?.dispose();o.material?.map?.dispose();o.material?.dispose()})
    renderer.dispose()
  },{once:true})
}
