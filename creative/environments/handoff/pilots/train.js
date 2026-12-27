// Perspective is rebuilt for every frame. Dimensions in P3 units, Y up.
function train(t,mode,link=false){
 const a=cfg.T17,exit=link?smooth((t-cfg.link.exitStart)/(6-cfg.link.exitStart)):0
 const z=link?a.startDistance:mix(a.startDistance,a.endDistance,smooth((t-a.followUntil)/(6-a.followUntil)))
 const r=cfg.link.turnRadius,arc=link?max(0,(t-cfg.link.exitStart)*speed/r):0
 const yaw=min(PI/2,arc)
 const track=speed*t-r*(arc-sin(yaw)),cam=track-z
 const x=r*(1-cos(yaw)+arc-yaw)
 const sway=sin(2*PI*t/period)*7
 ctx(540-sway-exit*478,0)
 const h=a.horizon,far=a.gangway-cam
 const point=(x,y,d)=>[x*a.focal/d,h+(a.eye-y)*a.focal/d]
 function face(f,x,y,X,Y,b,e){
  p(f,...point(x,y,b),...point(X,Y,b),...point(X,Y,e),...point(x,y,e))
 }
 function panel(f,x,y,X,Y,b){
  p(f,...point(x,y,b),...point(X,y,b),...point(X,Y,b),...point(x,Y,b))
 }
 if(mode.far){
  rect(fade(0,1920,night,petrol,ink),-1600,0,3400,1920)
  face(fade(770,2020,'#798587','#416078','#172b44'),-420,0,420,0,far,92)
  face(fade(0,821,'#192c46','#687f87','#e3bb86'),-405,648,405,648,far,92)
  for(let k of [-1,1]){
   ctx(0,0,k,1)
   face('#18273a',119,648,215,648,far,92)
   face(cream,130,646,195,646,far,92)
   face('#f69a45',132,645,140,645,far,92)
   face('#0f2035',323,646,395,646,far,92)
   face('#415f70',392,646,392,0,far,91)
   face('#0d2034',388,0,402,0,far,90)
   face('#162d42',166,0,173,0,far,90)
   face('#99c6bf',166,0,168,0,far,90)
   face('#ffffff12',69,0,100,0,far,90)
   end()
  }
  // Bellows, doors to the following car and illuminated route strip.
  panel(ink,-405,650,405,0,far)
  panel('#607182',-388,632,388,6,far)
  panel('#293749',-247,589,247,0,far)
  for(let i=0;i<5;i++){
   panel(i%2?ink:'#3f5568',-224+i*10,584-i*8,224-i*10,0,far)
  }
  panel('#de9153',-164,539,164,7,far)
  panel(cream,-147,522,147,484,far)
  panel(ink,-144,455,144,123,far)
  panel('#577181',-121,430,121,147,far)
  panel('#ffb557',-200,630,200,600,far)
  for(let y of [0,3,6])panel(ink,-190,y*4+1,190,y*4,far)
  for(let b=far-505;b> -505;b-=505){
   let lo=max(90,b),hi=b+505
   if(hi<=90)continue
   face('#17283e',-404,0,404,0,hi,hi-3)
   face('#1d3248',-410,648,410,648,hi,hi-10)
   if(b>100){
    face('#0e2238',-90,647,90,647,b+142,b+30)
    for(let i=0;i<7;i++)face('#516573',-86,647,86,647,b+34+i*15,b+38+i*15)
   }
   for(let k of [-1,1]){
    ctx(0,0,k,1)
    face('#fcad5029',-40,0,345,0,hi,lo+(hi-lo)*.61)
    face('#c8c6aa',392,584,392,19,hi,lo)
    face('#253446',393,641,370,573,hi,lo)
    face('#ffdc83',368,581,368,574,hi,lo)
    end()
   }
  }
 }
 // Four doorway bays, alternated with longitudinal seats.
 for(let i=0;i<5;i++){
  const center=a.sideExit-cam-i*1490
  for(let k of [-1,1]){
   ctx(0,0,k,1)
   function bay(b,e,door){
    if(e<105||b>=far)return
    const start=b,stop=e
    e=min(far,e);b=max(91,b)
    if(e-b<3)return
    const w=e-b
    const wall=(f,y,Y,t=0,u=1)=>face(f,390,y,390,Y,max(91,start+(stop-start)*t),max(91,start+(stop-start)*u))
    if(mode.far){
     wall(ink,572,0)
     wall('#758da0',565,12,.018,.982)
     if(door&&i===0&&k===1){
      wall(fade(180,1260,'#344d69','#ec9465','#ffcb74','#426778'),559,0,.05,.95)
      for(let m=0;m<4;m++)wall('#1a3248',350+m*28,65,.08+m*.2,.24+m*.2)
      wall(gold,55,41,.05,.95)
     }else{
      wall(ink,511,door?149:209,.05,.95)
      wall(fade(190,1260,'#243853','#9d6064','#ffab60','#ffe08c'),496,door?169:222,.074,.926)
      for(let m=0;m<8;m++){
       let u=.077+m*.105,top=260+82*rnd(m+31*i+k)
       wall('#223753',top,door?169:222,u,u+.1)
       wall('#dc995b',top-10,top-17,u+.02,u+.03)
      }
      wall('#bce6ec30',492,225,.31,.43)
      wall(ink,door?565:510,door?0:215,.48,.52)
      if(door){
       wall('#f8d798',135,122,.04,.96)
       wall(ink,38,0)
      }
     }
     wall('#e8b271',566,515,.025,.038)
     wall(ink,562,523,.18,.82)
     wall('#81cab1',551,545,.21,.79)
     for(let m=0;m<8;m++)wall(cream,556,539,.213+m*.08,.227+m*.08)
    }
    if(mode.mid&&!door){
     face(ink,238,110,238,0,b,e)
     face('#264158',234,94,234,26,b,e)
     if(b>100)panel('#132239',222,244,389,0,b)
     for(let m=6;m>=0;m--){
      let z=start+(stop-start)*m/7,v=z+(stop-start)/7
      // Clamp individual seats at the lens, without rescaling the full bench.
      if(z>=far)continue
      v=min(v,far)
      if(v<=96)continue
      z=max(z,96)
      const seat=(f,x,y,X,Y)=>face(f,x,y,X,Y,z,v)
      seat(ink,389,258,344,122);seat(ink,343,122,218,131)
      seat(ink,218,131,218,80)
      face('#d95b22',382,249,348,130,z+2,v)
      face('#ffad46',375,236,348,138,z+5,v-3)
      face('#ffca63',346,130,224,138,z+2,v-2)
      seat('#b34a24',221,126,221,93)
      seat(cream,222,135,222,127)
      if(z>100)panel(ink,218,136,344,123,z)
     }
    }
   }
   bay(center-210,center+210,true)
   bay(center-1280,center-210,false)
   end()
  }
 }
 function fixtures(b,front){
  if(b<92||b>far||front!==(b<z))return
  for(let k of [-1,1]){
   ctx(0,0,k,1)
   if(mode[front?'near':'mid']){
    let s=a.focal/b
    let pts=[...point(160,0,b),...point(160,464,b),...point(230,540,b),...point(230,644,b)]
    for(let [color,w] of [[ink,17],['#486474',11],[cream,4]])l(color,w*s,...pts)
    panel(ink,145,9,175,0,b)
    panel('#85b7b9',148,8,172,6,b)
    for(let j=0;j<4;j++){
     let f=b-j*203
     if(f<170)continue
     let [x,y]=point(211,540,f)
     ctx(x,y,a.focal/f)
     l(ink,9,0,-20,0,43,-21,81,21,81,0,43)
     l('#efb657',4,0,43,-21,81,21,81,0,43)
     rect(ink,-8,-9,16,23);rect(teal,-4,-4,8,8)
     end()
    }
   }
   end()
  }
 }
 if(mode.mid)for(let k of [-1,1]){
  face(ink,k*212,553,k*212,535,far,95)
  face('#e5bb7f',k*212,550,k*212,546,far,95)
 }
 for(let i=0;i<5;i++)fixtures(a.sideExit-cam-i*1490-209,false)
 if(mode.person)runner(mode.pose,z,x,yaw)
 for(let i=0;i<5;i++)fixtures(a.sideExit-cam-i*1490-209,true)
 if(mode.near){
  for(let k of [-1,1])halo(k*386,166,393,'#ffb33821')
 }
 end()
}
