// E4 approach and E5 platform. Coach floor at y=0, rails below the floor.
// Moving parts are sampled at the requested frame, including random seeks.
function railExterior({T,world,B,material,panel,sign,skyline,ink,shot}) {
  const navy='#193866', red='#e34542', pearl='#f7eddd', glass='#162b43'
  function gradient(g,h,...stops){
    const ramp=g.createLinearGradient(0,0,0,h)
    stops.forEach((c,i)=>ramp.addColorStop(i/(stops.length-1),c))
    return ramp
  }
  function round(g,x,y,w,h,r,fill,line,weight=3){
    g.beginPath();g.roundRect(x,y,w,h,r)
    if(fill){g.fillStyle=fill;g.fill()}
    if(line){g.lineWidth=weight;g.strokeStyle=line;g.stroke()}
  }
  function cab(g,W,H){
    g.scale(W/1000,H/1000)
    const path=(d,c)=>{g.fillStyle=c;g.fill(new Path2D(d))}
    g.fillStyle=gradient(g,1000,'#fff4d7','#dfeced','#a0b8cb')
    g.fillRect(0,0,1000,1000)
    path('M0 685Q500 847 1000 685V1000H0Z',navy)
    path('M0 633Q500 794 1000 633V684Q500 851 0 684Z',red)
    path('M0 592Q500 717 1000 592V622Q500 770 0 622Z',pearl)
    round(g,46,35,908,534,108,glass,ink,13)
    round(g,95,155,810,372,54,gradient(g,530,'#416885','#6187a3','#1c3558'),ink,12)
    path('M102 449L102 323H170V270H236V404H338V460H490V321H564V383H654V239H732V413H896V474H102Z','#2c465f')
    path('M95 421L378 155H473L95 508ZM205 524L543 155H573L241 524ZM598 523L879 193L896 254L662 523Z','#e8fbff36')
    path('M110 218Q530 176 896 207L896 231Q445 215 110 246Z','#f8d89188')
    round(g,230,62,540,76,12,'#090f20')
    g.fillStyle='#ffbe49';g.textAlign='center';g.font='bold 56px "Noto Sans Thai"'
    g.fillText('E23   เคหะฯ',500,121)
    for(const x of [0,500]){
      path('M'+(x+213)+' 515l105 -87 13 3 -98 84Z',ink)
      round(g,x+128,427,232,9,3,ink)
      round(g,x+89,750,185,97,40,ink,'#9aafc2',5)
      for(const d of [143,219]){
        round(g,x+d-33,765,66,66,33,'#ffeea7')
        round(g,x+d-21,777,42,42,21,'#fffff9')
      }
    }
    round(g,376,874,248,126,19,'#121a27')
    round(g,414,899,172,72,14,'#4d6277',ink,6)
    g.fillStyle=navy;g.font='bold 45px sans-serif';g.fillText('1042',500,630)
  }
  function flank(g,W,H){
    g.scale(W/2048,H/390)
    g.fillStyle=gradient(g,390,pearl,'#b6c8cf',pearl)
    g.fillRect(0,0,2048,390)
    for(const [color,y,h] of [[navy,4,29],[glass,74,156],[red,239,25],[navy,264,126]]){
      g.fillStyle=color;g.fillRect(0,y,2048,h)
    }
    for(let j=0;j<4;j++){
      const x=j*512
      round(g,x+35,78,245,147,18,'#64859b',ink,9)
      round(g,x+307,48,187,306,11,null,ink,6)
      for(const dx of [319,413]) round(g,x+dx,84,69,139,9,'#36516d',ink,6)
      round(g,x+398,49,6,304,0,ink)
      round(g,x+49,167,216,41,3,'#374e69')
      for(const dx of [68,122,214]) round(g,x+dx,118,47,82,23,'#233953')
      g.fillStyle='#fff3cb59'
      g.fill(new Path2D('M'+(x+107)+' 86h43l-70 130H42ZM'+(x+184)+' 86h14l-70 130H114Z'))
      round(g,x+88,40,135,20,5,'#263654')
    }
  }
  function platform(){
    const n=shot.number
    // Platform edge, warning line and threshold all use the same door origin.
    B(0,-.09,1.95,17,.18,8.9,'#8097aa')
    for(let i=-6;i<=6;i++)B(i,0,1.95,.012,.003,8.9,glass,false)
    for(let i=-2;i<6;i++)B(0,0,i,15,.003,.013,glass,false)
    B(0,.008,-1.86,15,.015,.23,'#fcb838',false)
    for(let i=-25;i<=25;i++)B(i*.17,.017,-1.86,.11,.004,.17,'#ffd765',false)
    B(0,.005,-2.43,15,.01,.09,pearl,false)
    B(0,-.07,-4.22,17,.14,3.25,'#526d82')
    B(0,1.25,-5.72,17,2.56,.09,'#cedbd6')
    B(0,2.58,-4.22,17,.14,3.25,'#bfd1cf')
    for(let i=-2;i<=2;i++){
      const x=i*1.9
      B(x,1.36,-5.64,1.8,1.01,.07,ink)
      panel(x,1.36,-5.59,1.69,.92,glass,skyline)
      B(x,.49,-5.46,1.83,.19,.47,'#3b76a1')
      B(x+.86,1.25,-5.09,.046,2.48,.046,pearl)
      B(x,2.13,-5.54,1.86,.2,.09,navy)
      for(let k=-1;k<=1;k++){
        B(x+.62*k,2.3,-4.72,.034,.38,.03,glass)
        const ring=new T.Mesh(new T.TorusGeometry(.079,.016,6,12),material({color:'#ffae32'}))
        ring.position.set(x+.62*k,2.037,-4.72);world.add(ring)
      }
    }
    for(const s of [-1,1]){
      const x=s*2.79
      B(x,1.085,-2.71,3.62,2.17,.109,pearl)
      B(x,.235,-2.64,3.619,.46,.04,navy)
      B(x,.594,-2.64,3.619,.155,.04,red)
      B(x,1.369,-2.64,3.619,1.13,.04,glass)
      panel(x,1.38,-2.606,2.82,.98,glass,(g,w,h)=>{
        g.fillStyle=gradient(g,h,'#1b324e','#506e83','#263447')
        g.fillRect(0,0,w,h)
        for(let j=0;j<4;j++){
          round(g,j*261+36,46,177,190,24,'#dd9873')
          round(g,j*261+36,98,177,139,0,'#6e7181')
          round(g,j*261+48,119,80,163,36,'#263853')
          round(g,j*261+124,126,75,165,36,'#263853')
        }
        g.fillStyle='#fff2d536'
        g.fill(new Path2D('M234 0H376L183 356H41ZM430 0H471L278 356H237Z'))
        round(g,501,0,23,h,1,ink)
      })
      B(s*1.015,1.091,-2.602,.07,2.18,.04,ink)
      sign(s*1.335,.292,-2.61,.48,.176,navy,'1042')
    }
    B(0,2.36,-2.72,15,.39,.17,navy)
    B(0,2.61,-2.74,15,.11,.23,pearl)
    B(0,2.74,-2.84,15,.18,.09,'#40526a')
    B(0,.01,-2.584,2,.02,.157,'#d3dada')
    // Station sign is suspended on the platform, separate from the train.
    for(const s of [-1,1])B(s*1.17,3.427,-2.28,.05,.378,.05,ink)
    sign(0,2.99,-2.24,2.91,.49,'#0e485e','E5   พร้อมพงษ์    PHROM PHONG')
    B(0,2.72,-2.24,2.91,.052,.04,'#98d148')
    B(0,3.62,-.7,14,.14,5.8,'#53657b')
    for(const z of [-1.74,-.67,.53])B(0,3.51,z,13,.095,.23,'#fff5dc')

    const doors=[-1,1].map(s=>{
      const door=new T.Group()
      world.add(door)
      // A real aperture lets the P9 characters remain behind the window frames.
      const part=(x,y,w,h,c)=>door.add(B(x,y,-2.571,w,h,.055,c))
      part(0,.402,.994,.804,pearl)
      part(0,2.027,.994,.286,pearl)
      for(const side of [-1,1])part(.456*side,1.344,.085,1.08,pearl)

      for(const y of [.828,1.864])part(0,y,.839,.045,ink)
      const pane=panel(0,1.345,-2.536,.828,1.006,glass,(g,w,h)=>{
        g.fillStyle='#a9e4ff';g.fillRect(0,0,w,h)
        g.fillStyle='#ffffff'
        g.fill(new Path2D('M678 0H964L245 1244H0ZM152 0H268L0 492V233Z'))
      })
      pane.material.transparent=true
      pane.material.depthWrite=false
      pane.material.opacity=.135
      pane.renderOrder=2
      door.add(pane)
      const trim=(x,y,z,w,h,c)=>door.add(B(x,y,z,w,h,.01,c,false))
      trim(0,.23,-2.534,.994,.451,navy)
      trim(0,.595,-2.534,.994,.142,red)
      trim(-s*.485,1.085,-2.524,.022,2.17,ink)
      return door
    })
    return f=>{
      const u=n===29?Math.min(1,Math.max(0,(f-4)/18)):n>=30?1:0
      const shift=.5+u*u*(3-2*u)*1.007
      doors[0].position.x=-shift
      doors[1].position.x=shift
    }
  }
  function approach(){
    const cv=document.createElement('canvas')
    cv.width=900;cv.height=1600
    const ctx=cv.getContext('2d')
    ctx.fillStyle=gradient(ctx,cv.height,'#657eab','#f59375','#ffdb91','#db846b','#354768')
    ctx.fillRect(0,0,900,1600)
    ctx.fillStyle='#fff7c0';ctx.beginPath();ctx.arc(653,407,123,0,Math.PI*2);ctx.fill()
    for(let j=0;j<12;j++){
      const x=(j*349)%1080-100
      ctx.fillStyle='#ffefbb7a'
      ctx.fillRect(x,112+(j*71)%360,70+(j*107)%250,3+j%5)
    }
    for(let j=0;j<18;j++){
      const y=523+(j*97)%249
      ctx.fillStyle=j%2?'#aa7173':'#89637a';ctx.fillRect(j*53,y,54,1600)
      ctx.fillStyle='#ffc687'
      for(let k=0;k<20;k++)ctx.fillRect(j*53+10,y+19+24*k,33,7)
    }
    world.background=new T.CanvasTexture(cv)
    world.background.colorSpace=T.SRGBColorSpace
    window.addEventListener('pagehide',()=>world.background.dispose(),{once:true})
    // A sequence of high-rises along the viaduct. The far skyline remains visible.
    for(const side of [-1,1])for(let i=0;i<7;i++){
      const z=-4.8-i*5.5, x=side*(9.5+(i*71%5)), h=11+(i*7%12)
      B(x,h/2-13,z,4.5,h,4.3,'#647893')
      B(x,h-13,z,4.75,.23,4.48,pearl)
      for(let j=0;j<8;j++){
        B(x,h-14-j*1.28,z+2.17,4.09,.58,.05,(i+j)%3?'#274765':'#ffc980',false)
        B(x-side*2.26,h-14-j*1.28,z,.04,.58,4.1,(i+j)%4?'#364d68':'#ffcf8c',false)
      }
    }
    B(0,-1.62,-10,5.2,.79,51,'#787f8e')
    B(0,-1.19,-10,5.44,.17,51,'#c4c5bd')
    B(0,-1.1,-10,3.68,.1,51,'#364153')
    for(let i=0;i<43;i++)B(0,-.99,11-i*1.06,2.43,.13,.28,'#687480')
    for(const side of [-1,1]){
      B(.8*side,-.87,-10,.116,.17,51,'#bcc8c6')
      B(2.48*side,-.79,-10,.28,.74,51,'#a59889')
      B(2.48*side,-.4,-10,.31,.062,51,pearl)
      B(2.29*side,-.59,-10,.065,.055,51,'#ffc358')
    }
    const train=new T.Group()
    world.add(train)
    const box=(...args)=>train.add(B(...args))
    // Soft shoulders and curved end cap. The texture follows the nose curvature.
    box(0,-.442,-1.38,2.52,.2,2.15,navy)
    box(0,-.63,-1.43,2.18,.17,2.03,ink)
    box(0,-.777,-1.04,2.03,.013,1.98,'#222c40',false)
    const face=panel(0,1.1,0,2.94,2.96,pearl,cab)
    face.geometry.dispose()
    face.geometry=new T.PlaneGeometry(2.94,2.96,32,24)
    const pos=face.geometry.attributes.position
    for(let i=0;i<pos.count;i++){
      const x=pos.getX(i), y=pos.getY(i)
      const top=Math.max(0,y/1.48)
      pos.setXYZ(i,x*(1-.075*top**3),y,-.38*(x/1.47)**6-.53*top**2-.13*(y/1.48)**4)
    }
    train.add(face)
    for(let j=0;j<3;j++){
      const z=-8.66-j*14.9
      box(0,1.03,z,2.87,2.86,14.45,'#adc2cc')
      box(0,2.49,z,2.62,.19,14.44,pearl)
      box(0,-.42,z,2.67,.3,14.26,navy)
      box(0,1.1,z-7.45,2.3,2.43,.52,glass)
      for(const k of [-4.8,0,4.8]){
        box(0,2.72,z+k,1.91,.28,3.65,'#718399')
        box(0,-.65,z+k,2.39,.25,2.46,ink)
      }
      const wall=panel(1.445,1.05,z,14.45,2.8,pearl,flank,Math.PI/2)
      wall.material.map.anisotropy=8
      train.add(wall)
      box(0,-.782,z,2.25,.018,14.41,'#273344',false)
      for(const side of [-1,1]){
        for(const d of [-6.24,-5.19,5.19,6.24]){
          const wheel=new T.Mesh(new T.CylinderGeometry(.285,.285,.21,18),material({color:'#151e31'}))
          wheel.position.set(side*.8,-.496,z+d)
          wheel.rotation.z=Math.PI/2
          train.add(wheel)
        }
        box(side*1.32,-.53,z,.095,.21,13.87,'#202639')
      }
    }
    // Loft the cab sides back to the first coach. A flat cap here would
    // cut across the sloped windscreen and cover the destination display.
    function skin(indices){
      const points=[],colors=[]
      function vertex(i,back,shade){
        const x=pos.getX(i),y=pos.getY(i)
        points.push(back?Math.sign(x)*1.439:x,1.1+y,back?-1.49:pos.getZ(i))
        colors.push(...new T.Color(shade).toArray())
      }
      for(let k=1;k<indices.length;k++){
        const a=indices[k-1],b=indices[k],h=1.1+pos.getY(a)
        const shade=h<.64?navy:h<.8?red:h>2.29?pearl:h>.91?glass:'#b6c5c7'
        vertex(a,false,shade);vertex(a,true,shade);vertex(b,true,shade)
        vertex(a,false,shade);vertex(b,true,shade);vertex(b,false,shade)
      }
      const geo=new T.BufferGeometry()
      geo.setAttribute('position',new T.Float32BufferAttribute(points,3))
      geo.setAttribute('color',new T.Float32BufferAttribute(colors,3))
      train.add(new T.Mesh(geo,material({vertexColors:true,side:T.DoubleSide})))
    }
    skin(Array.from({length:25},(_,i)=>33*i))
    skin(Array.from({length:25},(_,i)=>33*i+32))
    // At the roof the y value is constant, so a narrow horizontal strip suffices.
    const roof=new T.PlaneGeometry(2.68,1.21)
    const cap=new T.Mesh(roof,material({color:pearl}))
    cap.rotation.x=-Math.PI/2;cap.position.set(0,2.575,-1.24);train.add(cap)
    return f=>{
      const u=f/(shot.frames-1)
      train.position.z=-12.4*(1-u)**1.45
    }
  }
  if(shot.number===11)return approach()
  return platform()
}
