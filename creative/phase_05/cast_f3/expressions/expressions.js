const names=['ตกใจ','ร้องไห้','กลัว','โกรธ','กังวล']
const keys=['shock','cry','fear','anger','worry']
const group=atlas.group,people=cast.slice(group*5,group*5+5)
const canvas=(w,h)=>Object.assign(document.createElement('canvas'),{width:w,height:h})
const el=id=>document.getElementById(id)
const idFor=(i,v)=>people[i].id+v.toUpperCase()
async function loadImage(src){
  const img=new Image()
  img.src=src
  await img.decode()
  return img
}

// Use connected ink instead of rectangular fifths. Some profiles and hats
// enter the neighbouring cell, and transparent gutters vary between rows.
function splitAtlas(image,anchors){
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
  if(frames.length!==25)throw Error('Expected 25 separate heads, found '+frames.length)
  frames.sort((a,b)=>a.top+a.bottom-b.top-b.bottom)
  return names.map((_,row)=>frames.slice(row*5,row*5+5).sort((a,b)=>a.left-b.left).map((box,i)=>{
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
    const [earX,earY,targetWidth,adjustments]=anchors[i]
    const [dx,dy]=adjustments?.[row]||[0,0]
    return {img,x:earX+2+dx,y:earY+2+dy,scale:targetWidth/width}
  }))
}

let bodyArt,heads
function base(i){
  const p=people[i],cv=canvas(400,1080),c=cv.getContext('2d')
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
function render(i,v,row,type='full',degrees=0){
  const p=people[i],f=heads[v][row][i]
  const crop=type==='head',cv=crop?canvas(400,400):canvas(400,1080)
  const c=cv.getContext('2d')
  if(type==='full')c.drawImage(base(i),0,0)
  if(crop)c.translate(170,232)
  else c.translate(200-p.cx+p.ear[0]+p.offset[0],32+p.ear[1]+p.offset[1])
  c.rotate(degrees*Math.PI/180)
  // Use one framing per person so the head stays the same width on a swap.
  const zoom=crop?Math.min(...heads[v].map(frames=>{
    const h=frames[i]
    return Math.min(1.2,156/h.x,217/h.y,215/(h.img.width-h.x),151/(h.img.height-h.y))/h.scale
  })):1
  const k=f.scale*zoom
  c.scale(k,k);c.imageSmoothingQuality='high'
  c.drawImage(f.img,-f.x,-f.y)
  return cv
}

function sheet(v,withBody=false){
  const cv=canvas(1600,1740),c=cv.getContext('2d')
  c.fillStyle='#0d2225';c.fillRect(0,0,1600,1740)
  const text=(msg,x,y,font,color,align='left')=>{
    c.font=font;c.fillStyle=color;c.textAlign=align;c.fillText(msg,x,y)
  }
  text('WHAT IF THAILAND',44,68,'900 44px Arial','#fff3d8')
  text('F3   /   ASOK     •     EXPRESSION LIBRARY',46,99,'bold 18px Arial','#67d8ca')
  text('0'+(group+1)+v.toUpperCase()+'   /   '+sets[group].title,1555,80,'bold 40px Thai','#fff3d8','right')
  names.forEach((name,j)=>text(name,303+j*277,171,'bold 33px Thai','#72dfce','center'))
  people.forEach((person,i)=>{
    const y=198+i*300
    text(idFor(i,v),88,y+164,'bold 43px Arial','#ffab64','center')
    for(let row=0;row<5;row++){
      const x=169+277*row
      c.fillStyle='#f6ead4';c.fillRect(x,y,270,291)
      if(withBody){
        const p=render(i,v,row)
        c.drawImage(p,200-person.cx+person.ear[0]-96,32+person.ear[1]-123,231,248,x,y,270,291)
      }else{
        const p=render(i,v,row,'head')
        c.drawImage(p,x-7,y+2,285,285)
      }
    }
  })
  return cv
}

let index=0,variant='a',row=0
const pitches=Array(10).fill(0)
const selected=()=>index+(variant==='a'?0:5)
const angle=()=>pitches[selected()]
function picture(type){return render(index,variant,row,type,angle())}
function save(cv,name){
  cv.toBlob(blob=>{
    const a=document.createElement('a')
    a.href=URL.createObjectURL(blob);a.download=name+'.png'
    a.click();setTimeout(()=>URL.revokeObjectURL(a.href),5000)
  })
}
function refresh(){
  const who=idFor(index,variant)
  el('name').textContent=who+'  /  '+people[index].label
  el('degree').textContent=angle()+'°'
  el('angle').value=angle()
  el('pose').replaceChildren(picture('full'))
  el('portrait').replaceChildren(picture('head'))
  el('feeling').textContent=names[row]
  Array.from(el('faces').children).forEach((btn,j)=>btn.setAttribute('aria-pressed',j===row))
  Array.from(el('people').children).forEach((btn,j)=>btn.setAttribute('aria-pressed',j===selected()))
}
function choose(i,v){
  index=i;variant=v
  el('faces').replaceChildren()
  names.forEach((name,j)=>{
    const btn=document.createElement('button')
    btn.append(render(i,v,j,'head'),name)
    btn.onclick=()=>{row=j;refresh()}
    el('faces').append(btn)
  })
  refresh()
}
async function start(){
  const [,body,a,b]=await Promise.all([document.fonts.load('bold 36px Thai'),loadImage(atlas.body),loadImage(atlas.a.image),loadImage(atlas.b.image)])
  bodyArt=body
  heads={a:splitAtlas(a,atlas.a.frames),b:splitAtlas(b,atlas.b.frames)}
  for(const v of ['a','b'])people.forEach((p,i)=>{
    const btn=document.createElement('button')
    btn.textContent=idFor(i,v);btn.title=p.label
    btn.onclick=()=>choose(i,v)
    el('people').append(btn)
  })
  el('angle').oninput=event=>{pitches[selected()]=event.target.valueAsNumber;refresh()}
  el('reset').onclick=()=>{pitches[selected()]=0;refresh()}
  for(const type of ['head','layer','full','base']){
    el(type).onclick=()=>{
      const id=idFor(index,variant)
      if(type==='base')return save(base(index),'F3_'+people[index].id+'_base')
      save(picture(type),'F3_'+id+'_'+keys[row]+'_'+type+(angle()?'_'+angle()+'deg':''))
    }
  }
  el('sheet').onclick=()=>save(sheet(variant),'F3_0'+(group+1)+variant.toUpperCase()+'_faces')
  el('title').textContent='0'+(group+1)+'  /  '+sets[group].title
  choose(0,'a')
  el('loading').hidden=true;el('editor').hidden=false;window.ready=true
}
start().catch(error=>{el('loading').textContent=error.message;console.error(error)})
