globalThis.demo=(()=>{
 const E=WitExpression,names=Object.keys(E.poses),icons=Object.keys(E.paths)
 const cast=['W05/T05','07/07A','04/04A']
 const order=[6,1,9,3,11,5,0,8,2,10,4,7]
 const motions=['walk','walk','stop','walk','sprint','stop','stop','walk','stop','stop','walk','run']
 const fx=['sparkle','sparkle','angerMark','tears','sweatDrop','surpriseLines','questionMark','questionMark','blush','shockLines','stressShadow','exclamationMark']
 const gaze=[[0,0],[0,0],[0,0],[-.25,.85],[.3,0],[0,-.4],[.93,0],[-.6,-.35],[-.86,.7],[0,0],[0,.55],[0,0]]
 const cue=i=>({emotion:names[i],intensity:100,actingStyle:'Cinematic',gazeTarget:gaze[i],blink:i===9?[]:[5],onsetFrames:9,holdFrames:21,releaseFrames:6,
  emotionFX:i?[{enabled:true,name:fx[i],side:'right'}]:[],fxIntensity:100})
 function bg(c,w,h){
  const grad=c.createLinearGradient(0,0,0,h);grad.addColorStop(0,'#183748');grad.addColorStop(.73,'#54848b');grad.addColorStop(1,'#284554')
  c.fillStyle=grad;c.fillRect(0,0,w,h)
  c.fillStyle='#10263733'
  for(let i=0;i<6;i++)c.fillRect(i*w*.21,0,w*.018,h)
  c.fillRect(0,h*.79,w,h*.21)
 }
 const canvas=document.createElement('canvas');canvas.width=432;canvas.height=768
 const c=canvas.getContext('2d',{alpha:false})
 function shot(pair,i,mode,framing,f,angle=0,override){
  bg(c,432,768)
  const q=override||cue(i), motion='CD'.includes(mode)?motions[i]:'idle'
  const actor={pair,motion,angle},t=(i===3&&motion==='walk'?.62:1)*f/24,u=Math.min(1,f/35)
  const p=P9.pose(actor,t,u),height=-P9.pose({...actor,motion:'idle'},0,0).face[1]
  const z=[5.1,4.05,600/(height+40)][framing]
  const y=[343,238,170][framing]
  c.save()
  c.translate(216-p.face[0]*z,framing===2?687:y-p.face[1]*z);c.scale(z,z)
  const result=E.draw(c,actor,q,f,t,u,mode);c.restore()
  return result
 }
 function trial(n){
  const f=n%36,segment=Math.floor(n/36),index=Math.floor(segment/4)%12,framing=Math.floor(segment/48)
  const i=order[index],mode='ABCD'[segment%4]
  const pair=cast[(index+framing)%3]
  return {pair,i,mode,framing,f}
 }
 function play(n,continuous=false){
  if(continuous){
   const flow=[0,6,4,2,11,1,0],i=Math.floor(n/36),q=cue(flow[i])
   Object.assign(q,{fromEmotion:names[flow[Math.max(0,i-1)]],onsetFrames:13,holdFrames:23,releaseFrames:0,blink:[9]})
   shot(cast[0],flow[i],'B',0,n%36,0,q)
  }else{
   const {pair,i,mode,framing,f}=trial(n)
   shot(pair,i,mode,framing,f)
  }
  return canvas.toDataURL('image/jpeg',.94).split(',')[1]
 }
 function gallery(type){
  const isFX=type==='FX',angles=type==='Angles', cols=angles?6:4,rows=isFX?3:angles?3:12
  const sheet=document.createElement('canvas'),g=sheet.getContext('2d'),w=260,h=angles?310:285
  sheet.width=w*cols;sheet.height=h*rows+80;g.fillStyle='#0b1c29';g.fillRect(0,0,sheet.width,sheet.height)
  g.fillStyle='#ffcc84';g.font='bold 26px sans-serif';g.fillText('SIGNAL STUDIO    /    '+type+'    •    P1     /     INTERNAL',22,46)
  for(let r=0;r<rows;r++)for(let j=0;j<cols;j++){
   const x=j*w,y=80+r*h
   let label=''
   if(isFX){
    const name=icons[r*4+j];E.glyph(g,name,x+130,y+110,170,1);label=name
   }else{
    const a=angles?[0,45,90,180,270,315][j]:0
    const pair=cast[angles?r:Math.max(0,j-1)]
    shot(pair,angles?2:r,(!angles&&!j)?'A':'B',0,18,a)
    g.drawImage(canvas,0,55,432,432,x+5,y,250,250)
    label=angles?pair+'   '+a+'°':(j?pair:'Original')+'   /   '+names[r]
   }
   g.fillStyle='#f3e6cb';g.font='bold 16px sans-serif';g.fillText(label,x+12,y+(isFX?239:273))
  }
  return sheet.toDataURL('image/jpeg',.96).split(',')[1]
 }
 return {gallery,play,trial,shot,cast,order,cue,motions,canvas,names}
})()
