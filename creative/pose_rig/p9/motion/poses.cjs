const fs=require('node:fs'),path=require('node:path')
require('./browser.cjs')(async(p,out)=>{
 const sheet=await p.evaluate(()=>{
  play=false
  const c=document.createElement('canvas'),g=c.getContext('2d')
  const ink='#103137',sun='#ffca70',mint='#a6e0ce',W=272,H=345
  c.width=W*7;c.height=92+5*H
  g.fillStyle=ink;g.fillRect(0,0,c.width,c.height)
  function label(s,x,y,size,col){g.fillStyle=col;g.font='bold '+size+'px system-ui';g.fillText(s,x,y)}
  label('F3    /    P9    •    R8     /     07A',32,61,38,sun)
  label('ท่าหลัก     •     90°',c.width-342,60,33,mint)
  const samples=[[0,.13,.26,.39,.5,.67,.83],[0,.2,.315,.49,.66,.81,1],[0,.21,.34,.45,.58,.71,.98],[0,.29,.5,.63,.71,.83,1],[0,.3,.48,.59,.71,.82,1]]
  for(const [i,motion] of Object.keys(F3Motion.names).entries()){
   const y=92+H*i
   label('0'+(i+1)+'     '+F3Motion.names[motion],32,y+31,27,'#fff6e3')
   for(const [j,u] of samples[i].entries()){
    const a={pair:'07/07A',motion,angle:90}
    const x=j*W
    g.save();g.translate(x,y+47)
    g.fillStyle=j%2?'#f4ebd4':'#fff6e3';g.fillRect(0,0,W-1,H-48)
    g.fillStyle='#14353725';g.fillRect(0,H-74,W,2)
    const pose=F3Motion.pose(a,u)
    const scale=motion==='jump'?.70:.87
    g.translate(W/2,H-74);g.scale(scale,scale)
    g.translate(-pose.hip[0],0);F3Motion.draw(g,a,u,pose);g.restore()
   }
  }
  return c.toDataURL('image/jpeg',.95).split(',')[1]
 })
 fs.writeFileSync(path.join(out,'poses.jpg'),Buffer.from(sheet,'base64'))
})
