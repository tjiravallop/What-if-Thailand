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
 [3,954,791,1,.44],[8,1085,799,-1,.46],[4,src.rearX??1440,805,-1,.48],
 [9,140,875,1,.58],[2,829,890,1,.63],[6,1786,895,-1,.61],
 [7,649,1020,-1,.75],[0,1310,1040,1,.81],
 [5,395,1195,1,1.06],[1,1575,1240,-1,1.12]
]
const tall=[
 [3,125,1385,1,.75],[8,414,1390,-1,.68],[4,665,1400,1,.73],[6,960,1420,-1,.74],
 [9,265,1690,1,.91],[2,548,1710,1,.98],[7,802,1730,-1,.95],
 [0,120,2160,1,1.31],[5,508,2290,-1,1.31],[1,935,2200,-1,1.29]
]
function groupIndex(){return groups.findIndex(g=>g.includes(active))}
function scene(vertical,clear=false,group=groupIndex()){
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
    const cvActor=actor(groups[group][i]),ink=cvActor.getContext('2d')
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
  c.fillText((src.title||'ตัวประกอบ')+'   /   '+code(start)+' – '+code(start+4),1550,77)
  c.textAlign='center';c.font='bold 32px Thai';c.fillStyle='#67d8ca'
  names.slice(0,5).forEach((s,j)=>c.fillText(s,303+j*277,171))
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

function extraCatalog(start){
  return plusSheet(looks.slice(start,start+5).map((_,i)=>code(i+start)),
    (i,r)=>actor(i+start,'head',{r,b:i+start,a:0}),
    (src.title||'ตัวประกอบ')+'   /   '+code(start)+' – '+code(start+4))
}

function redrawScene(){
  if(groups.length>1)el('crew').textContent='กลุ่ม '+(groupIndex()+1)+'   ·   '+groups[groupIndex()].map(code).join('  ')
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
  el('outfit').replaceChildren()
  outfits.forEach((p,b)=>{
    if(compatible(i,b))el('outfit').add(new Option(p.id+'  ·  '+p.label,b))
  })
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
  heads=await Promise.all(images.map((img,j)=>loadFaces(img,src.anchors[j],src.plus[j])))
  platform=await loadImage(src.platform)
  bases=await buildBases()
  looks.forEach((look,i)=>{
    const btn=document.createElement('button')
    btn.title=look;btn.append(actor(i,'head',{r:4,b:i,a:0}),code(i))
    btn.onclick=()=>choose(i);el('people').append(btn)
  })
  el('outfit').onchange=e=>{state[active].b=Number(e.target.value);refresh()}
  el('angle').oninput=e=>{state[active].a=e.target.valueAsNumber;refresh()}
  el('vertical').onchange=redrawScene
  el('more').onclick=()=>{
    const start=Math.floor(active/5)*5
    save(extraCatalog(start),'F3_'+code(start)+'-'+code(start+4)+'_plus')
  }
  function mix(choices){
    for(const i of groups[groupIndex()])state[i].r=choices.splice(Math.floor(Math.random()*choices.length),1)[0]
    refresh()
  }
  el('mix').onclick=()=>mix([0,0,0,1,2,2,2,3,4,4])
  el('mixMore').onclick=()=>mix([5,5,6,6,6,6,7,7,7,8])
  if(groups.length>1){
    el('next').hidden=false
    el('next').onclick=()=>choose(groups[(groupIndex()+1)%groups.length][0])
  }
  el('reset').onclick=()=>{state=defaults();el('vertical').checked=false;choose(0)}
  for(const kind of ['base','full','layer','head']){
    el(kind).onclick=()=>save(kind==='base'?bases[state[active].b]:actor(active,kind),filename(active,kind))
  }
  for(const kind of ['scene','cutout'])el(kind).onclick=()=>{
    const vertical=el('vertical').checked
    save(scene(vertical,kind==='cutout'),'F3_'+(groups.length>1?'tourists_'+(groupIndex()+1)+'_':'')+kind+(vertical?'_9x16':'_16x9'))
  }
  choose(0)
  el('loading').hidden=true;el('editor').hidden=false;window.ready=true
}
start().catch(error=>{el('loading').textContent=error.message;console.error(error)})
