// F3.01–04. All masks use the original sheet coordinates. Shoe and knee
// targets are in scene units, so a paused body never marches in place.
const outfits = {
  1:{belt:416,cloth:'#164241',shadow:'#0e1822',shoe:[146,914,127,84],pivot:178,
     arm:'M87 219L119 233 127 282 114 327 119 359 98 400 174 383 147 527 104 546 50 550 6 537 9 395 58 389 31 314Z',shoulder:[96,235]},
  2:{belt:433,cloth:'#c49a67',shadow:'#5a3a29',shoe:[427,925,139,66],pivot:459,
     arm:'M336 211L367 195 400 234 405 314 383 324 399 396 434 442 409 488 304 370Z',shoulder:[370,226]},
  3:{belt:543,cloth:'#493e3e',shadow:'#211e29',shoe:[740,929,157,67],pivot:776,
     arm:'M645 262L682 250 705 279 710 352 697 403 683 407 681 513 710 545 735 778 694 802 584 780 587 360Z',shoulder:[667,305]},
  4:{belt:581,cloth:'#2d3049',shadow:'#181622',shoe:[1048,923,127,71],pivot:1081}
}
function stampLook(code,mask){
 const a=looks[parseInt(code)-1]
 enter()
 if(mask)c.clip(new Path2D(mask))
 c.drawImage(a.images[Number(code.endsWith('B'))],a.cx-200,-32)
 exit()
}
function bust(code,x,y,scale,dir,angle){
 const a=looks[parseInt(code)-1]
 enter(x,y,angle,dir*scale,scale)
 c.translate(-a.ear[0],-a.ear[1])
 stampLook(code)
 exit()
}
function pantsLink(start,end,w1,w2,base,fold){
 const dx=end.x-start.x,dy=end.y-start.y,len=Math.hypot(dx,dy)
 enter(start.x,start.y,-Math.atan2(dx,dy))
 p(ink,`M${-w1-2} -6H${w1+2}L${w2+2} ${len+4}H${-w2-2}Z`)
 p(base,`M${-w1} -6H${w1}L${w2} ${len+2}H${-w2}Z`)
 p(fold,`M${-w1} -5L${w2*.68} 4 ${-w2*.6} ${len*.57} ${w2} ${len*.31} ${-w2} ${len}Z`)
 line('#36c6b0',1.4,-w1-2,-4,-w2-2,len)
 exit()
}
function legsF3(code,o,hip,q,side,move,run,slope){
 const near=side<0,child=parseInt(code)===4
 const reach=hip*.47,f=side*sin(q),s=side*cos(q)
 const dx=f*move*reach*(run?.73:.56)+side*11
 const lift=Math.max(0,s)*move*(run?reach*.87:reach*.34)
 const foot={x:dx,y:-16-lift+dx*slope}
 const a={x:side*12,y:-hip}
 const knee=joint(a,foot,Math.max((hip-16)*.501,Math.hypot(a.x-foot.x,a.y-foot.y)*.5005),1)
 const cloth=near?o.cloth:o.shadow
 pantsLink(a,knee,21,17,cloth,ink)
 disk(knee.x,knee.y,17,cloth)
 pantsLink(knee,foot,child?10:16,child?8:13,child?'#ffac50':cloth,child?'#af5430':ink)
 if(child)line(paper,16,foot.x,foot.y+4,foot.x*.74+knee.x*.26,foot.y*.74+knee.y*.26)
 const [x,y,w,h]=o.shoe
 enter(foot.x,foot.y,move*(.28-.65*f)*Math.max(0,s),.32)
 c.translate(-o.pivot,-y-17)
 stampLook(code,`M${x} ${y}h${w}v${h}h-${w}Z`);exit()
}
function commuter(code,x,y,k,dir,t,run=0,fall=0,move=1,slope=0){
 const id=parseInt(code),a=looks[id-1],o=outfits[id]
 const q=t*(run?9.7:5.35)+id*1.25+(code.endsWith('B')?1.5:0)
 const hip=(980-o.belt)*.335-8-6*move*cos(2*q)-7*run
 if(x < -340 || x > 1010)return
 enter(x,y,dir*fall,k*dir,k)
 glow(0,0,71,9,'#020816bd')
 disk(0,-hip+1,33,o.cloth)
 for(let d of [1,-1])legsF3(code,o,hip,q,d,move,run,slope)
 let lean=.026*sin(t*3+id)+.05*move+.19*run
 enter(0,-hip,lean,.335)
 c.translate(-a.cx,-o.belt)
 // Fill the moving arm's former silhouette with the matching shirt.
 const upper=`M${a.range[0]} 0H${a.range[1]}V${o.belt+26}H${a.range[0]}Z`
 if(o.arm){
  const [sx,sy]=o.shoulder
  const fill=['','#f8e4b9','#174341','#bd3e1e'][id]
  // The far arm counter-swings from the shoulder. The short sleeves
  // in the atlas conceal the overlap where the elbow bends.
  enter(a.cx+(id===3?113:75),sy+69,-.08+(.28+.38*run)*move*sin(q))
  const ex=12,ey=101,angle=.14+1.19*run+.11*sin(q)
  const hx=ex+125*sin(angle),hy=ey+125*cos(angle)
  line(ink,42,0,0,ex,ey,hx,hy)
  line('#c97230',31,0,0,ex,ey,hx,hy)
  line(fill,41,0,0,7,55)
  enter(hx,hy,-angle)
  p(ink,'M-21 -9H20L26 21 9 50 -14 45 -23 19Z')
  p('#ed983e','M-15 -5H14L21 20 7 44 -10 40 -17 16Z')
  b(ink,-20,-17,40,10)
  exit();exit()
  enter();c.clip(new Path2D(upper))
  const path=new Path2D(upper)
  path.addPath(new Path2D(o.arm));c.clip(path,'evenodd')
  stampLook(code);exit()
  p(fill,`M${sx-6} ${sy}l38 6 6 64 34 67 6 ${o.belt-sy-135}h-85Z`)
  p('#151323aa',`M${sx} ${sy+31}l43 71 25 -23 -42 79 -16 -42Z`)
  if(id===3)line(cream,3,672,302,692,384,706,525)
  if(id===2){
   // Backfill the pocket and restore the knuckles hidden by the pocket seam.
   p('#134044','M357 256L393 243 427 400 377 402Z')
  }
  enter(sx,sy,(id===2?.08:0)-(.21+.32*run)*move*sin(q)+.025*sin(4*t))
  c.translate(-sx,-sy)
  if(id===2){
   p(ink,'M392 451L421 435 451 469 429 508 401 496Z')
   p('#f7a13f','M395 455L419 441 446 470 426 501 405 491Z')
   line('#692f19',4,407,484,426,493)
  }
  stampLook(code,o.arm);exit()
 }else stampLook(code,upper)
 exit();exit()
}
function person(id,x,y,k,dir,t,run=0,fall=0,move=1,slope=0){
 commuter(roster[id%roster.length],x,y,k,dir,t,run,fall,move,slope)
}
const roster=['02A','01A','04A','02B','01B','04B','03B','03A']
function audition(){
 for(let i=0;i<4;i++)commuter(['01A','02A','03A','04A'][i],70+i*134,411,1.0,1,.12,0,0,0)
 for(let i=0;i<4;i++)commuter(['01B','02B','03B','04B'][i],63+i*130,868,1.0,1,.31,1)
}
