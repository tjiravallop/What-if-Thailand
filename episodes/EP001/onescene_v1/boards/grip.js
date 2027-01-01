// Elbow and wrist in projected P9 units. Forearm direction is also the palm axis.
function reach(p,i,elbow,wrist,kind='loose'){
 const a=p.arms[i]
 a.elbow.splice(0,2,...elbow);a.hand.splice(0,2,...wrist)
 a.layer=1100+i;a.grip=kind;a.forceBehind=false
}
function strokeHand(c,d,color,w=.94){
 let path=new Path2D(d);c.fillStyle=color;c.fill(path);c.strokeStyle=ink;c.lineWidth=w;c.stroke(path)
}
function grip(c,a,skin){
 const [x,y]=a.hand,dx=x-a.elbow[0],dy=y-a.elbow[1],theta=Math.atan2(dy,dx)
 if(Math.hypot(dx,dy)<4)throw Error('degenerate wrist')
 const kind=a.grip
 c.save();c.translate(x,y);c.rotate(theta)
 const path=(d,col=skin,w)=>strokeHand(c,d,col,w)
 if(kind==='loose'){
 if(n===12&&projection&&cue.frame>=628){
  // Curl across the top of the radio instead of passing through the platform.
  c.rotate(-1.62*ease((cue.frame-628)/4))
 }
 path('M-3 -4 L4 -5 Q7 -6 13 -3 L18 0 Q19 2 17 2 L14 1 Q17 5 13 5 L5 5 L-3 4')
 path('M3 0 Q8 -1 11 2 L14 4 Q13 6 10 5 L6 4',skin,.65)
 path('M9 -3 L15 1 M8 -1 L13 2',skin,.45)
 }else{
 if(kind!=='phone'&&kind!=='radio')path('M-3 -4 L1 -4 Q7 -9 13 -5 L15 2 Q13 7 6 7 L-3 4')
 if(kind==='skewer'){
 c.save();c.rotate(-theta);c.translate(a.skewer?.dx??0,a.skewer?.dy??0);c.rotate(a.skewer?.angle??-.16)
 rect(c,2,-37,2,42,ink);rect(c,2.5,-36,1,40,'#ffdc89')
 for(let j=0;j<(a.skewer?.count??(n===6?3:1));j++){
 const y=-12-9*j-(a.skewer?.lift??0)
 dot(c,3,y,5,ink);dot(c,3,y,4.2,'#bc602d');dot(c,2,y-1,2.2,'#ecaa5a')
 }
 c.restore()
 }
 if(kind==='phone'||kind==='radio'){
 if(kind==='radio'&&projection&&n===13){
  const drop=1-cue.channels.radioGripL
  if(drop>.19){
   c.rotate(-theta)
   c.save();c.translate(-4*drop,160*drop*drop);c.rotate(3.58+drop)
   c.drawImage(img.front,-10,-38,20,40);c.restore()
   // Rotate from the wrist as the fingers open after the radio clears.
   F3Hands.draw(c,'open',{side:'left',view:45,width:8.6,angle:Math.PI+.42*(1-drop),skin})
   c.restore();return
  }
 }
 // The back of the device faces the lens. Hide the far thumb behind its rim.
 const deviceAngle=n===12&&projection?1.43+2.15*ease((cue.frame-635)/12):3.58
 c.rotate(-theta+(kind==='phone'?-.116:[12,13].includes(n)?deviceAngle:-.09))
 const mobile=kind==='phone',dir=mobile?-1:1
 path('M-5 2 L-7 -6 Q-8 -12 2 -12 L7 -9 Q9 2 3 4 L-3 4 Z')
 if(mobile){
 rect(c,-7.6,-25,14.1,28.2,ink,2)
 rect(c,-6.94,-24.37,12.8,26.75,'#657e92',1.6)
 rect(c,-6.52,-24,12,25.9,'#23374c',1.4)
 rect(c,-5.9,-23.4,6.1,7.5,'#384d5d',1)
 for(let j=0;j<2;j++){dot(c,-4,-21.5+j*3.4,1.52,'#101520');dot(c,-4.23,-21.85+j*3.4,.58,'#b1d2e1')}
 dot(c,-1.3,-20,.7,white)
 }else{
 c.drawImage(img.front,-10,-38,20,40)
 }
 c.scale(dir,1)
 // Four fingers curl around the near edge, leaving the lens or pink tape exposed.
 const edge=mobile?6.65:6.05
 path('M4 -11 Q9 -11 9 -6 L8 0 Q7 5 2 5 L-1 4 L4 0')
 for(let j=0;j<4;j++){
 let yy=(mobile?-10:-6.4)+j*(mobile?2.96:2.55),left=edge-[7.8,9.1,8.5,6.4][j]
 path('M'+edge+' '+yy+' q-3 -1 -5 -.6 L'+left+' '+(yy+.19)+' q-2.2 1.25 0 2.45 L'+(edge+.2)+' '+(yy+2.55)+' q2 -1.3 -.2 -2.55',skin,.6)
 rect(c,left-.24,yy+.71,1.64,1.12,'#ffce94',.46)
 }
 }else if(kind==='grasp'){
 path('M0 -4 Q6 -10 12 -9 L16 -5 L16 4 Q12 8 6 6 L0 4')
 for(let i=0;i<4;i++){
  c.save();c.translate(8,-5.7+i*3.1);c.rotate((i-1.5)*.07)
  const len=[8.7,9.6,8.4,6][i]
  path('M0 0 Q3 -1 '+len+' 0 q3.1 1.2 .4 3 L0 3',skin,.62)
  c.restore()
 }
 path('M2 -3 Q6 -10 10 -10 L15 -9 Q17 -6 14 -6 L10 -6 L7 -2')
 }else{
 for(let i=0;i<3;i++){let yy=-3+i*3;path('M6 '+yy+' q9 -3 8 1 l-1 2 -6 0',skin,.65)}
 path('M2 -2 Q4 -8 11 -6 Q15 -4 11 -3 L7 -2 L6 1')
 }
 }
 c.restore()
}
function handset(p,ear=false){
 if(ear){
  const tilt=cue.channels.earTilt||0
  reach(p,0,[28,-177],[11-2*tilt,-204-2*tilt],'phone')
 }
 else reach(p,0,[-47,-158],[-15,-179],'phone')
}
function setupHands(p,id){
 if(id==='Z'){
 if(n!==13){
 reach(p,0,[-27,-142],[-36,-109])
 reach(p,1,[28,-143],[25,-106])
 }
 if(n===9)reach(p,1,[36,-152],[62,-140])
 if(n===10)reach(p,0,[-39,-149],[-23,-130])
 if(n===13){
 // Retain the rig's approach, pinning the near hand as the grip closes.
 const t=Math.min(1,cue.channels.guardGrip/.65),arm=p.arms[0]
 if(projection){
  const lift=Math.min(1,cue.phase*1.48)
  arm.elbow[0]=30+lift*7;arm.elbow[1]=-116-13*lift
  arm.hand[0]=39+lift*15;arm.hand[1]=-87-46*lift
 }
 const blend=(from,x,y)=>[from[0]*(1-t)+x*t,from[1]*(1-t)+y*t]
 reach(p,0,blend(arm.elbow,51,-132),blend(arm.hand,79,-134),'grasp')
 reach(p,1,[16,-126],[19,-91])
 p.arms[1].forceBehind=true;p.arms[1].layer=-10
 }
 if(n===2)reach(p,1,[34,-152],[51,-150],'grasp')
 }
 if(id==='26'&&(n===2||n===13)){
 if(n===13){
 const offer=projection?cue.channels.offerLeft:1
 reach(p,0,[-26,-145],[-28-34*offer,-94-16*offer],'radio')
 }
 else reach(p,0,[-27,-146],[-61,-144],'hold')
 reach(p,1,[31,-148],[36,-108])
 }
 if(n===12&&id==='26'&&projection){
  const up=ease((cue.frame-634)/13)
  const closing=ease((cue.frame-624)/8)
  // Lead with fingertips. Keep the wrist above the platform through the pickup.
  const open=cue.frame<632
  const lead=closing*(1-ease((cue.frame-628)/4))
  const wrist=[-65+37*up+12*lead,-43+34*closing-85*up-14*lead]
  const shoulder=p.arms[0].sh
  const elbow=[(shoulder[0]+wrist[0])*.5+6*(1-up),(shoulder[1]+wrist[1])*.5]
  reach(p,0,elbow,wrist,open?'loose':'radio')
 }
 if(id==='05'){
 reach(p,1,[38,-147],n===32?[16,-158]:[14,-191],'radio')
 reach(p,0,[-31,-143],[-44,-162],'hold')
 }
 if(id==='02'&&[4,12,28,31,33].includes(n))handset(p,n===33)
 if(!projection&&id==='01'&&[6,7].includes(n))reach(p,n===6?1:0,n===6?[29,-145]:[-26,-140],n===6?[53,-156]:[-38,-167],'skewer')
 if(!projection&&id==='01'&&n===7)reach(p,1,[24,-146],[21,-106])
 if(!projection&&id==='08'&&[6,7,8].includes(n))reach(p,0,[-26,-144],n===6?[-51,-158]:[-36,-124],n===6?'hold':'loose')
 const base=p.palm
 p.palm=(c,side,col)=>{
 const a=p.arms[side>0?1:0]
 if(n===13&&side<0&&(id==="Z"||id==="26")){
 // Blend the two rigid limb segments across the elbow crease.
 c.save();c.translate(...a.elbow.slice(0,2))
 const z=id==="Z"
 const joint=new Path2D(z?"M-8 -4 Q-7 5 -4 6 Q-2 8 7 8 L6 -4 L-2 -6 L-4 -6":"M-6 -4 L-6 4 L4 5 L6 -2 L5 -6")
 c.fillStyle=col;c.fill(joint)
 c.strokeStyle=ink;c.lineWidth=1
 c.stroke(new Path2D(z?"M-9 -8 Q-7 4 -4 6 Q-2 8 7 8 M-1 -7 Q2 -9 6 -8":"M7 -6 Q7 1 4 5 M-7 -2 L-5 -5"))
 c.restore()
 }
 if(a.grip)grip(c,a,col)
 else base(c,side,col)
 }
}
function landing(){
 const kit=EP001AsokStairsKit.buildAsokStairs3D(T,{heroS01Rail:true,skywalkS02:true,gridlockStreet:true})
 kit.s20CutawayRail.visible=false
 kit.mountSigns({khehaTex:tex(img.sign_return_to_kheha_landing_decal),exitStreetTex:tex(img.sign_exit_street_landing_decal)})
 sc.add(kit.group)
 view([8.15,.04,13.23],[4.91,-.50,11.19],52)
 const uncle=actor('03',4.49,-1.60,11.49,45,'idleBreath',.33,'worry',p=>{
 reach(p,0,[-24,-154],[-46,-144],'hold')
 reach(p,1,[25,-145],[18,-109])
 })
 let v=uncle.point(-54,-141,-.02)
 bar([v.x,-1.59,v.z],[v.x,v.y,v.z],.021,'#8e9dac')
 bar([v.x,v.y,v.z],[v.x-1.13,v.y-.63,v.z],.031,'#cbd4da')
 actor('W05',5.27,-1.60,10.98,315,'idleBreath',.025,'worry',p=>{
 if(!projection||cue.phase<.54)reach(p,1,[31,-151],[-15,-178],'hold')
 })
}
