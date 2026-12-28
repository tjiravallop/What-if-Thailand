// Reuse the Stage material, linear fog and shared world. No external maps.
globalThis.buildBtsStage=({T,world,material,stage,library,art})=>{
  const face=art?.face
  const {bays,seats,panels}=F3BtsLayout
  const paints=new Map(), batches=new Map(), strokes=[], leaves=new Map()
  function paint(id,tone) {
    const key=id+tone
    if(!paints.has(key)) {
      const spec=library.materials[id], glass=spec?.mode==='blend'
      const m=material({color:id==='ink'?library.ink:spec.stops[tone],
        transparent:glass,opacity:glass?library.glassAlpha:1,depthWrite:!glass})
      m.name=key
      paints.set(key,m)
    }
    return paints.get(key)
  }
  const cube=new T.BoxGeometry(), rim=new T.EdgesGeometry(cube).attributes.position
  const tube=new T.CylinderGeometry(.5,.5,1,10)
  const rail=art?tube.clone():null
  if(art) {
    const a=rail.attributes.uv
    for(let i=0;i<a.count;i++) a.setXY(i,...art.uv('tube',a.getX(i),a.getY(i)))
  }
  const hoop=new T.TorusGeometry(.061,.011,6,16)
  if(art) {
    const a=hoop.attributes.uv
    for(let i=0;i<a.count;i++) a.setXY(i,a.getY(i),a.getX(i)*2*Math.PI*.061/.1)
  }
  function part(g,id,tone,x,y,z,w,h,d,rx=0,rz=0,edge=false,parent=null) {
    let mat=paint(id,tone)
    if(art&&g===tube) {
      mat=art.bind('metal/tube/rail/shaft')
      g=rail
    }
    if(art&&g===hoop) mat=art.bind('grip/grip_ribs/grip/handle')
    const o=new T.Object3D()
    o.position.set(x,y,z)
    o.rotation.set(rx,g===hoop?Math.PI/2:0,rz)
    o.scale.set(w,h,d)
    o.updateMatrix()
    if(parent||mat.transparent) {
      const mesh=new T.Mesh(g,mat)
      mesh.applyMatrix4(o.matrix)
      ;(parent||world).add(mesh)
    } else {
      const key=g.uuid+mat.name
      if(!batches.has(key)) batches.set(key,{g,mat,list:[]})
      batches.get(key).list.push(o.matrix)
    }
    if(edge) for(let i=0;i<rim.count;i++) {
      const p=new T.Vector3().fromBufferAttribute(rim,i).applyMatrix4(o.matrix)
      strokes.push(p.x,p.y,p.z)
    }
  }
  const box=(id,t,x,y,z,w,h,d,edge=false)=>part(cube,id,t,x,y,z,w,h,d,0,0,edge)
  function bar(x,y,z,h,diam=.04,axis='y') {
    part(tube,'metal',1,x,y,z,diam,h,diam,axis==='z'?Math.PI/2:0,axis==='x'?Math.PI/2:0)
  }
  face?.('floor/rubber/rubber/aisle','xz',0,.0002,0,2.8,14.4)
  face?.('concrete/paving/deck/platform','xz',3.88,.0002,0,4.8,14.4)
  if(art?.spill) face('fx/spill_mask/spill/threshold','xz',.77,.005,0,1.2,1.5,world,true)
  if(art) for(let j=-11;j<=11;j++) {
    const z=.6*j
    face(j%6===0?'panel/hatch/ceiling/access':'panel/ivory/ceiling/liner','xz',0,2.319,z,.598,.598)
    for(const side of [-1,1]) {
      face('panel/ivory/ceiling/cove','xz',side*1.095,2.282,z,.57,.598)
      face('panel/vent/ceiling/air','xz',side*1.095,2.28,z,.32,.48,world,true)
    }
  }
  // Rubber floor with graphic shadows, warm diffusers and inset ceiling.
  box('floor',1,0,-.06,0,2.8,.12,14.4)
  box('panel',2,0,2.37,0,2.8,.1,14.4)
  box('floor',2,0,-.25,0,2.8,.3,14.4)
  for(const side of [-1,1]) {
    box('metal',2,side*.89,.001,0,.02,.002,14.4)
    box('metal',1,side*.86,.001,0,.012,.002,14.4)
    for(const z of bays) {
      if(side>0) box('metal',2,0,2.31,z-2.39,2.79,.017,.018)
      box('metal',2,side*1.28,2.02,z,.036,.045,1.72,true)
      box('grip',1,side*1.28,2.005,z,.04,.013,1.70)
    }
    box('floor',2,side*1.22,.001,0,.36,.002,14.4)
    box('metal',1,side*.51,2.308,0,.03,.02,14.4,true)
    box('panel',1,side*1.095,2.301,0,.57,.035,14.4)
    bar(side*.62,2.08,0,14.4,.038,'z')
    for(const z of seats) {
      const x=side*1.145
      box('ink',0,x,.003,z,.62,.005,1.95)
      box('metal',2,x,.195,z,.43,.38,1.84,true)
      for(const dz of [-.69,-.23,.23,.69]) {
        const v=z+dz
        face?.('seat/cushion/bench/base','xz',x,.4505,v,.44,.46,world,true)
        face?.('seat/cushion/bench/back','yz',side*1.296,.66,v,.45,.44)
        box('seat',2,x,.39,v,.49,.09,.46,true)
        box('seat',1,x,.424,v,.49,.052,.452,true)
        if(!art) box('seat',0,x-side*.17,.452,v,.12,.006,.433)
        box('seat',1,side*1.34,.66,v,.086,.44,.45,true)
        box('seat',0,side*1.294,.845,v,.012,.045,.425)
        box('metal',2,side*.62,1.984,v,.026,.184,.043)
        box('grip',1,side*.62,2.08,v,.057,.055,.064,true)
        part(hoop,'grip',0,side*.62,1.812,v,1.25,1,1)
      }
      for(const end of [-1,1]) {
        const v=z+end
        bar(side*.83,1.16,v,2.32)
        bar(side*.725,2.08,v,.21,.034,'x')
        for(const h of [.04,2.28]) bar(side*.83,h,v,.08,.069)
        box('metal',0,side*.83,.99,v+.019,.012,1.8,.004)
        box('panel',1,side*1.154,.43,v,.44,.78,.045,true)
      }
      // Recessed windows. The shell stops at the frame, leaving actual apertures.
      box('panel',0,side*1.43,.52,z,.06,1.04,1.8)
      box('panel',0,side*1.43,2.11,z,.06,.42,1.8)
      for(const end of [-1,1]) {
        box('metal',2,side*1.43,1.47,z+end*.875,.085,.9,.05,true)
        box('metal',2,side*1.43,1.47+end*.43,z,.09,.045,1.76,true)
      }
      if(art) {
        face('glass/pane/window/fixed','yz',side*1.43,1.47,z,1.70,.82)
        for(const e of [-1,1]) {
          face('metal/seal/window/vertical','yz',side*1.386,1.47,z+e*.875,.05,.9)
          face('metal/seal/window/horizontal','yz',side*1.384,1.47+e*.43,z,1.76,.045,world,true)
        }
        for(const dz of [-.6,0,.6]) {
          face('panel/ivory/shell/frieze','yz',side*1.399,2.11,z+dz,.6,.42)
          face('panel/ivory/shell/kick','yz',side*1.399,.52,z+dz,.6,1.04)
        }
      } else
        box('glass',0,side*1.43,1.47,z,.008,.82,1.70)
    }
  }
  function door(d,x,z,mobile) {
    const group=new T.Group()
    group.position.set(x,0,z+d.z)
    world.add(group)
    if(mobile) leaves.set(d.id,group)
    const train=d.h>2, t=d.thickness
    const leaf=(id,c,y,v,h,w,depth=t)=>part(cube,id,c,0,y,v,depth,h,w,0,0,false,group)
    if(train) {
      leaf('panel',1,.515,0,1.03,.75)
      leaf('panel',1,1.95,0,.20,.75)
      for(const s of [-1,1]) {
        leaf('panel',1,1.44,s*.305,.82,.14)
        leaf('ink',0,1.44,s*.244,.82,.018,t+.003)
        leaf('ink',0,1.44+s*.416,0,.016,.5,t+.003)
      }
      if(art) {
        const side=Math.sign(x)
        face('glass/pane/slider/window','yz',0,1.44,0,.47,.82,group)
        for(const [y,v,h,w] of [[.515,0,1.03,.75],[1.95,0,.20,.75],[1.44,.305,.82,.14],[1.44,-.305,.82,.14]]) {
          face('panel/ivory/slider/inside','yz',-side*(t/2+.0004),y,v,w,h,group)
          face('panel/body/slider/outside','yz',side*(t/2+.0004),y,v,w,h,group,false,
            [.5+(v-w/2)/.75,(y-h/2)/2.05,w/.75,h/2.05])
        }
        for(const e of [-1,1]) {
          face('metal/seal/slider/meeting','yz',e*(t/2+.003),1.025,-d.side*.36,.03,2.05,group)
        }
      } else leaf('glass',0,1.44,0,.82,.47,.007)
      leaf('metal',2,.08,0,.12,.75,t+.003)
      leaf('metal',0,.99,0,.018,.68,t+.003)
    } else {
      if(art) {
        face('glass/pane/barrier/leaf','yz',0,.77,0,.714,1.2,group)
        for(const e of [-1,1]) face('metal/post/barrier/top','yz',e*(t/2+.0005),1.39,0,.75,.12,group,true)
      } else leaf('glass',1,.77,0,1.2,.714,.008)
      leaf('metal',2,.09,0,.18,.75)
      leaf('metal',2,1.39,0,.12,.75)
      leaf('warning',0,1.38,0,.033,.72,t+.002)
      leaf('warning',1,.93,0,.036,.71,.012)
    }
    leaf('ink',0,d.h/2,-d.side*.36,d.h,.03,t+.004)
  }
  for(const b of bays) {
    for(const d of panels(null,0)) {
      door(d,d.x,b,b===0)
      if(d.h>2) door(d,-d.x,b,false)
    }
    for(const s of [-1,1]) {
      const x=s*1.43
      box('panel',0,x,2.185,b,.08,.27,1.50,true)
      if(art) {
        // Preserve the two end caps at the sign's own height.
        const cap=.1*.166/.46
        for(const e of [-1,1]) face('sign/blank/route/end','yz',s*1.369,2.18,b+e*(1.39-cap)/2,cap,.166,world,false,
          [e<0?0:1-.1/1.9,0,.1/1.9,1])
        face('sign/blank/route/centre','yz',s*1.369,2.18,b,1.39-2*cap,.166,world,false,[.1/1.9,0,1.7/1.9,1])
        face('metal/sill_ribs/sill/tread','xz',s*1.34,.0013,b,.12,1.5,world,true)
      }
      box('sign',2,s*1.38,2.18,b,.02,.166,1.39,true)
      box('sign',1,s*1.366,2.18,b,.009,.022,1.23)
      for(let i=-4;i<=4;i++) box(i===1?'warning':'sign',0,s*1.36,2.18,b+i*.14,.012,.055,.038)
      for(const e of [-1,1]) {
        const z=b+e*1.125
        if(art) {
          face('panel/body/shell/pocket','yz',s*1.48,1.025,z,.75,2.05)
          for(const y of [.29,.87,1.45,2.03]) face('panel/ivory/shell/pocket','yz',s*1.38,y,z,.75,.58)
          face('panel/hatch/shell/service','yz',s*1.379,.58,z,.48,.48)
        }
        for(const a of [-1,1]) box('panel',0,x+a*.04,1.16,z,.018,2.32,.75)
        box('metal',2,s*1.365,1.024,b+e*.8,.07,2.048,.1,true)
        bar(s*1.28,1.025,b+e*.85,2.05,.035)
        if(!art) box('sign',2,s*1.49,.8,z,.014,.21,.75)
        if(!art) box('seat',1,s*1.49,.935,z,.014,.052,.75)
        if(Math.abs(b+e*2.4)>7) box('panel',0,x,1.16,b+e*1.95,.08,2.32,.9)
      }
      box('metal',1,s*1.34,-.012,b,.12,.025,1.5)
      for(let k=0;k<3;k++) box('ink',0,s*(1.30+k*.036),.004,b,.009,.004,1.5)
      for(let k=0;k<4;k++) {
        const z=b-1.8+1.2*k
        box('metal',2,s*.72,2.29,z,.26,.05,1.09,true)
        box('light',0,s*.72,2.26,z,.22,.04,1.02)
        face?.('light/diffuser/light/saloon','xz',s*.72,2.239,z,.22,1.02,world,true)
        if(!art) for(let j=0;j<4;j++) box('metal',2,s*1.04,2.28,z+j*.052,.24,.014,.018)
      }
    }
  }
  // Articulated end frames and short vestibule beyond the playable bounds.
  for(const s of [-1,1]) {
    box('panel',1,0,2.18,s*7.18,2.8,.28,.04)
    box('floor',1,0,-.06,s*8.5,1.1,.12,2.6)
    box('panel',2,0,1.1,s*9.8,1.14,2.2,.05,true)
    for(const e of [-1,1]) {
      face?.('panel/hatch/gangway/access','xy',e*.975,1.34,s*7.159,.48,.48)
      box('panel',1,e*.975,1.02,s*7.18,.85,2.04,.04,true)
      for(let i=0;i<9;i++) box('metal',i%2?1:2,e*.59,1.02,s*(7.2+i*.09),.08,2.04,.09)
      box('panel',1,e*.58,1.02,s*8.9,.06,2.04,1.8)
    }
    box('light',0,0,2.03,s*8.4,.68,.03,1.92)
  }
  // Platform faces the same openings on the +X side. Nothing mirrors on reverse.
  box('concrete',0,3.88,-.1,0,4.8,.2,14.4)
  box('metal',2,3.88,3.66,0,4.8,.12,14.4)
  for(const z of seats) {
    for(const e of [-1,1]) {
      face?.('metal/post/canopy/column','yz',4.65+e*.211,1.8,z,.42,3.6)
      face?.('metal/post/canopy/column','xy',4.65,1.8,z+e*.211,.42,3.6)
    }
    box('metal',1,4.65,1.8,z,.42,3.6,.42,true)
    box('metal',2,4.65,.22,z,.45,.44,.45)
    box('metal',2,3.88,3.5,z,4.8,.2,.22,true)
    for(const h of [.35,.7,1.1]) bar(6.24,h,z,4.8,.046,'z')
  }
  for(const b of bays) {
    for(const e of [-1,1]) {
      box('metal',2,1.65,.76,b+e*.83,.14,1.52,.16,true)
      if(art) {
        face('glass/pane/barrier/fixed','yz',1.72,.72,b+e*1.65,1.5,1.32)
        for(const side of [-1,1]) face('metal/post/barrier/stanchion','yz',1.65+side*.071,.76,b+e*.83,.16,1.52)
      } else box('glass',1,1.72,.72,b+e*1.65,.012,1.32,1.5)
      box('metal',2,1.72,1.43,b+e*1.65,.05,.07,1.5)
      box('metal',1,1.72,.11,b+e*1.65,.05,.22,1.5)
    }
    for(const x of [2.75,5.45]) for(const z of [-1.8,-.6,.6,1.8]) {
      box('metal',2,x,3.39,b+z,.28,.12,1.06,true)
      face?.('light/diffuser/light/platform','xz',x,3.299,b+z,.22,1.02,world,true)
      face?.('panel/vent/canopy/air','xz',x+.48,3.599,b+z,.32,.48,world,true)
      box('light',0,x,3.32,b+z,.22,.04,1.02)
    }
    for(let k=0;k<4;k++) {
      const z=b-1.8+1.2*k
      if(!art) box('concrete',1,3.88,.001,z,4.8,.003,.012)
      bar(6.24,.55,z,1.1,.05)
    }
    if(art) {
      face('warning/stud/tactile/edge','xz',2,.004,b,.3,4.8)
      face('warning/guide/tactile/path','xz',3.5,.004,b,.3,4.8)
      face('sign/blank/wayfinding/station','yz',4.609,2.67,b,1.90,.46)
    } else {
      box('warning',1,2,.003,b,.3,.004,4.8)
      for(let j=0;j<3;j++) box('warning',0,3.40+j*.1,.004,b,.044,.005,4.8)
      for(let i=0;i<48;i++) {
        box('warning',0,2,.006,b-2.35+.10*i,.225,.004,.045)
      }
    }
    for(const side of [-1,1]) bar(4.65,3.25,b+side*.72,.70,.025)
    box('sign',2,4.65,2.67,b,.08,.46,1.90,true)
    box('sign',1,4.65,2.57,b,.085,.042,1.84)
    // Replaceable vector station code. Read from the train, looking +X.
    for(const u of [-.16,.08]) {
      for(const h of [2.65,2.75,2.85]) box('sign',0,4.604,h,b+u,.014,.15*.18,.15)
      for(const h of [2.70,2.80]) {
        const dz=u>0&&h<2.75?.062:-.062
        box('sign',0,4.604,h,b+u+dz,.014,.1,.027)
      }
    }
    for(const e of [-1,1]) box('warning',0,4.65,2.69,b+.67*e,.092,.15,.12)
    box('floor',2,3.04,.003,b+.945,3.02,.002,.09)
  }
  // A graphic sunset built from palette swatches and two rows of silhouettes.
  for(const s of [-1,1]) {
    if(art) face('city/sukhumvit/city/evening','yz',s*10,.15,0,24,12)
    else for(let i=0;i<2;i++) for(let j=-10;j<=10;j++) {
      const x=s*(s>0?10:6)+s*i*4, z=j*1.85+i*.8
      const h=.3+Math.abs(Math.sin(j*8.53+i*17))*1.75+i*1.4
      box('city',2-i,x,h-4,z,1.2,8,1.67)
      if(j%3===0) {
        box('city',2-i,x,h+.38,z,.4,.65,.24)
        box('metal',2,x,h+.85,z,.045,.68,.035)
        box('light',1,x,h+1.2,z,.07,.07,.07)
      }
      box('city',2-i,x,h+.09,z,.57,.18,.76)
      for(let k=0;k<4;k++) box(k===1?'light':'metal',k===1?1:2,x-s*.608,h-.34-k*.56,z,.025,.12,1.32)
    }
  }
  // Dusk bands behind the skyline and viaduct girders at middle depth.
  for(const side of [-1,1]) {
    // The reverse platform camera sees beyond y=12. Retain the lower edge at 4 m.
    const top=stage.visual?.extendSky && side<0 ? 14 : 12
    box('city',1,side*17,(top+4)/2,0,.1,top-4,64)
    box('light',1,side*16.9,3.68,0,.1,.035,64)
    box('city',2,side*8,.36,0,.4,.22,40)
    box('city',1,side*8,.51,0,.45,.08,40)
    for(const z of bays) box('city',2,side*8,-1,z,.28,2.68,.36)
  }
  for(const {g,mat,list} of batches.values()) {
    const mesh=new T.InstancedMesh(g,mat,list.length)
    list.forEach((m,i)=>mesh.setMatrixAt(i,m))
    world.add(mesh)
  }
  const lines=new T.BufferGeometry()
  lines.setAttribute('position',new T.Float32BufferAttribute(strokes,3))
  world.add(new T.LineSegments(lines,material({color:library.ink},true)))
  world.background=new T.Color(library.materials.city.stops[0])
  const spill=art?.finish()
  // Unlit Stage uses an additive floor patch. Keep the original threshold map.
  let light
  if(stage.visual?.doorLight) {
    const geo=new T.PlaneGeometry(1.36,1.7)
    const colors=[]
    const pos=geo.attributes.position
    for(let i=0;i<pos.count;i++) {
      const k=pos.getX(i)>0?1:0
      colors.push(k,k*.79,k*.51)
    }
    geo.setAttribute('color',new T.Float32BufferAttribute(colors,3))
    light=new T.Mesh(geo,material({vertexColors:true,transparent:true,
      blending:T.AdditiveBlending,depthWrite:false,fog:false}))
    light.rotation.x=-Math.PI/2
    light.position.set(.72,.007,0)
    world.add(light)
  }
  return f=>{
    const open=Math.min(...panels(stage.doors,f).map(d=>d.open))
    spill?.(open)
    if(light) {
      light.visible=open>0
      light.scale.y=open
      light.material.opacity=.18*open
    }
    for(const d of panels(stage.doors,f)) leaves.get(d.id).position.z=d.z
  }
}
