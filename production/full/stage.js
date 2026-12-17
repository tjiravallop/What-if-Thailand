// Shared custom_html contract for P8 and the offline reviewer.
const stageCanvas=document.getElementById('stage')
const g=stageCanvas.getContext('2d')
const dataImages=new Map()
function imageFor(path) {
  if(!dataImages.has(path)){
    const img=new Image()
    img.src=window.files?.[path] || '/'+path
    dataImages.set(path,img)
  }
  return dataImages.get(path)
}
window.SHOT_READY=Promise.all([F3Rig.ready,F3Wardrobe.ready,document.fonts.load('700 52px F3')])
let activeScene
async function initCustomShot(params) {
  await window.SHOT_READY
  if(params.template.startsWith('P6.'))activeScene=P6.build(params.template.slice(3))
  if(params.template==='PHONE'){
    const role=Object.values(params.roles)[0]
    const person=F3Wardrobe.bind(...role.pair.split('/'))
    const pose=F3Rig.sequence({duration:6,timeline:[
      {time:0,motion:'stop',item:'phone',hand:0,offset:[112,-12],look:'down',emotion:'worry'},
      {time:2.1,motion:'startle',blend:.35,emotion:'shock',look:'forward'},
      {time:3,motion:'stop',blend:.38,emotion:'fear',look:'down'}
    ]},person.options)
    const bg=imageFor(params.plate)
    await bg.decode()
    activeScene={person,pose,bg}
  }
}
function phoneFrame(t,p) {
  const {person,pose,bg}=activeScene
  const sample=pose.sample(t)
  const zoom=lerp(p.camera.zoom_from,p.camera.zoom_to,smoothstep(t/6))
  g.save()
  g.translate(540,887);g.scale(zoom,zoom);g.translate(-540,-887)
  g.drawImage(bg,-260,0,1600,1920)
  g.fillStyle='#081932ad';g.fillRect(0,0,1080,1920)
  const x=342+sample.root*3.65,y=2150
  person.draw(g,sample.m,t<2.1?'worry':t<3.5?'shock':'fear',{x,y,scale:3.65,shadow:false})
  const wrist=sample.m.arm[0].wrist
  g.translate(x+wrist.x*3.65,y+wrist.y*3.65)
  g.rotate(-.24+.027*Math.sin(61*t)*Math.exp(-Math.abs(t-2)*4))
  g.translate(29,-8)
  function box(x,y,w,h,r,color){
    g.beginPath();g.roundRect(x,y,w,h,r);g.fillStyle=color;g.fill()
  }
  box(-54,-158,108,198,14,'#061524')
  box(-49,-153,98,188,11,'#366079')
  g.fillStyle='#8cead8';g.fillRect(-42,-146,91,163)
  g.fillStyle='#21495a';g.fillRect(-32,-124,70,32)
  g.fillStyle='#ffb639';g.fillRect(-32,-83,70,12)
  box(-15,-145,30,6,3,'#0a1d31')
  // The palm is behind the handset. Wrap the thumb and fingertips around the bezel.
  g.strokeStyle='#241b27';g.lineWidth=5
  for(let i=0;i<3;i++){
    box(31+i*3,-43+i*20,32-i*3,18,9,'#f4a963');g.stroke()
  }
  g.translate(-53,8);g.rotate(-.96)
  box(-17,-15,75,26,13,'#fbc077');g.stroke()
  box(30,-11,18,11,5,'#ffe0a0')
  g.restore()
  const a=smoothstep(clamp((t-.7)/.45,0,1))
  g.save();g.globalAlpha=a;g.translate(108,1300+(1-a)*128)
  g.fillStyle='#081728f2';g.fillRect(0,0,864,238)
  g.fillStyle='#ffad48';g.fillRect(0,0,10,238)
  g.font='700 38px F3';g.fillText('ข้อความเข้า    /    17:45',54,73)
  g.fillStyle='#fcf1d5';g.font='700 58px F3';g.fillText('หลีกเลี่ยงสถานีอโศก',54,168)
  g.restore()
}
function renderFrame(i,total,p){
  const t=i/24+(p.offset||0)
  if(p.template==='PHONE')return phoneFrame(t,p)
  if(p.template.startsWith('P6.'))return paintScene(p.template.slice(3),activeScene.sample(t),t)
  paintRun(p.template==='REAR'?2:p.camera.direction===-1?1:0,i)
}
