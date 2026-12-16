// Static staging in the pixel space of the original 1942 × 809 platform.
// Each tuple holds costume number, centre, floor line, direction, and depth scale.
const platform=new Image()
platform.src='../motion_15/platform.png'
const commuters=[
 [16,946,574,1,.246], [19,1008,575,-1,.235],
 [2,846,637,1,.319], [14,1137,642,-1,.316],
 [27,900,675,1,.34], [28,964,688,-1,.344],
 [23,1068,713,-1,.394], [12,806,770,1,.49]
]
const extra=[
 [13,368,632,1,.32], [8,532,636,1,.312], [11,1428,639,-1,.313],
 [6,1655,646,-1,.33], [21,1251,651,1,.324], [30,434,681,1,.368],
 [29,617,693,-1,.37], [18,1512,705,-1,.398], [20,703,748,1,.455],
 [15,1353,758,-1,.465], [22,322,785,1,.505], [24,1578,799,-1,.52]
]
// The forward lean moves the infected heads away from the standing pose.
const stagger={2:839,12:814,16:941,19:1026,23:1083,27:897,28:971,14:1156}
function drawCrowd(cv,vertical,selection){
  cv.width=vertical?1080:1920
  cv.height=vertical?1920:1080
  const c=cv.getContext('2d')
  const zoom=cv.height/platform.height
  c.translate(cv.width/2,0)
  c.scale(zoom,zoom)
  c.translate(-971,0)
  c.imageSmoothingQuality='high'
  c.drawImage(platform,0,0)
  const shade=c.createLinearGradient(0,0,0,809)
  shade.addColorStop(0,'#030e21a0')
  shade.addColorStop(.35,'#00173120')
  shade.addColorStop(.7,'#03152969')
  shade.addColorStop(1,'#00112530')
  c.fillStyle=shade;c.fillRect(0,0,1942,809)
  // Suspended station sign, kept within the narrow frame.
  c.fillStyle='#081520'
  for(const x of [877,1060]) c.fillRect(x,0,5,72)
  c.fillRect(836,59,270,72)
  c.strokeStyle='#f6dfb3';c.lineWidth=1.5;c.strokeRect(840,63,262,64)
  c.textAlign='center';c.fillStyle='#ffbc59';c.font='bold 33px Thai'
  c.fillText('อโศก',971,98)
  c.fillStyle='#faedd0';c.font='bold 13px Arial';c.fillText('A S O K',971,118)
  c.fillStyle='#74d9c8';c.fillRect(855,93,54,3);c.fillRect(1033,93,54,3)
  const people=(vertical?[...commuters]:commuters.concat(extra)).sort((a,b)=>a[2]-b[2])
  for(const [id,x,y,dir,k] of people){
    const actor=character(cast[id-1],selection[id-1])
    const ink=actor.getContext('2d')
    ink.globalCompositeOperation='source-atop'
    ink.fillStyle=y<600?'#73381163':y<665?'#09274b65':y<700?'#02214840':'#05192f22'
    ink.fillRect(0,0,400,1080)
    c.save()
    const infected=selection[id-1]==='Z'
    const size=infected&&id===12 ? .435 : k
    c.translate(infected?(stagger[id]??x):x,y)
    c.scale(size*dir,size)
    if(y>600){
      c.save();c.scale(1,-.68);c.globalAlpha=.23
      c.drawImage(actor,-200,-1032);c.restore()
    }
    const shadow=c.createRadialGradient(0,0,0,0,0,180)
    shadow.addColorStop(0,'#010915ed');shadow.addColorStop(.64,'#020815aa');shadow.addColorStop(1,'#04132400')
    c.save();c.scale(1,.12);c.fillStyle=shadow;c.fillRect(-180,-180,360,360);c.restore()
    c.drawImage(actor,-200,-1032)
    c.restore()
  }
  return people.sort((a,b)=>a[1]-b[1]).map(p=>p[0])
}
