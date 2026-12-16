// marks = [screen-space foot Y, walking lane centre X, standing height for 170 cm].
// Interpolate only on the continuous plane defined per shot.
function placement(s,depth){
  if(s.id==='aerial')return null
  const d=Math.min(2,Math.max(0,depth*2)), a=Math.min(1,Math.floor(d))
  const [y,x,height]=s.marks[a].map((v,i)=>v+(s.marks[a+1][i]-v)*(d-a))
  return {x,y,height}
}
function drawScale(c,s,pan,depth,t,run,guide){
  const mark=placement(s,depth)
  if(!mark)return
  const {height,y}=mark
  const cx=mark.x-pan*s.travel[0]
  const k=height/473
  c.save()
  if (guide){
    c.strokeStyle='#7fffea';c.lineWidth=3
    const a=cx+height*.3
    c.beginPath();c.moveTo(a,y-height);c.lineTo(a,y);c.stroke()
    for(let i=0;i<=17;i++){
      c.fillStyle='#7fffea';c.fillRect(a,y-i*height/17,i%5===0||i===17?19:8,2)
    }
  }
  // 990 rig units/s, one pair of steps per 0.58 s. Stay on the horizontal landing.
  if(run&&s.id!=='skywalk'){
    const range=1080+480*k
    const x=(t*990*k+range*.5)%range-240*k-pan*s.travel[0]
    const n=Math.floor(t/.58*16)%16
    c.translate(x,y);c.scale(k,k)
    c.fillStyle='#12253370'
    c.beginPath();c.ellipse(0,3,126,10,0,0,Math.PI*2);c.fill()
    c.drawImage(stride,(n%4)*480,Math.floor(n/4)*550,480,550,-240,-520,480,550)
  }else{
    c.translate(cx,y);c.scale(k/2.12,k/2.12)
    c.drawImage(cast,-405,-1620)
  }
  c.restore()
}
