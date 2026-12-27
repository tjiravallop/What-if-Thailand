// Build a portable idle comparison with only the required portrait sheets.
const {chromium}=require('playwright')
const fs=require('node:fs'), path=require('node:path')
const root=path.resolve(__dirname,'../..')
const frontOnly=process.argv.includes('--front')
const out=path.join(root,'output',frontOnly?'P9-R5.3':'P9-R5.2')
const read=file=>fs.readFileSync(path.resolve(root,file),'utf8')
const sheet=file=>fs.readFileSync(path.resolve(root,file)).toString('base64')
const portraits=Array(13).fill('')
portraits[0]=sheet('p9/heads-0.webp')
portraits[12]=sheet('p9/heads-12.webp')
const wardrobe=read('wardrobe.js')
 .replace('/*OUTFITS*/',()=>read('outfits.json'))
 .replace('/*SPRITES*/',()=>JSON.stringify([sheet('p5-0.webp')]))
 .replace('/*P9*/[]',()=>JSON.stringify(portraits))
 .replace("if(typeof Image==='undefined')","if(!data||typeof Image==='undefined')")
const scripts=[read('output/f3-rig.js'),wardrobe,read('p9/body/study.js')]
if(require.main!==module){module.exports=scripts;return}
if(frontOnly)scripts.push('window.frontReview=true')
const html=read('p9/body/viewer.html').replace('<!--LIBS-->',()=>scripts.map(s=>'<script>'+s+'</script>').join(''))
fs.mkdirSync(out,{recursive:true})
fs.writeFileSync(path.join(out,'review.html'),html)

