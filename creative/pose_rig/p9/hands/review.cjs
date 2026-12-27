const fs=require('node:fs'),path=require('node:path'),{chromium}=require('playwright')
const out=path.resolve(__dirname,'../../output/P9-R6.1')
const scripts=[...require('../body/review.cjs'),fs.readFileSync(path.join(__dirname,'hands.js'),'utf8')]
const html=fs.readFileSync(path.join(__dirname,'viewer.html'),'utf8')
 .replace('<!--LIBS-->',()=>scripts.map(s=>'<script>'+s+'</script>').join(''))
fs.mkdirSync(out,{recursive:true})
fs.writeFileSync(path.join(out,'review.html'),html)
;(async()=>{
 const b=await chromium.launch({executablePath:process.env.CHROMIUM||'/usr/bin/chromium',args:['--disable-gpu']})
 try{
 const p=await b.newPage({viewport:{width:480,height:870}})
 p.on('pageerror',e=>{throw e})
 await p.setContent(html)
 await p.evaluate('F3Wardrobe.ready')
 // Optional original hand module for a reproducible before/after page.
 const baseline=process.env.R6_BASE
 if(baseline)await p.addScriptTag({path:baseline})
 const cards=await p.evaluate(compare=>{
  const cards={},c=document.createElement('canvas'),g=c.getContext('2d')
  const ink='#102e33',cream='#faf3df',mint='#9bdacc',sun='#ffcc77'
  function label(x,y,t,size=34,color=ink,align='center'){
   g.fillStyle=color;g.font='bold '+size+'px system-ui';g.textAlign=align;g.fillText(t,x,y)
  }
  function sheet(title,height){
   c.width=1800;c.height=height;g.fillStyle=ink;g.fillRect(0,0,c.width,height)
   label(50,72,'F3    /    P9     •     '+title,39,sun,'left');label(1750,72,'R6.1    /    รอรีวิว',32,mint,'right')
  }
  function send(id){
   cards[id+'.jpg']=c.toDataURL('image/jpeg',.97).split(',')[1]
   cards[id+'.webp']=c.toDataURL('image/webp',.93).split(',')[1]
  }
  const labels=['แบมือ','กำมือ','เยี่ยม','Peace','คาราบาว','เกี่ยวก้อย','กำหลวม','ลองด้าม','มือคู่']
  for(const hand of ['left','right']){
   sheet('ท่ามือ'+(hand==='left'?'ซ้าย':'ขวา')+'    •    8 มุม',2100)
   lib.views.forEach((v,j)=>label(270+j*202,153,v+'°',30,cream))
   for(const [i,name] of [...lib.poses,'grip','linked'].entries()){
    const y=178+i*212
    label(86,y+116,labels[i],28,i<7?cream:sun)
    lib.views.forEach((view,j)=>{
     const x=169+j*202
     g.fillStyle=(j+i)%2?'#f9f3e5':'#eee7d6';g.fillRect(x,y,202,212)
     const k=[44,47,44,44,44,47,47,40,36][i]
     const baseline=[183,151,173,186,170,159,151,151,144][i]
     lib.draw(g,name,{side:hand,skin:hand==='right'&&name==='linked'?'#d68a50':'#ffb05c',other:hand==='right'?'#ffb05c':'#d68a50',
      x:x+101,y:y+baseline,width:k,view,handle:i===7})
    })
   }
   send(hand)
  }
  sheet('คาราบาว  /  เกี่ยวก้อย  /  กำหลวม',1390)
  for(const [i,name] of ['horns','pinky','grip'].entries()){
   const x=600*i
   g.fillStyle=i===1?'#eee6d4':cream;g.fillRect(x,120,600,514)
   lib.draw(g,name,{x:x+300,y:i===0?534:502,width:118})
   label(x+300,696,lib.names[name],38,cream)
  }
  g.fillStyle='#f9f1dc';g.fillRect(0,740,1800,544)
  lib.draw(g,'linked',{x:444,y:1160,width:151})
  lib.draw(g,'grip',{x:1330,y:1160,width:174,handle:true})
  label(444,1350,'เกี่ยวก้อยคู่',38,cream);label(1330,1350,'กำหลวม  /  ทดสอบสอดด้าม',38,cream)
  send('hands')
  if(compare){
   sheet('เทียบความยาวนิ้ว   /   ข้อมือเท่ากัน',1176)
   for(const [i,name] of ['horns','pinky','linked'].entries()){
    const x=600*i
    label(x+300,144,i===2?'เกี่ยวก้อยคู่':lib.names[name],32,cream)
    for(let j=0;j<2;j++){
     const y=175+j*495
     g.fillStyle=j?'#fff5df':'#ede7d8';g.fillRect(x,y,596,490)
     label(x+28,y+55,j?'R6.1':'R6',31,j?'#146654':'#726755','left')
     const width=i===2?101:108
     const baseline=y+(i===2?375:426)
     g.fillStyle='#12343726';g.fillRect(x+15,baseline,565,2)
     ;(j?lib:F3Hands).draw(g,name,{width,x:x+300,y:baseline})
    }
   }
   send('compare')
  }
  sheet('ตัวอย่างบนตัวละคร    /    8 มุม',2290)
  lib.views.forEach((angle,j)=>label(270+j*202,155,angle+'°',30,cream))
  for(const [i,name] of lib.poses.entries()){
   const actor=[0,1,2,3,1,0,2][i]
   const y=180+i*298
   label(86,y+146,labels[i],28,cream)
   label(86,y+190,pairs[actor].slice(3),24,mint)
   for(const [j,v] of lib.views.entries()){
    const x=j*202+169
    g.save();g.beginPath();g.rect(x,y,202,296);g.clip()
    g.fillStyle=i%2?'#eee6d4':cream;g.fillRect(x,y,202,296)
    const side=v>0&&v<180?'right':'left'
    const t=v*Math.PI/180,shift=(side==='left'?1:-1)*Math.cos(t)+Math.sin(t)*.58
    demo(g,actor,name,side,x+101-23*shift,y+102,actor===3?2.05:1.72,v,name==='grip')
    g.restore()
   }
  }
  send('cast')
  return cards
 },Boolean(baseline))
 for(const [key,bytes] of Object.entries(cards))fs.writeFileSync(path.join(out,key),Buffer.from(bytes,'base64'))
 // Export transparent cards with identical SVG / PNG coordinates.
 const jobs=await p.evaluate(()=>{
  const list=[]
  for(const view of lib.views){
   const deg=String(view).padStart(3,'0')
   for(const side of ['left','right']){
    for(const name of lib.poses)list.push({name,id:name+'-'+side+'-'+deg,opts:{side,view}})
    for(const layer of ['base','cover'])list.push({name:'grip',id:'grip-'+side+'-'+deg+'-'+layer,opts:{side,view,layer}})
    list.push({name:'grip',id:'grip-'+side+'-'+deg+'-handle',opts:{side,view,handle:true}})
   }
   list.push({name:'linked',id:'linked-'+deg,opts:{view}})
  }
  return list
 })
 for(const format of ['svg','png'])fs.mkdirSync(path.join(out,format),{recursive:true})
 for(const job of jobs){
  const asset=await p.evaluate(async({name,opts,id})=>{
    const svg=lib.svg(name,opts),bitmap=cutout(name,opts)
    const w=bitmap.width,h=bitmap.height
    const image=new Image()
    image.src='data:image/svg+xml;charset=utf-8,'+encodeURIComponent(svg)
    await image.decode()
    if(image.naturalWidth!==w||image.naturalHeight!==h)throw Error(id+' SVG size')
    const ctx=bitmap.getContext('2d')
    const png=bitmap.toDataURL().split(',')[1],a=ctx.getImageData(0,0,w,h).data
    ctx.clearRect(0,0,w,h);ctx.drawImage(image,0,0)
    const b=ctx.getImageData(0,0,w,h).data
    let filled=0,delta=0
    for(let j=3;j<a.length;j+=4){
     if(a[j]){
      const v=(j-3)/4
      if(v<w||v>=w*(h-1)||v%w===0||v%w===w-1)throw Error(id+' cropped')
      filled++
     }
     delta+=Math.abs(a[j]-b[j])
    }
    if(filled<1000||delta>filled*255*.012)throw Error(id+' SVG mismatch '+[filled,delta])
    return {svg,png}
  },job)
  for(const format of ['svg','png'])fs.writeFileSync(path.join(out,format,job.id+'.'+format),asset[format],format==='png'?'base64':'utf8')
 }
 console.log(jobs.length+' PNG/SVG pairs checked')
 await p.screenshot({path:path.join(out,'mobile.png')})
 }finally{await b.close()}
})()
