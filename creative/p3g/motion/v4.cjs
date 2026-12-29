// Additive timing for g03_w05_t05. Never overwrite world root, legs or camera.
const ease=t=>{t=Math.max(0,Math.min(1,t));return t*t*(3-2*t)}
function touch(f){
  const weight=ease((f-1117)/9)*(1-ease((f-1128)/8))
  return {frame:f,weight,contact:f>=1126&&f<=1128,cardVisible:false}
}
function chin(f){
  if(f<3192||f>3238)throw RangeError('S49 visible frames only')
  return 148-6*Math.min(1,(f-3191)/36)
}
function reach(p,f){
    const l=p.arms.find(a=>a.s===1)
    const t=touch(f).weight
    const dist=(a,b)=>Math.hypot(...a.map((v,i)=>v-b[i]))
    const A=dist(l.sh,l.elbow),B=dist(l.elbow,l.hand)
    const target=[-.165+.034,-1.240+.032,.020].map(v=>v/.00676)
    const hand=l.hand.map((v,i)=>v+(target[i]-v)*t)
    hand[2]+=17*Math.sin(Math.PI*t)
    const d=dist(hand,l.sh)
    if(d>A+B||d<Math.abs(A-B))throw Error('unreachable '+f)
    const axis=hand.map((v,i)=>(v-l.sh[i])/d)
    const along=(d*d+A*A-B*B)/(2*d)
    const bend=[0,1,.25].map((v,i)=>v-axis[i]*(axis[1]+.25*axis[2]))
    const scale=Math.sqrt(A*A-along*along)/Math.hypot(...bend)
    l.elbow=l.sh.map((v,i)=>v+along*axis[i]+scale*bend[i])
    l.hand=hand
}
module.exports={touch,chin,reach}

if(require.main===module){
  const {c,g,fs}=require('./probe.cjs')
  const {reveal}=require('./render.cjs')
  const out=process.argv[2]
  fs.mkdirSync(out,{recursive:false})
  function save(f){
    fs.writeFileSync(out+'/F'+f+'.png',c.toBuffer('image/png'),{flag:'wx'})
  }
  // Front diagnostic in actor space only. X right on actor = left on screen.
  function front(f){
    const a={pair:'W05/T05',angle:0,motion:'idle',turn:0}
    const p=P9.pose(a,0,0)
    reach(p,f)
    g.save();g.translate(390,895);g.scale(4,4)
    // Witness strip in the hidden layer, not a production prop.
    g.fillStyle='#ff00ff';g.fillRect(-10,-179,3,10)
    P9.drawPart(g,a,p,null);g.restore()
    const rgba=g.getImageData(348,178,18,43).data
    for(let i=0;i<rgba.length;i+=4)
      if(rgba[i]>240&&rgba[i+1]<16&&rgba[i+2]>240)throw Error('witness visible '+f)
  }
  F3Wardrobe.ready.then(()=>{
    // S14 garment fit only. Never export these samples as S14 footage.
    for(const angle of [0,45,135,180]){
      g.fillStyle='#b2c3cb';g.fillRect(0,0,640,360)
      const actor={pair:'W05/T05',angle,motion:'idle'}
      const p=P9.pose(actor,0,0)
      p.drawSkirt=require('./polish.cjs').skirt
      g.save();g.translate(320,345);g.scale(1.32,1.32)
      P9.drawPart(g,actor,p,null)
      g.restore()
      fs.writeFileSync(out+'/fit-'+angle+'.png',c.toBuffer('image/png'))
    }
    const keys=[]
    for(let f=1117;f<=1136;f++){
      g.fillStyle='#b2c3cb';g.fillRect(0,0,c.width,c.height)
      front(f);save(f);keys.push(touch(f))
    }
    fs.writeFileSync(out+'/touch.json',JSON.stringify(keys,null,2))
    for(let f=3192;f<=3239;f++){
      g.fillStyle=f===3239?'black':'#b2c3cb';g.fillRect(0,0,c.width,c.height)
      if(f!==3239){
        reveal(f,chin(f))
        // Static tape locator only, no simulated S14 crease.
        g.fillStyle='#F2C92E';g.fillRect(349,267,13,7)
      }
      save(f)
    }
  })
}
