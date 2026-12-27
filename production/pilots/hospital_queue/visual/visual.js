// F3 plates in 1080 x 1920 space. All samples are random-access.
function paint(f, inspect) {
  const id = ['HQ01',null,'HQ03','HQ04','HQ05','HQ06','HQ07'][
    [72,144,240,300,384,504,576].findIndex(end=>f<end)]
  if(!id || f<0 || !Number.isInteger(f)) throw Error('Outside F3 shots')
  const c=canvas.getContext('2d'), ink='#152a36', teal='#116571', amber='#ffc058'
  const ease=(a,b)=>{const t=Math.min(1,Math.max(0,(f-a)/(b-a)));return t*t*(3-2*t)}
  function box(x,y,w,h,r,color,line=5){
    c.beginPath(); c.roundRect(x,y,w,h,r); c.fillStyle=color;c.fill()
    if(line){c.lineWidth=line;c.strokeStyle=ink;c.stroke()}
  }
  function path(d,color,line=5){
    const p=new Path2D(d);c.fillStyle=color;c.fill(p)
    if(line){c.strokeStyle=ink;c.lineWidth=line;c.stroke(p)}
  }
  function label(str,x,y,size,col){
    c.textAlign='center';c.fillStyle=col;c.font='bold '+size+'px "Noto Sans Thai",sans-serif'
    c.fillText(str,x,y)
  }
  function view(x,y,k){
    if(y+960/k>1920.001 || y-960/k<0)throw Error("camera exceeds T37 at "+f)
    c.translate(540,960);c.scale(k,k);c.translate(-x,-y)
  }
  function point(x,y) {
    const v=c.getTransform().transformPoint({x,y}), k=1080/canvas.width
    return [v.x*k,v.y*k]
  }
  function actor(i,x,y,k,angle,motion,face,edit){
    const a={pair:cast[id][i],motion,angle,face}
    const p=P9.pose(a,Math.min(f,569)/24,0)
    c.save();c.translate(x,y);c.scale(k,k)
    if(edit)edit(p)
    for(const leg of p.legs){
      c.beginPath();c.ellipse(leg.foot[0],leg.toe[1],23,4,0,0,7)
      c.fillStyle='#18374155';c.fill()
    }
    if(inspect){
      const [cx,cy]=point(p.face[0],p.face[1]-8)
      const unit=Math.hypot(c.getTransform().a,c.getTransform().b)*1080/canvas.width
      inspect({f,id,i,cx,cy,unit,feet:p.legs.map(l=>[...point(...l.toe),l.lift||0]),
        knees:p.legs.map(l=>point(...l.knee)),wrist:point(...p.arms[0].hand),
        elbow:point(...p.arms[0].elbow),grip:point(-1,-89),root:point(0,0)})
    }
    P9.drawPart(c,a,p)
    c.restore()
  }
  c.save();c.scale(canvas.width/1080,canvas.width/1080);c.lineJoin='round'
  if(id==='HQ03'){
    view(540,960,1+.065*ease(144,225))
    c.drawImage(bg,-390,0)
    const reach=ease(149,174)-ease(195,218)
    const down=ease(174,179)-ease(189,195)
    c.save();c.transform(1,.04,0,1,0,-20)
    box(95,390,710,1800,65,'#60868c',9)
    box(50,360,700,1800,65,'#d5e6e1',9)
    box(91,408,616,366,40,ink)
    box(109,426,580,330,28,teal)
    label('รับบัตรคิว',399,590,96,'white')
    label('ผู้ป่วยนอก',399,696,55,'#afe7dd')
    box(200,833,415,185,85,'#789296')
    box(218,835+down*15,379,144,78,f>=179?'#62e2bd':amber,7)
    label('กด',407,932+down*15,71,ink)
    box(150,1120,508,69,25,ink)
    if(f>=188){
      const y=895+248*ease(188,209)
      c.save();c.beginPath();c.rect(165,1154,485,500);c.clip()
      box(200,y,408,289,3,'#fff9df')
      label('คิวตรวจ',404,y+69,42,teal)
      label('A 047',404,y+190,104,ink)
      for(let j=0;j<42;j++)box(241+j*8,y+220,2+j%5,34,0,ink,0)
      c.restore()
    }
    const anchor=point(460,906+15*down)
    c.translate(460+370*(1-reach),906+15*down+135*(1-reach))
    if(inspect)inspect({id,f,anchor,tip:point(0,0),paper:f>=188})
    c.rotate(-.13)
    path('M750 -40 L440 -18 Q370 -95 288 -72 L33 -37 Q-17 -26 4 10 Q13 24 39 23 L175 18 Q148 52 180 82 Q162 116 203 134 Q201 173 266 177 Q360 193 465 112 L750 140Z','#c3a45c',8)
    path('M175 18 Q200 0 263 4 Q308 22 273 50 L180 82 M203 134 L282 102 Q315 80 276 50 M266 177 Q333 135 282 102','#a28245')
    path('M18 -22 L58 -28 L61 -5 L20 1Z','#e8d093',3)
    path('M340 -35 Q403 -36 431 12 L317 47 Q274 46 296 9Z','#c3a45c')
    c.restore()
  } else {
    const rise=ease(400,462), opening=f<72
    if(opening)view(394+5*ease(-10,70),1140-26*ease(-10,70),1.26+.03*ease(-10,70))
    if(id==='HQ06')view(394+146*rise,1140-180*rise,1.26-.26*rise)
    if(id==='HQ07'){
      if(f<531)view(800,1305,2.65)
      else view(395,808,2.2)
    }
    c.drawImage(bg,-260,0)
    box(660,627,183,98,7,ink)
    label(f>=240?'A 047':'A 046',751,696,53,f>=240?amber:'#b0ebda')
    if(id==='HQ04'){
      actor(0,548,1280,2.05,-35,'idle','shock')
      // Two short sidesteps. Root follows the mean foot displacement.
      function retreat(i,x,y,k,dir,start){
        const first=ease(start,start+14), second=ease(start+16,start+30)
        const drift=(first+second)*.5, stride=dir*162
        actor(i,x+stride*drift,y,k,dir*26,'idle',i===1?'fear':'shock',p=>{
          const sway=dir*5*Math.sin(Math.PI*drift)
          for(const j of [p.face,p.neck,...p.arms.flatMap(a=>[a.sh,a.elbow,a.hand])]) j[0]+=sway
          for(const l of p.legs){
            const t=l.s===dir?first:second, dx=stride*(t-drift)/k
            l.lift=10*Math.sin(Math.PI*t)
            for(const j of [l.foot,l.toe,l.heel]){j[0]+=dx;j[1]-=l.lift}
            l.knee[0]+=dx*.6+dir*l.lift*.4
            l.knee[1]-=l.lift*.65
          }
        })
      }
      retreat(1,332,1500,3,-1,244)
      retreat(2,741,1610,3.35,1,253)
    }else{
      const k=3.85
      // Chair is fixed in world space. The pelvis travels over planted feet.
      c.save();c.translate(218,1610);c.scale(k,k)
      for(const x of [-28,38])box(x,-57,6,57,2,'#95b5b5',1.7)
      box(-39,-144,15,90,6,'#ce712c',2)
      box(-36,-66,87,12,5,'#f9ac49',2)
      box(-32,-140,13,67,5,'#ffb960',1.6)
      box(-28,-85,4,23,1,'#70969c',1.4)
      box(-31,-86,49,5,2,'#314656',1.4)
      const r=opening?.035*ease(-8,70):rise
      c.restore()
      actor(0,218,1610,k,56,'idle',f>=531?'happy':'worry',p=>{
        const lean=opening?6*ease(-10,64):20*(ease(387,415)-ease(415,457)), nod=ease(533,549)-ease(549,567)
        const move=(j,x,y)=>{j[0]+=x;j[1]+=y}
        const dx=43*(opening?r:ease(395,452)), dy=47*(1-r)
        move(p.hip,dx,dy);move(p.neck,dx+lean,dy+lean*.22)
        move(p.face,dx+lean+nod*2,dy+lean*.22+nod*4)
        p.m.tilt=(f>=300&&f<420?.25*(ease(302,342)-ease(380,418)):0)+nod*.19
        for(const l of p.legs){
          move(l.h,dx,dy)
          move(l.knee,43+lean*.28,0)
          for(const pt of [l.foot,l.toe,l.heel])move(pt,43,0)
        }
        // Wrap the long sinh over the knees instead of hanging it through the chair.
        p.drawSkirt=()=>{
          c.translate(0,p.hip[1])
          const a=dx-21,b=dx+20,h=49-dy*.54
          const y=88-dy*.86
          path(`M${a} -11 L${b} -14 Q${b+4} ${-4+40*r} ${66+lean*.23} ${h-27} Q${76+lean*.3} ${h-19} 69 ${y} Q44 ${y+6} 17 ${y} L18 ${h} Q${a-5} ${h-9} ${a} -11Z`,'#282344',1.6)
          for(let i=0;i<6;i++){
            const x=22+i*8
            path(`M${a+6+i*5} 0 L${x} ${h-8} L${x+3} ${y} L${x-2} ${y}Z`,'#181a3555',0)
          }
          box(18,y-17,51,11,0,'#b4493b',0)
          for(const t of [17,7])box(18,y-t,51,1.7,0,amber,0)
          for(let x=22;x<68;x+=8)path(`M${x} ${y-15}l3 4 -3 4 -3 -4Z`,amber,0)
        }
        for(const b of p.arms){
          move(b.sh,dx+lean,dy+lean*.22)
          const offer=b.s<0?ease(450,485):0
          const push=opening?ease(-9,34):ease(384,398)
          const release=b.s<0?ease(420,462):r
          const hx=b.s<0?12-13*push:49
          b.hand[0]=hx*(1-release)+(43+(b.s<0?-9:38))*release-52*offer
          b.hand[1]=-89-18*release-9*offer
          // Bend along the perpendicular to the shoulder/wrist chord.
          const ax=b.hand[0]-b.sh[0], ay=b.hand[1]-b.sh[1]
          const d=Math.hypot(ax,ay), bend=Math.sqrt(Math.max(0,40**2-(d/2)**2))/d
          b.elbow[0]=b.sh[0]+ax*.5-ay*bend
          b.elbow[1]=b.sh[1]+ay*.5+ax*bend
        }
      })
      actor(1,875+(opening?220*(1-ease(-10,60)):0),1590,3.55,-42,
            opening?'stagger':'idle','infected',p=>{
        for(const l of p.legs)l.knee[0]+=l.s*2.7*Math.sin(Math.min(f,569)*1.2)
      })
    }
  }
  c.restore()
  return id
}
