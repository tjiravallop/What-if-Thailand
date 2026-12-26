// Optional EP003 G03 wardrobe for projected P9 poses. Apply before drawPart.
// The clothing shares the skeleton, torso silhouette and depth ordering of W16.
function dressWorker(p,wrapped=true,castingTest=false){
 if(p.rig.outfit!=='W16'||(!castingTest&&p.rig.head!=='T16'))throw Error('G03 wardrobe requires W16/T16')
 const draw=p.paint
 const line='#15172a', teal='#11918e', deep='#085365', gold='#ffc544',white='#fff4d9'
 const side=Math.sin(p.yaw),front=Math.cos(p.yaw)>-1e-6
 p.paint=(c,parts)=>{
  function path(d,fill,stroke=line,w=1.2){
   const a=new Path2D(d)
   if(fill){c.fillStyle=fill;c.fill(a)}
   if(stroke){c.lineWidth=w;c.strokeStyle=stroke;c.stroke(a)}
   return a
  }
  function torso(){
   const {neck:n,hip:h}=p
   c.save()
   c.translate(h[0],h[1]);c.rotate(Math.atan2(n[0]-h[0],h[1]-n[1]))
   c.scale(p.cut.width*(p.zShoulderBoost||1),Math.hypot(n[0]-h[0],h[1]-n[1])/80)
   c.translate(0,-80)
   path('M-20 65H21L22 84L5 93L0 89L-6 93L-22 84Z','#f4ddad')
   path('M-19 74L-6 81L-16 80L-21 83ZM18 74L6 86L12 85Z','#70473362',null)
   const shape=path(p.cut.outline(79),teal)
   c.save();c.clip(shape)
   path('M-26 5L-12 32L-19 24L-15 48L-4 43L-15 58L-6 56L-20 71L-27 82Z M25 31L13 51L21 46L12 60L25 56Z','#06324e73',null)
   path('M-24 11L-12 2L-16 10Z M24 23L12 39L21 35Z M6 65L20 51L16 60Z','#b4fff543',null)
   path('M-26 24H26V30H-26Z',deep,null)
   path('M-26 24H26',null,'#c4ebe6',1.65)
   c.translate(side*10,0);c.scale(1-.22*Math.abs(side),1)
   if(front){
    path('M-9 0L-14 11L-6 20L0 12L7 20L14 9L8 0L0 10Z',deep)
    path('M0 13V29',null,line,.9)
    path('M6 33H19V44L13 47L6 44Z',teal,line,.8)
    path('M7 36H18',null,white,1.4)
    path('M-9 4L0 44L10 4',null,line,3.6)
    path('M-7 13L-3 31',null,gold,3.7)
   }else{
    path('M-13 3Q0 12 13 3',null,line,3)
    path('M1 7L10 5',null,gold,3)
    path('M-18 35H18',null,deep,2)
   }
   c.restore()
   path('M-22 67Q0 71 22 67V74Q0 77 -22 74Z','#2e303e',line,1)
   if(front){
    path('M-5 69H5V75H-5Z',gold,line,.9)
    c.translate(side*10,0);c.scale(1-.37*Math.abs(side),1)
    path('M-2 39H2V45H-2Z',gold,line,.9)
    path('M-13 43H13V60H-13Z',white,line,1.3)
    path('M-12 44H12V48H-12Z','#22658c',null)
    path('M-10 50H-3V57H-10Z','#3f838c',null)
    path('M0 51H10M0 54H8M0 57H6',null,deep,1)
   }
   c.restore()
  }
  function arm(l){
   parts.arm(l)
   const [x,y]=l.sh, dx=l.elbow[0]-x,dy=l.elbow[1]-y
   const len=Math.hypot(dx,dy)
   if(len<6)return
   c.save();c.translate(x,y);c.rotate(Math.atan2(-dx,dy))
   c.scale(p.limbWidth,len/44)
   path('M-8 1Q-5 -9 4 -6Q10 -4 9 6L9 16Q1 19 -9 16Z',teal)
   path('M-9 11L9 12V16Q2 19 -9 16Z',deep,line,.9)
   path('M-7 0L-5 9L-3 2Z','#87d6bc',null)
   if(wrapped&&l.s===-1){
    path('M-8 18Q0 21 8 18L8 31Q0 34 -8 31Z',white,line,1)
    path('M-7 23L7 27M-6 28L7 30',null,'#bfaa8a',.95)
   }
   c.restore()
  }
  draw(c,{...parts,torso,arm})
 }
}
