// The guard is anchored at the soles. Both feet stay planted as his weight shifts.
function guard(t,reflection=false){
 const turn=keys(t,0,-.94,2.76,-.94,3.07,-1,3.4,-.44,3.79,-.14,4.04,.77,4.35,.65,4.8,.8,6,.78,7.8,1)
 const reach=keys(t,0,0,6.42,0,6.89,.18,7.12,.12,7.71,.94,8.23,1)
 const lean=keys(t,0,0,2.89,0,3.52,.76,3.84,.6,4.27,1,6.42,1,7.22,.83,7.78,1.48,8.26,1.79)
 const x=433,y=673
 enter(x,y,0,.808,reflection?-.55:.808)
 const hipX=1-5*lean, hipY=-135+3*lean;
 for(let side of [-1,1]){
  let fx=side*20,fy=side*5,knee=fx-lean*(side<0?8:4);
  enter(fx,fy);p('#0d1018',side<0?'M-10 -15L10 -13 12 0 -28 0 -29 -5Z':'M-11 -15L8 -15 24 -6 23 0 -12 0Z');exit()
  let top=hipX+side*13;
  p(side<0?'#202332':'#151924','M'+(top-14)+' '+hipY+'h28L'+(knee+11)+' -68 '+(fx+11)+' '+(fy-10)+'h-23L'+(knee-12)+' -70Z')
  p('#3e4143','M'+(top-13)+' -125L'+(knee-5)+' -73 '+(knee+1)+' -62 '+(fx-9)+' -16 '+(knee-10)+' -69Z')
 }
 enter(hipX,hipY,-.014-.113*lean)
 const wide=1.075-.115*Math.abs(turn)
 enter(0,0,0,wide,1)
 for(let s of [1,-1]){
   enter(s*32,-85,s===1?-.14+.1*lean:.16+reach*.93+.045*sin(4*t),s,1)
   p(black,'M-12 2L6 -3 15 8 17 42 11 45 9 95 1 106 -6 101 -7 55Z')
   p('#a09562','M0 44L14 40 10 66 8 91 2 100 -4 94 -5 62Z')
   p('#424338','M-5 45L10 40 1 64 3 93 -4 87Z')
   p('#ffc770','M14 42L11 69 9 72 9 42Z')
   p('#e6ae60','M-11 4L7 0 17 8 19 41 -9 45Z');p('#67504a','M-8 9L5 7 13 32 -6 43Z')
   p('#ffdf89','M8 0L17 7 19 40 15 26Z');b('#29202b',-6,36,23,4)
   p('#fae6b7','M0 4L9 2 15 9 13 26 7 17 16 36 3 34Z')
   p('#24242d','M-10 4L6 -1 11 4 -9 10Z')
   b('#f1c681',0,3,4,2)
   p('#161923','M0 14L9 13 10 20 6 25 1 22Z')
   p('#dbad66','M1 16L8 15 7 18 5 21Z M-6 40L7 39 5 46Z')
   if(s<0){
    enter(2,92,.15-.46*reach)
    p('#71694c','M-6 -3L7 -5 10 6 7 16 -4 15 -9 6Z')
    for(let i=0;i<4;i++){enter(i*4-5,10,(1.5-i)*.24*reach,1,.52+reach*.48);p(i===3?'#beb17e':'#696244','M-2 0H2L3 12 1 20 -1 13Z');exit()}
    exit()
   }
   exit()
 }
 p('#121724','M-29 -84L-11 -93 17 -92 36 -80 27 -29 26 7 -28 7 -27 -34 -39 -77Z')
 p('#282933','M-17 -88L19 -84 24 -60 13 -4 -15 0Z')
 p('#efa54b','M-39 -78L-28 -86 -13 -91 -31 -78 -30 -44Z M36 -81L23 -86 34 -74 30 -45Z')
 p('#101520','M-31 -59L-26 -43 -28 -34 -31 -38Z M27 -60L25 -45 32 -55Z M-26 -16L12 -12 25 -17 23 -9 -22 -10Z')
 p('#394043','M-25 -52L-21 -68 -20 -75 -14 -52Z M-30 -15L18 -11 -28 -9Z')
 p('#1aafb2','M-38 -76L-34 -70 -30 -48 -33 -53Z')
 enter(-turn*8,-88)
 p('#f0c487','M-21 -4L-12 -8H13L19 -4 12 14 0 9 -12 16Z')
 p(black,'M0 8L6 14 3 17 8 33 -7 35 -4 17 -7 14Z')
 p('#18191f','M-12 -22L6 -25 11 -13 12 -3 2 7 -10 -3Z')
 p('#565446','M-10 -21L8 -9 0 3Z')
 exit()
 for(let band of [-47,-28]){
  enter(0,band,.046*turn);b(grad(-29,0,29,0,'#ffcf77','#c19f79','#767a75','#f2a250'),-28,0,56,7);exit()
 }
 p('#1a1d25','M-26 -39H-7V-31H-25Z')
 b('#c58f50',-24,-37,13,3)
 p('#111219','M-7 -86L0 -79 8 -86 11 -47 -9 -47Z')
 for(let y of [-72,-58])b('#907858',0,y,1.4,1.4)
 p('#0c1119','M-23 -79L-17 -81 -11 -48 -16 -47Z M19 -81L23 -78 18 -52 13 -55Z')
 p('#374047','M-12 -40L14 -39 8 -36 -11 -37Z M-6 -19L20 -20 16 -17Z')
 b(black,-28,-6,55,12);b('#ab7747',-6-6*turn,-4,14,8)
 enter(17-6*turn,-62,.07*sin(t*3)-.12,1)
 b('#0d121a',-10,-9,19,31);b('#161626',6,-28,2,20);b('#474644',-7,-6,13,6)
 for(let j=0;j<3;j++)b('#453638',-7,9+j*3,12,1)
 const on=(t<1.1&&sin(25*t)>.07)||(t>2.53&&t<2.79)||t>3.92
 p('#464245','M-11 -10L-8 -11 7 -11 10 -8H-9V22L-11 19Z')
 b('#cca56d',-7,-12,4,2)
 b(on?'#ff541a':'#72353a',-7,3,8,4);if(on)glow(-4,5,16,16,'#ff6611cc')
 exit();exit()
 const roll=keys(t,0,.18,2.83,.18,3.29,.3,3.94,-.16,4.28,-.06,4.58,-.15,6.8,-.18,7.32,.1,8.26,.02)
 // Four drawn views with silhouette-specific neck anchors. Move the
 // pivot through the turn and release the eye shadow on the radio cue.
 const view=turn<-.69?0:turn<-.31?1:turn<.27?2:3
 const light=e(t,3.80,4.07)*(1-.27*e(t,6.05,6.24)+.27*e(t,6.8,6.98))
 const dip=keys(t,0,3,2.8,3,3.15,6,3.77,3,4.03,-2,4.28,.15,4.60,-.36,6.81,0,7.21,3,7.69,-2)
 enter(-turn*5,-92+dip,roll-.13*light+.07*reach,1.04)
 infectedHead(view,light)
 exit();exit();exit()
}

