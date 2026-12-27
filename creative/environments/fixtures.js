// Transparent planes. Keep cast between the two, with the base point on the floor.
// Draw the lettering separately from the art so Thai spelling is editable.
function fixtures(id,layer,c) {
  const near=layer===2, ink='#050f1c',edge='#57949e', cream='#ffe4aa'
  const rand=randomSource(747*layer)
  function rect(x,y,w,h,color) { c.fillStyle=color;c.fillRect(x,y,w,h) }
  function line(path,color,w) {
    c.beginPath();c.moveTo(...path[0]);for(const point of path.slice(1)) c.lineTo(...point)
    c.strokeStyle=color;c.lineWidth=w;c.stroke()
  }
  function dot(x,y,r,color) {
    c.beginPath();c.arc(x,y,r,0,Math.PI*2);c.fillStyle=color;c.fill()
  }
  function text(str,x,y,size,color=cream,align='left') {
    c.font='bold '+size+'px Thai, sans-serif';c.fillStyle=color;c.textAlign=align;c.fillText(str,x,y)
  }
  function steel(x,y,w,h) {
    const g=c.createLinearGradient(x,y,x+w,y)
    for(const [pos,color] of [[0,ink],[.1,'#122537'],[.2,'#285061'],[.24,'#1b3748'],[.56,ink],[.93,'#071826'],[1,'#99613e']])g.addColorStop(pos,color)
    rect(x,y,w,h,g)
    rect(x+w-5,y,3,h,'#ffd082')
    rect(x+2,y,3,h,edge)
  }
  function collar(x,y,w) {
    rect(x-6,y,w+12,32,ink)
    rect(x-6,y+1,w+12,3,edge)
    rect(x+w-14,y+3,15,21,'#814630')
    dot(x+w/3,y+17,6,'#264558');dot(x+w/3,y+15,3,edge)
  }
  function cable(y,drop,width,dy=0) {
    c.beginPath();c.moveTo(-270,y);c.quadraticCurveTo(450,y+drop,1350,y+dy)
    c.lineWidth=width;c.strokeStyle=ink;c.stroke()
  }
  function sign(x,y,w,thai,en,code) {
    c.save();c.translate(x,y);c.transform(1,.028,0,1,0,0)
    for (const a of [48,w-50])steel(a,-580,13,580)
    rect(-7,-7,w+14,163,ink);rect(0,0,w,148,'#d8aa68')
    rect(4,4,w-8,140,'#0a1e32');rect(4,4,14,140,'#48a794')
    text(thai,42,70,53);text(en,45,117,32,'#e0e1c9')
    if (en==='Exit') { line([[307,103],[361,49]],cream,11);line([[309,49],[361,49],[361,99]],cream,11) }
    if(code){
      dot(w-80,74,47,cream); dot(w-80,74,43,'#195456')
      text(code,w-80,87,36,cream,'center')
    }
    c.restore()
  }
  function light(x,y,r,col) {
    let g=c.createRadialGradient(x,y,0,x,y,r*3)
    g.addColorStop(0,col);g.addColorStop(1,col+'00')
    dot(x,y,r*3,g);dot(x,y,r,col);dot(x,y,r*.74,'#ffe397')
  }
  if(id==='platform') {
    if(!near) sign(128,288,402,'อโศก','Asok','E4')
    else {
      steel(-171,-20,170,2000)
      collar(-171,650,170);collar(-171,1660,170)
      rect(-95,730,62,240,'#091623');rect(-89,736,50,228,'#cc6737')
      for (let y=736;y<920;y+=68)line([[-89,y+32],[-39,y+2]],ink,22)
    }
  }
  if(id==='junction'){
    if(!near) {
      for(let i=0;i<4;i++) cable(12+i*27,265-i*48,5+i,180)
      steel(982,381,51,1840)
      collar(982,950,51)
      collar(982,380,51);line([[1010,427],[819,427],[819,474]],ink,24)
      rect(738,452,162,412,ink);rect(745,461,146,392,'#263947')
      rect(751,466,137,382,ink)
      for(let i=0;i<3;i++){
        const cy=541+i*118
        dot(819,cy,55,'#233640');dot(819,cy,50,'#081322')
        dot(819,cy,43,['#9b130e','#382624','#0e353a'][i])
        if(i===0) light(819,cy,40,'#ff3a16')
        line([[766,cy-22],[791,cy-50],[847,cy-50],[875,cy-22]],'#436875',5)
      }
    } else {
      steel(-162,0,195,2000)
      for(const y of [345,402,815,1405,1426])collar(-162,y,195)
      for(let i=0;i<4;i++)cable(-180+i*9,530,16,75+i*19)
      for(let i=0;i<5;i++)line([[-160,1622+i*76],[27,1550+i*76]],'#c47928',36)
    }
  }
  if(id==='skywalk'){
    if(!near) sign(264,222,540,'ทางออก','Exit','1')
    else {
      steel(1063,0,120,2020)
      for(const y of [627,1332,1525])collar(1063,y,120)
      line([[1031,0],[1031,399],[1072,435]],ink,24)
      line([[1023,0],[1023,400],[1065,440]],edge,3)
    }
  }
  if(id==='metro'){
    if(!near) {
      c.save(); c.translate(79,0)
      steel(147,530,48,992)
      collar(147,1394,48)
      rect(72,370,199,352,ink);rect(78,376,187,340,'#36557e')
      rect(83,381,177,330,'#0f3265')
      text('M',171,524,142,'#ffecc9','center')
      rect(86,554,171,152,'#f7ddb2')
      text('สุขุมวิท',171,603,37,ink,'center')
      text('Sukhumvit',171,641,26,ink,'center')
      text('BL22',171,689,34,ink,'center')
      rect(108,1508,126,18,ink)
      c.restore()
    }else{
      for(let x=-120;x<1400;x+=560) {
        steel(x,1669,74,400);collar(x,1669,74)
        rect(x,1706,74,22,'#cc712c')
      }
      steel(-265,1612,1630,57)
      rect(-265,1613,1630,5,'#a1bfc3')
    }
  }
  if(id==='park'){
    if(!near) {
      // cast-iron park lamp and water-side seat
      steel(902,588,37,832)
      c.save();c.translate(0,199)
      c.restore()
      steel(891,1170,59,282)
      for(const y of [1150,1190,1403,1428])collar(891,y,59)
      line([[922,397],[922,336],[867,276],[739,276],[700,312]],ink,35)
      line([[940,356],[876,261],[737,261],[690,303]],edge,5)
      line([[633,341],[672,315],[744,315],[786,341]],ink,45)
      rect(625,344,173,23,ink)
      c.save();c.shadowColor='#ff8025';c.shadowBlur=72
      for(let i=0;i<5;i++)rect(643,362,136,16,'#ffb43a')
      rect(653,362,116,13,cream);c.restore()
      for(let i=0;i<32;i++){
        let y=1460+i*11;rect(921-rand()*53,y,rand()*68,rand()*10,'#2022348c')
      }
      for(const x of [-156,237]){
        line([[x,1350],[x+10,1450],[x-15,1514]],ink,21)
        line([[x+9,1450],[x+32,1462],[x+49,1512]],ink,17)
      }
      for(let i=0;i<5;i++){
        let y=1340+24*i;rect(-212,y,510,21,ink)
        rect(-212,y,510,4,i===4?'#d39256':'#563c32')
      }
    } else {
      // arcing branches, with lance-shaped leaves clustered along each stem
      for(const [x,y,dx,dy] of [[-300,-40,910,105],[-225,-70,460,580],[1320,-105,-605,420],[1269,100,-166,497]]) {
        const pos=t=>[x+t*dx,y+t*dy+Math.sin(t*Math.PI)*77]
        for(let i=0;i<25;i++){
          const [u,v]=pos(i/25)
          line([[u,v],pos((i+1)/25)],ink,55-2*i)
          for(let j=0;j<9;j++) {
            let a=rand()*5-.7, d=rand()*142, len=38+rand()*104
            let X=u+Math.cos(a)*d,Y=v+Math.sin(a)*d
            line([[u,v],[X,Y]],ink,3)
            c.save(); c.translate(X,Y);c.rotate(a)
            c.fillStyle=['#06131c','#081927','#03101c','#0a2931'][j%4]
            c.beginPath();c.moveTo(0,0);c.quadraticCurveTo(len*.3,-len*.32,len,0)
            c.quadraticCurveTo(len*.5,len*.27,0,0);c.fill()
            if(rand()<.18)line([[len*.2,len*.07],[len*.5,len*.12],[len,0]],'#2e6265',2)
            c.restore()
          }
        }
      }
    }
  }
  // Speckle clipped to painted objects, so transparent pixels stay transparent.
  c.globalCompositeOperation='source-atop'
  for(let i=0;i<42000;i++) rect(rand()*1600-260,rand()*1920,rand()*3,rand()*5,
    i%2?'#eacab422':'#020b1d44')
  c.globalCompositeOperation='source-over'
}
