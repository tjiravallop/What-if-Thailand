// Source coordinates stay in pixels of each pair of transparent sheets.
// "body" follows the collar and back of the neck, not a straight crop.
// An entry pairs one costume with its own A and B head at the ear pivot.
const sets=[
  {title:'ผู้คนบนชานชาลา',a:'lineup-a.png',b:'heads-b.png'},
  {title:'ผู้คนในเมือง',a:'lineup-02-a.png',b:'heads-02-b.png'}
]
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
   alt:[1700,2172,1861,427,.345],offset:[-7,2]},
  {id:'06',set:1,label:'แพทย์ฉุกเฉิน',role:'ER DOCTOR',color:'#006c6c',
   range:[0,294],cx:147,ear:[127,114],face:[151,100,190],
   body:'M0 161H117L122 156 127 125 144 124 171 164 167 184 215 184H294V1024H0Z',
   alt:[0,416,132,397,.302],offset:[0,0]},
  {id:'07',set:1,label:'วินมอเตอร์ไซค์',role:'MOTO TAXI',color:'#ad3e23',
   range:[294,573],cx:433,ear:[420,97],face:[443,82,187],
   body:'M294 138H408L411 114 437 104 470 144 471 155 501 158H573V1024H294Z',
   headMask:"M414 0H818V724H427V322H414Z",alt:[414,818,534,376,.306],offset:[-1,-3]},
  {id:'08',set:1,label:'แม่ค้าสตรีทฟู้ด',role:'FOOD VENDOR',color:'#9d5a0a',
   edgeMask:"M573 0H910V370H917V1024H573Z",range:[573,917],cx:745,ear:[741,182],face:[741,154,210],
   body:'M573 224H725L737 220 747 192 773 196 799 229 820 236H917V1024H573Z',
   alt:[818,1295,985,403,.298],offset:[0,-5]},
  {id:'09',set:1,label:'นักศึกษาถ่ายภาพ',role:'PHOTO STUDENT',color:'#175272',
   edgeMask:"M914 0H1224V1024H919V365H914Z",range:[914,1224],cx:1065,ear:[1047,103],face:[1071,85,188],
   body:'M914 147H1039L1046 113 1065 110 1096 149 1096 169 1133 169H1224V1024H914Z',
   alt:[1295,1725,1427,388,.302],offset:[0,-3]},
  {id:'10',set:1,label:'คุณยายถือร่ม',role:'GRANDMOTHER',color:'#753964',
   range:[1224,1536],cx:1366,ear:[1356,236],face:[1367,221,196],
   body:'M1224 288H1345L1358 277 1366 240 1414 249 1415 272 1407 287 1441 290H1536V1024H1224Z',
   alt:[1725,2172,1872,435,.326],offset:[0,-3]}
];

function drawActor(ctx,person,b) {
  const atlas=art[person.set||0]
  const [x,right]=person.range, w=right-x
  ctx.save()
  if(person.edgeMask)ctx.clip(new Path2D(person.edgeMask))
  if(b)ctx.clip(new Path2D(person.body))
  ctx.drawImage(atlas.a,x,0,w,1024,x,0,w,1024)
  ctx.restore()
  if(!b)return
  const [u,v,px,py,k]=person.alt
  ctx.save()
  ctx.translate(person.ear[0]+person.offset[0],person.ear[1]+person.offset[1])
  ctx.scale(k,k)
  if(person.headMask){
    ctx.translate(-px,-py)
    ctx.clip(new Path2D(person.headMask))
    ctx.translate(px,py)
  }
  // Limit the second atlas to its inked rows, keeping stray alpha off collars.
  const height=person.set===1?563:atlas.b.naturalHeight
  ctx.drawImage(atlas.b,u,0,v-u,height,u-px,-py,v-u,height)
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
function drawSheet(cv,selection,setIndex=0){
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
  label('SIGNAL STUDIO     /     CHARACTER SHEET     +     0'+(setIndex+1),149,109,17,teal)
  label('อโศก   /   '+sets[setIndex].title,1760,78,40,paper,'right',700,'Thai,sans-serif')
  label('ASOK      •      BANGKOK      /      18.00',1760,109,17,teal,'right')
  for(const [i,p] of cast.filter(p=>(p.set||0)===setIndex).entries()){
    const x=32+i*348,mid=x+172,b=selection[cast.indexOf(p)]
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

// Overview pairs the two faces for each costume, preserving relative height.
function overview(){
  const cv=document.createElement('canvas')
  cv.width=2080;cv.height=1540
  const c=cv.getContext('2d')
  function rect(x,y,w,h,color){c.fillStyle=color;c.fillRect(x,y,w,h)}
  function title(s,x,y,font,color,align='left'){
    c.font=font;c.fillStyle=color;c.textAlign=align;c.fillText(s,x,y)
  }
  const ink='#102629',paper='#f4ecdb',teal='#69ddce'
  rect(0,0,cv.width,cv.height,ink)
  rect(34,28,80,76,'#e85322')
  title('F3',74,82,'900 47px Arial',paper,'center')
  title('WHAT IF THAILAND',140,74,'900 50px Arial',paper)
  title('SIGNAL STUDIO     /     CHARACTER LIBRARY',143,103,'bold 18px Arial',teal)
  title('อโศก  •  10 ชุด  /  20 ลุค',2040,85,'bold 46px Thai',paper,'right')
  cast.forEach((p,i)=>{
    const x=34+i%5*404,y=134+Math.floor(i/5)*687
    rect(x,y,395,676,paper)
    rect(x,y,395,64,'#e9dec7')
    title(p.id,x+18,y+44,'bold 32px Arial',p.color)
    title(p.label,x+374,y+44,'bold 30px Thai',ink,'right')
    for(let mode=0;mode<2;mode++){
      const cx=x+99+mode*197
      c.save()
      c.translate(cx,y+607);c.scale(.521,.521)
      c.translate(-p.cx,-1000)
      drawActor(c,p,Boolean(mode))
      c.restore()
      rect(cx-52,y+624,104,38,mode?ink:p.color)
      title(p.id+(mode?'B':'A'),cx,y+651,'bold 23px Arial',paper,'center')
    }
  })
  title('ASOK     /     BANGKOK      +      18.00',35,1526,'bold 18px Arial',teal)
  return cv
}
