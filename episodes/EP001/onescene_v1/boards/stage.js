const studioLight=window.labOptions?.studio===true
let releaseStudio=null
const T=THREE,V=(...a)=>new T.Vector3(...a),ink='#182337',lime='#abe044',gold='#ffd35a',white='#fff8e4'
const canvas=(w,h)=>{let a=document.createElement('canvas');a.width=w;a.height=h;return a.getContext('2d',{willReadFrequently:true})}
const g=canvas(540,960),{sin,cos,PI}=Math
let labelProbe=null
let projection,parts,sc,cam,n,cue,over,dispose=[]
function mesh(geo,color,x,y,z,parent=sc) {
 const m=new T.Mesh(geo,new T.MeshBasicMaterial(typeof color=='object'?color:{color}))
 m.position.set(x,y,z);parent.add(m);return m
}
function box(x,y,z,w,h,d,col,edge=false,parent=sc){
 const o=mesh(new T.BoxGeometry(w,h,d),col,x,y,z,parent)
 if(studioLight && !o.material.map && !o.material.transparent){
  const flat=o.material
  o.material=new T.MeshStandardMaterial({color:flat.color,roughness:.72,metalness:.06})
  flat.dispose()
 }
 if(edge)o.add(new T.LineSegments(new T.EdgesGeometry(o.geometry),new T.LineBasicMaterial({color:ink,transparent:true,opacity:.65})))
 return o
}
function bar(a,b,r,col,parent=sc){
 let v=V(...a),d=V(...b).sub(v),o=mesh(new T.CylinderGeometry(r,r,d.length(),12),col,...v.addScaledVector(d,.5).toArray(),parent)
 o.quaternion.setFromUnitVectors(V(0,1,0),d.normalize());return o
}
function tex(img){let m=new T.CanvasTexture(img);m.colorSpace=T.SRGBColorSpace;m.anisotropy=4;dispose.push(m);return m}
function plane(image,x,y,z,w,h,angle=0){
 let p=mesh(new T.PlaneGeometry(w,h),{map:tex(image),alphaTest:.42},x,y,z);p.rotation.y=angle;return p
}
function view(eye,target,fov=40,tilt=0){
 cam=new T.PerspectiveCamera(fov,9/16,.015,90);cam.position.set(...eye);cam.lookAt(...target);cam.rotateZ(tilt);cam.updateMatrixWorld()
}
function shadow(x,y,z,w,h){
 let o=mesh(new T.CircleGeometry(1,32),{color:'#10172c',opacity:.32,transparent:true,depthWrite:false},x,y+.008,z)
 o.scale.set(w,h,1);o.rotation.x=-PI/2
}
function arm(p,i,x,y,bend=1){
 const l=p.arms[i],dx=x-l.sh[0],dy=y-l.sh[1],d=Math.max(1,Math.hypot(dx,dy)),b=Math.sqrt(Math.max(0,42**2-(d/2)**2))*bend
 l.hand[0]=x;l.hand[1]=y;l.elbow[0]=l.sh[0]+dx*.5-dy*b/d;l.elbow[1]=l.sh[1]+dy*.5+dx*b/d;l.layer=1000
}
let rigDrawCount=0
const approvedDraw=P9.drawPart
function drawRigPart(...args){
 if(P9.drawPart!==approvedDraw)throw Error('Rig F renderer changed')
 approvedDraw(...args)
 rigDrawCount++
}
function actor(id,x,y,z,angle=0,action='idleBreath',u=.16,face='worry',mod=null,grey=false){
 const pair=id=='Z'?['05','Z05']:[id,id.startsWith('W')?'T'+id.slice(1):id+'A']
 if(window.castSeen&&projection){
  const key=pair.join('/')
  const span=window.castSeen[key]??=[cue.frame,cue.frame];span[1]=cue.frame
 }
 const rig=F3Wardrobe.bind(...pair),pose=rig.sample(action,u),p=F3Motion.project(angle,action,u,rig,pose,{elevation:.045})
 const c=projection?g:canvas(1080,1296),k=4,r=.00692
 if(rig.zombie){
  // F3Motion.project omits the infected flag consumed by P9.drawPart.
  p.z=rig.zombie
  p.zHeadScale=.86*(p.zHeadScale??1)
 }
 if(mod)mod(p)
 if(mod){
 const palm=p.palm
 p.palm=(ctx,side,skin)=>{
 let i=side>0?1:0,a=p.arms[i]
 if(a.layer!==1000)return palm(ctx,side,skin)
 ctx.save();ctx.translate(a.hand[0],a.hand[1])
 ctx.rotate(Math.atan2(a.hand[1]-a.elbow[1],a.hand[0]-a.elbow[0]))
 let band=id==='W08',fill=band?'#eee7d6':skin
 rect(ctx,-4,-6,16,13,ink,4);rect(ctx,-3,-5,14,11,fill,4)
 for(let k=-2;k<=4;k+=3){rect(ctx,6,k,7,2.8,ink,1);rect(ctx,6,k+.4,6,2,fill,1)}
 rect(ctx,0,-7,9,5,ink,2);rect(ctx,0,-6,8,3,fill,1)
 ctx.restore()
 }
 }
 setupHands(p,id)
 if(projection)projection(c,p);else c.setTransform(k,0,0,k,540,1184)
 const outfit={angle,pair:pair.join('/'),face:id=='Z'?'infected':face,motion:action}
 if(projection&&window.labOptions?.dry){inspectPose(p,id,outfit);return}
 drawRigPart(c,outfit,p,'motion')
 if(projection)return
 const o=plane(c.canvas,x,y+134*r,z,270*r,324*r)
 o.rotation.y=Math.atan2(cam.position.x-x,cam.position.z-z);o.renderOrder=3
 if(grey){
  o.material.color.set('#63758e')
  if(window.labOptions?.lod){
   const distance=cam.position.distanceTo(V(x,y,z))
   if(distance>4)o.material.color.set(distance>6?'#405166':'#8496a8')
   if(distance>6){
    const matte=canvas(135,162)
    matte.drawImage(c.canvas,0,0,135,162);matte.globalCompositeOperation='source-in'
    matte.fillStyle='#c9d5df';matte.fillRect(0,0,135,162);o.material.map=tex(matte.canvas)
   }
  }
 }
 shadow(x,y,z,.32,.16)
 const point=(a,b,d=.025)=>o.localToWorld(V(a*r,(-b-134)*r,d))
 return {p,point,hand:i=>point(...p.arms[i].hand.slice(0,2))}
}
function bts(open=1){
 let v=[{f:0,open}]
 buildBtsStage({T,world:sc,material:(o,l)=>l?new T.LineBasicMaterial(o):new T.MeshBasicMaterial(o),stage:{doors:{trainL:v,trainR:v,barrierL:v,barrierR:v},visual:{extendSky:true,doorLight:true}},library,art:null})(0)
}
function radio(x,y,z,yaw=0,rz=0,rx=0,sz=1){
 let r=OneSceneGLB.parseGLB(T,radioData,{ink:true}).group;r.position.set(x,y,z);r.rotation.set(rx,yaw,rz,'YXZ');r.scale.setScalar(sz);sc.add(r)
}
function draw(i,f){
 if(releaseStudio){releaseStudio();releaseStudio=null}
 n=i;cue=sample(f);over=[];sc=new T.Scene();sc.background=new T.Color('#667f99');sc.fog=new T.Fog('#91a0b1',6,24)
 sc.add(new T.AmbientLight(0xffffff,.78));let l=new T.DirectionalLight(0xffebcc,1.27);l.position.set(2,6,3);sc.add(l)
 if([1,2,3,4,5,9,10,11,12,13,14,20,29,30,32,34].includes(n))station()
 else if([6,7,8,15,16,17,18].includes(n))street()
 else outside()
 if(studioLight)releaseStudio=WitStudio.attach(T,renderer,sc)
 if(parts)prepareParts()
 renderer.render(sc,cam);g.drawImage(renderer.domElement,0,0)
 for(let fn of over)fn()
 const vig=g.createRadialGradient(270,450,180,270,450,620);vig.addColorStop(0,'#15223b00');vig.addColorStop(1,'#0e1a313f');g.fillStyle=vig;g.fillRect(0,0,540,960)
 if(parts&&i===8)return
 sc.traverse(o=>{o.geometry?.dispose();if(Array.isArray(o.material))o.material.forEach(m=>m.dispose());else o.material?.dispose()})
 dispose.forEach(m=>m.dispose());dispose=[]
 return g.canvas.toDataURL()
}
function station(){
 if(n===20){landing();return}
 if(n===14){
  bts(1);view([4.96,1.06,0],[2.17,1.05,0],65,-.013)
  actor('W05',2.16,0,.5,0,'idleBreath',.1,'fear')
  actor('W08',2.06,0,.02,0,'idleBreath',.2,'fear')
  actor('26',2.24,0,-.49,315,'idleBreath',.3,'fear')
  return
 }
 if(n===12&&cue.frame>=624){
  bts(1);view([4.12,.75,.14],[2.15,.67,-.19],46,-.025)
  actor('26',2.2,0,-.38,315,'pickupLow',.5,'worry')
  return
 }
 bts(n<=13&&![4,5,12].includes(n)?1:0)
 if(n===1){
 const kit=EP001AsokStairsKit.buildAsokStairs3D(T,{heroS01Rail:true,skywalkS02:true,gridlockStreet:true});sc.add(kit.group)
 const label=canvas(720,190);label.fillStyle=ink;label.fillRect(0,0,720,190);letter(label,'อโศก   ASOK',360,120,72);plane(label.canvas,5.21,.85,10.062,1.32,.35,PI)
 if(parts){
  parts.stairs=kit
  kit.khehaHousing.parent.visible=false
  for(const x of [4.75,5.67])bar([x,1,10.1],[x,3.36,10.1],.022,'#2d3d4a')
 }
 view([5.72,1.38,7.56],[5.5,-.27,10.4],69,.01)
 for(let [id,x,z,u] of [['01',5.61,8.42,.62],['13',4.78,10.6,.19]])actor(id,x,kit.surfaceYAt(x,z),z,0,'runPanic',u,'fear')
 }else if(n===9){
 view([4.2,1.53,3.34],[1.8,1.19,-.45],47,-.035)
 for(let [id,x,z,a] of [['01',2.7,-1.16,315],['13',2.6,-.21,45],['07',2.46,.84,225],['03',2.36,1.78,180]])actor(id,x,0,z,a,'walk',.26,'fear')
 actor('Z',1.36,0,.05,0,'zWalkLurch',.24)
 }else if(n===10){
 view([4.36,1.28,.22],[1.4,1.06,.05],43,.065)
 actor('Z',1.72,0,0,0,'zWalkLurch',.31,'worry',p=>{p.headRoll=.18})
 radio(1.86,.73,.23,1.55,-.21)
 }else if(n===11||n===3){
 view(n===11?[2.22,.19,.38]:[2.71,.81,.27],n===11?[1.89,.06,0]:[1.88,.58,0],n===11?33:48,.04)
 actor('Z',1.49,0,-.04,0,'zWalkLurch',.35)
 radio(1.88,n===11?.025:.36,.03,1.05,n===11?-.4:.48,n===11?-1.43:.05,1.2);shadow(1.89,0,0,.07,.17)
 }else if(n===13){
 view([4.8,.89,0],[2.27,1.044,-.1],50,-.025)
 actor("26",2.25,0,-.438,315,"idleBreath",.24,"fear")
 const guard=cue.actors.find(a=>a.actorId==='GUARD')
 if(guard.pair!=="05/Z05"||!guard.zombie)throw Error("S13 guard mismatch")
 actor("Z",2.46,0,.457,90,guard.motionIds[0].replace(/^f3\./,""),cue.phase,"infected")
 }else if(n===2){
 view([4.56,.89,0],[2.27,1.044,-.115],12,-.025)
 actor('26',2.25,0,-.365,315,'idleBreath',.24,'fear')
 actor('Z',2.46,0,.32,45,'zWalkLurch',.19,'worry')
 radio(2.39,.895,.078,1.5,-.24)
 }else if(n===4||n===12){
 view([.34,1.51,n===4?1.21:.82],[.18,1.414,0],n===4?39:43)
 let a=actor('02',.18,0,0,0,'idleBreath',.22,n===4?'worry':'fear',p=>{p.headRoll=n===4?-.08:.11})
 }else if(n===5){
 view([.22,1.57,.12],[1.3,2.12,0],43)
 plane(img.sign_route_strip_e4_e5_overhead,1.19,2.12,.48,2.14,.27,-PI/2)
 }else if(n===34){
 view([.17,1.47,1.04],[.13,2.26,0],34)
 box(.13,2.287,0,.45,.05,.41,'#ccd4d0',true)
 for(let i=-13;i<=13;i++)box(.13+.012*i,2.258,0,.006,.008,Math.sqrt(196-i*i)*.023,ink)
 }else{
 view(n===30?[.48,1.53,.62]:n===32?[.5,1.48,2.35]:[.66,1.24,1.57],n===30?[.114,1.37,.068]:[0,1.36,0],n===30?38:44,-.045)
 let a=actor('05',0,0,0,0,'idleBreath',.25,'worry',p=>{p.headRoll=.12})
 if(!parts){let v=a.point(-49,-169,-.022);bar([v.x,0,v.z],[v.x,2.29,v.z],.02,'#9eacb7')}
 actor('01',.42,0,-1.26,315,'idleBreath',.24)
 }
}
function letter(c,str,x,y,k,col=white){c.font='bold '+k+'px "Noto Sans Thai"';c.textAlign='center';c.fillStyle=col;c.fillText(str,x,y);labelProbe?.text(c,str,x,y)}
function wheel(x,y,z,r){
 for(let [d,k,col] of [[0,1,ink],[.025,.62,'#838c98'],[.04,.33,'#343e51'],[.052,.17,'#d5d7cc']])bar([x,y,z-.07],[x,y,z+d],r*k,col)
}
function city(){
 sc.background=new T.Color('#f6ad78');sc.fog=new T.Fog('#ad9c9d',6,29)
 box(0,-.07,0,60,.13,55,'#405065')
 for(let j=-10;j<=10;j++){
 box(j*2,.002,-2,1.1,.003,.08,white)
 box(j*1.2,.034,2,1.187,.07,3.6,'#7d8999',true)
 box(j*1.2,.077,1.91,1.19,.018,.29,'#d8a750')
 }
 for(let i=-7;i<=7;i++){
 let h=5+(i*i*17)%9
 box(i*2.6,h/2,-12,2.59,h,4,i%2?'#354966':'#576680',true)
 for(let j=1;j<h;j++)for(let k=0;k<3;k++)box(i*2.6-.69+k*.68,j,-9.97,.48,.52,.06,(j+i+k)%3?'#21334c':'#ffc776')
 }
 for(let x of [-6,1.6,9]){
 box(x,2.9,-4,1.15,5.8,1.28,'#495467',true);box(x+.42,2.9,-3.34,.16,5.8,.04,'#8995a0')
 box(x,5.66,-4,1.69,.65,4.7,'#657487',true)
 }
 box(0,6.21,-4,45,.55,5.1,'#394659',true)
 box(0,6.44,-1.4,45,.14,.12,'#abafb2')
 if(parts&&atStop(n)){if(n===8)buildTrain()}else{
 box(0,7.74,-4,29,2.38,2.6,'#d9d5c6',true)
 for(let j=-10;j<=10;j++)box(j*1.41,7.99,-2.67,1.21,1,.05,'#303d55',true)
 box(0,7.18,-2.65,29,.34,.08,'#a74343')
 }
 for(let j=0;j<4;j++)bar([-18,4.11+j*.12,-6],[16,3.8+j*.15,-6],.023,ink)
}
function bus(x,z){
 box(x-3.15,1.55,z-1,8.66,2.38,2,'#b93e30',true)
 box(x-3.15,2.18,z-1,8.68,1.4,2.01,'#f3dc9d',true)
 box(x-3.15,2.88,z-1,8.76,.135,2.09,'#e3dec4',true)
 for(let j=-7;j<1;j++){
 let X=x+j+.2
 if(!j)continue
 box(X,2.13,z+.04,.94,.95,.05,ink,true);box(X,2.13,z+.07,.84,.83,.03,'#475a6a')
 box(X,2.28,z+.09,.85,.04,.015,'#a7b8b9')
 }
 for(let y of [.55,1.28,1.35])box(x-3.15,y,z+.02,8.67,.036,.02,'#ffbd5e')
 box(x+.13,1.44,z+.11,1.04,2.19,.15,ink,true)
 for(let j=0;j<3;j++)box(x+.13,.38+j*.17,z+.2-j*.035,1,.08,.19,'#a0aab2',true)
 bar([x-.28,.59,z+.21],[x-.28,2.36,z+.21],.028,gold)
 for(let X of [x-1.36,x-6.02])wheel(X,.43,z+.23,.45)
 for(let j=0;j<3;j++)box(x-.6,.81+j*.057,z+.061,.19,.017,.01,'#ffd4a8').rotation.z=.25
 let panel=canvas(500,120);panel.fillStyle='#eee3c9';panel.fillRect(0,0,500,120);letter(panel,'อโศก   •   สุขุมวิท',250,88,68,ink)
 plane(panel.canvas,x-1.55,1.06,z+.05,1.62,.39)
}
function taxi(x,z,pink=false,open=false){
 let col=pink?'#d43d78':'#239068'
 box(x,.59,z,3.97,.67,1.69,col,true);box(x,.94,z,3.78,.12,1.62,gold,true)
 box(x-.24,1.19,z,2.32,.58,1.49,gold,true)
 for(let j of [-1,1]){
  box(x-.24+j*.55,1.21,z+.756,1.02,.42,.034,'#27374b',true)
  box(x-.24+j*.55,.78,z+.855,.21,.04,.026,ink)
  wheel(x+1.28*j,.33,z+.91,.34)
 }
 box(x,1.56,z,.46,.16,.24,white,true)
 const top=canvas(300,100);top.fillStyle=white;top.fillRect(0,0,300,100);letter(top,'TAXI',150,80,80,ink);plane(top.canvas,x,1.56,z+.124,.43,.14)
 for(let side of [-1,1]){
 box(x+side*1.978,.49,z,.056,.12,1.73,ink)
 box(x-.24+side*1.169,1.2,z,.04,.43,1.33,'#2c4051')
 }
 box(x,.51,z+.85,3.85,.023,.024,gold)

 box(x-1.95,.707,z+.755,.18,.19,.26,'#ff4c34',true)
 if(open){
 box(x-.84,.91,z+.93,1.01,1.14,.044,ink)
 const a=new T.Group();a.position.set(x-.31,0,z+.96);a.rotation.y=1.02;sc.add(a);if(parts)parts.door=a
 for(let [y,h,c] of [[.606,.61,col],[1.17,.54,gold],[1.186,.42,'#41556a']])box(-.51,y,0,1,h,.08,c,true,a)
 box(-.49,1.18,.06,.9,.38,.02,'#41556a',true,a)
 }
}
function stall(){
 const x=1.02
 box(x,.62,1.24,1.08,.66,.53,'#447080',true)
 box(x,.94,1.24,1.16,.07,.63,'#a4baba',true)
 box(x,.997,1.23,.86,.045,.42,ink,true)
 wheel(.69,.32,1.57,.25)
 for(let i of [1]){
 bar([x+i*.51,.16,1.1],[x+i*.51,2.13,1.1],.023,ink)
 }
 if(parts||n!==8)for(let i=-4;i<=4;i++)box(x+i*.17,2.13,1.19,.169,.105,.98,i%2?'#bf4541':'#ffedc0',true).rotation.x=.18
 for(let i=0;i<9;i++)skewer(.68+i*.079,1.038,1.46,PI/2)
}
function skewer(x,y,z,a=0,count=3){
 let group=new T.Group();sc.add(group);group.position.set(x,y,z);group.rotation.x=-a
 bar([0,-.04,0],[0,.32,0],.006,'#e6aa57',group)
 if(count===1)group.rotation.z=.27;for(let i=0;i<count;i++)mesh(new T.SphereGeometry(.036,10,8),i%2?'#c87733':'#f1ad62',0,(count===1?.24:.116)+i*.073,0,group)
}
function street(){
 city()
 if(n<9){
 bus(-.73,.03);stall()
 bar([-.135,.05,.66],[-.135,2.79,.66],.037,'#9ba8ac')
 box(-.135,2.44,.66,.36,.42,.09,ink,true)
 const sign=canvas(320,330);sign.fillStyle='#26496f';sign.fillRect(0,0,320,330);letter(sign,'BUS',160,138,100);letter(sign,'ป้ายรถเมล์',160,235,55,gold)
 plane(sign.canvas,-.135,2.44,.71,.33,.37)
 if(parts){
  stopCamera(cue.frame)
 }else view(n===8?[-.16,.63,3.89]:n===6?[.12,1.45,5.65]:[-.26,1.32,4.82],n===8?[.42,3.29,-1.88]:[n===7?-.195:.12,1.29,.72],n===8?70:53)
 if(n!==8){
 actor('01',n===6?-.305:-.585,.08,1.13,n===6?45:315,'idleBreath',.15,'worry')
 }
 actor('08',.54,.08,.91,315,'idleBreath',.24,'worry',p=>{p.headRoll=n===8?-.23:.03})
 }else{
 bus(1,-4.9);taxi(.04,-1,false,n===17);taxi(-3,-3.21,true);taxi(3,-3.3,true)
 if(n===15||n===18){
 view([3.78,6.15,4.19],[0,.58,-1.11],53)
 for(let j=0;j<4;j++)actor(['13','01','07','03'][j],-1.75+j*1.15,.078,.62+j*.29,45,'runPanic',.13+j*.23,'fear')
 if(n===18)over.push(()=>{g.strokeStyle='#ff6046';g.lineWidth=8;g.lineCap='round';g.beginPath();g.moveTo(21,563);g.lineTo(21+70*Math.min(1,cue.phase*3),563-74*Math.min(1,cue.phase*3));const t=Math.max(0,Math.min(1,cue.phase*3-1));if(cue.phase>=1/3)g.lineTo(91+31*t,489-60*t);g.stroke();if(t>0)circle(91+31*t,489-60*t,12,'#ff6046')})
 }else{
 view(n===17?[-2.38,.56,2.86]:[-.49,1.46,4.63],[n===17?-.69:-.375,.93,.46],n===17?53:51)
 actor('W08',-.91,.01,.31,135,n===17?'pickupLow':'idleBreath',n===17?.266:.12,'worry',p=>arm(p,1,37,-118,-.6))
 if(n===16)actor('26',.016,.079,1.47,45,'walkHeavy',.31,'strain',p=>arm(p,0,22,-167,.82))
 }
 }
}
function circle(x,y,r,col){g.fillStyle=col;g.beginPath();g.arc(x,y,r,0,2*PI);g.fill()}
function forecourt(){
 city()
 for(let j=-5;j<=5;j++){
 box(j*.88,.04,2,.877,.066,5,'#728494',true)
 box(j*.88,.079,2.42,.875,.025,.25,'#e3b952')
 box(j*.88,.12,-1,.877,.24,.28,'#d4cabe',true)
 }
 for(let j=-2;j<=2;j++){
 let x=j*3.75
 box(x,3.24,1,3.75,.17,4.2,'#34465b',true)
 for(let i=-2;i<=2;i++)box(x+i*.72,3.11,1,.061,.21,4.15,'#637181',true)
 box(x,3.01,1,.17,.047,1.48,'#fff0b5')
 box(x-1.81,1.6,.01,.24,3,.29,'#566579',true)
 box(x-1.81,.36,.01,.33,.62,.4,ink,true)
 }
 plane(img.sign_e5_phromphong,0,2.54,.36,1.94,1.31)
 taxi(-2.99,-2);taxi(2.88,-2,true)
 for(let x of [-.92,.36,1.41]){
 for(let k of [-.52,.52])wheel(x+k,.32,-.51,.244)
 box(x,.57,-.61,.99,.36,.26,x>0?'#ae4336':'#384964',true)
 box(x-.13,.78,-.61,.72,.1,.27,ink,true)
 bar([x+.51,.32,-.53],[x+.27,1.16,-.53],.029,ink)
 box(x+.37,.94,-.61,.21,.18,.24,'#edb453',true)
 }
 actor('07',-.76,.08,.31,45,'idleBreath',.21)
 for(let j=0;j<5;j++)actor(['01','13','03','01','13'][j],-1.44+j*.72,.08,-.91,135,'walk',j*.16,'worry',null,true)
}
function rect(c,x,y,w,h,col,r=0){c.fillStyle=col;c.beginPath();c.roundRect(x,y,w,h,r);c.fill()}
function dot(c,x,y,r,col){c.fillStyle=col;c.beginPath();c.arc(x,y,r,0,7);c.fill()}
// S36 uses the same cropped station grid for labels and fingertip targets.
const stationStep=160,phoneRouteLeft=-520
function stationFinger(stop){
 const px=phoneRouteLeft+(7-stop)*stationStep
 return -132+px*264/560
}
function route(c,x,y,scale,count,light=false){
 const ch=cue.channels
 if(n===35)count=ch.station1
 if(n===36)count=Math.floor(ch.fingerStop)
 if(n===37)count=3+ch.station4+ch.station5
 if(n===40)count=5+Math.round(ch.door6)
 c.save();c.translate(x,y);c.scale(scale,scale)
 let labels=['อโศก','พร้อมพงษ์','ทองหล่อ','เอกมัย','พระโขนง','อ่อนนุช','บางจาก']
 rect(c,-86,-147,1132,285,light?'#efece1':'#142238',8)
 rect(c,-86,-145,1132,8,lime)
 rect(c,-80,-4,1120,8,light?'#91ba37':'#506174')
 if(count)rect(c,(7-count)*stationStep,-5,(count-1)*stationStep,10,lime)
 for(let j=0;j<7;j++){
 if(n===36&&j<4)continue
 let on=j>0&&7-j<=count,x=j*stationStep,col=on?lime:light?ink:'#8699b1'
 dot(c,x,0,25,col);dot(c,x,0,21,on||(light&&j===1)?lime:light?'#ffffed':'#223047')
 letter(c,'E'+(j+4),x,7,18,on||light?ink:white)
 letter(c,labels[j],x,61,24,col)
 if(on){
 letter(c,''+(7-j),x,105,22,white)
 rect(c,x-34,-96,68,54,lime,6)
 for(let d of [-1,1])rect(c,x+d*21-8,-89,16,40,ink,2)
 }else if(light)letter(c,'BTS',x,-50,16,ink)
 }
 c.restore()
}
function screen(n){
 let c=canvas(560,1050);rect(c,0,0,560,1050,'#132035')
 letter(c,n===27?'17:33':'18:09',68,48,25);letter(c,'●●●   5G',470,48,22)
 rect(c,0,76,560,3,'#5d819c');dot(c,63,136,33,'#ddac56');letter(c,'B',63,147,34,ink)
 letter(c,'@bkk_commuter_live',257,141,28)
 if(n===36||n===38){
 // Keep the direction and destination above the moving thumb and lower bezel.
 letter(c,'สายสุขุมวิท',280,233,44,lime)
 letter(c,n===36?'พระโขนง  ←  อ่อนนุช  ←  บางจาก':'E5   พร้อมพงษ์',280,299,n===36?29:35)
 if(n===36)route(c,phoneRouteLeft,466,1,3)
 else route(c,91,490,1.17,6)
 }else{
 let older=n===27
 c.save();c.beginPath();c.rect(0,179,560,819);c.clip()
 c.translate(0,n===22?159*(1-cue.channels.swipe):older?120*(1-cue.channels.reversePost):0)
 letter(c,older?'คลิปก่อนหน้า  •  17:33':'อย่าไปอโศกนะ',280,249,older?36:46,white)
 letter(c,older?'ในขบวนรถไฟฟ้า':'ลงพร้อมพงษ์เลย!',280,315,44,gold)
 let image=older?img.guard:img.drop
 if(!image && window.labOptions?.dry){
  if(labelProbe)flag('missingInsert',older?'S29':'S03',cue.frame)
 }else c.drawImage(image,0,older?130:300,540,542,24,362,512,512)
 rect(c,38,382,213,53,'#0c172ce3',8);letter(c,older?'17:33  •  ในรถ':'17:50  •  อโศก',143,418,25)
 if(!older){c.globalAlpha=n===23?cue.channels.shareReveal:1;letter(c,'18.4K แชร์',144,946,35,lime)}
 else letter(c,'◀    00:03   ━━━   00:12',280,945,24)
 c.restore()
 }
 rect(c,188,1010,184,7,white,4);return c.canvas
}
function handScreen(){
 let close=n===23,k=close?1.7:n===38?.96:1.24
 let x=n===36?232:294,y=n===38?710:509
 g.save();g.translate(x,y);g.rotate(close?0:n===36?.07:-.05);g.scale(k,k)
 if(!close)strokeHand(g,'M-168 79 Q-166 49 -126 30 L100 66 Q178 115 209 267 L269 542 L-59 542 L-53 327 Q-157 286 -165 181 Z','#dc904f',4)
 rect(g,-146,-269,292,545,'#111621',22);rect(g,-143,-266,286,539,'#8998a7',21);rect(g,-141,-264,282,535,ink,20)
 labelProbe?.phone(g.getTransform())
 g.drawImage(screen(n),-132,-250,264,495)
 if(!close){
 const skin='#efaa68'
 // The four pads stay curled around the bezel, independent of screen gestures.
 for(let j=0;j<4;j++){
  g.save();g.translate(-168+j*j,50+40*j);g.rotate(-.14+j*.07)
  const l=[51,57,52,40][j]
  g.scale(l/53,1)
  strokeHand(g,'M0 22 Q1 3 19 1 L47 0 C74 -1 77 31 55 37 L18 40 Q1 41 0 22Z',skin,3.5)
  strokeHand(g,'M3 22 Q10 34 34 32 L60 28 Q56 36 39 36 L16 38 Q5 37 3 22Z','#d2874d',0.1)
  strokeHand(g,'M36 9 Q46 3 56 8 Q65 16 57 25 Q47 29 36 26 Q31 19 36 9Z','#ffd399',1.3)
  g.restore()
 }
 // Fixed thenar anchor in phone space. Preserve the route and swipe tip tracks.
 const routeShot=n===36
 const tx=routeShot?stationFinger(cue.channels.fingerStop):123
 const ty=routeShot?56:96-108*(cue.channels.swipe||cue.channels.closeAttempt||0)
 const bx=routeShot?130:189,by=routeShot?231:224
 // Draw one contour across the thumb joint, even at full extension.
 const angle=-Math.atan2(bx-tx,by-ty),length=Math.hypot(bx-tx,by-ty)
 const tip=(x,y)=>[tx+x*cos(angle)-y*sin(angle),ty+x*sin(angle)+y*cos(angle)]
 g.beginPath();g.moveTo(bx-2,by+330)
 g.bezierCurveTo(bx+8,by+160,bx-24,by+117,bx-40,by+54)
 g.bezierCurveTo(bx-58,by+6,...tip(-24,length*.71),...tip(-26,82))
 g.lineTo(...tip(-28,32))
 g.bezierCurveTo(...tip(-32,-26),...tip(24,-28),...tip(30,17))
 g.bezierCurveTo(...tip(36,58),...tip(25,83),...tip(43,109))
 g.bezierCurveTo(...tip(58,128),bx+102,by-42,bx+141,by+74)
 g.lineTo(bx+207,by+330);g.closePath()
 g.fillStyle=skin;g.fill();g.strokeStyle=ink;g.lineWidth=3.5;g.stroke()
 g.save();g.translate(tx,ty);g.rotate(angle)
 g.save();g.scale(1,length/175);labelProbe?.thumb(g.getTransform());g.restore()
 strokeHand(g,'M-18 13 C-15 -3 13 -6 19 12 L18 38 Q4 47 -16 40Z','#ffd398',1.6)
 g.strokeStyle='#ae623c';g.lineWidth=2.2;g.stroke(new Path2D('M-16 68 Q-2 74 17 66 M-8 77 Q1 80 11 75'))
 g.restore()
 g.save();g.translate(bx,by)
 g.fillStyle='#d2884c';g.fill(new Path2D('M-33 41 Q-12 76 6 87 Q23 121 21 192 L9 192 Q6 138 -17 100 Q-27 74 -33 41'))
 g.strokeStyle='#b76b3f';g.lineWidth=2.6;g.stroke(new Path2D('M-28 12 Q-28 56 30 76 M-5 92 Q12 103 38 99'))
 g.restore()
 }
 g.restore()
}
function outside(){
 if(n===22||n===23||n===24||n===35||n===37||n===40){
 bts(0);view([.2,1.46,1.27],[.06,1.45,-2],47)
 if(n===22)actor('02',-.086,0,.76,180)
 if(n===22||n===23)over.push(handScreen)
 else over.push(()=>{
 rect(g,0,0,540,960,'#0c1831a5')
 if(n===24){route(g,118,390,1.83,0,true);letter(g,'ลงก่อนหนึ่งสถานี',270,764,31)}
 else if(n===40){
 rect(g,0,265,540,423,'#142238');letter(g,'ประตูเปิดแล้ว',270,348,38);route(g,45,486,.47,6);letter(g,(5+Math.round(cue.channels.door6))+' / 6',270,635,54,lime)
 }else{
 rect(g,-2,238,544,482,'#142238');letter(g,'สายสุขุมวิท',270,301,32,white)
 route(g,n===35?-584:-217,474,1.01,n===35?1:5)
 letter(g,(n===35?cue.channels.station1:3+cue.channels.station4+cue.channels.station5)+' / 6',270,665,36,lime)
 }
 })
 return
 }
 if([27,36,38].includes(n)){
 view([0,1.48,3.61],[0,n===38?1.97:1.28,0],53);forecourt()
 if(n!==38)actor('02',n===36?.186:-.187,.08,3.07,180)
 over.push(handScreen);return
 }
 if(n===25){
 view([.16,1.51,2.48],[.03,1.28,1.59],55);forecourt()
 box(0,.59,1.44,.44,1.04,.98,'#576783',true)
 box(0,1.12,1.44,.46,.05,.99,ink,true)
 box(0,1.157,1.63,.28,.025,.27,n===25&&parts?'#678795':lime,true)
 box(0,1.175,1.63,.24,.015,.24,ink,true)
 const handStart=sc.children.length
 box(.021,1.193,1.65,.192,.013,.117,'#599db5',true).rotation.y=.22
 const ball=(x,y,z,w,h,d,color)=>{let o=mesh(new T.SphereGeometry(1,20,14),color,x,y,z);o.scale.set(w,h,d);return o}
 for(let i=0;i<4;i++){
 const z=1.63+i*.026
 bar([.089+i*.009,1.18,z],[.21,1.19,z+.02],.014,'#d58952')
 ball(.09+i*.009,1.18,z,.015,.013,.012,'#ffb96f')
 }
 let card=canvas(500,300);rect(card,0,0,500,300,'#173459');rect(card,0,242,500,43,lime);letter(card,'BTS',139,154,89);letter(card,'E–PASS',368,131,37,gold)
 const decal=plane(card.canvas,.021,1.201,1.65,.192,.117);decal.rotation.order='YXZ';decal.rotation.set(-PI/2,.22,0)
 ball(.224,1.205,1.704,.081,.039,.073,'#e18f4f')
 bar([.08,1.22,1.682],[.218,1.233,1.753],.023,'#ffc177')
 ball(.081,1.22,1.682,.023,.023,.022,'#ffc177')
 // Nail and knuckle follow the card on the same moving layer.
 ball(.085,1.225,1.702,.014,.012,.004,'#ffdda3')
 ball(.155,1.226,1.721,.03,.024,.024,'#f8ae65')


 bar([.238,1.193,1.723],[.461,1.125,1.82],.053,'#eaa465');bar([.297,1.174,1.749],[.46,1.125,1.82],.07,'#176568')
 if(parts)parts.hand=sc.children.slice(handStart)
 return
 }
 if(n>=41&&n<=43){
 view(n===41?[0,1.45,6.1]:n===42?[1.63,1.59,5.68]:[.28,1.63,4.24],[0,n===41?1.6:1.28,.74],n===41?46:49)
 forecourt()
 // Stagger the front of the queue to camera right through the three cuts.
 actor('13',.62,.08,.84,180,'walk',.43)
 actor('W05',.17,.08,1.64,180,n===43?'walk':'idleBreath',.28)
 actor('02',n===43?-.048:-.22,.08,n===43?2.86:2.36,180,'walk',.16)
 if(n===41){actor('03',1.14,.08,1.35,225,'walk',.52);actor('01',-1.09,.08,1.74,135,'walk',.23)}
 }else{
 let rear=n===33,angle=rear?90:n===39||n===44?315:0
 view([.08,1.588,n===26?3.85:rear?2.55:2.94],[n===44?-.056:0,rear?1.598:1.51,2],n===26?44:rear?38:42)
 forecourt()
 actor('02',0,.08,2,angle,'idleBreath',.1,n===26?'smirk':n===28?'worry':n===31?'shock':n===44?'worry':'worry',p=>{
 p.headRoll=n===33?.16:n===39?-.08:.061
 })
 if(n===44)actor('W05',-.20,.08,2.41,180)
 }
 if(n>=41)over.push(()=>{
 for(let j=0;j<95;j++){
 let x=(j*139+547-cue.frame*3%547)%547,y=(j*283+cue.frame*17)%941
 g.strokeStyle='#dbedff62';g.lineWidth=j%3===0?2:1;g.beginPath();g.moveTo(x,y);g.lineTo(x-3,y+14);g.stroke()
 }
 })
}
