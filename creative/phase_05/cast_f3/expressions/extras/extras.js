// Order also pairs each head with a different initial costume, regardless of screen order.
const outfits=[
 [14,'เชิ้ตขาว · แก้วชา'],[1,'เชิ้ตครีม · แฟ้มแดง'],[27,'เสื้อลายดอก'],[10,'ผ้าซิ่น · ร่มแดง'],[8,'ผ้ากันเปื้อน'],
 [13,'เชิ้ตผูกไท'],[3,'เชิ้ตลายตาราง'],[9,'แจ็กเก็ต · กล้อง'],[2,'เชิ้ตเขียวเข้ม'],[26,'โปโลเหลือง']
].map(([n,label])=>({...cast[n-1],label}))
const looks=['บ๊อบกิ๊บแดง','มวยต่ำ แว่นตาแมว','ผมสั้นสีน้ำตาลแดง','ผมลอนแซมเงิน','หางม้าผูกยางสีเหลือง',
 'แสกกลาง แว่นเหลี่ยม','ผมเกรียน เคราเต็ม','ผมหยักศกสีน้ำตาล','ผมเสยแซมเงิน หนวดบาง','ผมหยิกสั้น']
const code=i=>'C'+String(i+1).padStart(2,'0')
const defaults=()=>[2,0,1,4,3,2,3,0,4,2].map((r,b)=>({r,b,a:0}))
let state=defaults(),active=0,heads,bases,platform
function actor(i,kind='full',{r,b,a}=state[i]){
  return drawExpression(heads[Math.floor(i/5)],i%5,r,kind,a,outfits[b],bases[b])
}
function filename(i,kind,{r,b,a}=state[i]){
  const suit=outfits[b].id
  if(kind==='base')return 'F3_'+suit+'_base'
  return 'F3_'+code(i)+'_'+(kind==='head'?'':suit+'_')+keys[r]+'_'+kind+(a?'_'+a+'deg':'')
}

// Actor, floor x/y, facing direction and scale in output pixels. Keep the
// heads of the back row visible, with nearer bodies crossing the frame edge.
const wide=[
 [3,954,791,1,.44],[8,1085,799,-1,.46],[4,1440,805,-1,.48],
 [9,140,875,1,.58],[2,829,890,1,.63],[6,1786,895,-1,.61],
 [7,649,1020,-1,.75],[0,1310,1040,1,.81],
 [5,395,1195,1,1.06],[1,1575,1240,-1,1.12]
]
const tall=[
 [3,125,1385,1,.75],[8,414,1390,-1,.68],[4,665,1400,1,.73],[6,960,1420,-1,.74],
 [9,265,1690,1,.91],[2,548,1710,1,.98],[7,802,1730,-1,.95],
 [0,120,2160,1,1.31],[5,508,2290,-1,1.31],[1,935,2200,-1,1.29]
]
function scene(vertical,clear=false){
  const cv=vertical?canvas(1080,1920):canvas(1920,1080)
  const c=cv.getContext('2d'),w=cv.width,h=cv.height
  c.imageSmoothingQuality='high'
  if(!clear){
    const k=h/platform.height
    c.drawImage(platform,(w-platform.width*k)/2,0,platform.width*k,h)
    const fade=c.createLinearGradient(0,0,0,h)
    fade.addColorStop(0,'#00142780');fade.addColorStop(.52,'#031b3644');fade.addColorStop(1,'#051928aa')
    c.fillStyle=fade;c.fillRect(0,0,w,h)
  }
  for(const [i,x,y,dir,k] of vertical?tall:wide){
    const cvActor=actor(i),ink=cvActor.getContext('2d')
    if(!clear){
      ink.globalCompositeOperation='source-atop'
      ink.fillStyle=y/h<.77?'#08305960':y/h<.94?'#09284c30':'#09264712'
      ink.fillRect(0,0,400,1080)
    }
    c.save();c.translate(x,y);c.scale(dir*k,k)
    if(!clear){
      c.save();c.scale(1,-.65);c.globalAlpha=.22
      c.drawImage(cvActor,-200,-1032);c.restore()
      c.save();c.scale(1,.12)
      const shade=c.createRadialGradient(0,0,0,0,0,210)
      shade.addColorStop(0,'#010818f0');shade.addColorStop(1,'#04193200')
      c.fillStyle=shade;c.fillRect(-210,-210,420,420);c.restore()
    }
    c.drawImage(cvActor,-200,-1032)
    c.restore()
  }
  return cv
}

