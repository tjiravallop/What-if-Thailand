// Episode-only G1 blocking kit. All solid dimensions in metres.
function epSet({T,world,block:B,material,shot,ink}) {
  const n=shot.number, updates=[]
  const cream='#fff2d3', gold='#ffba38', teal='#165467', dark='#192c42'
  function panel(x,y,z,w,h,bg,draw,angle=0) {
    const cv=document.createElement('canvas')
    cv.width=1024; cv.height=Math.round(1024*h/w)
    const g=cv.getContext('2d')
    g.fillStyle=bg; g.fillRect(0,0,cv.width,cv.height)
    draw(g,cv.width,cv.height)
    const map=new T.CanvasTexture(cv)
    map.colorSpace=T.SRGBColorSpace
    const p=new T.Mesh(new T.PlaneGeometry(w,h),material({map}))
    p.position.set(x,y,z); p.rotation.y=angle; world.add(p)
    return p
  }
  function sign(x,y,z,w,h,bg,text,fg=cream,angle=0) {
    return panel(x,y,z,w,h,bg,(g,W,H)=>{
      g.fillStyle=fg;g.font='bold '+Math.floor(H*.61)+'px "Noto Sans Thai", sans-serif'
      g.textAlign='center';g.textBaseline='middle';g.fillText(text,W/2,H*.54,W*.92)
    },angle)
  }
  const skyKey=shot.skyKey||({road:n<=4?'haze':'morning',platform:'station',train:'rail',
    taxi:'dusk',office:'office',home:n===5?'haze':'home'})[shot.location]
  const skyline=(g,w,h)=>citySky(g,w,h,skyKey)
  if(shot.location==='road'){
    const cv=document.createElement('canvas')
    cv.width=720;cv.height=1280
    citySky(cv.getContext('2d'),720,1280,skyKey)
    world.background=new T.CanvasTexture(cv)
    world.background.colorSpace=T.SRGBColorSpace
    world.fog.color.set(n<=4?'#deae98':'#bde1f4')
    window.addEventListener('pagehide',()=>world.background.dispose(),{once:true})
  }
  function train() {
    // One continuous strip per side. Distances follow the same world Z axis.
    function windows(s){
      const cv=document.createElement('canvas')
      cv.width=3072;cv.height=180
      const g=cv.getContext('2d'),atlas=new T.CanvasTexture(cv),maps=[]
      const sky=g.createLinearGradient(0,0,0,180)
      sky.addColorStop(0,'#8383ad');sky.addColorStop(.42,'#ff9e70');sky.addColorStop(1,'#ffe194')
      updates.push(f=>{
        const time=({1:0,24:85,25:89.5}[n]||0)+f/24
        g.fillStyle=sky;g.fillRect(0,0,3072,180)
        g.fillStyle='#fff4b9'
        if(s===1){g.beginPath();g.arc(2070,65,32,0,7);g.fill()}
        function repeat(width,speed,fn){
          const shift=time*speed*s
          const start=Math.floor(-shift/width)
          for(let i=start;i<=start+3072/width+1;i++)fn(i*width+shift,i)
        }
        repeat(306,4,x=>{g.fillStyle='#ffe7bc88';g.fillRect(x,34,124,3)})
        for(const [size,speed,base,color] of [[57,31,81,'#856780'],[91,126,121,'#394868']]){
          repeat(size,speed,(x,i)=>{
            const y=base+Math.sin(i*13.42+s)*39
            g.fillStyle=color;g.fillRect(x,y,size-2,180)
            g.fillStyle='#ffcd82'
            for(let j=0;j<6;j++)g.fillRect(x+7,y+8+j*13,size*.55,4)
          })
        }
        g.fillStyle='#25354c';g.fillRect(0,158,3072,8)
        repeat(870,680,x=>{g.fillRect(x,0,17,180);g.fillRect(x-8,38,34,17)})
        for(const texture of maps)texture.needsUpdate=true
      })
      return (mesh,j)=>{
        const map=atlas.clone()
        map.colorSpace=T.SRGBColorSpace
        map.repeat.x=1.82/16.8
        map.offset.x=((s>0?7-j:j)+.067)/8
        mesh.material.map.dispose()
        mesh.material.map=map;maps.push(map)

      }
    }

    B(0,-.08,-4,3.3,.16,21,'#667a88')
    B(0,2.52,-4,3.3,.14,21,'#d5dcd2')
    B(0,1.25,-12.7,3.2,2.5,.2,'#bdcbc9')
    B(0,1.04,-12.53,1.55,2.09,.16,dark)
    panel(0,1.35,-12.42,1.28,1.07,dark,skyline)
    sign(0,2.26,-12.5,2,.28,dark,'E5   พร้อมพงษ์   →',gold)
    for(let i=0;i<17;i++)B(0,.001,3-i,2.9,.002,.011,'#425569',false)
    for(const s of [-1,1]){
      B(s*1.56,1.24,-4,.13,2.54,20,'#c3d5d3')
      B(s*.73,2.41,-4,.27,.09,20,'#ffffe9')
      B(s*.52,2.24,-4,.042,.042,20,'#536979')
      B(s*.81,.003,-4,.065,.005,20,'#f9b853',false)
      const glassView=windows(s)
      for(let j=0;j<8;j++){
        let z=3-2.1*j
        B(s*1.46,1.37,z,.08,1.05,1.94,dark)
        glassView(panel(s*1.412,1.37,z,1.82,.91,teal,skyline,-s*Math.PI/2),j)
        sign(s*1.41,2.13,z,1.88,.23,teal,j%2?'E4  ●  อโศก    →    E5  ●  พร้อมพงษ์':'รถไฟฟ้า   •   สายสุขุมวิท',cream,-s*Math.PI/2)
        B(s*1.29,.48,z,.53,.17,2.08,'#27648b')
        B(s*1.39,.77,z,.12,.5,2.08,'#538aba')
        B(s*1.25,.22,z,.42,.4,2.05,'#293c53')
        B(s*.97,1.22,z-1,.049,2.44,.049,'#f9f2df')
        for(let k=0;k<3;k++){
          const zz=z+.7-k*.7
          B(s*.52,2.15,zz,.046,.2,.04,dark,false)
          const ring=new T.Mesh(new T.TorusGeometry(.077,.018,6,12),material({color:gold}))
          ring.position.set(s*.52,1.986,zz);ring.rotation.y=s*.48;world.add(ring)
        }
      }
    }
    for(let i=0;i<5;i++)B(0,2.36,1-3*i,.53,.05,.73,'#718592')
    B(0,2.15,-3.95,1.62,.31,.2,dark)
    sign(0,2.15,-3.84,1.55,.26,dark,'→  พร้อมพงษ์    E5',gold)
  }
  if(shot.location==='train') train()
  if(shot.location==='platform') updates.push(railExterior({T,world,B,material,panel,sign,skyline,ink,shot}))
  // These painted front and three-quarter views keep a fixed orientation in world space.
  // The camera passes real depth layers without turning the plates to follow it.
  function car(id,x,z,height){
    const {image,bounds:[l,t,r,b]}=window.fleet[id]
    const unit=height/(b-t), width=(r-l)*unit
    const map=new T.Texture(image)
    map.colorSpace=T.SRGBColorSpace
    map.needsUpdate=true
    const mesh=new T.Mesh(new T.PlaneGeometry(image.width*unit,image.height*unit),
      material({map,alphaTest:.44}))
    mesh.position.set(x+(image.width-l-r)*unit/2,(b-image.height/2)*unit,z)
    world.add(mesh)
    // Tuck the contact shadow under the near tyre, not under the PNG margin.
    for(const [size,opacity] of [[1,.19],[.84,.36]]){
      const shadow=new T.Mesh(new T.CircleGeometry(1,40),
        material({color:'#13182a',transparent:true,depthWrite:false,opacity}))
      shadow.rotation.x=-Math.PI/2
      shadow.scale.set(width*.51*size,.9*size,1)
      shadow.position.set(x,.016,z-.06)
      shadow.renderOrder=-2
      world.add(shadow)
    }
  }
  function road(){
    const busy=n===6||n===7
    B(0,-.1,-6,22,.2,43,'#4a5160')
    panel(0,1.6,-18,34,6,cream,skyline)
    for(let i=0;i<14;i++)B(0,.004,5-2.3*i,.086,.008,1,cream,false)
    for(let i=-4;i<=4;i++)B(i*.83,.005,-7.25,.44,.01,2.4,'#d2c8b8',false)
    for(const s of [-1,1]){
      B(s*5,.14,-5,2.44,.28,33,'#a6a6a0')
      B(s*3.74,.02,-5,.15,.04,33,gold)
      for(let i=0;i<7;i++){
        let z=3-i*3.6
        const face=[teal,'#c55547','#f8cb7a','#435370'][i%4]
        B(s*8,4,z,4.4,10+i%3,3.55,'#ffdeaa')
        B(s*5.72,1.6,z,.22,3,3.52,'#4d6574')
        B(s*5.38,2.95,z,1.25,.13,3.6,face)
        for(const h of [4.25,6.47,8.68]){
          B(s*5.71,h,z,.19,1.56,2.68,'#29445e')
          B(s*5.58,h,z,.18,1.56,.09,cream)
          B(s*5.55,h-.8,z,.62,.14,3.5,face)
        }
        sign(s*4.9,3.36,z+1.25,1.76,.62,face,['กาแฟ','ยา +','ข้าวแกง','เปิด 24 ชม.'][i%4],i%4===2?dark:cream)
        if(i%2)B(s*4.32,3.09,z,.18,6.2,.18,dark)
      }
    }
    B(-3.33,5,-6,7.12,.87,38,'#575767')
    B(-3.32,5.53,-6,7.3,.42,38,'#a6988b')
    for(let i=0;i<4;i++){
      B(-3.41,2.32,1.91-6*i,.91,4.65,1.1,'#706e72')
      B(-3.41,4.17,1.91-6*i,4.92,.8,1.44,'#797578')
    }
    B(3.46,2,-6,.12,4,.12,dark)
    B(1.93,3.99,-6,3.15,.1,.1,dark)
    sign(1.96,3.54,-5.88,2.73,.7,teal,'อโศก    ASOK   ↑')
    B(.02,3.42,-6,.82,1.26,.2,ink)
    sign(.02,3.68,-5.88,.75,.48,ink,busy?'99':'07',busy?'#ff6842':'#54ffab')
    sign(.02,3.17,-5.88,.75,.46,ink,'●',busy?'#ff6842':'#54ffab')
    if(busy){
      // Offset the two queues to preserve a narrow motorcycle lane at centre.
      car('blue',-1.61,.25,1.48)
      car('silver',1.14,-.4,1.49)
      car('pink',-1.55,-4.04,1.59)
      car('red',1.63,-5.31,1.48)
      car('white',-1.43,-8.92,1.68)
      car('taxi',1.39,-10.16,1.63)
      car('lime',-1.52,-13.94,1.66)
      car('blue',1.51,-15.01,1.48)
    }else{
      car('taxi',-1.82,-2.61,1.63)
      car('red',1.72,-4.43,1.48)
    }
  }
  if(shot.location==='road') road()
  function inside(home) {
    B(0,1.4,-2,9,3.2,.22,home?'#dd9a69':'#76a8ae')
    B(0,-.05,0,10,.1,9,home?'#ae684d':'#416788')
    B(0,1.59,-1.8,3.16,1.99,.15,ink)
    panel(0,1.59,-1.69,3.01,1.84,dark,skyline)
    for(let i=-2;i<=2;i++)B(i*.67,1.58,-1.65,.05,1.9,.056,dark)
    if(home){
      B(.02,.43,-.84,2.86,.86,.71,'#843b50')
      for(const s of [-1,1])for(let i=0;i<5;i++){
        const x=n===5?.292:1.34
        B(s*(x+.13*i),1.55,n===5?.34:-1.4,.17,2.48,.12,i%2?'#23424d':'#296274')
      }
      if(n===5)B(.08,1.04,.33,1.15,.14,.21,'#6c4341')
    }else{
      B(-.4,.69,.3,2.59,.08,.95,'#c38b58')
      B(-.55,.84,.2,.091,.22,.06,dark)
      B(-.55,1.24,.23,1.04,.62,.082,dark)
      panel(-.55,1.24,.28,.97,.56,'#f4edde',(g,w,h)=>{
        g.fillStyle=teal;g.fillRect(0,0,w,100)
        g.font='bold 53px "Noto Sans Thai"';g.fillStyle=cream;g.fillText('กล่องข้อความ    /    17:29',50,72)
        for(let i=0;i<3;i++){
          g.fillStyle=i===2?'#ac3b31':ink;g.fillText('แก้สุดท้าย_final_v'+(10+i)+'.pptx',82,216+i*132)
        }
      })
      B(-.54,.76,.57,.67,.05,.27,dark)
      B(.36,.85,.57,.19,.25,.18,gold)
      B(.91,1.23,-1.19,.93,2.46,.13,'#335c70')
      sign(.91,1.78,-1.1,.63,.18,teal,'ทางออก   →')
    }
    if(n>=34){
      const front=n<36
      const x=front?0:-.14,y=front?1.23:1.04,z=front?.35:.29,w=front?.68:.22
      B(x,y,z,w,w*1.84,.05,ink)
      panel(x,y,z+.031,w*.92,w*1.69,'#d3e6de',(g,W,H)=>{
        const lines=n===34?['กลุ่มเพื่อน','รถไฟฟ้าอโศก','ดูคลิปนี้ดิ','ส่งต่อ  ↗']:
          n===35?['ที่ทำงาน','อโศกจริงเหรอ','ส่งให้ป้าจิ๋ม','อ่านแล้ว  1']:['ป้าจิ๋ม','หมู่บ้าน','กลุ่มโยคะ','ส่งให้ทุกกลุ่ม']
        g.fillStyle=teal;g.fillRect(0,0,W,286)
        lines.forEach((line,i)=>{
          if(i){
            g.fillStyle=i===3?'#79cc96':'#fff7e8'
            g.roundRect(80,50+i*397,855,238,52);g.fill();g.beginPath()
          }
          g.fillStyle=i?ink:cream;g.textAlign='center';g.font='bold 108px "Noto Sans Thai"'
          g.fillText(line,W/2,203+i*397,812)
        })
      })
      if(n===37)for(const s of [-1,1])for(let i=0;i<3;i++)
        sign(s*(.49+.052*i),1.74-i*.33,.23,.6,.204,s>0?teal:'#984235',['หมู่บ้าน','ที่ทำงาน','ส่งต่อแล้ว'][i])
    }
  }
  if(['home','office'].includes(shot.location))inside(shot.location==='home')
  if(shot.location==='taxi'){
    B(0,-.06,0,20,.12,20,'#384259')
    panel(0,2.91,-6,14,7,ink,skyline)
    for(let i=-7;i<=7;i++)
      B(i*.62,.107,-2.34,.61,.214,.38,i%2?'#b74845':'#fff1cf')
    B(0,.09,-3.57,15,.18,2.08,'#827983')
    B(0,.004,1.1,12,.008,.066,gold,false)
    for(const s of [-1,1]){
      B(s*1.96,1.35,-3.7,.085,2.7,.085,dark)
      B(s*1.96,2.68,-3.7,.31,.23,.31,cream)
      B(s*1.96,2.84,-3.7,.37,.07,.37,dark)
    }
    if(n===39) car('hero',0,0,1.63)
    if(n===38){
      // Matching passenger door insert. The opaque glass masks the passenger.
      panel(-.22,1.04,.24,1.02,1.34,ink,(g,W,H)=>{
        const gradient=(top,bottom,...colors)=>{
          const ramp=g.createLinearGradient(0,top,0,bottom)
          colors.forEach((c,i)=>ramp.addColorStop(i/(colors.length-1),c))
          return ramp
        }
        const fill=(d,c)=>{g.fillStyle=c;g.fill(new Path2D(d))}
        g.fillStyle=gradient(0,690,'#768597','#243953','#101d33')
        g.fillRect(0,0,W,H)
        fill('M0 358L129 358V215H280V460H384V305H593V516H1024V755H0Z','#131e32aa')
        fill('M0 0H412L0 571ZM501 0H565L0 731V652Z','#ffd59721')
        fill('M0 0H68L183 783H0Z',ink)
        fill('M0 733L1024 673V1346H0Z',gradient(700,917,'#ffec74','#ffbc09','#cc730d'))
        fill('M0 920L1024 847V1346H0Z',gradient(887,H,'#13834f','#006844','#063f37'))
        fill('M0 720L1024 661V698L0 758Z','#0e1b2a')
        fill('M0 751L1024 691V700L0 760Z','#cee5ee')
        fill('M0 785L1024 721V731L0 802Z','#ffefa6')
        fill('M0 924L1024 850V860L0 934Z','#055034')
        fill('M90 0L194 713L211 1346H204L182 713L64 0Z','#112634')
        g.save();g.translate(335,982);g.rotate(-.073)
        g.fillStyle='#073a35';g.beginPath();g.ellipse(0,8,102,46,0,0,7);g.fill()
        g.beginPath();g.roundRect(-132,-25,260,51,22)
        g.fillStyle=gradient(-24,26,'#b3e7da','#13845d','#003b31')
        g.fill();g.lineWidth=5;g.strokeStyle=ink;g.stroke();g.restore()
        // Extend the arm out of frame and cast a short shadow on the top trim.
        g.translate(110,17);g.scale(.94,.864)
        g.shadowColor='#09111d77';g.shadowOffsetY=14;g.shadowBlur=9
        const draw=(path,fill)=>{
          const p=new Path2D(path)
          g.lineWidth=13;g.strokeStyle='#101b29';g.fillStyle=fill;g.fill(p);g.stroke(p)
        }
        draw('M1024 208L596 522Q377 540 287 635L179 764Q155 817 214 813L298 772L287 868Q306 922 363 893Q385 931 446 896Q484 927 525 884Q588 890 605 852L744 741L1024 603Z','#cf8a63')
        g.shadowColor='transparent'
        draw('M307 629Q454 534 605 501L747 740L610 848Q498 742 245 722Z','#eadbc0')
        draw('M287 689L564 525L625 552L379 759Z','#fff2dc')
        draw('M358 615Q530 625 681 785L624 841Q560 735 261 702Z','#f6ebd6')
        for(const x of [364,447,522])draw('M'+x+' 890l12 -79','#975b4e')
      })
    }
  }
  if(n===22){
    panel(0,1.24,.25,1.12,1.84,dark,(g,W,H)=>{
      g.textAlign='center';g.font='bold 72px "Noto Sans Thai"';g.fillStyle=cream
      g.fillText('ทางเชื่อมตู้ถัดไป   ↑',W/2,125)
      g.lineWidth=21;g.strokeStyle='#87a7ac';g.strokeRect(130,209,764,1200)
      g.fillStyle='#54cbb8';g.fillRect(378,190,268,60)
      for(const x of [130,894]){
        g.fillStyle='#f56347';g.fillRect(x-20,756,40,335)
      }
      for(const [x,y,c] of [[355,750,gold],[670,803,'#9fadb7'],[690,565,'#349ad6'],
           [380,478,cream],[579,613,cream],[505,1151,'#ff5e42'],[374,901,cream],[359,333,cream]]){
        g.fillStyle=c;g.beginPath();g.arc(x,y,66,0,7);g.fill()
      }
      g.fillStyle='#ff8269';g.fillText('ประตูยังไม่เปิด',512,1590)
    })
  }
  return f=>updates.forEach(fn=>fn(f))
}
