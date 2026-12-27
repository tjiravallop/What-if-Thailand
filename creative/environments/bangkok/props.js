// Props are separate transparent planes. Keep the centre clear for the cast.
function fixtures(id,layer,c) {
  const near=layer===2, r=randomSource(id.length*517+layer)
  const ink='#0c2030',teal='#295064', brass='#bc8053', warm='#ffcc87'
  const box=(x,y,w,h,color)=>{c.fillStyle=color;c.fillRect(x,y,w,h)}
  function path(color,ps,stroke=0){
    c.beginPath();c.moveTo(...ps[0])
    for(const p of ps.slice(1))c.lineTo(...p)
    if(stroke){c.lineWidth=stroke;c.strokeStyle=color;c.stroke()}
    else {c.fillStyle=color;c.fill()}
  }
  function ellipse(x,y,w,h,color){
    c.beginPath();c.ellipse(x,y,w,h,0,0,Math.PI*2)
    c.fillStyle=color;c.fill()
  }
  function steel(x,y,w,h){
    const g=c.createLinearGradient(x,y,x+w,y)
    for(const [p,t] of [[0,ink],[.08,'#498193'],[.2,teal],[.48,ink],[.88,'#1b303e'],[1,brass]])g.addColorStop(p,t)
    box(x,y,w,h,g)
  }
  function light(x,y,w,h){
    c.save();c.shadowBlur=42;c.shadowColor='#ff9b40'
    box(x,y,w,h,warm);box(x+1,y+1,w-2,h*.55,'#fff4c4');c.restore()
  }
  function bollard(x,y,s){
    c.save();c.translate(x,y);c.scale(s,s)
    ellipse(0,3,91,9,'#1027397c')
    steel(-27,-188,54,188);ellipse(0,-188,27,6,teal)
    box(-27,-188,54,3,brass);light(-23,-169,46,15)
    box(-29,-17,58,16,ink);box(-29,-17,58,3,teal)
    box(-18,9,36,94,'#21374538');box(-7,90,17,17,'#eeb17846')
    c.restore()
  }
  function planter(x,y,size=1){
    c.save();c.translate(x,y);c.scale(size,size)
    ellipse(0,0,233,12,'#142c3d75')
    path('#243549',[[-180,-127],[180,-127],[162,0],[-163,0]])
    path('#4d5e66',[[-167,-114],[92,-114],[88,-9],[-156,-9]])
    box(-183,-128,368,12,brass)
    for(let i=0;i<240;i++){
      let u=r()*348-174,v=-130-r()*74
      ellipse(u,v,7+r()*25,6+r()*16,['#102c33','#1b3e41','#1c4c45','#326052'][i%4])
      if(v< -189&&r()>.6)ellipse(u,v-9,7,3,'#a59955')
    }
    c.restore()
  }
  function canopy(flip=false){
    c.save()
    if(flip){c.translate(W,0);c.scale(-1,1)}
    for(let i=0;i<6;i++){
      let endX=480-i*98,endY=i*105-23
      path(ink,[[-265,-60],[endX*.46,endY*.76],[endX,endY]],22)
      for(let j=0;j<135;j++){
        const t=r()
        c.save();c.translate(-251+(endX+251)*t,-60+(endY+60)*t+r()*145)
        c.rotate(r()*3-.78)
        const d=48+76*r()
        c.beginPath();c.moveTo(0,0);c.quadraticCurveTo(d*.4,-.26*d,d,0)
        c.quadraticCurveTo(d*.55,.32*d,0,0)
        c.fillStyle=['#0d2533','#102e39','#0c2730','#143c40','#194444'][j%5];c.fill()
        if(j%13===2)path('#487267',[[0,0],[d*.46,d*.105],[d,0]],2)
        c.restore()
      }
    }
    c.restore()
  }
  function lamp(x,y){
    ellipse(x,y,97,9,'#0e283873')
    steel(x-16,y-895,32,895);steel(x-26,y-176,52,176)
    for(const v of [0,175,797])box(x-30,y-v-9,60,9,ink)
    box(x-71,y-943,142,40,ink)
    box(x-70,y-944,140,4,brass)
    light(x-62,y-910,124,13)
  }
  function rail(y){
    for(let x=-150;x<1370;x+=490) {
      steel(x,y,55,650);box(x,y+81,55,15,brass)
    }
    box(-265,y,1620,55,ink);box(-265,y,1620,6,brass)
    box(-265,y+10,1620,13,teal)
    box(-265,y+139,1620,13,'#183343')
  }
  function signal(x){
    steel(x,400,43,1540)
    box(x-87,374,155,373,ink)
    box(x-84,378,148,365,'#263949')
    for(let i=0;i<3;i++){
      const y=444+i*116
      ellipse(x-10,y,56,54,ink)
      ellipse(x-10,y,40,40,['#eb3c1f','#393538','#183b40'][i])
      if(i===0){
        c.save();c.shadowColor='#ff491d';c.shadowBlur=58
        ellipse(x-10,y,35,35,'#ff6030');c.restore()
      }
    }
  }
  function festoon(){
    for(let i=0;i<=100;i++){
      const x=-270+16.2*i,y=157-0.00023*(x-485)**2
      path(ink,[[x,y],[x+17,157-.00023*(x+17-485)**2]],7)
      if(i%7===0){
        box(x-7,y,14,26,ink);c.save();c.shadowBlur=37;c.shadowColor='#ff9e35'
        ellipse(x,y+36,12,16,warm);ellipse(x,y+36,8,12,'#fff4ca');c.restore()
      }
    }
  }
  if(!near){
    switch(id){
      case 'paragon': bollard(110,1550,.88);bollard(965,1550,.88);break
      case 'central': planter(-15,1458,.96);bollard(974,1465,.88);break
      case 'iconsiam': planter(1075,1520,1.13);bollard(73,1515,.92);break
      case 'mbk': planter(45,1520,1.07);planter(1180,1520,1.07);break
      case 'asiatique': bollard(132,1496,.93);bollard(940,1496,.93);break
      case 'victory': lamp(96,1456);break
      case 'benjakitti': lamp(927,1460);planter(-76,1460,.93);break
      case 'arun': planter(-45,1502,1.18);planter(1156,1502,1.18);break
    }
  }else{
    switch(id){
      case 'paragon':canopy();break
      case 'central':signal(1110);break
      case 'iconsiam':rail(1770);break
      case 'mbk':steel(1050,0,144,H);box(1052,0,4,H,brass);box(1050,662,144,27,ink);break
      case 'asiatique':festoon();break
      case 'victory':rail(1728);break
      case 'benjakitti':canopy();canopy(true);break
      case 'arun':
        path('#512c29',[[-265,-20],[860,-20],[-265,303]])
        path('#c18344',[[-265,304],[866,-20]],14)
        path('#382329',[[-265,286],[860,-37]],29)
        steel(-125,0,143,H);break
    }
  }
}