function catalog(start){
  const cv=canvas(1600,1740),c=cv.getContext('2d')
  c.fillStyle='#0d2225';c.fillRect(0,0,1600,1740)
  c.font='900 44px Arial';c.fillStyle='#fff3d8';c.fillText('WHAT IF THAILAND',44,68)
  c.font='bold 18px Arial';c.fillStyle='#67d8ca';c.fillText('F3   /   ASOK     •     CROWD',46,99)
  c.textAlign='right';c.font='bold 38px Thai';c.fillStyle='#fff3d8'
  c.fillText('ตัวประกอบ   /   '+code(start)+' – '+code(start+4),1550,77)
  c.textAlign='center';c.font='bold 32px Thai';c.fillStyle='#67d8ca'
  names.forEach((s,j)=>c.fillText(s,303+j*277,171))
  for(let i=start;i<start+5;i++){
    const y=198+(i-start)*300
    c.fillStyle='#ffab64';c.font='bold 43px Arial';c.fillText(code(i),85,y+154)
    for(let r=0;r<5;r++){
      const x=169+277*r
      c.fillStyle='#f6ead4';c.fillRect(x,y,270,291)
      c.drawImage(actor(i,'head',{r,b:i,a:0}),x-7,y+2,285,285)
    }
  }
  return cv
}

function redrawScene(){
  el('preview').replaceChildren(scene(el('vertical').checked))
}
function refresh(){
  const {b,r,a}=state[active]
  el('outfit').value=b;el('angle').value=a;el('degree').textContent=a+'°'
  el('name').textContent=code(active)+'  /  '+looks[active]+'  ·  '+names[r]
  el('pose').replaceChildren(actor(active))
  for(const [name,selected] of [['people',active],['faces',r]]){
    Array.from(el(name).children).forEach((btn,j)=>btn.setAttribute('aria-pressed',j===selected))
  }
  redrawScene()
}
function choose(i){
  active=i
  el('faces').replaceChildren()
  names.forEach((name,r)=>{
    const btn=document.createElement('button')
    btn.append(actor(i,'head',{r,b:i,a:0}),name)
    btn.onclick=()=>{state[i].r=r;refresh()}
    el('faces').append(btn)
  })
  refresh()
}

async function start(){
  await document.fonts.load('bold 32px Thai')
  const images=await Promise.all(src.artwork.map(loadImage))
  heads=images.map((img,j)=>splitAtlas(img,src.anchors[j]))
  platform=await loadImage(src.platform)
  const art={}
  for(const [n,url] of Object.entries(src.bodies))art[n]=await loadImage(url)
  bases=outfits.map(p=>drawBase(art[p.set||0],p))
  looks.forEach((look,i)=>{
    const btn=document.createElement('button')
    btn.title=look;btn.append(actor(i,'head',{r:4,b:i,a:0}),code(i))
    btn.onclick=()=>choose(i);el('people').append(btn)
  })
  outfits.forEach((p,b)=>el('outfit').add(new Option(p.id+'  ·  '+p.label,b)))
  el('outfit').onchange=e=>{state[active].b=Number(e.target.value);refresh()}
  el('angle').oninput=e=>{state[active].a=e.target.valueAsNumber;refresh()}
  el('vertical').onchange=redrawScene
  el('mix').onclick=()=>{
    const choices=[0,0,0,1,2,2,2,3,4,4]
    for(const s of state)s.r=choices.splice(Math.floor(Math.random()*choices.length),1)[0]
    refresh()
  }
  el('reset').onclick=()=>{state=defaults();el('vertical').checked=false;choose(0)}
  for(const kind of ['base','full','layer','head']){
    el(kind).onclick=()=>save(kind==='base'?bases[state[active].b]:actor(active,kind),filename(active,kind))
  }
  for(const kind of ['scene','cutout'])el(kind).onclick=()=>{
    const vertical=el('vertical').checked
    save(scene(vertical,kind==='cutout'),'F3_'+kind+(vertical?'_9x16':'_16x9'))
  }
  choose(0)
  el('loading').hidden=true;el('editor').hidden=false;window.ready=true
}
start().catch(error=>{el('loading').textContent=error.message;console.error(error)})
