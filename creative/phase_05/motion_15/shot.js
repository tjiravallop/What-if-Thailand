window.heroHeadScale=.93
const layer=document.createElement('canvas')
const cues=contacts()
function camera(t){
 const h=position(t,false),z=position(t,true)
 if(t<5)return {x:h+keys(t,0,32,2.93,30,3.88,-32,4.99,-46),k:1.174-.045*e(t,3,4.99),y:792}
 if(t<7.96)return {x:z+keys(t,5,0,6.9,15,7.96,69),k:1.34-.14*e(t,5.9,7.9),y:815}
 return {x:(h+z)/2+keys(t,8,3,9.20,30,9.66,66,10.18,37,10.9,43,11.51,12,15,11),
  k:keys(t,7.96,1.095,9.54,.847,10.73,.914,11.44,.762,14.96,.755),y:740+2.3*sin(t*12)}
}
function platform(t,cam){
 const w=2290,h=w*bg.naturalHeight/bg.naturalWidth,top=611-.722*h
 b('#08172b',cam.x-440,-500,880,1700)
 for(let j=-1;j<=2;j++){
  if(Math.abs(j*w-cam.x)>w/2+412)continue
  enter(j*w,0,0,j%2?-1:1,1)
  c.drawImage(bg,-w/2,top,w+1,h)
  enter(0,top+h,0,1,-1);c.drawImage(bg,-w/2,-h,w+1,h);exit()
  b(grad(0,top+h,0,top+h+107,'#07183018','#061222ef'),-w/2,top+h,w,191)
  b(grad(0,130,0,820,'#01142722','#040f2c77','#0d15269f','#02142337'),-w/2,top,w,h)
  glow(0,459,238,320,'#ffad3429')
  exit()
 }
 // Platform canopy, separate from the train.
 enter(cam.x*.04)
 p('#0b1220','M-850 -480H5600V49H-850Z')
 b('#183c47',-850,46,6500,5)
 b('#0c131f',-850,58,6500,14)
 for(let j=-2;j<10;j++){
  const x=j*620-250
  if(Math.abs(x-cam.x)>730)continue
  enter(x,0)
  b('#081322',-101,45,8,50);b('#081322',90,45,8,50)
  b('#14242c',-124,91,246,64);b('#f2c575',-121,94,240,58)
  b('#0e1521',-118,97,234,52);b('#e44217',-115,100,8,45)
  c.fillStyle='#ffeac0';c.textAlign='center';c.font='bold 29px Thai'
  c.fillText('อโศก  /  ASOK',3,134)
  b('#e6ffdf',176,70,273,5);glow(316,73,235,53,'#62ede889')
  exit()
 }
 exit()
}
function wetActor(m){
 const {t,x,y,feet,z,size}=m
 const screen=c, res=cv.width/540
 if(layer.width!==520*res){layer.width=520*res;layer.height=672*res}
 c=layer.getContext('2d')
 c.setTransform(res,0,0,res,(260-x)*res,(584-y)*res)
 c.clearRect(x-260,y-584,520,672)
 actor(m)
 c.globalCompositeOperation='source-atop'
 b(grad(x,y-520,x,y,'#ffe77608','#e05d0900','#0435524a'),x-260,y-560,520,648)
 glow(-20,438,225,385,'#ff900b38')
 c.globalCompositeOperation='source-over'
 c=screen
 enter(x,y)
 glow(0,0,161*size,21*size,'#060917d4')
 for(let n=0;n<155;n++){
  const d=n*2
  c.globalAlpha=.38*Math.exp(-d/157)*(.69+.3*sin(n*n+3*t))
  const offset=(2*sin(n*2+7*t)+sin(n*.4-3*t))*(1+d/36)
  c.drawImage(layer,0,(580-d*1.26)*res,520*res,3.2*res,-260+offset,d-3,520,2.35)
 }
 exit()
 for(let f of feet){
  const a=clamp(1-(y-f.y)/61)
  enter();c.globalAlpha=.9*a
  glow(f.x+9*f.dir,Math.max(f.y,y-7),55*size,9*size,'#03040cff');exit()
 }
 c.drawImage(layer,x-260,y-584,520,672)
 for(let hit of cues){
  const dt=t-hit.t
  if(hit.z!==Number(z)||dt<0||dt>.34)continue
  enter(hit.x,hit.y)
  c.globalAlpha=(1-dt/.34)*.83
  c.strokeStyle='#abfaf8';c.lineWidth=1.2
  c.beginPath();c.ellipse(0,0,23+145*dt,1+24*dt,0,0,6.29);c.stroke()
  for(let j=0;j<16;j++){
   const v=dt*(74+j*14),dy=dt*(50+(j*183%240))*(hit.lift>60?1.53:.9)-dt*dt*1010
   if(dy>0)b(j%3?'#a5e5e8':'#ffd078',(14+v)*(j%2?1:-1),-dy,2,2+j%5)
  }
  exit()
 }
}
function paint(i){
 const t=i/24,cam=camera(t),r=cv.width/540
 c.setTransform(r,0,0,r,0,0)
 enter(270,cam.y,0,cam.k)
 c.translate(-cam.x,-lane)
 platform(t,cam)
 exit()
 const flash=keys(t,2.98,0,3.032,.34,3.105,0,3.17,.12,3.24,0,5,.09,5.24,0)
 enter();c.translate(-((cam.x*.3)%540),0);weather(t,false);c.translate(540,0);weather(t,false);c.translate(-1080,0);weather(t,false);exit()
 enter(270,cam.y,0,cam.k)
 c.translate(-cam.x,-lane)
 if(i>=120)wetActor(pose(t,true))
 if(i<120||i>=191)wetActor(pose(t,false))
 exit()
 weather(t,true)
 enter();c.globalAlpha=flash;b('#b7edff',0,0,540,960);exit()
 b(grad(0,0,0,960,'#010515ba','#00112800','#08122400','#050c1a00','#0213228a'),0,0,540,960)
 b(grad(0,0,540,0,'#01051555','#00001100','#080b1200','#06071100','#01041453'),0,0,540,960)
 enter();c.globalAlpha=.2;c.globalCompositeOperation='overlay';b(print,0,0,540,960);exit()

}

// Short shutter during the chase to soften the movement of feet and train.
// Sample the rig and camera together, keeping stationary details sharp.
const exposure=document.createElement('canvas')
function frame(i){
 const width=.34*e(i,260,276)
 if(width===0)paint(i)
 else{
  if(exposure.width!==cv.width){
   exposure.width=cv.width;exposure.height=cv.height
  }
  const ctx=exposure.getContext('2d')
  for(let j=0;j<3;j++){
   paint(i+(j-1)*width*.5)
   ctx.globalAlpha=1/(1+j)
   ctx.drawImage(cv,0,0)
  }
  c.resetTransform()
  c.drawImage(exposure,0,0)
 }
 return cv.toDataURL('image/jpeg',.955).split(',')[1]
}
