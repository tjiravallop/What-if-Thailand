// Check the ink, not the sprite rectangle. Compare unrotated heads at a
// common scale before testing their attachment in the assembled motion.
const fs=require('node:fs'),path=require('node:path')
require('./browser.cjs')(async(page,out)=>{
 const result=await page.evaluate(()=>{
  const c=document.createElement('canvas'),g=c.getContext('2d',{willReadFrequently:true})
  c.width=c.height=360
  function measure(draw){
   g.reset();g.translate(180,180);g.scale(4,4)
   draw()
   const a=g.getImageData(0,0,360,360).data
   let lo=360,hi=0
   for(let i=3;i<a.length;i+=4)if(a[i]>90){
    const y=Math.floor(i/(4*360))
    lo=Math.min(lo,y);hi=Math.max(hi,y)
   }
   if(hi<=lo||lo===0||hi===359)throw Error('Invalid head bounds')
   return {height:(hi-lo+1)/4,chin:(hi-180)/4}
  }
  const board=document.createElement('canvas'),b=board.getContext('2d')
  board.width=1760;board.height=1000
  b.fillStyle='#102e33';b.fillRect(0,0,board.width,board.height)
  b.font='bold 30px sans-serif';b.fillStyle='#ffcb71'
  b.fillText('F3   /   P9     +     R12      •      270°     /     45°     /     90°',30,52)
  const rows=[]
  const focus=['Z01','Z02','Z03','Z04','Z05','Z23','Z24','Z28']
  for(const {head,outfit} of F3Wardrobe.undead){
   const fr=F3Scenes.sample('drag',.33,outfit+'/'+head)
   const ref=measure(()=>F3Wardrobe.portrait(g,head,45))
   const sides=[90,270].map(view=>{
    const {list:[{p}]}=F3Scenes.project(fr,view)
    p.face=[0,0,0];p.m={...p.m,tilt:0,headScale:1}
    return measure(()=>P9.drawPart(g,{face:'infected'},p,'head'))
   })
   for(const {height,chin} of sides){
    const ratio=height/ref.height
    if(ratio<1.02||ratio>1.15||Math.abs(chin-ref.chin)>3.5)
     throw Error(head+' height '+height+' vs '+ref.height+' chin '+chin)
   }
   if(sides[0].height!==sides[1].height)throw Error(head+' not mirrored')
   rows.push([head,ref.height,sides[0].height])
   const i=focus.indexOf(head)
   if(i<0)continue
   const x=20+i%2*865,y=82+Math.floor(i/2)*230
   b.fillStyle='#ffeacb';b.fillRect(x,y,850,216)
   for(const [j,angle] of [270,45,90].entries()){
    const {list:[{p,origin}]}=F3Scenes.project(fr,angle)
    b.save();b.translate(x+j*281+8,y+5)
    b.beginPath();b.rect(0,0,271,211);b.clip()
    b.translate(135,112);b.scale(3.45,3.45)
    b.translate(-p.face[0]-origin[0],-p.face[1]-origin[1])
    F3Scenes.action(b,fr,angle)
    b.restore()
   }
   b.fillStyle='#102e33';b.font='bold 24px sans-serif';b.fillText(head,x+12,y+31)
  }
  return {rows,data:board.toDataURL('image/jpeg',.94).split(',')[1]}
 })
 fs.writeFileSync(path.join(out,'profiles.jpg'),Buffer.from(result.data,'base64'))
 console.log('Z01–30 height, 45° vs 90°/270°',result.rows)
})
