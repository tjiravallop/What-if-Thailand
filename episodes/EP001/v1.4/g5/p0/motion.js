// EP001 T09 • R02. Screen pixels for direction, native F3 units for drawing.
// Absolute frame sampling keeps arbitrary frame ranges and the second lens in sync.
function pilotMotion(W, stacks) {
  const {sin, cos, hypot, atan2, PI, min, max, abs, sqrt} = Math
  const add = ([x,y],dx,dy) => [x+dx,y+dy]
  const mix = (a,b,t) => a.map((x,i) => x+(b[i]-x)*t)
  const dist = (a,b) => hypot(a[0]-b[0],a[1]-b[1])
  const angle = (a,b) => atan2(b[1]-a[1],b[0]-a[0])
  const rotate = ([x,y],[u,v],r) =>
    [u+(x-u)*cos(r)-(y-v)*sin(r),v+(x-u)*sin(r)+(y-v)*cos(r)]
  function ease(t,a,b) {
    const u=max(0,min(1,(t-a)/(b-a)))
    return u*u*(3-2*u)
  }
  // P6 two-link construction. Preserve bend direction even near extension.
  function joint(a,b,L,M,side) {
    const d=dist(a,b)
    if (!(d>abs(L-M) && d<L+M)) throw Error('IK target outside reach '+[a,b,L,M])
    const along=(L*L-M*M+d*d)/(2*d), h=side*sqrt(max(0,L*L-along*along))
    return add(mix(a,b,along/d), -(b[1]-a[1])*h/d, (b[0]-a[0])*h/d)
  }
  const cast=stacks.map(s=>Object.fromEntries(Object.entries(s.actors).map(([id,c])=>{
    const rig=W.bind(...c.pair.split('/'))
    return [id,{c,rig,base:rig.sample(c.pose,c.t)}]
  })))
  function sample(frame) {
    const shot=stacks.findIndex(s=>frame>=s.start && frame<s.endExclusive)
    if(shot<0 || !Number.isInteger(frame)) throw Error('Invalid EP001 frame '+frame)
    const stack=stacks[shot], t=frame-stack.start
    const actors={},props={},qc={frame,feet:{},boneError:0}
    const e=(a,b)=>ease(t,a,b), pulse=(a,b,c)=>e(a,b)-e(b,c)
    const breath=(offset=0)=>sin((t+offset)*.118)
    function body(id,dx,dy,lean,nod,expression,step=0) {
      const {c,rig,base}=cast[shot][id], s=c.scale, sign=c.flip?-1:1
      const m=structuredClone(base), B=m.bones
      const world=p=>[c.x+p.x*sign*s,c.y+p.y*s]
      const local=([x,y])=>({x:(x-c.x)*sign/s,y:(y-c.y)/s})
      const pivot=world(base.hip), hip=add(pivot,dx,dy)
      const follow=p=>add(rotate(p,pivot,lean),dx,dy)
      const neck=follow(world(base.neck))
      const ear=rotate(follow(world(base.ear)),neck,nod)
      m.hip=local(hip); m.neck=local(neck); m.ear=local(ear)
      m.lean+=sign*lean; m.tilt+=sign*(lean+nod)
      const landmark=p=>rotate(add(p,ear[0]-world(base.ear)[0],ear[1]-world(base.ear)[1]),ear,lean+nod)
      for(const [i,l] of m.leg.entries()) {
        const orig=world(l.ankle)
        // R02 legs use the approved screen ankle X, not the default guard stance.
        const anchor=c.legs?.[i][2][0] ?? orig[0]
        let ankle=[anchor,orig[1]]
        if(id==='TON') {
          // Plant the rear foot, then transfer the lead foot in a short backstep.
          const advance=i?0:step
          ankle=[i?752:738-228*advance,c.y-m.profileSpec.foot.height*s-58*sin(PI*advance)]
          l.angle=0
          for(const [k,x] of [['toe',m.profileSpec.foot.toe],['heel',-m.profileSpec.foot.heel]])
            l[k]=local(add(ankle,x*s,m.profileSpec.foot.height*s))
        } else {
          for(const k of ['toe','heel']) l[k]=local(add(world(l[k]),anchor-orig[0],0))
        }
        l.hip=m.hip; l.ankle=local(ankle)
        l.knee=local(joint(hip,ankle,B.thigh*s,B.shin*s,-sign))
        qc.feet[id+i]=world(l.ankle)
      }
      const arms=m.arm.map((a,i)=>{
        const shoulder=follow(world(a.shoulder))
        a.shoulder=local(shoulder)
        const b=base.arm[i]
        a.elbow=local(follow(world(b.elbow))); a.wrist=local(follow(world(b.wrist)))
        a.hand+=sign*lean
        return {shoulder,elbow:world(a.elbow),wrist:world(a.wrist)}
      })
      function reach(i,target,hand,side=sign,style='normal',twist=0) {
        const arm=arms[i], a=m.arm[i], L=B.upper*s,M=B.fore*s
        const d=dist(arm.shoulder,target)
        const wrist=mix(arm.shoulder,target,min(d,L+M-1.5)/d)
        let elbow=joint(arm.shoulder,wrist,L,M,side)
        // Rotate the elbow plane about the shoulder–wrist axis for a cross-body grip.
        if(twist) {
          const length=dist(arm.shoulder,wrist)
          const axis=mix(arm.shoulder,wrist,(length*length+L*L-M*M)/(2*length*length))
          arm.depth=dist(axis,elbow)*sin(twist)
          elbow=mix(axis,elbow,cos(twist))
        }
        Object.assign(arm,{elbow,wrist})
        a.elbow=local(elbow); a.wrist=local(wrist)
        a.hand=hand ?? atan2(a.wrist.y-a.elbow.y,a.wrist.x-a.elbow.x)-PI/2
        if(style==='open') {
          a.fist=false; a.palm=rig.sample('waveCall',.4).arm[i].palm
        } else if(style==='fist') { a.fist=true; delete a.palm }
        return arm
      }
      return actors[id]={m,c,rig,expression:expression||c.emotion,arms,reach,follow,landmark,hip,ear}
    }
    const prop=(name,from,to,r=0,opacity=1)=>{props[name]={from,to,r,opacity}}
    if(shot===0) {
      // Offer help. The pointing gesture leads the reach. A late eye lift breaks the hold.
      const point=e(8,32), jab=pulse(26,34,46)+.6*pulse(48,54,65)
      const offer=e(14,64), settle=pulse(49,63,78), grab=e(82,95)
      const sway=breath(), warn=e(68,89)
      body('G02',9*breath(9)+12*warn,3*sway+6*warn,.022*sway+.03*warn,-.06*warn,warn>.7?'fear':'worry')
      const blue=body('G03',12+29*point+4*sway,5+4*sway+5*jab,
        .055*(1-point)-.024*jab,.09*(1-point)-.08*jab+.03*breath(15),point<.28?'worry':'fear')
      const finger=blue.reach(0,mix([399,1001],[384-29*jab,572-22*jab+5*sway],point),
        2.7+.44*point,-1,'fist')
      prop('G03_point',[348,605],finger.wrist,.8*(1-point)-.09*jab)
      const orange=body('G01',-34+67*offer+3*settle, -21+26*offer+8*settle+4*sway,
        -.133+.194*offer+.009*settle-.04*grab,-.02-.09*offer+.066*breath(4)-.08*grab)
      const left=orange.reach(0,mix([293,1350],[672+8*settle-12*grab,1135+5*sway-18*grab],offer),
        -.31-1.04*offer-.18*grab,1,'open')
      orange.reach(1,[176+116*offer,1391+24*sway],-.29,1,'open')
      const wake=e(72,88), dip=pulse(0,26,57), twitch=pulse(71,75,79)
      const z=body('Z01',23-66*offer-12*grab,9*dip+6*breath(11)+14*grab,
        .05*(1-offer)-.046*dip-.095*grab,.06*dip+.26*wake-.055*twitch)
      const grip=mix(left.elbow,left.wrist,.58)
      const hand=z.reach(0,mix([669+14*sway,1494+8*dip],add(grip,0,18),grab),-.47-1.75*grab,-1)
      z.reach(1,mix([730+16*breath(6),1534],add(grip,84,94),grab),-.25-1.8*grab,-1)
      qc.help=offer===1
      if(t===95) qc.capture=dist(grip,hand.wrist)
    } else if(shot===1) {
      // Contact on the cut. The jaw drives the forearm IK, then the opposing pull releases it.
      const impact=pulse(0,4,12), recoil=pulse(4,10,21), tug=pulse(17,22,29)
      const pull=e(26,44), letGo=e(29,42), shake=sin(t*1.31)*Math.exp(-t*.056)
      const z=body('Z01',-12*impact-18*recoil+38*pull,8*impact-14*recoil+10*tug-14*pull,
        -.015*impact-.022*recoil-.016*tug+.067*pull,.04*impact+.017*shake+.11*pull)
      const mouth=z.landmark(stack.probes.mouth), eye=z.landmark(stack.probes.eye)
      qc.mouth=mouth; qc.eye=eye
      const orange=body('G01',-23*recoil-8*pull,15*impact+26*recoil+15*pull,
        -.07*recoil-.04*tug-.035*pull,-.14*impact-.08*recoil+.22*pull+.03*shake,
        t<24?'shock':t<37?'strain':'fear')
      const origin=orange.arms[0].shoulder
      const B=orange.m.bones, s=orange.c.scale
      const bite=mix(origin,mouth,min(1,569/dist(origin,mouth)))
      const elbow=joint(origin,bite,B.upper*s,B.fore*s*.76,1)
      const locked=mix(elbow,bite,1/.76)
      const left=orange.reach(0,mix(locked,[434,1180+11*breath()],pull),
        angle(elbow,bite)-PI/2-.17*recoil-.4*pull,1,'open')
      const hold=mix(left.elbow,left.wrist,.36)
      const fist=z.reach(0,mix(add(hold,0,25),[670,1260],letGo),-2.28,-1,'fist')
      z.reach(1,mix(add(hold,102,73),[756,1333],letGo),-2.32,-1)
      prop('Z01_grip',[463,1086],fist.wrist,angle(left.elbow,left.wrist)+.15,1-e(30,35))
      if(t<=26) qc.biteError=dist(mouth,mix(left.elbow,left.wrist,.76))
      if(t<=29) qc.grabError=dist(add(hold,0,25),fist.wrist)
      orange.reach(1,mix([235,1500],[358,1312],e(14,50)),-.36-1.4*pull,1,'open')
      const flinch=pulse(5,13,32)
      const fah=body('FAH',-14*flinch,10*flinch,-.06*flinch,-.11*flinch+.023*breath())
      const camera=fah.reach(0,[624-28*flinch+5*breath(),787+25*flinch+4*shake],-2.82)
      prop('FAH_phone',[624,787],camera.wrist,.057*flinch+.02*shake)
    } else {
      // Ton rocks backward into Daniel. Bag response trails first contact.
      const startle=e(1,12), hit=e(6,23), ring=pulse(23,29,42), recover=e(34,80)
      const spring=pulse(24,32,51), wind=breath(), brace=e(5,27)
      body('G03',16*startle+5*wind,6+6*wind,.065*startle,-.12*startle+.11*recover)
      const dan=body('DAN',-25*spring-12*recover,14*spring+4*wind,
        -.084*spring-.018*recover,-.13*pulse(26,34,57)+.08*recover,t<24?'worry':'shock')
      prop('DAN_bag',[108,862],dan.follow([108,862]),dan.m.lean-cast[shot].DAN.base.lean+.041*pulse(27,38,55))
      const ton=body('TON',83*(1-hit)-17*ring+40*recover,-35*(1-hit)+33*ring-19*recover+6*wind,
        .215*(1-hit)-.043*ring+.16*recover,-.18*pulse(3,14,28)+.15*spring+.085*wind,
        t<5?'worry':t<44?'shock':'fear',e(4,22))
      for(let i=0;i<2;i++) {
        const target=mix([788+35*i,1310+33*i],[798+71*i,896+132*i],startle)
        ton.reach(i,add(target,-190*hit-38*ring+42*recover,104*hit+101*recover+11*wind),
          -.34-2.41*startle+.56*i+.36*recover,1,'open')
      }
      const pain=pulse(12,25,43)+.55*pulse(52,59,74)
      const orange=body('G01',19*(1-brace)-15*pain,5+25*pain+5*wind,
        .13*(1-brace)-.067*pain,.21*pain-.11*(1-brace)+.045*wind,
        t<15?'shock':pain>.38?'strain':'fear')
      const left=orange.reach(0,[975-62*pain-31*brace,1100-44*pain-20*brace+9*wind],-2.17-.22*pain,1,'open')
      const target=mix(left.elbow,left.wrist,.59)
      const right=orange.reach(1,mix([1011,1392],add(target,3,10),brace),-1.1-3.1*brace,-1,'fist',.42+.68*brace)
      prop('G01_right_grip',[884,1148],right.wrist,angle(left.elbow,left.wrist)+.71,e(20,26))
      if(t>=27) qc.claspError=dist(right.wrist,add(target,3,10))
    }
    for(const {m,c,arms} of Object.values(actors)) {
      const check=(a,b,n,depth=0)=>{
        const delta=hypot(a.x-b.x,a.y-b.y,depth/c.scale)-n
        qc.boneError=max(qc.boneError,abs(delta)*c.scale)
      }
      for(const l of m.leg) {check(l.hip,l.knee,m.bones.thigh); check(l.knee,l.ankle,m.bones.shin)}
      m.arm.forEach((a,i)=>{
        check(a.shoulder,a.elbow,m.bones.upper,arms[i].depth)
        check(a.elbow,a.wrist,m.bones.fore,arms[i].depth)
      })
    }
    return {actors,props,stack,shot,qc}
  }
  return sample
}
if(typeof module!=='undefined')module.exports=pilotMotion
