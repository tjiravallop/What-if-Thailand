// Fixed action studies. Locators only, never use these as finished props.
module.exports=({actor,box,line,label,ink,light,rail,skin,ease,mix,g})=>f=>{
 if(f<36){
  const drop=ease(f,23,35),open=ease(f,17,28),shake=f>28?7*Math.sin((f-28)*2.4):0
  for(let i=0;i<8;i++)box(82*i,319-i*32,85,58,rail)
  line(0,290+shake,640,95+shake,25,light)
  line(107,55,259-48*drop,185+130*drop,64,skin)
  for(let i=0;i<4;i++){
   const x=235+i*19-48*drop,y=182-i*5+130*drop
   line(x,y,x+16,y+42-32*open,17,skin)
   line(x+16,y+42-32*open,x+12+35*open,y+58-52*open,15,skin)
   line(x,y+6,x+5,y+14,3,light)
  }
  actor(465+f*2,173-f,.46,90,'walk',f/24,null,'02/02A')
 }else if(f<72){
  const v=ease(f,36,56),u=ease(f,36,68)
  for(let i=0;i<6;i++)box(104*i,305-i*34,108,90,rail)
  line(0,261,640,68,9,light)
  for(let i=0;i<3;i++){
   actor(325+98*i-50*v,240-i*34+16*v,.49,-90,'stop',v,null,'03/03A')
   actor(36+98*i+79*u,339-i*34-26*u,.49,90,'walk',(f-36)/24,null,'02/02A')
  }
 }else if(f<120){
  box(425,36,29,324,rail);box(187,42,189,89,ink)
  const t=ease(f,82,115)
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
