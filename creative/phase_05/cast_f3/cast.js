// Source coordinates stay in pixels of each pair of transparent sheets.
// "body" follows the collar and back of the neck, not a straight crop.
// An entry pairs one costume with its own A and B head at the ear pivot.
const sets=[
  {title:'ผู้คนบนชานชาลา',a:'lineup-a.png',b:'heads-b.png'},
  {title:'ผู้คนในเมือง',a:'lineup-02-a.png',b:'heads-02-b.png'},
  {title:'วัยเรียน',a:'lineup-03-a.png',b:'heads-03-b.png'},
  {title:'เจ้าหน้าที่ฉุกเฉิน',a:'lineup-04-a.png',b:'heads-04-b.png'},
  {title:'อาชีพในเมือง',a:'lineup-05-a.png',b:'heads-05-b.png'},
  {title:'ครอบครัว',a:'lineup-06-a.png',b:'heads-06-b.png'}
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
   alt:[1725,2172,1872,435,.326],offset:[0,-3]},
  {id:'11',set:2,label:'นักเรียนชาย',role:'SCHOOLBOY',color:'#ad3e23',
   shadow:'M150 132L188 148 183 163 181 177 180 163Z',
   range:[0,297],cx:147,ear:[138,121],face:[151,103,185],
   body:'M0 169H130L137 152 140 132 153 131 183 165 184 180 215 180H297V1024H0Z',
   alt:[0,412,133,407,0.309],offset:[0,0]},
  {id:'12',set:2,label:'นักเรียนหญิง',role:'SCHOOLGIRL',color:'#175272',
   shadow:'M439 171L465 183 460 201 456 218 457 199Z',
   range:[297,557],cx:429,ear:[417,155],face:[429,135,192],
   body:'M297 209H418L426 170 440 168 458 198 457 216 485 216H557V1024H297Z',
   alt:[412,885,606,415,0.292],offset:[0,0]},
  {id:'13',set:2,label:'นักศึกษาชาย',role:'UNDERGRAD',color:'#9d5a0a',
   shadow:'M720 113L754 132 747 151 740 168 743 151Z',
   range:[557,919],cx:738,ear:[707,100],face:[729,85,199],
   edgeMask:'M557 0H919V600H905V1024H557Z',
   body:'M557 151H686L694 138 707 109 721 110 746 153 740 164 774 164H919V1024H557Z',
   alt:[885,1309,1015,403,0.309],offset:[0,0]},
  {id:'14',set:2,label:'นักศึกษาหญิง',role:'UNDERGRAD',color:'#006c6c',
   shadow:'M1064 167L1097 183 1091 201 1085 219 1088 199Z',
   range:[915,1210],cx:1059,ear:[1048,154],face:[1040,131,220],
   edgeMask:'M923 0H1210V1024H915V600H923Z',
   body:'M915 211H1043L1054 165 1067 165 1091 199 1086 215 1134 215H1210V1024H915Z',
   alt:[1309,1735,1455,406,0.308],offset:[0,0]},
  {id:'15',set:2,label:'นักเต้นสตรีต',role:'STREET DANCER',color:'#ad3e23',
   shadow:'M1363 129L1404 149 1398 163 1395 179 1395 163Z',
   range:[1210,1536],cx:1373,ear:[1350,117],face:[1357,94,209],
   body:'M1210 156H1320L1337 164 1348 126 1364 123 1397 162 1395 177 1423 177H1536V1024H1210Z',
   alt:[1735,2172,1895,407,0.31],offset:[0,0]},
  {id:'16',set:3,label:'ตำรวจ',role:'POLICE OFFICER',color:'#9d5a0a',
   shadow:'M159 127L205 148 197 162 195 181 194 161Z',
   range:[0,293],cx:151,ear:[144,113],face:[164,86,193],
   body:'M0 153H136L146 123 158 121 196 162 196 175 221 175H293V1024H0Z',
   alt:[0,454,145,444,0.309],offset:[0,0]},
  {id:'17',set:3,label:'ทหาร',role:'SOLDIER',color:'#006c6c',
   shadow:'M440 168L478 181 472 196 469 214 469 195Z',
   range:[293,590],cx:438,ear:[424,153],face:[431,130,193],
   edgeMask:'M293 0H590V500H550V800H590V1024H293Z',
   body:'M293 201H421L429 166 442 164 471 196 469 206 499 206H590V1024H293Z',
   alt:[454,873,584,445,0.294],offset:[0,0]},
  {id:'18',set:3,label:'อาสากู้ภัย',role:'RESCUE VOLUNTEER',color:'#ad3e23',
   shadow:'M742 123L790 142 782 157 779 173 779 155Z',
   range:[550,910],cx:726,ear:[727,108],face:[740,90,190],
   edgeMask:'M590 0H910V1024H590V775H550V530H590Z',
   body:'M550 158H709L718 141 728 119 743 119 783 155 780 172 805 172H910V1024H550Z',
   headMask:'M873 0H1239V285L1257 302V724H873Z',alt:[873,1258,966,430,0.3],offset:[0,0]},
  {id:'19',set:3,label:'พยาบาล',role:'NURSE',color:'#175272',
   shadow:'M1041 167L1080 181 1074 198 1069 219 1071 198Z',
   range:[910,1184],cx:1047,ear:[1024,152],face:[1019,132,212],
   body:'M910 207H1017L1029 164 1042 164 1073 199 1069 212 1100 212H1184V1024H910Z',
   headMask:'M1242 0H1710V424H1697V724H1270V318L1242 291Z',alt:[1242,1710,1447,445,0.298],offset:[0,0]},
  {id:'20',set:3,label:'นักดับเพลิง',role:'FIREFIGHTER',color:'#ad3e23',
   shadow:'M1343 146L1412 165 1403 183 1395 204 1399 183Z',
   range:[1184,1536],cx:1358,ear:[1329,134],face:[1341,103,230],
   body:'M1184 185H1287L1302 170 1326 146 1344 143 1402 184 1400 187 1440 187H1536V1024H1184Z',
   headMask:'M1722 0H2172V724H1706V430L1722 389Z',alt:[1706,2172,1862,445,0.347],offset:[0,0]},
  {id:'21',set:4,label:'พนักงานโรงงาน',role:'FACTORY WORKER',color:'#175272',
   shadow:'M137 119L178 139 173 151 167 176 169 151Z',
   range:[0,275],cx:137,ear:[119,104],face:[134,90,185],
   body:'M0 154H116L125 116 136 116 172 152 168 172 204 172H275V1024H0Z',
   alt:[0,417,140,407,0.314],offset:[0,0]},
  {id:'22',set:4,label:'ช่างก่อสร้าง',role:'BUILDER',color:'#ad3e23',
   shadow:'M440 114L483 136 478 147 472 176 475 147Z',
   range:[275,583],cx:428,ear:[426,100],face:[446,85,195],
   body:'M275 157H403L415 130 422 110 439 108 477 148 473 165 511 165H583V1024H275Z',
   alt:[417,839,544,406,0.303],offset:[0,0]},
  {id:'23',set:4,label:'ไรเดอร์ส่งอาหาร',role:'FOOD COURIER',color:'#006c6c',
   shadow:'M766 132L805 150 798 166 794 182 795 165Z',
   range:[583,894],cx:740,ear:[755,118],face:[755,94,196],
   body:'M583 166H742L757 126 769 125 797 166 794 175 826 175H894V1024H583Z',
   headMask:'M839 0H1277V318H1269V724H839Z',alt:[839,1277,998,432,0.322],offset:[0,0]},
  {id:'24',set:4,label:'คนขับแท็กซี่',role:'TAXI DRIVER',color:'#175272',
   shadow:'M1098 183L1140 185 1132 198 1128 213 1129 196Z',
   range:[894,1244],cx:1069,ear:[1058,154],face:[1081,137,185],
   body:'M894 192H1044L1064 161 1080 158 1131 198 1130 205 1163 205H1244V1024H894Z',
   headMask:'M1277 0H1710V724H1277V355H1289V326H1277Z',alt:[1277,1710,1400,406,0.318],offset:[0,0]},
  {id:'25',set:4,label:'ช่างซ่อมรถ',role:'MECHANIC',color:'#ad3e23',
   shadow:'M1399 143L1439 158 1433 171 1428 200 1430 171Z',
   range:[1244,1536],cx:1394,ear:[1380,131],face:[1359,109,236],
   body:'M1244 201H1371L1382 194 1390 144 1401 140 1432 172 1428 202 1465 202H1536V1024H1244Z',
   alt:[1710,2172,1896,414,0.311],offset:[0,0]},
  {id:'26',set:5,label:'คุณพ่อ',role:'FATHER',color:'#9d5a0a',
   shadow:'M155 114L204 141 199 158 195 179 196 157Z',
   range:[0,304],cx:156,ear:[141,101],face:[162,90,192],
   body:'M0 155H126L135 139 144 111 156 113 198 158 195 175 226 175H304V1024H0Z',
   alt:[0,421,122,421,0.33],offset:[0,0]},
  {id:'27',set:5,label:'คุณแม่',role:'MOTHER',color:'#006c6c',
   shadow:'M472 167L518 185 511 205 507 226 508 204Z',
   range:[304,650],cx:469,ear:[451,154],face:[458,130,212],
   body:'M304 195H445L455 165 474 162 510 205 510 212 532 212H650V1024H304Z',
   alt:[421,855,566,447,0.341],offset:[0,0]},
  {id:'28',set:5,label:'หนูน้อยกอดไดโน',role:'LITTLE BOY',color:'#ad3e23',
   shadow:'M756 501L794 511 786 531Z',
   range:[650,892],cx:768,ear:[736,495],face:[748,456,190],
   body:'M650 523H744L752 498 766 500 788 525 797 523H892V1024H650Z',
   alt:[855,1277,991,467,0.313],offset:[0,0]},
  {id:'29',set:5,label:'พี่สาวเสื้อกันฝน',role:'BIG SISTER',color:'#753964',
   shadow:'M1044 251L1076 264 1070 282 1065 299 1067 281Z',
   range:[892,1171],cx:1038,ear:[1020,235],face:[1021,216,200],
   body:'M892 285H1024L1032 244 1047 247 1069 281 1065 290 1094 290H1171V1024H892Z',
   headMask:'M1277 0H1720V310H1716V390H1731V724H1277Z',alt:[1277,1731,1440,453,0.294],offset:[0,0]},
  {id:'30',set:5,label:'คุณตาไม้เท้า',role:'GRANDFATHER',color:'#175272',
   shadow:'M1350 133L1398 149 1387 164 1379 180 1384 163Z',
   range:[1171,1536],cx:1354,ear:[1328,119],face:[1351,97,191],
   body:'M1171 169H1321L1337 129 1352 129 1387 161 1380 181 1418 181H1536V1024H1171Z',
   headMask:'M1720 0H2172V724H1733V394H1720Z',alt:[1720,2172,1860,425,0.325],offset:[0,0]}
];

