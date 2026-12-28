// One GPU sampler per verified page. All sub-rect transforms live on geometry.
globalThis.btsMaps=async (T,world,material,{records,pages,cutoff})=>{
  const textures=new Map(), paints=new Map(), groups=new Map(), bindings=new Set()
  await Promise.all(Object.entries(pages).map(async ([sha,data])=>{
    const a=Object.values(records).find(r=>r.sha256===sha)
    const img=new Image()
    img.src='data:image/png;base64,'+data
    await img.decode()
    if(img.width!==a.dimensions[0]||img.height!==a.dimensions[1]) throw Error('BTS size '+a.assetId)
    const tex=new T.Texture(img)
    tex.flipY=true
    tex.colorSpace=T.SRGBColorSpace
    tex.premultiplyAlpha=false
    ;[tex.wrapS,tex.wrapT]=[...a.wrap].map(w=>w==='R'?T.RepeatWrapping:T.ClampToEdgeWrapping)
    if(a.atlasRect) {
      tex.generateMipmaps=false
      tex.minFilter=tex.magFilter=T.LinearFilter
    }
    tex.needsUpdate=true
    textures.set(sha,tex)
  }))
  function bind(slot) {
    const [id,key,kit,part]=slot.split('/')
    const a=records[key]
    if(!part||a?.materialId!==id||!a.compatibleKitIds.includes(kit)) throw Error('BTS binding '+slot)
    bindings.add(slot)
    if(!paints.has(key)) {
      const blend=a.alphaMode==='straight'
      const m=material({map:textures.get(a.sha256),color:0xffffff,transparent:blend,
        opacity:a.opacity,depthWrite:!blend,alphaTest:a.alphaMode==='mask'?cutoff:0,
        side:T.DoubleSide})
      m.forceSinglePass=true
      m.name=key
      // Only the sky swatch on the far city card receives the E5 dusk gradient.
      if(key==='sukhumvit') {
        const fog=m.onBeforeCompile
        m.onBeforeCompile=shader=>{
          fog(shader)
          shader.fragmentShader=shader.fragmentShader.replace('#include <map_fragment>',`
            #include <map_fragment>
            float sky = 1.0-smoothstep(.01,.11,distance(diffuseColor.rgb,vec3(.604,.658,.672)));
            vec3 dusk = mix(vec3(1.,.375,.147),vec3(.136,.159,.386),smoothstep(.48,.97,vMapUv.y));
            diffuseColor.rgb=mix(diffuseColor.rgb,dusk,sky);
          `)
        }
      }
      paints.set(key,m)
    }
    return paints.get(key)
  }
  function uv(key,u,v) {
    const a=records[key]
    return [u,v].map((t,i)=>a.uvOffset[i]+a.uvScale[i]*(a.wrap[i]==='R'?t:Math.min(1,Math.max(0,t))))
  }
  // yz faces run U along +Z, xz along +X. Rotate for transverse fittings.
  // Clamp maps use a centred physical crop on narrow pieces. Larger fittings
  // preserve aspect by cropping the short axis. Repeat maps retain metre pitch.
  function face(slot,axis,x,y,z,w,h,parent=world,rotate=false,rect=null) {
    const mat=bind(slot), a=records[mat.name]
    const [tw,th]=a.physicalTileM
    const du=(rotate?h:w)/tw,dv=(rotate?w:h)/th
    const zoom=Math.max(1,du,dv)
    const span=(d,i)=>a.wrap[i]==='R'?d:d/zoom
    const su=span(du,0),sv=span(dv,1)
    const start=(size,i)=>a.wrap[i]==="R"?0:(1-size)/2
    const [u0,v0,us,vs]=rect||[start(su,0),start(sv,1),su,sv]
    const key=parent.uuid+mat.name
    const batch=groups.get(key)||{parent,mat,pos:[],uvs:[]}
    for(const [u,v] of [[0,0],[1,0],[1,1],[0,0],[1,1],[0,1]]) {
      const i=(u-.5)*w,j=(v-.5)*h
      batch.pos.push(...(axis==='yz'?[x,y+j,z+i]:axis==='xz'?[x+i,y,z+j]:[x+i,y+j,z]))
      batch.uvs.push(...uv(mat.name,u0+us*(rotate?v:u),v0+vs*(rotate?1-u:v)))
    }
    if(mat.transparent) emit(batch) // independent centre for back-to-front sorting
    else groups.set(key,batch)
  }
  function emit({parent,mat,pos,uvs}) {
    const g=new T.BufferGeometry()
    g.setAttribute('position',new T.Float32BufferAttribute(pos,3))
    g.setAttribute('uv',new T.Float32BufferAttribute(uvs,2))
    const mesh=new T.Mesh(g,mat)
    if(mat.name==='spill_mask') mesh.renderOrder=-2
    parent.add(mesh)
  }
  function finish() {
    groups.forEach(emit)
    const missing=Object.keys(records).filter(k=>!paints.has(k))
    if(missing.length) throw Error('Unbound maps '+missing)
    window.btsAudit={slots:[...bindings].sort(),pages:textures.size,assets:paints.size}
    return f=>{if(paints.has('spill_mask')) paints.get('spill_mask').opacity=records.spill_mask.opacity*f}
  }
  return {face,finish,bind,uv,spill:!!records.spill_mask}
}
