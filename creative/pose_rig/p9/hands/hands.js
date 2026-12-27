// F3 eight-view hand cutouts. Wrist centre (0,0), fingers up. Units are 1/34 wrist width.
;(function(root,make){
 const api=make()
 if(typeof module==='object'&&module.exports)module.exports=api
 else root.F3Hands=api
})(globalThis,()=>{
 const names=Object.freeze({open:'แบมือ',fist:'กำมือ',thumbsUp:'เยี่ยม',peace:'สองนิ้ว',horns:'คาราบาว',pinky:'เกี่ยวก้อย',grip:'กำหลวม'})
 const ink='#171525'
 // A shared vector display list keeps the Canvas and standalone SVG versions identical.
 function paint(pose,skin,linked=false,view=0,handle=false,layer='all'){
  if(!Object.hasOwn(names,pose))throw Error('Unknown hand pose '+pose)
  if(!/^#[0-9a-f]{6}$/i.test(skin))throw Error('Expected #rrggbb')
  const paths=[]
  const color=(hex,t)=>'#'+[1,3,5].map(i=>Math.round(parseInt(skin.slice(i,i+2),16)*(1-t)+parseInt(hex.slice(i,i+2),16)*t).toString(16).padStart(2,'0')).join('')
  const shadow=color('#5c1c25',.39),dark=color('#43192b',.69),lit=color('#fff3c3',.59),nail=color('#ffe0af',.48)
  const fill=(d,f=skin)=>paths.push([d,f,0])
  const line=(d,w=1.8,c=dark)=>paths.push([d,c,w])
  const cut=(d,w=3.1)=>{fill(d);line(d,w,ink)}
  const gleam=d=>fill(d,lit),shade=d=>fill(d,shadow)
  // Turn about the wrist's long axis. Thumb-side and little-finger-side
  // profiles use different depth orders; angle remains the in-plane rotation.
  if(view||pose==='grip'){
   const rad=view*Math.PI/180,cs=Math.cos(rad),sn=view===180?0:Math.sin(rad)
   const back=cs<-.1,edge=Math.abs(cs)<.1,near=sn>0
   const open=pose==='open',peace=pose==='peace',horns=pose==='horns'
   const hook=pose==='pinky',grip=pose==='grip',up=pose==='thumbsUp'
   const axis=(x,z=0)=>Math.round(cs*x+sn*z)
   const tone=color('#80361f',.2)
   const round=(d,w,c=skin)=>{line(d,w+3,ink);line(d,w-2,c)}

   const palmW=edge?(open?13:18):view===0||view===180?31:26
   const top=open||peace||horns?-56:grip?-55:-54
   const backX=Math.round(-sn*5)
   const L=backX-palmW,R=backX+palmW
   const palm=`M-17 5L-17 -6Q${L} -21 ${L} -38L${L} ${top+8}Q${L} ${top} ${L+9} ${top}L${R-8} ${top+2}Q${R} ${top+2} ${R} ${top+12}L${R} -35Q${R} -20 17 -6L17 5Z`
   function base(){
    cut(palm)
    shade(`M-16 4L-16 -6Q${L+1} -21 ${L+1} -39L${L+5} -46L${L+8} -28L-6 -12L1 -11L-9 -7L-7 4Z`)
    gleam(`M10 1L12 -10L${R-3} -30L${R-4} -20L15 -5L14 2Z`)
    line(`M${L+1} -43L${L+1} -32`,2,'#16b9b3')
   }
   // Endpoints carry distinct depths so the fingers still separate in profile.
   const digits=open?[
    [-23,-54,-28,-104,14,-6],[-8,-55,-2,-119,15,0],[8,-51,22,-108,14,5],[22,-44,42,-81,12,11]
   ]:peace?[[-22,-54,-46,-111,15,-9],[-8,-55,12,-121,15,7]]:
    horns?[[-22,-54,-27,-96,15,-7],[22,-45,36,-79,13,10]]:[]
   const rays=digits.map(([x,y,X,Y,w,z])=>{
    const a=axis(x,-5),b=axis(X,z)
    return {a,y,b,Y,w,d:`M${a} ${y+8}Q${a} ${y-4} ${b} ${Y}`}
   })
   if(near)rays.reverse()
   function extend(){
    for(const {d,w} of rays)line(d,w+3,ink)
    for(const {a,y,b,Y,d,w} of rays){
     line(d,w-2,skin)
     const t=(a+b)/2,h=(y+Y)/2
     line(`M${a-3} ${y+4}L${t-3} ${h}L${b-3} ${Y+3}`,2.6,shadow)
     if(back){
      fill(`M${b-4} ${Y+6}q0 -11 8 -7l-1 9 -6 1Z`,nail)
      line(`M${b-4} ${Y+6}l5 1M${t-3} ${h}l6 -1`,1.25)
     }else{
      line(`M${b+1} ${Y-2}L${b+2} ${Y+5}`,2.2,lit)
      line(`M${t-3} ${h}l6 -1`,1.45)
     }
    }
   }
   function hookTip(){
    if(!hook||linked)return
    const x=axis(23,-5),k=axis(31,edge?6:2)
    const end=edge?axis(39,22):k+Math.sign(cs)*11
    const d=`M${x} -41Q${x} -62 ${k} -69Q${end} -78 ${end} -60`
    round(d,13)
    line(`M${x-2} -45L${k-2} -63`,2.5,shadow)
    line(`M${end-2} -62l4 1`,1.5)
    line(`M${k} -70L${(end+k)/2} -72`,2.5,lit)
   }
   function openThumb(){
    const x=axis(-21,3),t=axis(-51,14),q=axis(-37,12)
    round(`M${x} -26Q${q} -43 ${t} -60`,16)
    line(`M${x-3} -26L${q-3} -46`,4,shadow)
    line(`M${t} -62l2 4`,3,lit)
    line(`M${q-3} -47l6 -3`,1.7)
   }
   function thumb(){
    if(open)return openThumb()
    const x=axis(-21,4),mid=axis(-24,18),tip=axis(grip?-2:1,grip?28:25)
    const low=grip?-21:-36,hi=grip?-28:-48
    round(`M${x} -25Q${mid} -32 ${mid} ${hi}L${tip} ${low}`,19)
    line(`M${x-3} -25L${mid-3} ${hi+4}L${tip-3} ${low+4}`,4,shadow)
    line(`M${tip} ${low-3}l-3 5`,5,nail)
    line(`M${mid} ${hi-3}l${(tip-mid)*.42} 3`,2.5,lit)
   }
   // Grip layers share one handle axis. The prop lies under the curled pads.
   let split
   function rod(){
    split=paths.length
    if(!grip||!handle)return
    const x=axis(0,15),span=axis(60)
    round(`M${x-span} -42h${span*2}`,16,'#754535')
    line(`M${x-span} -46h${span*2}`,3,'#df9e56')
    if(!sn)return
    const end=x-Math.sign(sn)*Math.abs(span),r=Math.max(1,Math.abs(sn)*7)
    cut(`M${end} -50a${r} 8 0 1 0 .01 0Z`,2)
    line(`M${end} -45v6`,2,'#7d4430')
   }
   function curled(){
    const xs=[-23,-7.5,8,22],ys=[-59,-61,-57,-51]
    const order=near?[3,2,1,0]:[0,1,2,3]
    for(const i of order){
     if(open||(peace&&i<2)||(horns&&(i===0||i===3))||(hook&&i===3))continue
     const x=axis(xs[i],-5),y=ys[i]+(grip?-6:0)
     const j=axis(xs[i],grip?18:13),v=axis(xs[i]*.93,grip?24:16)
     const b=y+(grip?18:26),w=i===3?13:15
     const d=`M${x} ${y+10}Q${x} ${y} ${(j+x)/2} ${y}Q${j} ${y} ${j} ${y+7}L${v} ${b}`
     round(d,w,near===(i===3)&&edge?tone:skin)
     line(`M${(j+x)/2-2} ${y-2}l4 1`,3,lit)
     line(`M${j-3} ${y+11}l6 -1`,1.55)
     line(`M${v-2} ${b-3}l4 -1`,5,nail)
    }
   }
   function dorsal(){
    // Back of the hand, knuckle ridge and raised tendons.
    const bump=grip?6:0
    if(!open)fill(`M${L+3} -47L${axis(15,-6)} -55L${axis(-6,-6)} -60L${axis(-20,-6)} -58L${R-4} -47Z`)
    for(let i=0;i<4;i++){
     const x=axis([-22,-7,8,22][i],-6)
     const y=[-57,-59,-56,-49][i]-bump
     if(!open&&!(peace&&i<2)&&!(horns&&(i===0||i===3))&&!(hook&&i===3)){
      fill(`M${x-6} ${y+10}v-8q2 -10 12 -4l1 10Z`)
      line(`M${x-7} ${y+2}q1 -11 14 -5`,2.5,ink)
     }
     gleam(`M${x-4} ${y+4}l6 -1 -2 5 -5 1Z`)
     if(i===0||i===2)line(`M${x} ${y+14}L${x*.46} -16`,1.9,shadow)
    }
   }
   if(up){
    // The thumb rotates across the stack of four rolled fingers. The two
    // oblique views expose different amounts of the knuckle ridge.
    const tx=axis(-6,14)
    function stem(){
     const x=axis(-18,4)
     cut(`M${x-8} -37Q${tx-9} -73 ${tx-9} -96Q${tx-8} -106 ${tx+1} -105Q${tx+11} -103 ${tx+9} -86L${x+10} -42`)
     shade(`M${tx-7} -96L${tx-4} -78L${x} -41L${x-7} -38Q${tx-8} -77 ${tx-7} -96Z`)
     line(`M${tx} -99l2 8`,5,back?nail:lit)
     line(`M${tx-5} -79h8`,1.8)
    }
    const toward=near&&!back
    if(!toward)stem()
    base()
    if(!near&&!back){
     for(let i=3;i>=0;i--){
      const y=-54+i*14
      round(`M${edge?-16:-23} ${y}Q0 ${y-4} ${edge?10:16} ${y}`,15-i*.58)
      line(`M${edge?-12:-19} ${y-1}h8`,2.5,lit)
     }
    }else{
     const k=near?R-3:L+3,d=near?1:-1
     for(let i=3;i>=0;i--){
      const y=-54+i*13
      const outer=k+d*(6-i*1.5)
      fill(`M${k-d*11} ${y+9}L${k-d*11} ${y-2}Q${outer} ${y-10} ${outer} ${y+2}L${outer} ${y+9}Z`)
      line(`M${k-d*9} ${y-3}Q${outer} ${y-10} ${outer} ${y+2}L${outer} ${y+9}`,2.6,ink)
      line(`M${k-d*4} ${y}h${d*3}`,2.5,lit)
     }
     line(`M${k+d*1.5} -6L${17*d} -5`,2.5,ink)
     if(back)line(`M${k-d*13} -46l${-d*11} 22M${k-d*6} -30l${-d*11} 13`,2,shadow)
    }
    if(toward)stem()
   }else{
    if(back||edge&&!near)thumb()
    if(back){rod();curled()}
    if(near&&!edge&&!back)hookTip()
    extend()
    base()
    // Hide the proximal boundary of the straight fingers at the knuckles.
    for(const {a,y,w} of rays)line(`M${a} ${y-3}v10`,w-2,skin)
    if(back)dorsal()
    else{
     if(open||peace)line(`M${L+5} -42Q0 -49 ${R-5} -41`,1.8)
     if(grip){
      fill(`M${L+1} -48L${R-1} -48L${R-1} -37Q0 -24 ${L+1} -36Z`,dark)
     }
     rod();curled()
    }
    if(!near||edge||back)hookTip()
    if(!back&&(!edge||near))thumb()
    if(grip&&edge){
     const x=sn*15
     const hole=`M${x} -50a8 8 0 1 0 .01 0Z`
     fill(hole,handle?'#9b5d34':dark);line(hole,2.4,ink)
     if(handle)line(`M${x-3} -44l6 4`,2.5,'#f0ad58')
    }
   }
   if(grip&&layer!=='all')return layer==='base'?paths.slice(0,split):paths.slice(split)
   return paths
  }

  if(pose==='open'){
   cut('M-17 5L-18 -6Q-32 -22 -35 -34L-56 -58Q-60 -65 -53 -67Q-48 -68 -42 -62L-29 -51Q-24 -47 -24 -55L-34 -102Q-35 -110 -29 -111Q-22 -113 -20 -103L-11 -68Q-10 -65 -9 -69L-10 -119Q-9 -127 -2 -126Q4 -126 5 -117L5 -70Q6 -65 7 -70L15 -109Q17 -117 23 -115Q29 -114 28 -106L22 -60Q22 -55 25 -60L36 -84Q40 -90 45 -87Q50 -85 47 -77L32 -37Q30 -24 19 -10L17 5Z')
   shade('M-17 4L-18 -6L-30 -25L-34 -35L-54 -58L-40 -49L-28 -38L-21 -25L-6 -12L-12 -11L-8 4Z M-30 -108L-24 -82L-17 -61L-22 -46L-23 -54Z M-9 -116L-4 -65L-9 -58Z M9 -60L20 -97L17 -67L12 -53Z M25 -48L44 -81L31 -49L19 -33Z M5 -11L24 -32L18 -13Z')
   gleam('M-30 -107L-25 -107L-22 -96L-26 -94Z M0 -121L3 -119L2 -96L-1 -99Z M20 -110L25 -110L22 -100L19 -99Z M-52 -65L-44 -61L-40 -54Z M-17 -42L-3 -48L14 -45L2 -42L6 -40Z M19 -7L14 3L11 -4Z')
   line('M-23 -49Q-5 -44 -7 -22M-10 -34Q4 -43 17 -37M-17 -54Q0 -60 17 -50M-30 -83L-23 -84M-6 -94L1 -94M15 -87L21 -86M34 -67L39 -65M-43 -53L-40 -57')
   line('M-32 -102L-29 -88',2,'#19b6b2')
   return paths
  }
  if(pose==='thumbsUp'){
   cut('M-17 5L-19 -6Q-32 -17 -32 -36L-30 -53L-17 -74Q-11 -82 -11 -99Q-10 -107 -3 -105Q7 -103 8 -88Q9 -76 3 -62L23 -61Q32 -60 32 -52L29 -44L30 -34L26 -24L24 -16L16 -5L17 5Z')
   shade('M-17 4L-19 -6Q-32 -21 -30 -38L-27 -51L-13 -73L-4 -90L-8 -69L-21 -45L-24 -27L-13 -15L-5 -10L-9 4Z M5 -78L-2 -60L11 -57L5 -20L-3 -23L-12 -55Z')
   gleam('M-8 -100L-3 -102Q4 -98 4 -89L0 -85L-2 -96Z M-25 -47L-12 -65L-19 -45L-24 -36Z')
   const tips=['M26 -62Q35 -61 34 -53Q34 -46 27 -45L1 -43Q-8 -43 -8 -51Q-8 -59 1 -60Z','M26 -45Q35 -45 33 -37Q32 -30 25 -29L-1 -29Q-10 -31 -9 -38Q-8 -44 0 -44Z','M24 -30Q32 -30 30 -24Q29 -17 21 -16L0 -16Q-8 -17 -7 -24Q-6 -30 0 -30Z','M19 -16Q26 -17 24 -11Q23 -5 14 -5L4 -5Q-2 -5 -2 -11Q-2 -16 4 -16Z']
   tips.forEach((d,i)=>{
    cut(d,2.6)
    const x=[-6,-7,-5,0][i],y=[-51,-37,-23,-10][i]
    shade('M'+x+' '+y+'q2 5 12 4l13 -1q-24 7 -25 -3')
    gleam('M'+(x+4)+' '+(y-3)+'l9 -1 -3 4 -7 -1Z')
   })
   line('M-29 -51L-20 -66',2.2,'#1ab7b0')
   line('M-20 -40Q-13 -40 -12 -31M-10 -70L-4 -68')
   return paths
  }
  // The folded fingers fan around the palm. Thumb crosses on top.
  const v=pose==='peace',rock=pose==='horns',hook=pose==='pinky'
  const left=v?'L-30 -63L-52 -108Q-55 -115 -49 -118Q-42 -121 -38 -113L-14 -73Q-11 -69 -9 -75L5 -123Q8 -131 15 -128Q21 -126 19 -117L5 -60':
   rock?'L-29 -62L-34 -95Q-35 -103 -28 -104Q-21 -105 -20 -96L-13 -65':'L-30 -57L-25 -64'
  const right=rock?'L16 -56L29 -80Q33 -88 39 -85Q45 -82 42 -75L31 -47':
   hook&&!linked?'L16 -54L24 -67Q31 -79 42 -74Q51 -70 49 -60Q48 -54 42 -54Q37 -54 37 -61Q36 -65 34 -61L30 -43':'L30 -51'
  cut('M-17 5L-18 -6Q-31 -18 -32 -35'+left+'L0 -55'+right+'Q33 -26 19 -9L17 5Z')
  shade('M-17 4L-18 -6Q-30 -20 -30 -39L-21 -42L-15 -21L11 -15L-3 -11L-11 -11L-8 4Z M13 -9L25 -34L29 -44L27 -28L20 -12Z')
  gleam('M6 -6L17 -15L14 3L10 1Z M-9 -20L12 -22L5 -18Z')
  if(v){
   shade('M-49 -112L-22 -68L-18 -49L-26 -54L-30 -65Z M-10 -72L11 -119L-2 -71L-2 -56Z')
   gleam('M-46 -114L-42 -112L-31 -95L-35 -96Z M12 -125Q17 -125 16 -118L13 -107L10 -112Z M-24 -56L-9 -61L-1 -55Z')
   line('M-38 -88L-32 -91M-2 -97L5 -95M-26 -70L-20 -72M-7 -79L-1 -78')
   line('M-51 -107L-43 -91',2.2,'#16b9b3')
  }
  if(rock){
   shade('M-32 -95L-24 -73L-23 -46L-28 -58Z M19 -56L36 -82L25 -46Z')
   gleam('M-28 -100L-24 -98L-21 -85L-25 -88Z M36 -82L40 -81L36 -73L32 -74Z')
   line('M-29 -82L-23 -83M-27 -70L-22 -71M27 -67L33 -64')
   line('M-32 -95L-30 -81',2.3,'#19b6b2')
  }
  if(hook&&!linked){
   shade('M18 -54L30 -70L27 -57L23 -46Z M34 -65L42 -67L40 -57L37 -62Z')
   gleam('M31 -71Q43 -77 47 -63L44 -65L40 -70Z')
   line('M25 -63L30 -60M40 -61L46 -61')
  }
  function finger(x,y,w,h){
   const r=x+w,b=y+h
   cut(`M${x} ${y+7}q0 -7 ${w*.48} -7Q${r-1} ${y} ${r} ${y+7}L${r-1} ${b-6}q-1 6 ${-w*.5} 6Q${x} ${b} ${x} ${b-7}Z`,2.45)
   shade(`M${x+1} ${y+7}l4 10 2 8 5 2 -6 1 -5 -4Z`)
   gleam(`M${x+4} ${y+5}l6 -2 3 4 -7 1Z`)
   fill(`M${x+4} ${b-4}v-6q${w*.24} -3 ${w-8} 0v6q-4 3 ${8-w} 0`,nail)
   line(`M${x+4} ${y+13}l${w-8} -1`,1.4)
  }
  if(!rock&&!v)finger(-32,-66,17,33)
  if(!v)finger(-15,-68,17,34)
  finger(2,-64,16,33)
  if(!hook&&!rock)finger(18,-57,14,29)
  // Rounded thenar pad and the tip of the folded thumb.
  cut('M-26 -17Q-37 -27 -35 -42L-29 -51Q-26 -55 -19 -52L3 -42Q11 -38 6 -32Q1 -24 -9 -28L-17 -31Q-15 -25 -11 -23',2.8)
  shade('M-33 -41L-25 -46L-16 -36L-5 -31L-17 -31L-18 -24L-13 -18L-26 -19L-32 -28Z')
  gleam('M-27 -49L-23 -50L-9 -43L-20 -44Z M-28 -35L-23 -33L-20 -25Z')
  fill('M-5 -41Q6 -39 5 -34L0 -30L-9 -35Z',nail)
  line('M-8 -42L-11 -36M-25 -37L-20 -36')
  line('M-34 -40L-31 -26',2.4,'#17b8ae')
  return paths
 }
 const defaults='#ffb05c'
 const views=Object.freeze([0,45,90,135,180,225,270,315])
 const poses=Object.freeze(Object.keys(names))
 // Both wrist centres and the contact move together as the camera turns.
 function pairAnchors(view=0){
  const t=view*Math.PI/180,x=Math.round(40*Math.cos(t)),y=Math.round(7*Math.sin(t))
  return [[-x,y],[x,-y]]
 }
 function linked(skin,other,view){
  const [[lx,ly],[rx,ry]]=pairAnchors(view)
  const left=[paint('pinky',skin,true,view),lx,1,ly]
  const right=[paint('pinky',other,true,(360-view)%360),rx,-1,ry]
  // Fingers overlap in profile. Put the far knuckles behind the near palm.
  const reverse=view>180
  const near=reverse?right:left,far=reverse?left:right
  const axis=lx>0?-1:1
  const a=reverse?-axis:axis
  const front=reverse?other:skin,rear=reverse?skin:other
  const edge=view===90||view===270
  const under=[
   ['M22 -51Q9 -74 -2 -66Q-10 -61 -9 -48Q-8 -41 -3 -42Q3 -43 3 -54Q7 -57 16 -38L19 -35',rear,3,ink],
   ['M19 -38L10 -59L4 -59L-2 -51L0 -63L7 -65L22 -50Z','#44143244',0]]
  const over=[
   ['M-23 -51L-11 -66Q-3 -76 6 -68Q12 -63 9 -49Q6 -42 2 -44Q-4 -45 -3 -54L-4 -57L-16 -39L-19 -35',front,3,ink],
   ['M-19 -39L-9 -61L-3 -63L2 -58L5 -46L0 -46L-4 -54L-6 -53L-16 -38Z','#44143244',0],
   ['M-12 -64Q-2 -76 6 -64L-3 -66L-10 -61Z','#fff0b1aa',0],
   ['M-14 -56L-9 -53M3 -56L8 -55',ink,1.5]]
  if(edge){
   const profile=[
    ['M-4 -39Q-8 -56 7 -65Q20 -75 25 -58Q26 -47 18 -47Q13 -47 12 -55Q5 -51 8 -37',front,3,ink],
    ['M-2 -48L9 -62L16 -64L8 -56Z','#fff0b1aa',0],
    ['M2 -54L6 -50M17 -56L23 -56',ink,1.6]]
   return [far,[under,-4*a,a,-5],near,[profile,0,a,3]]
  }
  return [far,near,[under,0,a,-3],[over,0,a,1]]
 }
 const cache=new Map()
 function layers(pose,opts){
  const {skin=defaults,other='#d68a50',side='left'}=opts
  if(!['left','right'].includes(side))throw Error('Expected left or right')
  if(pose!=='linked'&&!poses.includes(pose))throw Error('Invalid pose')
  if(![skin,other].every(v=>typeof v==='string'&&/^#[0-9a-f]{6}$/i.test(v)))throw Error('Expected #rrggbb')
  const {view=0,handle=false,layer='all'}=opts
  if(layer!=='all'&&(pose!=='grip'||handle||!['base','cover'].includes(layer)))throw Error('Grip layer needs a bare grip')
  if(!views.includes(view))throw Error('Hand view must be 0 to 315 in 45 degree steps')
  const facing=side==='left'?view:(360-view)%360
  const key=[pose,skin,other,side,view,Boolean(handle),layer].join('/')
  if(!cache.has(key)){
   const data=pose==='linked'?linked(skin,other,view):[[paint(pose,skin,false,facing,handle,layer),0,side==='left'?1:-1]]
   if(cache.size>=128)cache.clear()
   cache.set(key,data)
  }
  return cache.get(key)
 }
 const shapes=new Map()
 function draw(ctx,pose,opts={}){
  const {x=0,y=0,angle=0,width=34}=opts
  if(!(width>0)||![x,y,angle,width].every(Number.isFinite))throw Error('Invalid hand transform')
  const parts=layers(pose,opts)
  ctx.save()
  ctx.translate(x,y);ctx.rotate(angle);ctx.scale(width/34,width/34)
  ctx.lineJoin=ctx.lineCap='round'
  for(const [paths,dx,s,dy=0] of parts){
   ctx.save();ctx.translate(dx,dy);ctx.scale(s,1)
   for(const [d,color,w,outline] of paths){
    if(!shapes.has(d))shapes.set(d,new Path2D(d))
    if(!w||outline){ctx.fillStyle=color;ctx.fill(shapes.get(d))}
    if(w){ctx.lineWidth=w;ctx.strokeStyle=outline||color;ctx.stroke(shapes.get(d))}
   }
   ctx.restore()
  }
  ctx.restore()
 }
 // Accept the Master Rig's {x,y} or P9's [x,y,z] joints.
 function attach(ctx,pose,arm,opts={}){
  const {elbow:e,wrist:w=arm.hand}=arm
  const x=w.x??w[0],y=w.y??w[1],dx=x-(e.x??e[0]),dy=y-(e.y??e[1])
  const length=Math.hypot(dx,dy)
  const width=opts.width??length*.225
  draw(ctx,pose,{...opts,x,y,width,angle:opts.angle??(Math.atan2(dx,-dy)+(opts.bend??0))})
 }
 // Return false for an unassigned arm, leaving the original hand/contact pose intact.
 function renderer(config){
  return (ctx,arm,near,skin,width)=>{
   const spec=config[near?'near':'far']
   if(!spec)return false
   const opts=typeof spec==='string'?{pose:spec}:spec
   attach(ctx,opts.pose,arm,{skin,width,side:near?'right':'left',...opts})
   return true
  }
 }
 function svg(pose,opts={}){
  const box=pose==='linked'?'-92 -90 184 104':'-72 -136 144 150'
  const groups=layers(pose,opts).map(([paths,dx,s,dy=0])=>{
   const body=paths.map(([d,c,w,outline])=>`<path d="${d}" fill="${!w||outline?c:'none'}"${w?' stroke="'+(outline||c)+'" stroke-width="'+w+'"':''}/>`).join('\n')
   return `<g transform="translate(${dx} ${dy}) scale(${s} 1)">${body}</g>`
  })
  return `<svg xmlns="http://www.w3.org/2000/svg" width="${pose==='linked'?1472:1152}" height="${pose==='linked'?832:1200}" viewBox="${box}" stroke-linecap="round" stroke-linejoin="round">${groups.join('\n')}</svg>`
 }
 return Object.freeze({poses,names,views,pairAnchors,draw,attach,renderer,svg})
})