// User-controlled pitch of the detachable B head, in degrees from its source.
const pitch=Array(cast.length).fill(0)
function drawActor(ctx,person,mode) {
  if(mode==='Z')return drawInfected(ctx,person)
  const b=mode===true||mode==='B'
  const atlas=art[person.set||0]
  const [x,right]=person.range, w=right-x
  ctx.save()
  if(person.edgeMask)ctx.clip(new Path2D(person.edgeMask))
  if(b)ctx.clip(new Path2D(person.body))
  ctx.drawImage(atlas.a,x,0,w,1024,x,0,w,1024)
  ctx.restore()
  if(!b)return
  // Taper the ink shadow from the new jaw into the original collar.
  if(person.shadow){
    ctx.save()
    ctx.fillStyle='#201916'
    ctx.fill(new Path2D(person.shadow))
    ctx.restore()
  }
  const [u,v,px,py,k]=person.alt
  ctx.save()
  ctx.translate(person.ear[0]+person.offset[0],person.ear[1]+person.offset[1])
  const degrees=pitch[Number(person.id)-1]
  if(degrees)ctx.rotate(degrees*Math.PI/180)
  ctx.scale(k,k)
  if(person.headMask){
    ctx.translate(-px,-py)
    ctx.clip(new Path2D(person.headMask))
    ctx.translate(px,py)
  }
  // Limit the second atlas to its inked rows, keeping stray alpha off collars.
  const height=[atlas.b.naturalHeight,563,547,604,568,570][person.set||0]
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
  const [fx,fy,span]=b==='Z'?infectedFace(p):p.face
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
    label('F3.'+p.id+b,x+18,185,26,p.color)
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
    for(const [n,variant] of variants.entries()){
      const left=x+116*n,selected=b===variant
      fill(selected?teal:'#435659',left,1227,112,198)
      fill('#ebe1cc',left+4,1231,104,151)
      faceIcon(c,p,variant,left+4,1255,104)
      label(variant,left+56,1413,23,selected?ink:paper,'center')
    }
  }
  label('05   COSTUMES      /      A + B   HUMAN      /      Z   INFECTED',34,1466,19,teal)
  label('F3     +     CAST STUDY     /     V2',1765,1466,19,paper,'right')
}

// Overview pairs the two faces for each costume, preserving relative height.
function overview(infected=false){
  const cv=document.createElement('canvas')
  cv.width=2080;cv.height=166+687*sets.length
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
  title(infected?'อโศก  •  ก่อนและหลังติดเชื้อ  /  30 คู่':'อโศก  •  ' + cast.length + ' ชุด  /  ' + cast.length*2 + ' ลุค',2040,85,'bold 46px Thai',paper,'right')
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
      drawActor(c,p,mode?(infected?'Z':'B'):'A')
      c.restore()
      rect(cx-52,y+624,104,38,mode?ink:p.color)
      title(p.id+(mode?(infected?'Z':'B'):'A'),cx,y+651,'bold 23px Arial',paper,'center')
    }
  })
  title('ASOK     /     BANGKOK      +      18.00',35,cv.height-14,'bold 18px Arial',teal)
  return cv
}
