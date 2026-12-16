const group=atlas.group,people=cast.slice(group*5,group*5+5)
const idFor=(i,v)=>people[i].id+v.toUpperCase()
let bodyArt,heads
function base(i){return drawBase(bodyArt,people[i])}
function render(i,v,row,type='full',degrees=0){
  return drawExpression(heads[v],i,row,type,degrees,people[i],type==='full'?base(i):null)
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
  names.slice(0,5).forEach((name,j)=>text(name,303+j*277,171,'bold 33px Thai','#72dfce','center'))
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

function extraCatalog(v){
  return plusSheet(people.map((_,i)=>idFor(i,v)),(i,r)=>render(i,v,r,'head'),
    sets[group].title+'   /   '+idFor(0,v)+' – '+idFor(4,v))
}

let index=0,variant='a',row=0
const pitches=Array(10).fill(0)
const selected=()=>index+(variant==='a'?0:5)
const angle=()=>pitches[selected()]
function picture(type){return render(index,variant,row,type,angle())}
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
  heads={a:await loadFaces(a,atlas.a.frames,atlas.a.plus),b:await loadFaces(b,atlas.b.frames,atlas.b.plus)}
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
  el('more').onclick=()=>save(extraCatalog(variant),'F3_0'+(group+1)+variant.toUpperCase()+'_plus')
  el('sheet').onclick=()=>save(sheet(variant),'F3_0'+(group+1)+variant.toUpperCase()+'_faces')
  el('title').textContent='0'+(group+1)+'  /  '+sets[group].title
  choose(0,'a')
  el('loading').hidden=true;el('editor').hidden=false;window.ready=true
}
start().catch(error=>{el('loading').textContent=error.message;console.error(error)})
