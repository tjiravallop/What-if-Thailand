// P5 is an optional module. Load it after f3-rig.js to keep older reviews small.
;(function(root,factory){
 if(typeof module==='object'&&module.exports)module.exports=factory(require('./f3-rig.js'))
 else root.F3Wardrobe=factory(root.F3Rig)
})(globalThis,R=>{
 const outfits=/*OUTFITS*/
 const images=/*SPRITES*/.map(data=>{
  if(typeof Image==='undefined')return null
  const img=new Image()
  img.src='data:image/webp;base64,'+data
  return img
 })
 const ready=Promise.all([R.ready,...images.map(img=>img?.decode())])
 const expressions='shock fear anger worry cry smirk happy laugh strain'.split(' ')
 const pad=i=>String(i).padStart(2,'0')
 const crowd=['14','01','27','10','08','13','03','09','02','26']
 const heads=outfits.slice(0,30).flatMap(({id})=>[id+'A',id+'B'])
 for(let i=1;i<=10;i++)heads.push('C'+pad(i))
 for(let i=1;i<=20;i++)heads.push('T'+pad(i))
 const pairs=[]
 for(const o of outfits){
  const travel=o.id.startsWith('W')
  const choices=travel?heads.slice(70).filter(h=>Math.floor((+h.slice(1)-1)/5)===Math.floor((+o.id.slice(1)-1)/5))
   :[o.id+'A',o.id+'B',...(crowd.includes(o.id)?heads.slice(60,70):[])]
  for(const head of choices)pairs.push({outfit:o.id,head})
 }
 const undead=outfits.slice(0,30).map(o=>({outfit:o.id,head:'Z'+o.id}))
 const skin={near:'#ffa74c',sh:'#c8632e',far:'#c47435'}
 const skins={
  T16:{near:'#a46137',sh:'#6c392b',far:'#85432a'},
  T17:{near:'#995430',sh:'#603325',far:'#783d26'},
  T12:{near:'#df843a',sh:'#91432a',far:'#a45630'},
  T18:{near:'#c87b3d',sh:'#8e4227',far:'#994f2b'}
 }
 const ink='#151421',paper='#ffe7af',gold='#ffae35'
 function path(g,color,d,stroke=0){
  const shape=new Path2D(d)
  g.fillStyle=color;g.fill(shape)
  if(stroke){g.strokeStyle=ink;g.lineWidth=stroke;g.lineJoin='round';g.stroke(shape)}
 }
 function band(g,color,x,y,w,h){g.fillStyle=color;g.fillRect(x,y,w,h)}
 function fabric(g,color,x,w,far){
  const grad=g.createLinearGradient(x,0,x+w,0)
  const rgb=[1,3,5].map(i=>parseInt(color.slice(i,i+2),16))
  for(const [pos,b] of [[0,.62],[.32,.91],[1,1.11]]){
   grad.addColorStop(pos,'rgb('+rgb.map(v=>Math.min(255,Math.round(v*b*(far?.69:1)))).join(',')+')')
  }
  return grad
 }
 function segment(g,a,b,width,draw){
  g.save();g.translate(a.x,a.y);g.rotate(Math.atan2(a.x-b.x,b.y-a.y))
  g.scale(width,Math.hypot(b.x-a.x,b.y-a.y)/100)
  draw();g.restore()
 }
 function paintHead(g,m,index,col,zombie){
  const face=m.face??1,look=m.look??1,width=.44+.56*Math.abs(face)
  const scale=m.profileSpec.headScale
  g.save();g.translate(m.ear.x,m.ear.y-1);g.rotate(m.tilt)
  g.scale(scale*(look<0?-1:1)*(face<0?-1:1)*(.56+.44*Math.abs(look))/width,scale)
  if(Math.abs(look)<.36){
   path(g,ink,'M-42 5 Q-47 -47 1 -47 Q48 -47 42 7 L24 23 -4 17 -26 22Z')
   path(g,'#333146','M-33 -15 Q-21 -49 21 -37 L4 -35 14 -29 -7 -33Z')
  }else if(zombie){
   const n=index-6
   g.drawImage(images[6],n%5*192,Math.floor(n/5)*192,192,192,-71,-97,145,145)
  }else{
   g.drawImage(images[Math.floor(index/15)],col*176,(index%15)*176,176,176,-51,-69.6,120,120)
  }
  g.restore()
 }

 function bind(outfit,head){
  const o=outfits.find(v=>v.id===outfit)
  const zombie=undead.some(p=>p.outfit===outfit&&p.head===head)
  if(!o||(!zombie&&!pairs.some(p=>p.outfit===outfit&&p.head===head)))throw Error('Unsupported outfit/head '+outfit+'/'+head)
  const options=zombie?{profile:'R08',baseProfile:o.profile}:{profile:o.profile}
  const custom=o.style!=='native',profile=R.profiles[o.profile]
  const spec=custom?{nativeProfile:o.profile,skin:skins[head]||skin,neckW:10.8*profile.torsoWidth}:R.characters[outfit]
  const index=zombie?+outfit:heads.indexOf(head)
  const {shirt,pants,style,sleeve}=o
  const has=(...styles)=>styles.includes(style)
  const skirt=has('sarong','sailor','student','nurse','dress','skirt','long','pleat')
  const shorts=has('school','tank','aloha','denim','trek','sport','kid')&&outfit!=='W15'&&outfit!=='W19'
  const boot=has('fire','rescue','badge','camo','safety','mechanic','kid','trek')
  const stripe=has('rescue','fire','courier','safety','vest')
  const pack=has('courier','trek','school','plaid','wind')
  const w=profile.limbWidth
  function leg(g,m,l,near,sk){
   const bare=shorts||skirt,body=near?sk.near:sk.far
   const trouser=()=>fabric(g,pants,-20,41,!near)
   segment(g,l.hip,l.knee,w,()=>{
    path(g,bare?body:trouser(),'M-21 -6 Q-12 -25 18 -16 L25 11 15 94 Q14 115 -14 106 L-21 48Z',3.5)
    if(shorts)path(g,trouser(),'M-23 -10 L15 -17 25 -2 24 77 17 86 -24 83 -21 48Z',3)
    if(!bare||shorts){
     path(g,'#17162388','M-21 6 L18 1 -9 23 8 19 -15 50Z M-14 77 L17 56 9 71Z')
     path(g,'#fff8c738','M19 11 L12 44 18 56Z')
     if(has('trek','factory','hoodie','courier'))path(g,pants,'M-16 29 L10 25 10 51 -12 53Z M-16 29 L12 25 7 33 -10 37Z',2)
    }
   })
   segment(g,l.knee,l.ankle,w,()=>{
    path(g,bare?body:trouser(),bare?'M-13 -4 Q0 -15 13 -6 L15 29 7 94 9 103 -8 102 -16 38Z':'M-16 -4 Q0 -13 16 -6 L18 36 13 80 20 93 13 103 -21 101 -17 65 -20 26Z',3)
    if(!bare)path(g,'#15122388','M-18 16 L12 1 -4 22 9 18 -16 62Z M-18 78 L15 94 -19 91Z')
    if(boot||has('school','sailor'))path(g,boot?(has('kid')?gold:'#2d2830'):paper,'M-16 58 L15 57 12 102 -15 102Z',3)
    if(has('rescue','fire'))band(g,has('fire')?'#e6ec49':paper,-17,44,34,7)
   })
   const f=profile.foot
   g.save();g.translate(l.ankle.x,l.ankle.y);g.rotate(l.angle);g.scale(f.heel/18,f.height/19)
   const shoe=has('school','sailor','badge','suit','sarong','pleat')?ink:boot?'#473329':paper
   path(g,ink,'M-17 -9 L8 -11 22 -1 39 3 45 15 43 19 -18 19Z')
   path(g,shoe,'M-14 -6 L7 -7 19 1 36 6 40 12 -14 12Z')
   path(g,'#645456','M-14 5 L-5 -3 10 10 -14 11Z M6 -4 L17 0 8 5 19 4 12 9Z')
   band(g,near?'#d1a26d':'#9d6d55',-15,13,56,3);g.restore()
   if(near&&skirt)hem(g,m)
  }
  function hem(g,m){
   // The moving hem spans both knees, including split strides.
   const [a,b]=m.leg.map(l=>l.knee).sort((a,b)=>a.x-b.x)
   const h=m.hip,x=h.x,y=h.y,W=profile.hipRadius+6
   const extension=has('sarong','skirt','long')?48:6
   const left=a.x-22*w,right=b.x+22*w,ay=a.y+extension,by=b.y+extension
   path(g,fabric(g,pants,left,right-left),'M'+[x-W,y-8]+' L'+[x+W,y-10]+' '+[right,by]+' Q'+[(left+right)/2,Math.max(ay,by)+15]+' '+[left,ay]+'Z',3)
   for(let i=1;i<=4;i++){
    const r=i/5,xx=left+(right-left)*r,yy=ay+(by-ay)*r
    path(g,'#19173366','M'+[x+(r-.5)*W,y+3]+' L'+[xx-7,yy]+' '+[xx+3,yy+2]+'Z')
   }
  }
  function arm(g,m,l,near,sk){
   const bare=near?sk.near:sk.far
   const cloth=()=>fabric(g,has('varsity')?'#f8dfab':shirt,-19,39,!near)
   segment(g,l.shoulder,l.elbow,w,()=>{
    path(g,sleeve===2?cloth():bare,'M-15 -3 Q0 -26 16 -8 L16 19 11 103 Q0 115 -12 104 L-17 34Z',3)
    if(sleeve){
     path(g,cloth(),'M-21 3 Q-14 -22 9 -16 L20 2 17 48 22 58 18 68 -22 63 -19 49Z',3)
     path(g,'#130f234f','M-19 6 L4 -12 -10 10 3 40 -18 28Z M-20 57 L15 46 -11 53 18 60Z')
     if(stripe||has('badge','factory','sailor','kid'))band(g,has('fire')?'#e7ed42':paper,-19,43,36,8)
     if(has('aloha','floral','apron','resort','camo','plaid'))pattern(g,-3,17)
    }
   })
   segment(g,l.elbow,l.wrist,w,()=>{
    path(g,sleeve===2?cloth():bare,'M-12 -5 Q-1 -13 12 -4 L14 20 8 102 -9 102 -15 29Z',3)
    path(g,'#29133654','M-12 3 L11 17 -7 15 -8 78Z')
    if(sleeve===2)band(g,stripe?gold:ink,-11,81,22,10)
    else if(near&&has('polo','tank','taxi','skirt','aloha','mechanic','camera'))band(g,ink,-11,73,22,10)
   })
  }
  function pattern(g,x,y){
   g.save();g.translate(x,y)
   if(has('plaid','kid')){
    band(g,paper,-12,0,24,3);band(g,ink,1,-12,3,24)
   }else if(has('camo'))path(g,'#2d3324','M-15 3 L2 -15 13 0 0 5 4 15Z')
   else{
    for(let i=0;i<5;i++){g.rotate(1.257);path(g,paper,'M0 0 L-4 -8 2 -12 5 -6Z')}
    band(g,gold,-3,-3,6,6)
   }
   g.restore()
  }
  function pelvis(g,m){
   g.fillStyle=pants;g.beginPath();g.ellipse(m.hip.x,m.hip.y,31*profile.torsoWidth,profile.hipRadius,0,0,Math.PI*2);g.fill()
  }
  function torso(g,m){
   g.save();g.translate(m.hip.x,m.hip.y);g.rotate(m.lean);g.scale(profile.torsoWidth,profile.bones.collar/163)
   const cloth=fabric(g,shirt,-42,83)
   if(pack){
    const packColor=has('school')?'#d74327':has('courier')?'#1c8160':has('trek')?'#556036':'#b4562d'
    path(g,packColor,'M-29 -145 L-61 -138 -79 -115 -82 -36 -66 -18 -28 -19Z',5)
    path(g,'#19122b70','M-73 -106 L-40 -113 -42 -43 -72 -36Z')
    band(g,ink,-77,-88,43,6);band(g,gold,-76,-83,10,6)
   }
   if(has('hoodie','wind','rain','trek'))path(g,shirt,'M-9 -147 Q-71 -207 -50 -105 L-18 -79Z',4)
   path(g,cloth,'M-15 -155 L-37 -141 -43 -117 -32 -63 -39 -21 -32 2 29 8 42 -12 36 -64 44 -103 30 -140 15 -153Z',4)
   path(g,'#120f255f','M-38 -115 L6 -80 -20 -88 24 -51 -29 -62 -35 -29 29 -42 -7 -21 30 -19 -16 -1 -34 -6Z')
   path(g,'#fff1ad54','M22 -144 L37 -101 20 -110 27 -92 3 -114Z')
   if(has('floral','apron','resort','aloha','plaid','camo','kid')){
    for(const [x,y] of [[-14,-118],[23,-88],[-8,-65],[23,-39],[-16,-27]])pattern(g,x,y)
   }
   if(has('coat','resort','suit','cardigan','plaid')){
    path(g,has('coat')?'#195b65':'#ffe4b6','M-7 -154 L18 -144 35 -20 16 -14Z',2)
    path(g,shirt,'M-9 -155 L-22 -129 -3 -124 -14 -109 21 -61Z',2)
    if(has('coat','resort'))path(g,shirt,'M-36 -35 L18 -51 5 86 -54 81Z',4)
   }
   if(has('badge','factory','taxi','nurse','safety','vest','fire','rescue')){
    if(stripe){
     const flash=has('fire')?'#e6ef41':has('rescue')?'#fb6920':'#ff681a'
     if(has('safety','vest'))path(g,flash,'M-5 -150 L19 -127 36 -40 38 -12 -16 -3 -33 -104Z',3)
     for(const y of [-96,-44]){band(g,ink,-34,y,71,18);band(g,flash,-34,y+3,71,10);band(g,paper,-34,y+7,71,3)}
    }
    path(g,shirt,'M9 -114 L35 -112 33 -90 23 -86 10 -92Z',2)
    band(g,has('nurse')?'#d8321b':gold,15,-112,16,5)
    if(has('nurse'))band(g,'#d8321b',20,-117,5,16)
   }
   if(has('sailor','school','tie','student','suit','badge')){
    path(g,has('sailor')?pants:ink,'M-30 -143 L4 -142 14 -124 26 -145 32 -135 16 -103Z')
    path(g,has('suit','badge')?gold:has('sailor','school')?'#ae2924':ink,'M9 -128 L23 -131 18 -114 31 -62 24 -52 14 -114Z')
   }else if(!has('tank','sport','dress','apron','hoodie')){
    path(g,shirt,'M-16 -155 L13 -137 24 -151 33 -125 13 -133 3 -116Z',3)
   }
   if(has('apron','mechanic','denim')){
    const bib=has('apron')?'#f69021':pants
    path(g,bib,'M-18 -151 L-8 -154 5 -108 26 -108 21 -142 29 -135 40 -76 40 -7 -33 -5 -34 -56 -11 -93Z',3)
    band(g,ink,-3,-84,35,3)
   }
   if(has('varsity','rain','wind','hoodie','sport')){
    path(g,has('hoodie','sport')?paper:ink,'M-28 -72 L21 -102 -7 -68 30 -79 -25 -42Z')
    band(g,ink,19,-138,3,124)
   }
   if(has('school','tie','student','camera','dress','sport','pleat','trek','courier')){
    path(g,ink,'M32 -141 L40 -125 -28 -21 -38 -37Z')
    if(has('camera','dress')){
     path(g,'#47444a','M-8 -78 H36 V-49 H-8Z',3)
     path(g,ink,'M8 -71 L20 -72 25 -61 18 -53 5 -57Z')
    }
   }
   if(has('sash','belt'))path(g,'#a82d21','M-34 -41 L35 -49 38 -31 -35 -25Z',3)
   if(!has('dress','long','hoodie','coat','resort','rain','nurse','wind')){
    band(g,ink,-33,-16,69,10);band(g,gold,15,-15,12,7)
   }
   if(zombie){
    path(g,'#511a1d','M-14 -126 L8 -97 -1 -64 18 -81 3 -47 -19 -87Z M19 -45 L35 -71 20 -30Z')
    path(g,'#2a202b99','M-32 -13 L-21 -82 -5 -41 18 -9Z')
   }
   g.restore()
  }
  function render(expression){
   const col=expressions.indexOf(expression)
   if(zombie?expression!=='infected':col<0)throw Error('Unsupported expression '+expression)
   return {id:outfit,spec,zombie,custom,arm,leg,torso,pelvis,
    head:zombie&&!custom?null:(g,m)=>paintHead(g,m,index,col,zombie)}
  }
  const faces=new Map((zombie?['infected']:expressions).map(e=>[e,render(e)]))
  return {outfit,head,zombie,options,
   sample:(motion,u)=>(zombie?R.sampleZombie:R.sample)(motion,u,options),
   draw(ctx,m,expression,settings={}){
    if(!faces.has(expression)||m.profileSpec?.id!==options.profile||
       (zombie&&m.profileSpec.baseId!==o.profile)||!!m.infected!==zombie)throw Error('Invalid cast, pose or expression')
    R.draw(ctx,m,{...settings,wardrobe:faces.get(expression)})
   }}
 }
 return {outfits,heads,pairs,undead,expressions,bind,ready}
})
