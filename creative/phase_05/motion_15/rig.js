const paper='#fff2c7', rim='#16b8b4'
function link(a,d,base,w,draw){
 const dx=d.x-a.x,dy=d.y-a.y
 enter(a.x,a.y,Math.atan2(-dx,dy),w,Math.hypot(dx,dy)/base)
 draw();exit()
}
function trousers(m,i){
 const {start,knee,end,foot}=m.legs[i],s=m.size,z=m.z
 const mid=i?'#22202b':z?'#253342':'#353037',shine=i?'#33303b':z?'#465366':'#55464a'
 link(start,knee,122,s,()=>{
  if(!i)p(rim,'M-30 -5L-34 41 -22 130 -11 131 -18 -6Z')
  p(black,'M-28 -12L18 -17 29 24 18 108 12 137 -19 130 -29 33Z')
  p(mid,'M-26 -11L20 -8 20 47 9 99 -17 126 -28 47Z')
  p(shine,'M-26 3L8 -1 -18 44 -24 82Z M-21 108L6 59 -13 111Z')
  p(black,'M-24 10L21 -2 -16 18Z M19 41L-10 99 14 69Z')
 })
 link(knee,end,122,s,()=>{
  if(!i)p(rim,'M-19 -7L-25 28 -16 116 -9 111 -13 -10Z')
  p(black,'M-17 -11L15 -12 23 19 13 94 18 114 12 124 -15 126 -17 111 -13 103 -21 34Z')
  p(mid,'M-14 -7L10 -2 16 17 -4 88 2 101 -14 116 -12 98 -19 29Z')
  p(shine,'M-16 7L8 -1 -13 30 -12 76Z M-13 97L5 88 -13 106Z')
  p(black,'M-18 23L13 -1 -17 12Z M-17 110L13 98 -5 111 16 110 -13 120Z')
 })
 const f=foot.dir
 enter(end.x,end.y,foot.tilt*f,s*(f<0?-1:1)*(.66+.34*Math.abs(f)),s)
 p(black,'M-15 -6L12 -8 22 0 43 6 47 18 37 20 -19 20 -20 10Z')
 p(z?'#28343a':i?'#c39664':'#ffce90','M-14 -4L12 -5 21 3 39 8 43 14 -16 13Z')
 p(z?'#46525b':'#fff0bc','M-17 14L43 14 43 17 -18 18Z M21 11L32 6 40 10Z')
 p(z?'#111320':'#835440','M-14 1L0 3 12 12 -15 11Z M10 1L20 1 12 4Z M15 5L26 4 18 8Z')
 exit()
}
function hand(z,open){
 if(z||open){
  p(black,'M-12 -7L9 -9 16 5 17 26 12 31 8 17 6 38 1 40 -3 25 -7 39 -13 35 -16 13Z')
  p(z?'#aba368':'#ffae54','M-10 -7L8 -6 13 5 15 24 10 13 5 11 4 34 -2 16 -9 32 -13 9Z')
  p(z?'#685939':'#cc5c2d','M-11 1L1 8 -8 11 -10 23Z')
 }else{
  p(black,'M-12 -5L9 -8 17 5 15 18 3 24 -12 17 -15 7Z')
  p('#ffad50','M-10 -6L9 -6 14 5 12 15 4 20 -10 15 -12 4Z')
  p('#af4926','M-10 12L8 16 4 19Z M2 2L14 5 10 8 10 6Z')
 }
}
function sleeve(m,far){
 const {t,z,phase,walk,moving,back,run,shock,lean,face}=m
 const side=far?-1:1
 const swing=moving*cos(walk-.17)*.48+back*.28*cos((t-8)*Math.PI/.47)
 // Shoulders counter-rotate against the travelling pelvis. Arms are
 // already reversing when the opposite shoe touches down.
 const drive=side*cos(phase+.87)
 const startX=mix(-side*(19+18*(1-Math.abs(face)))-swing*14*side,-side*13+drive*10,run)
 let a=.11-side*swing,el=.36+.16*side*cos(walk)
 if(z){
  a=mix(far?-.23+.35*sin(5*t):-.05-.32*sin(5*t),far?.65:.24,run)+.53*e(t,6.8,8.17)
  const grab=e(t,12.7,13.18)-e(t,13.43,13.87)
  a=mix(a,(far?.98:.09)+(far?.26:.68)*drive+(far?.46:.25)*grab,run)
  el=mix(far?.66:.32,far?.46:.82,e(t,5.82,7.78))+.19*sin(7*t+side)
  el=mix(el,(far?.44:.86)+.2*side*cos(phase+.12),run)
 }else{
  a+=keys(t,3,0,3.32,.45,3.8,-.23,4.35,-.05,7.88,0,8.23,.98,8.79,.53,9.32,.84,9.68,far?1.33:-1.42,10.28,.46,10.83,0)
  el+=keys(t,3,0,3.4,.52,4,.08,7.96,0,8.29,1.31,8.92,.78,9.64,.21,10.31,.77,10.83,.46)
  a=mix(a*face,-.44+1.055*drive,run)
  el=mix(el,1.53+.21*side*cos(phase+.45)-.08*sin(phase*2),run)
 }
 enter(startX,-130+2*sin(8*t+side),-a-lean)
 const sleeve=z?far?'#a08b66':'#f5d593':far?'#ae3017':'#f65015'
 const skin=z?'#a09862':far?'#d16b2f':'#ffab50'
 if(!far)p(rim,'M-18 -12L-29 -1 -25 51 -28 68 -14 79 -13 5Z')
 p(black,'M-22 -7L-8 -19 14 -14 24 10 20 63 25 72 14 89 -19 88 -25 69 -21 51Z')
 p(sleeve,'M-18 -5L-8 -15 12 -12 20 9 13 49 19 58 -19 63 -18 50 -23 11Z')
 p(z?'#88785a':'#7c221b','M13 0L-14 40 16 15 15 44 -15 61 21 52Z')
 p(z?'#ffe9b2':'#ff7824','M-18 -5L-6 -14 -16 26Z')
 p(sleeve,'M-21 65L15 57 20 69 -16 78Z')
 if(z){p('#172536','M-14 13L7 10 9 25 -1 34 -12 30Z');p('#ffbe49','M-8 17L4 16 2 23 -4 26Z')}
 enter(0,82,-el*face)
 p(black,'M-18 -6L17 -9 18 9 10 76 -11 81 -18 14Z')
 p(skin,'M-15 -4L13 -6 14 11 8 76 -9 75 -15 10Z')
 p(z?'#635536':'#c86025','M13 0L7 68 1 65Z M-13 0L9 -5 -13 7Z')
 if(!far){p(black,'M-11 57L11 55 11 65 -12 68Z');b('#ebbb72',-9,59,7,5)}
 enter(0,76,z?.26+.19*sin(12*t):.14*face)
 hand(z,shock&&t<10.5);exit();exit();exit()
}
function satchel(m){
 const {t,walk,run,phase,moving,back,lean}=m
 const sw=sin(walk-.67)*moving*.23+sin(phase-.86)*run*.106+back*sin(6*t)*.26
 const bx=-46-4*run+sw*33,by=-8+10*run-16*Math.abs(sw)+4*sin(phase*2-.5)*run
 p(black,'M24 -157L40 -149 '+(bx+5)+' '+(by+17)+' '+(bx-12)+' '+by+'Z')
 p('#72554a','M30 -98L13 -97 5 -79 19 -75Z')
 p('#edbd78','M14 -98L28 -93 21 -80 8 -85Z')
 p('#231c25','M15 -95L24 -92 20 -84 12 -87Z')
 enter(bx,by,-lean*.7+sw+.21)
 p(rim,'M-42 1L-49 68 -34 72 -27 -1Z')
 p('#12111a','M-39 -6L27 -8 39 2 34 65 -16 76 -43 65Z')
 p('#322b35','M-33 0L26 -2 29 59 -15 68 -37 59Z')
 p('#57444a','M-29 22L-12 28 -17 68 -37 59Z M-33 -2L32 -3 25 25 -15 31 -39 24Z')
 p('#1b1720','M-40 25L-13 29 29 21 28 27 -13 36 -38 29Z M-6 19L6 16 2 58 -11 60Z')
 p('#ffc577','M-7 31L4 29 4 37 -8 39Z')
 exit()
}
function torso(m){
 const {z,t,lean,run,shock,look,face}=m
 const body='M-37 -140L-9 -162 25 -153 47 -128 39 -58 48 -12 21 8 -44 0 -37 -59 -51 -113Z'
 enter(-4,0);p(rim,body);exit()
 p(black,body)
 if(z){
  p('#273646','M-33 -137L-8 -157 20 -150 42 -127 35 -59 40 -16 -38 -12 -32 -59Z')
  p('#151822','M-28 -128L24 -46 -22 -10 -39 -12Z')
  p('#f8dca2','M-24 -153L24 -151 31 -144 17 -110Z M-42 -101L42 -96 40 -79 -39 -84Z M-39 -57L38 -54 41 -38 -40 -40Z')
  p('#141620','M3 -146L21 -145 16 -136 22 -111 15 -103 8 -110 11 -135Z M-34 -22H44V-8H-34Z')
  p('#daa250','M17 -20H36V-8H17Z M22 -124H36V-119H22Z')
  b('#15141c',-31,-136,20,37);b(black,-31,-164,4,31)
  b('#ef4416',-26,-132,6,4)
  glow(-24,-130,18,16,sin(t*9)>0?'#ff2303dc':'#fa461035')
 }else{
  p(grad(-42,-48,48,-125,'#bc2b0d','#f24b12','#ff7523'),'M-34 -139L-9 -158 24 -149 43 -127 34 -63 40 -36 33 -31 43 -15 21 1 -40 -4 -33 -63 -47 -114Z')
  p('#721d17','M-36 -42L18 -86 -13 -46 39 -34 -26 -21Z M-38 -135L14 -125 -20 -93Z')
  p(black,'M-39 -3L27 -31 -2 -8 42 -13 24 3Z M-30 -81L7 -97 -31 -63Z M34 -62L26 -81 36 -73Z')
  p('#ff912e','M-5 -156L25 -149 42 -125 28 -135Z M-27 -18L-6 -20 -37 -9Z')
 }
 // The head leads both pivots. Show the nape for the two passing frames.
 enter(7,-148)
 p(black,'M-23 0L-17 -50 16 -49 21 0 8 22Z')
 p(z?'#948153':'#ed842f','M-18 -2L-14 -43 15 -38 15 -4 10 11Z')
 p(z?'#484237':'#ab4124','M-17 -22L16 -44 17 -5 -1 -13Z')
 p(black,'M-30 3L-19 -11 11 12 20 -8 33 5 16 0 11 26 -4 6 -22 16Z')
 p(z?'#ffe3aa':'#ee5016','M-27 3L-18 -7 6 12 -4 2 -21 12Z')
 if(z){
  enter(13+6*sin(7*t),-7,(.25*sin(5*t)+.14*sin(11*t))*(1-.69*run)-lean*.54,1.53)
  infectedHead(t<5.58?2:t<6.98?1:0,.51+.45*e(t,5.14,6.28));exit()
 }else{
  const pitch=-lean*.79+.07*sin(5*t)*(1-.75*run)+.014*run*sin(2*m.phase)+keys(t,3,0,3.24,-.19,3.61,.03,7.91,0,8.14,.25,8.42,0,10.88,.08)
  enter(-2*look,-36,pitch)
  if(Math.abs(look)<.43){
   p(rim,'M-42 -10L-30 -35 14 -42 41 -12 19 23 -24 29Z')
   p(black,'M-38 -8L-28 -33 -34 -37 8 -38 22 -33 35 -35 31 -27 39 -13 28 -14 21 21 11 14 4 23 -21 27 -29 8 -37 12 -33 -3Z')
   p(paper,'M-22 -22L0 -32 21 -18 -1 -25 -10 -14 -7 -24Z')
  }else{
   const h=.405*window.heroHeadScale
   enter(0,0,0,Math.sign(look)*h,h)
   portrait(t,e(Math.abs(look),.45,1)*.26,shock,.25*run*(1+sin(14*t)))
   exit()
  }
  exit()
 }
 exit()
}
function actor(m){
 const {hip,size,lean,z}=m
 trousers(m,1)
 enter(hip.x,hip.y,lean,size)
 sleeve(m,true)
 exit()
 enter(hip.x,hip.y,0,size)
 p(black,'M-38 -16L32 -14 36 19 8 35 -33 21Z')
 p('#3f3740','M-29 -8L27 -4 9 15 -24 25Z')
 exit()
 trousers(m,0)
 enter(hip.x,hip.y,lean,size)
 torso(m)
 if(!z)satchel(m)
 sleeve(m,false)
 exit()
}
