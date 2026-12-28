// Fixed action studies. Locators only, never use these as finished props.
module.exports=({actor,box,line,label,ink,light,rail,skin,ease,mix,g})=>f=>{
 // Same flight and rail across the cut. Actors share one stair coordinate system.
 const flight=(start,dir,phase,pair)=>{
  const n=Math.floor(phase),u=phase-n,at=start+n*dir
  const fixed=[at*30+15,344-14*at]
  const t=dir>0?1-u:u
  const swing=[fixed[0]+30-60*ease(t,0,.82),
    fixed[1]-14+14*ease(t,.38,.70)+14*ease(t,.68,1)-6*Math.sin(Math.PI*t)**2]
  const x=fixed[0]+dir*(u-.5)*30,y=fixed[1]-14*dir*(u-.5)+8
  const k=.49
  actor(x,y,k,dir*90,'idle',0,p=>{
    for(const leg of p.legs)require('./steps.cjs').solve(p,leg,leg.s===(n%2?1:-1)?fixed:swing,x,y,k)
    for(const a of p.arms)a.hand[0]+=14*a.s*Math.cos(phase*Math.PI)
  },pair)
 }
 if(f<72){
  const shake=f>28?7*Math.sin((f-28)*2.4)*Math.exp(-(f-28)/9):0
  for(let i=0;i<22;i++)box(i*30,344-i*14,30,320,rail)
  line(0,303+shake,640,4+shake,f<36?21:8,light)
 }
 if(f<36){
  const drop=ease(f,23,35),open=ease(f,17,28)
  flight(8,1,f/12,'02/02A')
  line(107,55,259-48*drop,185+130*drop,64,skin)
  for(let i=0;i<4;i++){
   const x=235+i*19-48*drop,y=182-i*5+130*drop
   line(x,y,x+16,y+42-32*open,17,skin)
   line(x+16,y+42-32*open,x+12+35*open,y+58-52*open,15,skin)
   line(x,y+6,x+5,y+14,3,light)
  }
 }else if(f<72){
  const v=Math.min(1,(f-36)/24)
  for(let i=0;i<3;i++){
   flight(5*i+4,-1,1.5*(2*v-v*v),'03/03A')
   flight(5*i+1,1,(f-36)/12,'02/02A')
  }
 }else if(f<120){
  box(425,36,29,324,rail);box(187,42,189,89,ink)
  const t=Math.max(0,Math.min(1,(f-82)/33))
  g.save();g.translate(299+84*t,136+153*t*t);g.rotate(.32*t)
  box(-30,-43,60,86,ink);box(-27,-22,54,12,'#eb87b2');box(11,-64,7,24,ink)
  g.restore()
 }else if(f<180){
  const v=ease(f,120,136),u=ease(f,141,166)
  actor(309,718,2.58,0,'idle',0,p=>{
    p.head=42*u*Math.PI/180;p.face[1]+=7-12*u;p.face[0]+=7*u
  },'02/02A')
  box(218,235,100,155,ink);line(343,336,280,304-41*v,17,skin)
  line(393,83,465,54,5,rail)
 }else{
  const a=Math.min(f,203),s=4*Math.sin((a-180)*.34)
  line(130,142,530,142,6,rail)
  for(const [x,n] of [[208,'E4 ASOK'],[422,'E5 PHROM PHONG']]){
   box(x-9,133,18,18,ink);label(n,x-40,114,18,ink)
  }
  line(390+s,360,424,240,47,skin);line(424,240,422,176,21,skin)
  label('?',513,229,48,ink)
 }
}
