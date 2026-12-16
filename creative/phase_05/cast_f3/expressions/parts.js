const names=['ตกใจ','ร้องไห้','กลัว','โกรธ','กังวล','ยิ้มเจ้าเล่ห์','ยิ้มมีความสุข','หัวเราะ','ฝืนกลั้น']
const keys=['shock','cry','fear','anger','worry','smirk','happy','laugh','strain']
const canvas=(w,h)=>Object.assign(document.createElement('canvas'),{width:w,height:h})
const el=id=>document.getElementById(id)
async function loadImage(src){
  const img=new Image()
  img.src=src
  await img.decode()
  return img
}

// Use connected ink instead of rectangular fifths. Some profiles and hats
// enter the neighbouring cell, and transparent gutters vary between rows.
function splitComponents(image,rows){
  const w=image.width,h=image.height
  const ctx=canvas(w,h).getContext('2d')
  ctx.drawImage(image,0,0)
  const data=ctx.getImageData(0,0,w,h).data
  const labels=new Int32Array(w*h),stack=new Int32Array(w*h)
  let serial=0
  const frames=[]
  for(let i=0;i<labels.length;i++){
    if(labels[i]||data[i*4+3]<60)continue
    labels[i]=++serial
    let n=1,left=w,top=h,right=0,bottom=0
    stack[0]=i
    for(let q=0;q<n;q++){
      const j=stack[q],x=j%w,y=Math.floor(j/w)
      left=Math.min(x,left);right=Math.max(x,right)
      top=Math.min(y,top);bottom=Math.max(y,bottom)
      for(const k of [j-w,j-1,j+1,j+w]){
        if(!labels[k]&&data[k*4+3]>=60&&Math.abs(k%w-x)<=1){
          labels[k]=serial;stack[n++]=k
        }
      }
    }
    if(n>1500)frames.push({serial,left,top,right,bottom})
  }
  if(frames.length!==5*rows)throw Error('Expected '+(5*rows)+' separate sprites, found '+frames.length)
  frames.sort((a,b)=>a.top+a.bottom-b.top-b.bottom)
  return Array.from({length:rows},(_,row)=>frames.slice(row*5,row*5+5).sort((a,b)=>a.left-b.left).map(box=>{
    const {left,right,top,bottom,serial}=box
    const width=right-left+1,height=bottom-top+1
    const img=canvas(width+4,height+4)
    const dest=img.getContext('2d')
    const pixels=dest.createImageData(img.width,img.height)
    for(let y=top-2;y<=bottom+2;y++)for(let x=left-2;x<=right+2;x++){
      if(x<0||y<0||x>=w||y>=h)continue
      const k=y*w+x
      if(labels[k]!==serial){
        if(labels[k]||![k-1,k+1,k+w,k-w].some(j=>labels[j]===serial))continue
      }
      const offset=((y-top+2)*img.width+x-left+2)*4
      pixels.data.set(data.subarray(4*k,4*k+4),offset)
    }
    dest.putImageData(pixels,0,0)
    return {img,width,height,left,top}
  }))
}
function splitAtlas(image,anchors){
  return splitComponents(image,5).map((frames,row)=>frames.map(({img,width},i)=>{
    const [earX,earY,targetWidth,adjustments,framing=1]=anchors[i]
    const [dx,dy]=adjustments?.[row]||[0,0]
    return {img,x:earX+2+dx,y:earY+2+dy,scale:targetWidth/width,framing}
  }))
}

// Anchor the new artwork relative to the original ear position. Use the
// quietest of the original frames (worry) to estimate face proportions.
async function loadFaces(image,anchors,plus){
  const originals=splitAtlas(image,anchors)
  const more=splitComponents(await loadImage(plus.image),4)
  const faces=more.map((line,r)=>line.map(({img,width,height},i)=>{
    const ref=originals[4][i]
    const [dx,dy,scale=1]=plus.adjust?.[i]||[0,0]
    const [rx,ry]=plus.rows?.[r]?.[i]||[0,0]
    const x=2+width*((ref.x-2)/(ref.img.width-4)+dx+rx)
    const y=2+height*((ref.y-2)/(ref.img.height-4)+dy+ry)
    return {img,x,y,scale:anchors[i][2]*scale/width,framing:ref.framing}
  }))
  return originals.concat(faces)
}

// Four columns in the order used by both editors and the exported PNG files.
function plusSheet(ids,face,subtitle){
  const cv=canvas(1600,1930),c=cv.getContext('2d')
  c.fillStyle='#0d2225';c.fillRect(0,0,cv.width,cv.height)
  c.fillStyle='#fff3d8';c.font='900 44px Arial';c.fillText('WHAT IF THAILAND',42,65)
  c.font='bold 20px Arial';c.fillStyle='#7fe4d4';c.fillText('F3   /   ASOK     •     EXPRESSIONS    06 – 09',45,102)
  c.textAlign='right';c.fillStyle='#fff3d8';c.font='bold 38px Thai'
  c.fillText(subtitle,1554,78,880)
  c.textAlign='center'
  names.slice(5).forEach((name,j)=>{
    const x=174+j*346
    c.fillStyle='#7fe4d4';c.font='bold 35px Thai';c.fillText(name,x+170,171)
    ids.forEach((id,i)=>{
      const y=198+i*338
      if(!j){
        c.font='bold 42px Arial';c.fillStyle='#ffb46d';c.fillText(id,84,y+175)
      }
      c.fillStyle='#f6ead4';c.fillRect(x,y,338,330)
      c.drawImage(face(i,j+5),x+4,y,330,330)
    })
  })
  return cv
}

function drawBase(bodyArt,p){
  const cv=canvas(400,1080),c=cv.getContext('2d')
  c.translate(200-p.cx,32)
  c.save()
  if(p.edgeMask)c.clip(new Path2D(p.edgeMask))
  c.clip(new Path2D(p.body))
  const [left,right]=p.range
  c.drawImage(bodyArt,left,0,right-left,1024,left,0,right-left,1024)
  c.restore()
  if(p.shadow){c.fillStyle='#201916';c.fill(new Path2D(p.shadow))}
  return cv
}
function drawExpression(frames,i,row,type,degrees,p,body){
  const f=frames[row][i]
  const crop=type==='head',cv=crop?canvas(400,400):canvas(400,1080)
  const c=cv.getContext('2d')
  if(type==='full')c.drawImage(body,0,0)
  if(crop)c.translate(170,232)
  else c.translate(200-p.cx+p.ear[0]+p.offset[0],32+p.ear[1]+p.offset[1])
  c.rotate(degrees*Math.PI/180)
  // Use one framing per person so the head stays the same width on a swap.
  const zoom=crop?Math.min(...frames.map(line=>{
    const h=line[i]
    return Math.min(1.2,156/h.x,217/h.y,215/(h.img.width-h.x),151/(h.img.height-h.y))/h.scale
  })):1
  const k=f.scale*zoom*(crop?f.framing:1)
  c.scale(k,k);c.imageSmoothingQuality='high'
  c.drawImage(f.img,-f.x,-f.y)
  return cv
}

function save(cv,name){
  cv.toBlob(blob=>{
    const a=document.createElement('a')
    a.href=URL.createObjectURL(blob);a.download=name+'.png'
    a.click();setTimeout(()=>URL.revokeObjectURL(a.href),5000)
  })
}