;(async()=>{
 const b=await chromium.launch({executablePath:process.env.CHROMIUM||'/usr/bin/chromium',args:['--disable-gpu']})
 try{
 const p=await b.newPage({viewport:{width:480,height:850}})
 p.on('pageerror',err=>{throw err})
 await p.setContent(html)
 await p.evaluate('F3Wardrobe.ready')
 const cards=await p.evaluate(()=>{
   const c=document.createElement('canvas'),g=c.getContext('2d')
   const mint='#98dcca',sun='#ffcc70',dark='#112d30',cream='#fff1d5'
   function label(x,y,txt,size=25,col=dark,align='center'){
    g.fillStyle=col;g.font='bold '+size+'px sans-serif';g.textAlign=align;g.fillText(txt,x,y)
   }
   function row(pair,index,angle,X,Y,k,engine=P9){
    g.save();g.translate(X,Y);g.scale(k,k)
    g.beginPath();g.ellipse(0,2,37,4,0,0,7);g.fillStyle='#15363d1f';g.fill()
    engine.draw(g,{pair,motion:'idle',angle},0,0)
    g.restore()
   }
   function top(title,desc){
    g.fillStyle=dark;g.fillRect(0,0,c.width,c.height)
    label(50,63,title,32,sun,'left')
    label(c.width-50,63,desc,28,mint,'right')
   }
   const cards={}
   const send=(id)=>{
    cards[id+'.jpg']=c.toDataURL('image/jpeg',.97).split(',')[1]
    if(['child','lineup','04A','detail','front'].includes(id))cards[id+'.webp']=c.toDataURL('image/webp',.92).split(',')[1]
   }
   const names=['สาวออฟฟิศ','ชายวัยทำงาน','ผู้สูงอายุ','เด็กนักเรียน']
   if(frontOnly){
    c.width=2080;c.height=1520
    top('P9     /     แนวไหล่หน้าตรง    0°','ซ้าย   R5.2      /      ขวา   R5.3     •     ผ่านแล้ว')
    for(const [i,pair] of list.entries()){
     const x=i%2*1040,y=100+Math.floor(i/2)*710
     const k=[6.45,6.4,6.5,7.45][i]
     for(const [j,engine] of [base,P9].entries()){
      const left=x+520*j
      g.save();g.beginPath();g.rect(left,y,520,635);g.clip()
      g.fillStyle='#f8f1e0';g.fillRect(left,y,520,635)
      const neck=engine.pose({pair,motion:'idle',angle:0}).neck
      row(pair,i,0,left+260,y+(i===3?355:304)-neck[1]*k,k,engine)
      label(left+30,y+54,j?'R5.3':'R5.2',28,j?'#126254':'#736857','left')
      g.restore()
     }
     g.fillStyle=dark;g.fillRect(x+1037,y,6,635)
     g.fillStyle='#16393830';g.fillRect(x+519,y,2,635)
     label(x+520,y+685,pair.slice(3)+'   /   '+names[i],32,cream)
    }
    send('front')
   }else{
   c.width=2400;c.height=1070
   for(const [i,pair] of list.entries()){
    top('F3    /    R5.2    •    รอรีวิว     •     '+pair.slice(3)+'     '+names[i], 'ไหล่และแขน  /  รอรีวิว')
    for(let j=0;j<8;j++){
     g.fillStyle=j%2?'#ede6d4':'#f7f1e2';g.fillRect(j*300,105,300,884)
     g.fillStyle='#16393825';g.fillRect(j*300,941,300,2)
     row(pair,i,j*45,j*300+150,941,3.08)
     label(j*300+150,1040,j*45+'°',27,cream)
    }
    send(pair.slice(3))
   }
   }
   c.width=1640;c.height=1230
   top('F3    /    '+(frontOnly?'R5.3    •    ผ่านแล้ว':'R5.2    •    รอรีวิว')+'     •     01 — 04','ตัวอย่างสรีระ  /  สเกลเดียวกัน')
   for(const [i,pair] of list.entries()){
    g.fillStyle=i%2?'#ede6d4':'#f7f1e2';g.fillRect(i*410,105,410,1025)
    g.fillStyle='#16393821'
    for(let j=0;j<=5;j++)g.fillRect(i*410,1080-185*j,410,2)
    row(pair,i,0,i*410+205,1080,3.7)
    label(i*410+205,1193,pair.slice(3)+'   /   '+names[i],30,cream)
   }
   send('lineup')
   if(frontOnly)return cards
   c.width=2080;c.height=1680
   top('F3    /    R5.2    •    รอรีวิว     •     BEFORE    +    AFTER','ซ้าย  R5.1     /     ขวา  R5.2')
   for(const [i,pair] of list.entries()){
    g.fillStyle=i%2?'#ede6d4':'#f7f1e2';g.fillRect(i*520,105,520,1470)
    for(let j=0;j<2;j++){
     row(pair,i,90*j,i*520+125,800+735*j,2.55,base)
     row(pair,i,90*j,i*520+385,800+735*j,2.55)
    }
    label(i*520+260,1640,pair.slice(3)+'   /   '+names[i],34,cream)
   }
   send('compare')
   c.width=2160;c.height=2010
   top('F3    /    P9     •     แนวคอและไหล่', 'ซ้าย  R5.1      /      ขวา  R5.2')
   for(let j=0;j<3;j++){
    const x=j*720
    label(x+360,119,['หน้าตรง  0°','เฉียง  45°','ด้านข้าง  90°'][j],31,cream)
    for(let col=0;col<2;col++){
     const X=x+360*col,engine=col?P9:base
     for(const [i,pair] of list.entries()){
      const y=150+465*i, k=i===3?4.4:4.25, angle=j*45
      g.save();g.beginPath();g.rect(X,y,360,461);g.clip()
      g.fillStyle=col?'#fbf4e4':'#ece5d5';g.fillRect(X,y,360,461)
      const neck=engine.pose({pair,motion:'idle',angle},0,0).neck
      row(pair,i,angle,X+180-(i===2?neck[0]*k*.7:0),y+(i===3?227:204)-neck[1]*k,k,engine)
      if(j===0&&!col) label(20,y+44,pair.slice(3),25,dark,'left')
      g.restore()
     }
    }
    if(j>0){g.fillStyle=dark;g.fillRect(x-4,150,8,1860)}
   }
   send('detail')
   c.width=1680;c.height=1060
   top('04A    /    เด็กนักเรียน     •     คอและไหล่', 'R5.2   /   รอรีวิว')
   for(const [j,angle] of [0,45,90,180].entries()){
    const x=j*390+120,pair=list[3]
    label(x+195,120,angle+'°',28,cream)
    for(const [i,engine] of [base,P9].entries()){
     const y=144+458*i,k=4.65
     if(!j)label(60,y+230,i?'R5.2':'R5.1',29,i?sun:mint)
     g.save();g.beginPath();g.rect(x,y,388,454);g.clip()
     g.fillStyle=i?'#fff4df':'#eae5d8';g.fillRect(x,y,388,454)
     row(pair,3,angle,x+195,y+230-engine.pose({pair,motion:'idle',angle}).neck[1]*k,k,engine)
     g.restore()
    }
   }
   send('child')
   return cards
 })
 for(const [name,bytes] of Object.entries(cards))fs.writeFileSync(path.join(out,name),Buffer.from(bytes,'base64'))
 // Validate in the portable viewer, with the same code used for the sheets.
 console.log(await p.evaluate(()=>{
  const c=document.createElement('canvas')
  c.width=c.height=240
  const ctx=c.getContext('2d',{willReadFrequently:true})
  function mask(a,part){
   ctx.clearRect(0,0,240,240)
   ctx.save()
   ctx.translate(120,160-P9.pose(a).neck[1]*4)
   ctx.scale(4,4)
   P9.draw(ctx,a,part)
   ctx.restore()
   return ctx.getImageData(0,0,240,240).data
  }
  for(let i=0;i<8;i++){
   const a={pair:list[3],motion:'idle',angle:45*i}
   const {face,neck}=P9.pose(a)
   if(Math.abs(face[0]-neck[0])>1.01)throw Error('Ear alignment '+a.angle)
   const h=mask(a,'head'),n=mask(a,'neck'),t=mask(a,'torso')
   let top=0,bottom=0,visible=0
   for(let j=3;j<h.length;j+=4){
    if(n[j]<200)continue
    if(h[j]>200)top++
    if(t[j]>200)bottom++
    if(h[j]<20&&t[j]<20)visible++
   }
   if(Math.min(top,bottom,visible)<50)throw Error('Neck '+[a.angle,top,bottom,visible])
  }
  if(frontOnly){
   function raster(engine,a,part){
    ctx.clearRect(0,0,240,240)
    ctx.save()
    ctx.translate(120,226);ctx.scale(.84,.84)
    engine.draw(ctx,a,part);ctx.restore()
    return c.toDataURL()
   }
   for(const pair of list){
    for(let angle=0;angle<360;angle+=45){
     const a={pair,angle,motion:'idle'}
     if((raster(base,a)===raster(P9,a))!==(angle!==0))throw Error(pair+' '+angle)
     if(angle===0){
      for(const layer of ['neck','head','hand1','hand-1','forearm1','forearm-1']){
       if(raster(base,a,layer)!==raster(P9,a,layer))throw Error(pair+' changed '+layer)
      }
      for(const layer of ['torso','sleeve1','sleeve-1']){
       if(raster(base,a,layer)===raster(P9,a,layer))throw Error(pair+' unchanged '+layer)
      }
     }
    }
   }
  }
  if(!zoom||el('who').value!=='3')throw Error('Expected child close-up')
  el('zoom').click()
  let count=0
  for(const id of ['all','0','1','2','3']){
   el('who').value=id;el('who').onchange()
   for(let i=0;i<(frontOnly?1:8);i++){
    if(!frontOnly)keys[i].click()
    if(angle!==45*i)throw Error('angle')
    const w=canvas.width/(id==='all'?4:2)
    const samples=[]
    for(let x=0;x<canvas.width;x+=w){
     const a=g.getImageData(x,0,w,1105).data
     let pixels=0,top=1200,bottom=0
     for(let n=0;n<a.length;n+=4)if(a[n]<130){
      pixels++;top=Math.min(top,Math.floor(n/4/w));bottom=Math.max(bottom,Math.floor(n/4/w))
     }
     if(pixels<10000||top<=0||bottom>1103)throw Error([id,i,x,pixels,top,bottom])
     samples.push(a)
    }
    if(id!=='all'&&!samples[0].some((v,k)=>Math.abs(v-samples[1][k])>60))throw Error('No change '+id+' '+i)
    count++
   }
  }
  return count+' views, 8 child neck checks passed'+(frontOnly?', 4 shoulder changes, 28 other views identical':'')
 }))
 await p.click('#zoom')
 if(frontOnly){await p.screenshot({path:path.join(out,'mobile.png')});return}
 await p.click('#next')
 await p.click('#turn')
 await p.waitForFunction('angle===45',{},{timeout:4000})
 await p.click('#turn')
 await p.screenshot({path:path.join(out,'mobile.png')})
 }finally{await b.close()}
})()
