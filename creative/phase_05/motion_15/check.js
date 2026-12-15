// Measure ink bounds (half-resolution alpha mask), lengths, and ground contact.
// Reconstruct heel positions from joint rotations and nominal bone lengths.
function checkMotion(){
 const screen=c,probe=document.createElement('canvas')
 probe.width=300;probe.height=350
 c=probe.getContext('2d',{willReadFrequently:true})
 let result=[]
 const angle=(a,b)=>Math.atan2(b.y-a.y,b.x-a.x)
 for(let z of [false,true]){
  let prev=null,margin=999,marginAt,drift=0,delta=0,checked=0,hipJump=0,kneeJump=0,kneeAt
  let clips=[],floorError=0,low=Infinity,high=-Infinity
  for(let i=0;i<360;i++){
   if(!(z?i>=120:i<120||i>=191)){prev=null;continue}
   let t=i/24,m=pose(t,z),cam=camera(t)
   c.resetTransform();c.clearRect(0,0,300,350)
   c.setTransform(.5,0,0,.5,150-m.x/2,297-m.y/2)
   actor(m)
   let data=c.getImageData(0,0,300,350).data,left=300,right=0,top=350,bot=0
   for(let j=3;j<data.length;j+=4)if(data[j]>100){
    const x=(j>>2)%300,y=Math.floor(j/1200)
    left=Math.min(left,x);right=Math.max(right,x+1);top=Math.min(top,y);bot=Math.max(bot,y+1)
   }
   const v=Math.min(270+(m.x+2*left-300-cam.x)*cam.k,270-(m.x+2*right-300-cam.x)*cam.k,
    cam.y+(m.y+2*top-594-lane)*cam.k,960-cam.y-(m.y+2*bot-594-lane)*cam.k)
   if(v<margin){margin=v; marginAt=i}
   if(v<0)clips.push(i)
   if(prev)hipJump=Math.max(hipJump,Math.abs(m.hip.y-prev.hip.y))
   m.legs.forEach(({start,knee,end,foot,depth},index)=>{
    if(t>=11.22){
     const maxY=end.y+Math.max(37*sin(foot.tilt),-19*sin(foot.tilt))+20*cos(foot.tilt)
     floorError=Math.max(floorError,maxY-(lane-6*index))
     low=Math.min(low,m.hip.y)
     high=Math.max(high,m.hip.y)
    }
    let l=Math.sqrt((122*m.size)**2-depth**2),a=angle(start,knee),d=angle(knee,end)
    const heel={x:start.x+l*(cos(a)+cos(d)),y:start.y+l*(sin(a)+sin(d))+20*m.size}
    // When the heel rises the support point is the ball of the shoe.
    if(foot.fixed){
     heel.x+=m.size*(37*(cos(foot.tilt)-1)-20*sin(foot.tilt))
     heel.y+=m.size*(37*sin(foot.tilt)+20*(cos(foot.tilt)-1))
    }
    delta=Math.max(delta,Math.abs(122*m.size-Math.hypot(knee.x-start.x,knee.y-start.y,depth)))
    const old=prev?.legs[index]
    if(old){
     const jump=Math.hypot(old.knee.x-knee.x,old.knee.y-knee.y)
     if(jump>kneeJump){kneeJump=jump;kneeAt=i}
     if(foot.fixed&&old.foot.fixed){
      drift=Math.max(drift,Math.hypot(heel.x-old.heel.x,heel.y-old.heel.y))
      checked++
     }
    }
    m.legs[index].heel=heel
   })
   prev=m
  }
  result.push({role:z?'guard':'hero',minMargin540:margin,marginAt,clips,checked,drift,delta,floorError,runHipRange:high-low,hipJump,kneeJump,kneeAt})
 }
 c=screen
 return result
}
