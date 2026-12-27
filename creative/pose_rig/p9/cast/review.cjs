const {chromium}=require('playwright')
const fs=require('node:fs'),path=require('node:path')
const base=path.resolve(__dirname,'../..'),out=path.join(base,'output/P9-R7')
fs.mkdirSync(out,{recursive:true})
for(const f of ['output/f3-rig.js','output/f3-wardrobe.js','../../.agents/skills/wit-production/scripts/angle.js','p9/body/study.js','p9/hands/hands.js','p9/cast/review.html'])
 fs.copyFileSync(path.resolve(base,f),path.join(out,path.basename(f)))
;(async()=>{
 const b=await chromium.launch({executablePath:process.env.CHROMIUM||'/usr/bin/chromium',args:['--disable-gpu']})
 try{
 const p=await b.newPage()
 p.on('pageerror',e=>{throw e})
 await p.route('http://localhost/**',r=>r.fulfill({path:path.join(out,path.basename(r.request().url()))}))
 await p.goto('http://localhost/review.html')
 await p.evaluate('F3Wardrobe.ready')
 const sheets=await p.evaluate(()=>{
  const c=document.createElement('canvas'),g=c.getContext('2d'),sheets={}
  const pen='#102e33',mint='#9bdacc',sun='#ffcc77'
  function sheet(key,title,items,cols,zoom=1.8,cell=248){
   const h=Math.round(zoom*285)+56
   c.width=cell*cols;c.height=84+h*Math.ceil(items.length/cols)
   g.fillStyle=pen;g.fillRect(0,0,c.width,c.height)
   g.font='bold 34px sans-serif';g.fillStyle=sun;g.fillText('F3    /    P9     •     '+title,36,54)
   g.textAlign='right';g.fillStyle=mint;g.font='bold 27px sans-serif';g.fillText('R7    /    รอรีวิว',c.width-34,52)
   for(const [i,item] of items.entries()){
    const {pair,angle=0,old,gestures,handle}=item
    const x=i%cols*cell,y=84+Math.floor(i/cols)*h
    g.save();g.translate(x,y)
    g.fillStyle=old?'#e4e3d9':(i%cols+Math.floor(i/cols))%2?'#f3ecd9':'#fff6e3'
    g.fillRect(0,0,cell-1,h-1)
    g.fillStyle=pen;g.textAlign='center';g.font='bold 24px sans-serif'
    g.fillText(item.label||pair+'   •   '+angle+'°',cell/2,h-17)
    g.translate(cell/2,h-62);g.scale(zoom,zoom)
    g.beginPath();g.ellipse(0,0,44,4,0,0,Math.PI*2);g.fillStyle='#24333d20';g.fill()
    const a={pair,motion:'idle',angle,gestures,handle}
    if(old)P9.draw(g,a,0,0)
    else rig.draw(g,a)
    g.restore()
   }
   sheets[key]=c.toDataURL('image/jpeg',.94).split(',')[1]
  }
  const sample=['06/06A','12/12B','20/20A','28/28B','10/10A','07/07B','W01/T01','23/Z23']
  sheet('compare','เทียบแนวไหล่และสัดส่วน',sample.flatMap(pair=>[true,false].map(old=>({pair,old,label:pair+(old?'   เดิม':'   R7')}))),8)
  sheet('angles','ชุดทำงาน   /   เด็ก   /   สูงวัย   /   ร่างใหญ่', ['19/19B','28/28A','30/30B','16/16A'].flatMap(pair=>F3Hands.views.map(angle=>({pair,angle}))),8,1.6)
  sheet('grips','ท่ามือบนตัวละคร',sample.map((pair,i)=>({pair,angle:[0,45,315,0,315,180,45,0][i],gestures:{[i%3===1?'right':'left']:['grip','horns','pinky','peace','thumbsUp','fist','open','grip'][i]},handle:true})),4,2.15,365)
  const crowd=['14','01','27','10','08','13','03','09','02','26']
  const main=F3Wardrobe.heads.map(head=>{
   const outfit=head[0]==='T'?'W'+head.slice(1):head[0]==='C'?crowd[+head.slice(1)-1]:head.slice(0,2)
   return {pair:outfit+'/'+head}
  }).concat(F3Wardrobe.undead.map(({head,outfit})=>({pair:outfit+'/'+head})))
  for(let j=0;j<main.length;j+=20)sheet('cast-'+(1+j/20),'ตัวละครหน้าตรง    /    '+(1+j/20)+'   จาก   6',main.slice(j,j+20),5,1.65,310)
  return sheets
 })
 for(const [file,data] of Object.entries(sheets))fs.writeFileSync(path.join(out,file+'.jpg'),Buffer.from(data,'base64'))
 console.log('Exported',Object.keys(sheets))
 }finally{await b.close()}
})()
