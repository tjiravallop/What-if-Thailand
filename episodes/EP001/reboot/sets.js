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
  function skyline(g,W,H) {
    const sky=g.createLinearGradient(0,0,0,H)
    for(const [p,c] of [[0,'#7787a9'],[.47,'#f89e71'],[.68,'#ffcf84'],[1,'#a65656']])sky.addColorStop(p,c)
    g.fillStyle=sky;g.fillRect(0,0,W,H)
    g.fillStyle='#fff6bc';g.beginPath();g.arc(W*.61,H*.55,H*.16,0,7);g.fill()
    for(let i=0;i<24;i++){
      const y=(.38+.36*Math.abs(Math.sin(i*4.9)))*H
      g.fillStyle=i%2?'#364a61':'#485977';g.fillRect(i*44,y,49,H)
      for(let j=0;j<9;j++) {
        g.fillStyle=(j+i)%3?'#ffcc7e':'#748595';g.fillRect(i*44+6,y+6+j*15,29,5)
      }
    }
  }
  function platform() {
    const asok=n===11
    B(0,-.09,0,16,.18,14,'#8297a1')
    for(let i=-6;i<=6;i++)B(i,0,0,.012,.003,14,dark,false)
    B(0,.01,-1.8,15,.02,.28,gold)
    B(0,1.45,-3.12,16,3,.2,'#cad8d5')
    for(let i=-3;i<=3;i++){
      const x=i*1.44
      B(x,1.1,-3,1.42,2.2,.1,'#8799a1')
      B(x,1.43,-2.91,1.19,1.12,.05,dark)
      panel(x,1.43,-2.87,1.09,1,ink,skyline)
      B(x,1,-2.85,1.43,.12,.03,teal)
    }
    B(0,2.5,-2.9,13,.58,.25,teal)
    sign(0,2.52,-2.74,3.25,.44,teal,asok?'E4    อโศก    ASOK':'E5    พร้อมพงษ์    PHROM PHONG')
    B(0,2.23,-2.72,14,.054,.05,'#90d54c')
    for(const s of [-1,1])B(s*2.44,1.6,-2.12,.43,3.2,.51,'#e9dec6')
  }
  function train() {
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
      for(let j=0;j<8;j++){
        let z=3-2.1*j
        B(s*1.46,1.37,z,.08,1.05,1.94,dark)
        panel(s*1.412,1.37,z,1.82,.91,teal,skyline,-s*Math.PI/2)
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
  if(shot.location==='platform') platform()
  function taxi(x,z,paint,roof) {
    const body=(dx,y,dz,w,h,d,c)=>B(x+dx,y,z+dz,w,h,d,c)
    body(0,.51,0,1.78,.58,3.91,paint)
    body(0,.84,0,1.79,.11,3.91,roof)
    body(0,1.14,-.15,1.56,.52,2.26,'#23364a')
    body(0,1.42,-.15,1.64,.1,2.34,roof)
    body(0,.47,1.965,1.8,.13,.04,'#425062')
    body(0,.63,1.976,.74,.2,.03,ink)
    body(0,.38,2,.49,.13,.02,gold)
    for(const s of [-1,1]){
      body(s*.63,.67,1.97,.38,.14,.06,cream)
      body(s*.79,1.16,-.08,.04,.51,.15,paint)
      body(s*.93,1.01,.84,.2,.13,.18,paint)
      for(const d of [-1.24,1.24]){
        const wheel=new T.Mesh(new T.CylinderGeometry(.31,.31,.23,18),material({color:ink}))
        wheel.position.set(x+s*.81,.31,z+d);wheel.rotation.z=1.571;world.add(wheel)
      }
    }
    if(paint==='#06765c'){
      body(0,1.56,.4,.7,.2,.29,cream)
      sign(x,1.56,z+.552,.69,.18,cream,'TAXI-METER',dark)
      sign(x-.43,1.04,z+.994,.45,.18,'#a92c40','ว่าง')
    }
  }
  function road(){
    const busy=n===6||n===7
    B(0,-.1,-6,22,.2,43,'#4a5160')
    panel(0,7.2,-18,34,17,cream,skyline)
    for(let i=0;i<14;i++)B(0,.004,5-2.3*i,.086,.008,1,cream,false)
    for(let i=-4;i<=4;i++)B(i*.83,.005,-5,.44,.01,2.4,'#d2c8b8',false)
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
    taxi(-2.17,-1.06,'#06765c',gold)
    taxi(2.44,-3.71,'#ad4d49','#d16a50')
    if(busy)for(let j=0;j<4;j++){
      taxi(1.03,-.78-j*4.4,j%2?teal:'#e47143',cream)
      taxi(-1.66,-5.57-j*4.4,'#335985','#537aa3')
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
    B(0,-.06,0,20,.12,20,'#304357')
    panel(0,2,-4,10,5,ink,skyline)
    taxi(0,-2.05,'#06765c',gold)
    if(n===38){
      B(-.35,1.15,.1,1.54,.94,.1,'#1a3141')
      B(-.32,.79,.18,1.58,.25,.1,gold)
      // Right hand with wrapped knuckles, in silhouette against the belt line.
      panel(-.22,1.12,.25,.79,.77,'#1a3141',(g,W,H)=>{
        g.fillStyle=gold;g.fillRect(0,790,W,240)
        const draw=(path,fill)=>{
          const p=new Path2D(path)
          g.lineWidth=13;g.strokeStyle='#101b29';g.fillStyle=fill;g.fill(p);g.stroke(p)
        }
        draw('M1024 208L596 522Q377 540 287 635L179 764Q155 817 214 813L298 772L287 868Q306 922 363 893Q385 931 446 896Q484 927 525 884Q588 890 605 852L744 741L1024 603Z','#cf8a63')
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
