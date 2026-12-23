// P5 is an optional module. Load it after f3-rig.js to keep older reviews small.
;(function(root,factory){
 if(typeof module==='object'&&module.exports)module.exports=factory(require('./f3-rig.js'))
 else root.F3Wardrobe=factory(root.F3Rig)
})(globalThis,R=>{
 const outfits=/*OUTFITS*/
 function loadSheet(data){
  if(typeof Image==='undefined')return null
  const img=new Image()
  img.src='data:image/webp;base64,'+data
  return img
 }
 const images=/*SPRITES*/.map(loadSheet)
 const portraits=/*P9*/[].map(loadSheet)
 const front={}
 for(const [face,sheets] of Object.entries(/*FRONT*/{}))front[face]=sheets.map(loadSheet)
 const ready=Promise.all([R.ready,...images.concat(portraits,...Object.values(front)).map(img=>img?.decode())])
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
 // Visual fit in rig units. Only these portraits expose extra neck below the jaw.
 // Apply at draw time so the shared P4 poses stay unchanged across cast swaps.
 const neckFit=Object.freeze({T13:10,T08:6,'13B':6,'21A':5,'26B':5})
 function fitPose(m,head){
  const drop=neckFit[head]
  if(!drop)return m
  const amount=drop/m.profileSpec.bones.neck
  const ear={x:m.ear.x+(m.neck.x-m.ear.x)*amount,y:m.ear.y+(m.neck.y-m.ear.y)*amount}
  if(head==='T13'){
   // Shift along the portrait's local horizontal before projection and mirroring.
   // Ease the correction from 12 to 8 as the torso pitches into a sprint.
   const lean=Math.max(0,Math.min(1,(m.lean-.06)/.18))
   const back=12-4*lean*lean*(3-2*lean)
   const direction=(m.look??1)*(m.face<0?-1:1)
   ear.x-=back*direction*Math.cos(m.tilt)
   ear.y-=back*direction*Math.sin(m.tilt)
  }
  return {...m,ear}
 }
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
 // Keep the same jaw anchor in native Master and projected P9 profiles.
 function infectedProfile(g,index){
  if(index<=5)return R.drawZombieProfile(g,'Z'+pad(index))
  const n=index-6
  const [height,bottom]=({23:[80,27],24:[78,24],28:[72.5,30]})[index]||[72.5,24]
  // Z24 includes a sliver of the old shoulder behind the ear. Exclude it
  // from both renders and the rim mask without shifting the crop origin.
  const trim=index===24?67:0
  const offset=trim*72.5/192
  g.drawImage(images[6],n%5*192+trim,Math.floor(n/5)*192,192-trim,192,
   -35.5+offset,bottom-height,72.5-offset,height)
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
   g.scale(2,2)
   infectedProfile(g,index)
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
  const gleam='#fff4c95e',crease='#100e234d'
  const field=has('badge','factory','rescue','fire','camo','courier','safety','trek','vest')
  // Short angular facets follow the bone, keeping the large colour blocks legible.
  function sleeveDetail(g){
   path(g,gleam,'M-17 5 L-10 -10 6 -12 -5 -6Z M13 1 L17 12 14 31Z')
   path(g,crease,'M-17 51 L10 38 -7 49 3 48 -14 54Z M-18 58 L17 63 16 66 -18 61Z')
   path(g,gleam,'M-17 56 L17 60 15 62 -17 58Z')
   if(has('trek')){
    path(g,ink,'M-13 19 L-2 5 10 18 1 28 -9 27Z')
    path(g,gold,'M-9 20 L-3 11 1 17 4 15 7 21Z')
   }else if(field){
    const accent=has('rescue','vest','safety')?'#ff8132':has('courier')?'#81cf83':gold
    path(g,ink,'M-11 9 L6 7 8 23 0 30 -9 24Z')
    path(g,accent,'M-8 12 L4 10 5 15 -7 17Z M-6 21 L4 19 0 25Z')
   }else if(has('plaid','kid')){
    band(g,'#fff4ca70',-16,32,31,2);band(g,crease,8,0,2,49)
   }
  }
  function leg(g,m,l,near,sk){
   const bare=shorts||skirt,body=near?sk.near:sk.far
   const trouser=()=>fabric(g,pants,-20,41,!near)
   segment(g,l.hip,l.knee,w,()=>{
    path(g,bare?body:trouser(),'M-21 -6 Q-12 -25 18 -16 L25 11 15 94 Q14 115 -14 106 L-21 48Z',3.5)
    // The upper thigh sits under the waistband even during a long stride.
    if(skirt)path(g,pants,'M-21 -6 Q-12 -25 18 -16 L25 11 21 32 -21 32Z')
    if(shorts)path(g,trouser(),'M-23 -10 L15 -17 25 -2 24 77 17 86 -24 83 -21 48Z',3)
    if(!bare||shorts){
     path(g,'#17162388','M-21 6 L18 1 -9 23 8 19 -15 50Z M-14 77 L17 56 9 71Z')
     path(g,'#fff8c738','M19 11 L12 44 18 56Z')
     if(near){
      path(g,crease,'M-16 8 L-10 17 -13 66 -16 40Z M14 70 L-4 85 11 79Z')
      path(g,gleam,'M19 16 L21 21 13 48Z M-16 24 L-12 20 -15 44Z')
      if(has('trek','factory','hoodie','courier','rescue','fire','camo','safety')){
       path(g,pants,'M-16 29 L10 25 10 51 -12 53Z M-16 29 L12 25 7 33 -10 37Z',2)
       path(g,crease,'M-11 39 L8 34 8 40 -7 42 -9 51Z')
       band(g,paper,-3,31,3,2)
      }else path(g,crease,'M-14 8 L-11 11 6 6 -11 17Z')
     }
    }
   })
   segment(g,l.knee,l.ankle,w,()=>{
    path(g,bare?body:trouser(),bare?'M-13 -4 Q0 -15 13 -6 L15 29 7 94 9 103 -8 102 -16 38Z':'M-16 -4 Q0 -13 16 -6 L18 36 13 80 20 93 13 103 -21 101 -17 65 -20 26Z',3)
    if(!bare)path(g,'#15122388','M-18 16 L12 1 -4 22 9 18 -16 62Z M-18 78 L15 94 -19 91Z')
    if(near&&!bare){
     path(g,gleam,'M12 10 L16 33 10 61Z M-15 89 L9 95 -13 94Z')
     path(g,crease,'M-13 73 L12 61 0 72 10 71 -8 80Z')
    }
    if(boot||has('school','sailor'))path(g,boot?(has('kid')?gold:'#2d2830'):paper,'M-16 58 L15 57 12 102 -15 102Z',3)
    if(has('rescue','fire'))band(g,has('fire')?'#e6ec49':paper,-17,44,34,7)
   })
   const f=profile.foot
   g.save();g.translate(l.ankle.x,l.ankle.y);g.rotate(l.angle);g.scale(f.heel/18,f.height/19)
   const shoe=has('school','sailor','badge','suit','sarong','pleat')?ink:boot?'#473329':paper
   path(g,ink,'M-17 -9 L8 -11 22 -1 39 3 45 15 43 19 -18 19Z')
   path(g,shoe,'M-14 -6 L7 -7 19 1 36 6 40 12 -14 12Z')
   path(g,'#645456','M-14 5 L-5 -3 10 10 -14 11Z M6 -4 L17 0 8 5 19 4 12 9Z')
   if(near){
    path(g,'#130f2077','M-14 7 L-4 6 6 10 36 8 38 12 -14 12Z')
    path(g,'#ffeac0ac','M10 -4 L17 0 11 1 5 -2Z M14 2 L21 4 16 6 10 4Z M25 3 L35 7 23 6Z')
   }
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
   path(g,ink,'M'+[x-W,y-16]+' L'+[x+W,y-16]+' '+[x+W,y-5]+' '+[x-W,y-5]+'Z')
   band(g,gleam,x-W+3,y-14,2*W-6,2)
   band(g,gold,x+W-13,y-13,7,5)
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
    if(!sleeve&&near)path(g,'#fff3bd55','M-12 1 L-6 -10 5 -9 -4 -6Z M10 8 L13 15 10 37Z')
    if(sleeve){
     path(g,cloth(),'M-21 3 Q-14 -22 9 -16 L20 2 17 48 22 58 18 68 -22 63 -19 49Z',3)
     path(g,'#130f234f','M-19 6 L4 -12 -10 10 3 40 -18 28Z M-20 57 L15 46 -11 53 18 60Z')
     if(stripe||has('badge','factory','sailor','kid'))band(g,has('fire')?'#e7ed42':paper,-19,43,36,8)
     if(has('aloha','floral','apron','resort','camo','plaid'))pattern(g,-3,17)
     if(near)sleeveDetail(g)
    }
   })
   segment(g,l.elbow,l.wrist,w,()=>{
    path(g,sleeve===2?cloth():bare,'M-12 -5 Q-1 -13 12 -4 L14 20 8 102 -9 102 -15 29Z',3)
    path(g,'#29133654','M-12 3 L11 17 -7 15 -8 78Z')
    if(sleeve===2){
     band(g,stripe?gold:ink,-11,81,22,10)
     if(near){
      path(g,gleam,'M9 17 L12 21 8 49Z M-9 80 L8 77 9 80Z')
      band(g,paper,-6,84,3,3)
     }
    }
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
    path(g,gleam,'M-72 -113 L-58 -133 -43 -134 -56 -127Z M-73 -77 L-70 -48 -76 -51Z')
    path(g,crease,'M-75 -61 L-51 -72 -53 -44 -71 -41Z M-61 -127 L-54 -130 -56 -96 -63 -96Z')
    band(g,ink,-77,-88,43,6);band(g,gold,-76,-83,10,6)
    path(g,ink,'M-66 -95 H-53 V-79 H-66Z')
    band(g,'#e5bb78',-63,-92,7,3);band(g,'#9c8055',-63,-85,7,3)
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
   if(has('polo','taxi','coat','cardigan','floral','aloha','skirt','resort','plaid')){
    path(g,crease,'M15 -124 L20 -121 30 -39 26 -44Z')
    for(const y of [-112,-86,-60])band(g,paper,17+(-110-y)*.12,y,3,3)
   }
   if(has('badge','taxi','nurse','factory')){
    path(g,ink,'M-28 -147 L-10 -151 1 -144 -27 -139Z')
    band(g,gold,-14,-148,5,3)
    path(g,crease,'M12 -106 L32 -105 25 -99 14 -102Z')
   }
   if(has('trek','courier','sport','school','tie','student','pleat')){
    path(g,gleam,'M26 -129 L30 -132 -33 -36Z')
    path(g,ink,'M11 -110 L27 -100 19 -88 3 -98Z')
    path(g,'#baaa85','M12 -107 L23 -100 21 -97 10 -104Z M8 -101 L19 -94 18 -92 7 -99Z')
   }
   if(has('camera','dress')){
    path(g,ink,'M3 -80 H19 L23 -76 H-1Z')
    path(g,'#5cc8c4','M10 -65 L17 -69 14 -63 8 -61Z')
    band(g,paper,27,-74,5,3)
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
    R.draw(ctx,fitPose(m,head),{...settings,wardrobe:faces.get(expression)})
   }}
 }
 // P9 cutout in a centered 52-unit box, including the five original infected.
 function sheetHead(ctx,id,expression='worry'){
  const z=id.startsWith('Z'),i=z?Number(id.slice(1)):heads.indexOf(id)
  if(z&&i<=5)return R.drawZombieHead(ctx,id,-30,-30,60)
  const n=z?i-6:i, cell=z?192:176
  const col=z?n%5:expressions.indexOf(expression)
  if(i<0||col<0)throw Error('Unknown head or expression '+id)
  ctx.drawImage(images[z?6:Math.floor(n/15)],col*cell,(z?Math.floor(n/5):n%15)*cell,cell,cell,-27,-27,54,54)
 }
 // Sheets 0–11 have two triples per row. Sheets 12–15 have six 45° keys per row.
 const ids=heads.concat(undead.map(p=>p.head))
 // Fit the skull under hair and headgear, without moving the jaw anchor.
 // Large silhouettes need more space than a close crop or a receding hairline.
 const portraitSize={
  '08A':51,'12B':50,'14A':50,'20A':50,'20B':50,'21A':45,'25A':51,'29A':51,
  Z01:51,Z02:47,Z03:47,Z04:49,Z05:51,Z06:44,Z07:44,Z08:52,Z09:45,
  Z11:44,Z12:47,Z13:46,Z14:52,Z16:50,Z17:50,Z18:46,Z19:50,Z20:51,
  Z21:44,Z24:46,Z25:56,Z27:52,Z28:45,Z29:51
 }
 function portrait(ctx,id,view,expression='worry'){
  const n=ids.indexOf(id)
  if(n<0||![0,45,135,180].includes(view))throw Error('Unknown portrait '+id+' / '+view)
  const emoting=view===0&&n<heads.length&&expression!=='worry'
  if(emoting&&!Object.hasOwn(front,expression))throw Error('Unknown front expression '+expression)
  const single=view===45||emoting
  const atlas=emoting?front[expression][Math.floor(n/30)]:
   portraits[view===45?12+Math.floor(n/30):Math.floor(n/10)]
  const column=single?n%6:n%2*3+[0,135,180].indexOf(view)
  const row=single?Math.floor(n%30/6):Math.floor(n%10/2)
  const size=portraitSize[id]||48
  const bottom=view<=45?15:12
  ctx.drawImage(atlas,column*224,row*224,224,224,-size/2,bottom-217*size/224,size,size)
 }
 return {outfits,heads,pairs,undead,expressions,bind,ready,sheetHead,portrait,infectedProfile}
})
