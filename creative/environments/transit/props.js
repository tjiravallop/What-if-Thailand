// Occluding fixtures are illustrative staging elements. No physical rail in aerial views.
function fixtures(id,layer,c) {
  const near=layer===2
  function rect(x,y,w,h,col){c.fillStyle=col;c.fillRect(x,y,w,h)}
  const dark='#0d2231', trim='#577585'
  function pole(x,w){
    const g=c.createLinearGradient(x,0,x+w,0)
    for(const [p,v] of [[0,dark],[.16,trim],[.24,'#274658'],[.7,dark],[.96,'#182d3b'],[1,'#f6b464']])g.addColorStop(p,v)
    rect(x,0,w,1920,g)
    for(const y of [425,1600]){
      rect(x-4,y,w+8,22,dark);rect(x-4,y,w+8,3,trim)
    }
  }
  function board(label,x,width){
    for(const u of [x+26,x+width-30])rect(u,0,6,172,dark)
    rect(x,161,width,103,dark);rect(x+4,165,width-8,95,'#315264')
    rect(x+8,169,width-16,87,'#102938');rect(x+8,169,8,87,'#50c4af')
    c.fillStyle='#ffe3af';c.font='bold 40px Thai, sans-serif'
    c.fillText(label,x+32,230,width-57)
  }
  function rail(y){
    for(let x=-161;x<1360;x+=451)rect(x,y,42,360,dark)
    rect(-260,y,1600,43,dark);rect(-260,y,1600,6,'#ca8e5c');rect(-260,y+11,1600,8,trim)
  }
  if(id==='aerial'){
    const x=near?1080:0,y=near?165:1640
    c.save();c.translate(x,y);c.scale(1.8,1)
    const g=c.createRadialGradient(0,0,20,0,0,450)
    g.addColorStop(0,near?'#ffb9814f':'#8badca45');g.addColorStop(1,'#aabdd200')
    rect(-460,-460,920,920,g);c.restore()
  }else if(near){
    if(['skywalk','pier'].includes(id))rail(1835)
    else pole(['stairs','win','bus'].includes(id)?1056:-90,117)
  }else if(id==='skywalk'){
    rect(-260,0,1600,41,dark);rect(-260,41,1600,5,trim)
    rect(40,0,23,2100,dark)
  }else if(id==='condo'){
    for(const x of [39,978]){
      rect(x,1347,48,144,dark);rect(x,1361,48,17,'#fed498')
    }
  }else{
    const labels={e4:'E4   อโศก  Asok',stairs:'ขึ้นชานชาลา',bus:'ป้ายรถเมล์',pier:'ท่าเรือ',win:'วินมอเตอร์ไซค์'}
    board(labels[id],108,id==='e4'?393:330)
  }
}
