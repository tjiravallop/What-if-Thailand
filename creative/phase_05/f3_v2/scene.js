const paper='#ffe9b6'
function train(t){
 // Same physical doorway throughout. Reflected silhouettes are clipped to wet stone.
 enter()
 c.beginPath();c.moveTo(382,397);c.lineTo(483,355);c.lineTo(483,723);c.lineTo(382,681);c.clip()
 const dark=keys(t,0,.05,5.7,.05,5.8,.65,5.9,.28,6.07,.79,6.8,.82,6.92,.04)
 b('rgba(28,12,33,'+dark+')',380,350,120,380)
 if(t>5.94){
  c.globalAlpha=e(t,6.08,6.85)
  for(let [i,x] of [423,391,476,410,453].entries()){
   let delay=6.86+i*.109;
   let a=e(t,delay,delay+.33)
   enter(x+sin(i*14)*a*5,469+9*cos(i*8)+a*5,0,.8+.06*i)
   p('#27202b','M-21 199L-28 84 -22 31 -5 19 7 20 32 36 23 198Z')
   enter(0,19,(i%2?.38:-.29)*(1-a))
   p(black,'M-6 5L-8 -9 -16 -21 -13 -39 4 -45 15 -36 16 -20 8 -11 7 6Z')
   if(a>.62){
    p('#ffefbf','M-12 -25L-3 -24 -5 -20 -11 -21Z M2 -24L11 -26 8 -21 4 -21Z')
    glow(0,-23,23,9,'#ef933534')
   }
   exit();exit()
  }
 }
 exit()
 enter();p('#0c1221c9','M403 666L430 666 460 677 448 680 412 680Z')
 glow(430,677,45,9,'#0b0f1ef5')
 glow(413,669,26,6,'#0b0e12ff');glow(447,677,24,5,'#0b0e12ff');exit()
 enter();c.globalAlpha=.46;c.beginPath();
 for(let i=0;i<57;i++)c.rect(368+5*sin(i*2.6+t*3),718+i*4,117,2.5+sin(i))
 c.clip();c.translate(-49+sin(t*4)*2,31);c.transform(1,0,.07,1,0,0);guard(t,true);exit()
 guard(t);glow(391,428,43,77,'#ffd1553d');glow(477,535,49,116,'#ff8b2c26')
}
function platform(t,doors=true){
 c.drawImage(bg,0,0,540,960)
 c.fillStyle=paper;c.font='32px Thai';c.fillText('อโศก',131,181);
 c.font='bold 24px sans-serif';c.fillText('/ ASOK',220,180)
 b('#040d2038',0,0,540,960)
 glow(482,52,141,113,'#ffad4b44')
 for(let k=0;k<70;k++){
  const [x,y,z]=rain[k];let r=(t*1.7+x*13)%1
  enter(540*x,728+217*y,0,1,.17);c.strokeStyle='rgba(255,215,136,'+(.45*(1-r))+')';c.lineWidth=3;c.beginPath();c.arc(0,0,r*(4+12*z),0,Math.PI*2);c.stroke();exit()
 }
 if(doors)train(t)
}
function caption(){
 c.font='36px Thai';const title='พี่ครับ'
 c.lineWidth=6;c.strokeStyle='#0e101ae0';c.strokeText(title,221,772)
 c.fillStyle='#fff1d7';c.fillText(title,221,772)
}
window.frame=(i)=>{
 const t=i/24;
 c.setTransform(2,0,0,2,0,0)
 const closeGuard=i>=64&&i<116, reaction=i>=116&&i<149
 if(i>=164){
  const z=2.83+.18*e(t,6.83,8.24)
  enter(310-z*423,428-z*507,0,z)
  platform(t);exit()
  glow(505,172,166,283,'#ffbe5638')
 }else if(closeGuard){
  const z=4.05+.36*e(t,2.66,4.8)
  enter(277-z*429,411-z*517,0,z)
  platform(t);exit()
  glow(34,148,126,390,'#ffba5344')
 }else{
  const z=reaction?1.73:1+.03*e(t,0,2.64)
  enter((reaction?103:540)*(1-z),430*(1-z),0,z)
  platform(t,!reaction);exit()
  weather(t,false)
  if(reaction){
   b('#09162b44',0,0,540,960)
   enter(9,-285,0,1.56)
  }else enter(-12+7*sin(t*1.8),10,0,.975)
  lead(t);exit()
  // The train fixture dims across the platform and the passenger together.
  const flicker=keys(t,0,0,5.70,0,5.79,.18,5.9,.04,6.08,.27,6.8,.22)
  b('rgba(12,27,49,'+flicker+')',0,0,540,960)
  glow(5,261,221,371,'#088e9e21')
  glow(332,511,111,218,'#ffab3624')
 }
 weather(t,true)
 b(grad(0,732,0,961,'#10132400','#0c0e20b8'),0,732,540,229)
 enter();c.globalAlpha=.215;c.globalCompositeOperation='overlay';b(print,0,0,540,960);exit()
 if(t>=1.19&&t<2.24)caption()
 if(i>=198)b('#0b0d17',0,0,540,960)
 return cv.toDataURL('image/jpeg',.96).split(',')[1]
}