// Each isolated cel is sampled from the same transparent atlas. Shade the
// head inside its alpha only, keeping the outline clear of the train plate.
const cels=[]
function infectedHead(index,light){
 const row=index>=4?1:0
 const width=cast.naturalWidth/4,height=cast.naturalHeight/2
 if(!cels[index]){
  const lit=document.createElement('canvas'),dark=document.createElement('canvas')
  lit.width=dark.width=width;lit.height=dark.height=height
  const ll=lit.getContext('2d'),dd=dark.getContext('2d')
  ll.drawImage(cast,(index%4)*width,row*height,width,height,0,0,width,height)
  dd.drawImage(lit,0,0);dd.globalCompositeOperation='source-atop'
  const shade=dd.createLinearGradient(0,0,0,height)
  shade.addColorStop(0,'#18162840');shade.addColorStop(.42,'#171727f7')
  shade.addColorStop(.72,'#18212bdc');shade.addColorStop(1,'#1313229b')
  dd.fillStyle=shade;dd.fillRect(0,0,width,height)
  cels[index]={lit,dark}
 }
 const w=56, h=w*height/width
 const x=[-22,-25,-28,-32,-28,-28,-28,-28][index]
 const atY=-h+2
 const {lit,dark}=cels[index]
 c.drawImage(lit,x,atY,w,h)
 if(light<1){enter();c.globalAlpha*=1-light;c.drawImage(dark,x,atY,w,h);exit()}
 if(index===3&&light>.15){
  enter();c.globalAlpha*=light
  glow(x+25,atY+25,6,3,'#ffdc7891')
  exit()
 }
}

function commuters(t){
 // Stagger passengers in depth and turn in response to the same chime.
 const people=[
  // id, x, chin height, size, delay, initial roll, shirt, shadow
  [4,421,450,.61,.03,.32,'#b79459','#544443'],
  [6,456,448,.635,.20,-.22,'#576976','#22243a'],
  [5,439,487,.62,.29,-.38,'#896360','#432638'],
  [7,470,494,.68,.45,.42,'#9d9d82','#374348']
 ]
 for(const [id,x,y,k,lag,roll,shirt,shade] of people){
  const a=e(t,6.77+lag,7.16+lag)
  const focus=e(t,6.92+lag,7.27+lag)
  const hunch=e(t,7.29+lag,7.91+lag)
  const sway=sin(t*3+id*12)*.7
  enter(x+(id===5?2:-3)*hunch,y+7*(1-a)+sway,roll*.12,k)
  p(black,'M-9 -12H10L13 4 38 15 48 91 29 94 24 60 29 219 -24 217 -25 70 -34 98 -45 90 -37 17 -12 3Z')
  p(shirt,'M-9 4L10 5 35 17 26 54 29 87 -27 87 -34 21Z')
  p(shade,'M-34 21L-16 32 -3 52 -12 19 12 15 24 53 29 86 -27 87Z')
  p('#171926','M-10 -13H11L9 10 1 22 -9 8Z M-28 44L-9 59 -21 56Z')
  p('#9a9665','M-6 -11H8L6 4 1 16 -4 5Z')
  if(id===5){
   p('#ec9f50','M-12 5L1 19 11 6 7 22 -3 23Z')
   p('#311d24','M-30 16L-24 12 21 72 19 80Z')
  }else if(id===7){
   p('#e1c18e','M-30 16L-12 4 -3 28 -20 20 -14 29Z M10 3L25 14 17 23 11 21 -3 30Z')
   p(black,'M-16 18L2 56 13 19 6 52 1 63Z')
   b('#b29f6d',-3,57,10,13)
  }else{
   p('#ddd2a5','M-13 4L1 18 -9 23 -19 11Z M11 5L17 13 11 22 1 18Z')
   p('#2b2530','M-4 19H5L2 26 7 61 0 74 -5 65 -2 26Z')
  }
  enter(roll*10*(1-a)-hunch*2,2+3*(1-a),roll*(1-a)-.16*hunch+sway*.02)
  infectedHead(id,.03+.84*focus)
  exit();exit()
 }
}
