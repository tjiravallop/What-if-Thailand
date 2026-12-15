// Source coordinates stay in pixels of the two transparent sheets.
// "body" follows the collar and back of the neck, not a straight crop.
// An entry pairs one costume with its own A and B head at the ear pivot.
const cast = [
  {id:'01',label:'สาวออฟฟิศ',role:'OFFICE WORKER',color:'#ad3e23',
   range:[0,288],cx:143,ear:[145,133],face:[156,121,205],
   body:'M0 202H122L140 187 145 149 161 146 178 183 173 201 210 208H288V1024H0Z',
   alt:[0,432,146,431,.355],offset:[0,0]},
  {id:'02',label:'ชายวัยทำงาน',role:'COMMUTER',color:'#006c6c',
   range:[288,573],cx:439,ear:[441,96],face:[451,84,169],
   body:'M288 150H416L424 148 433 111 455 107 476 151 474 161 506 166H580V1024H288Z',
   alt:[432,854,565,426,.35],offset:[0,0]},
  {id:'03',label:'ชายสูงวัย',role:'SHOPKEEPER',color:'#ad3e23',
   range:[580,912],cx:742,ear:[741,174],face:[766,163,186],
   body:'M580 208H725L732 207 744 188 765 189 797 231 810 240H912V1024H580Z',
   alt:[854,1296,984,440,.354],offset:[0,0]},
  {id:'04',label:'เด็กนักเรียน',role:'SCHOOLBOY',color:'#9d5a0a',
   range:[912,1183],cx:1045,ear:[1036,357],face:[1049,340,187],
   body:'M912 403H1028L1036 395 1042 367 1059 371 1078 399 1095 408H1183V1024H912Z',
   alt:[1296,1700,1443,454,.38],offset:[0,0]},
  {id:'05',label:'เจ้าหน้าที่ รปภ.',role:'TRANSIT SECURITY',color:'#175272',
   range:[1183,1536],cx:1348,ear:[1347,105],face:[1354,85,200],
   body:'M1183 155H1318L1327 152 1330 112 1354 112 1393 157 1421 163H1536V1024H1183Z',
   alt:[1700,2172,1861,427,.345],offset:[-7,2]}
];

function drawActor(ctx,person,b) {
  const [x,right]=person.range, w=right-x
  ctx.save()
  if(b)ctx.clip(new Path2D(person.body))
  ctx.drawImage(art.a,x,0,w,1024,x,0,w,1024)
  ctx.restore()
  if(!b)return
  const [u,v,px,py,k]=person.alt
  ctx.save()
  ctx.translate(person.ear[0]+person.offset[0],person.ear[1]+person.offset[1])
  ctx.scale(k,k)
  ctx.drawImage(art.b,u,0,v-u,724,u-px,-py,v-u,724)
  ctx.restore()
}

// A clean 400 x 1080 transparent cutout with a common shoe baseline.
function character(person,b) {
  const cv=document.createElement('canvas')
  cv.width=400;cv.height=1080
  const c=cv.getContext('2d')
  c.translate(200-person.cx,32)
  drawActor(c,person,b)
  return cv
}
function faceIcon(c,p,b,x,y,size){
  const [fx,fy,span]=p.face
  c.save()
  c.beginPath();c.rect(x,y,size,size);c.clip()
  c.translate(x+size/2,y+size/2)
  c.scale(size/span,size/span)
  c.translate(-fx,-fy)
  drawActor(c,p,b)
  c.restore()
}
function drawSheet(cv,selection){
  const c=cv.getContext('2d')
  const ink='#102629',paper='#f4ecdb',teal='#55d7c7',red='#e85322'
  const fill=(col,x,y,w,h)=>{c.fillStyle=col;c.fillRect(x,y,w,h)}
  function label(txt,x,y,size,col=ink,align='left',weight=700,lang='Arial,sans-serif'){
    c.font=weight+' '+size+'px '+lang
    c.fillStyle=col;c.textAlign=align;c.fillText(txt,x,y)
  }
  cv.width=1800;cv.height=1490
  fill(ink,0,0,1800,1490)
  fill(red,34,32,85,79)
  label('F3',76,91,51,paper,'center',900)
  label('WHAT IF THAILAND',146,80,52,paper,'left',900)
  label('SIGNAL STUDIO     /     CHARACTER SHEET     +     01',149,109,17,teal)
  label('อโศก   /   ผู้คนบนชานชาลา',1760,78,40,paper,'right',700,'Thai,sans-serif')
  label('ASOK      •      BANGKOK      /      18.00',1760,109,17,teal,'right')
  for(const [i,p] of cast.entries()){
    const x=32+i*348,mid=x+172,b=selection[i]
    fill(paper,x,143,344,1078)
    fill('#ebe1cc',x,143,344,63)
    label('F3.'+p.id,x+18,185,26,p.color)
    label(p.role,x+326,184,17,ink,'right')
    for(let j=0;j<10;j++){
      fill('#cfc2aa',x,1084-j*91,j%2?10:16,2)
      fill('#cfc2aa',x+344-(j%2?10:16),1084-j*91,j%2?10:16,2)
    }
    fill('#cfc2aa',x,1125,344,2)
    c.save()
    c.translate(mid,1124)
    c.scale(.89,.89)
    c.fillStyle='#18242228';c.beginPath()
    c.ellipse(0,-1,119,9,0,0,2*Math.PI);c.fill()
    c.translate(-p.cx,-1000)
    drawActor(c,p,b)
    c.restore()
    label(p.label,mid,1190,34,ink,'center',700,'Thai,sans-serif')
    for(let n=0;n<2;n++){
      const left=x+174*n,selected=Number(b)===n
      fill(selected?teal:'#435659',left,1227,170,198)
      fill('#ebe1cc',left+4,1231,162,151)
      faceIcon(c,p,Boolean(n),left+11,1233,148)
      label(n?'B':'A',left+85,1413,23,selected?ink:paper,'center')
    }
  }
  label('05   COSTUMES      /      10   HEAD OPTIONS',34,1466,19,teal)
  label('F3     +     CAST STUDY     /     V1',1765,1466,19,paper,'right')
}
