// F3 · camera positions are normalized from -1 (left) to 1 (right).
// All coordinates use a 1080 x 1920 window centered on a 1600 x 1920 stage.
// Dates refer to the photographs. Newer site conditions still need checking.
const references = {
  platform: ["Train_leaving_Asok_Station.jpg", 2006, "มองข้ามราง เห็นเสาโค้งสีอ่อนและช่องเปิดกลางหลังคา ตรวจประตูกั้นชานชาลาจากภาพใหม่อีกครั้ง"],
  junction: ["Sukhumwit_Road_with_BTS_Asok_and_Asok_Montri_Rd.jpg", 2019, "มองตามแนวสุขุมวิท เห็นทางยกระดับด้านซ้ายและห้างด้านขวา ต้องเลือกทิศกล้องก่อนวางตึก"],
  skywalk: ["BTS_Asok_station,_Watthana,_Bangkok_10110,Thailand_-_panoramio.jpg", 2013, "ริมสถานีข้างห้างมีช่วงเปิดโล่งและราวเขียวขาว ยังไม่ยืนยันทางออกหรือหลังคาโค้งตลอดทางแบบในภาพร่าง"],
  metro: ["Sukhumvit_Station_-_entrance_no.3.jpg", 2016, "ทางออก 3 มีป้ายแขวนสีน้ำเงินและเพดานเป็นช่อง ป้ายตั้งในฉากยังเป็นแบบสมมติ"],
  park: ["Bangkok_Benjakiti_Park_2.jpg", 2015, "ทางเดินเลียบริมน้ำ มีต้นปาล์มและแปลงดอกไม้ บึงอยู่ขวา ใช้เทียบต้นไม้และอาคารฝั่งตรงข้าม"],

}
const locations = [
  ['platform','ชานชาลาอโศก','BTS ASOK  /  E4','Asok BTS Station Bangkok','Asok BTS station platform', [36,94,182], 0.06],
  ['junction','แยกอโศกมนตรี','SUKHUMVIT RD','Asok Montri Intersection Bangkok','Asok intersection Terminal 21 Bangkok',[28,99,208],1],
  ['skywalk','ทางเชื่อมเทอร์มินอล 21','SKYWALK','Terminal 21 Asok BTS Skywalk Bangkok','Terminal 21 Asok skywalk',[44,107,218],0],
  ['metro','ทางลง MRT สุขุมวิท','SUKHUMVIT  /  BL22','Sukhumvit MRT Station Entrance Bangkok','Sukhumvit MRT station entrance',[35,96,194],.75],
  ['park','ริมบึงเบญจกิติ','BENJAKITTI PARK','Benjakitti Park Lake Bangkok','Benjakitti Park lake skyline',[18,81,212],.55]
].map(([id,title,label,map,query,travel,rain])=>({
  id,title,label,travel,rain,referenceStatus:'photo-reviewed-draft',
  reference:'https://commons.wikimedia.org/wiki/File:'+references[id][0],
  photoYear:references[id][1], notes:references[id][2],
  map:'https://www.google.com/maps/search/?api=1&query='+encodeURIComponent(map),
  photos:'https://commons.wikimedia.org/wiki/Special:MediaSearch?type=image&search='+encodeURIComponent(query)
}))
const W=1080,H=1920,pad=260
function randomSource(s) {
  return ()=>((s=Math.imul(1664525,s)+1013904223>>>0)/4294967296)
}
function plate() {
  let a=document.createElement('canvas')
  a.width=W+2*pad; a.height=H
  a.getContext('2d').translate(pad,0)
  return a
}
async function prepare(index, source=asset(locations[index].id)) {
  const scene=locations[index], bitmap=new Image()
  bitmap.src=source
  await bitmap.decode()
  const img=plate(), c=img.getContext('2d')
  const shift=scene.id==='platform'?117:0
  const width=H*bitmap.naturalWidth/bitmap.naturalHeight
  if (width<W+2*(scene.travel[0]+Math.abs(shift))) throw Error('Plate too narrow: '+scene.id)
  c.imageSmoothingQuality='high'
  c.drawImage(bitmap,(W-width)/2-shift,0,width,H)
  const layers=[img,plate(),plate()]
  for (let i=1;i<=2;i++) fixtures(scene.id,i,layers[i].getContext('2d'))
  return {scene,layers}
}
function render(c,shot,x,t,opts={}) {
  const {scene,layers}=shot
  x=Math.max(-1, Math.min(1,x))
  c.save()
  c.scale(c.canvas.width/W,c.canvas.height/H)
  c.clearRect(0,0,W,H)
  for (let i=0;i<3;i++) {
    if (i===1 && opts.mid===false || i===2 && opts.near===false) continue
    let dx=-x*scene.travel[i]
    c.drawImage(layers[i],dx-pad,0)
    if (i===1 && opts.actor) opts.actor(c,dx,t)
  }
  if (opts.rain!==false && scene.rain) weather(c,x,t,scene.rain)
  c.restore()
}
function weather(c,pan,t,rate) {
  const r=randomSource(421)
  for(let i=0;i<220*rate;i++){
    let depth=.25+.75*r(), speed=depth*2150
    let y=(r()*2040+t*speed)%2040-40
    let x=(r()*2400-pan*depth*200-y*.162+2400)%2400-660
    let len=depth*50
    c.strokeStyle='rgba(189,234,255,'+(.10+depth*.16)+')'
    c.lineWidth=depth*2.1
    c.beginPath();c.moveTo(x,y);c.lineTo(x-len*.162,y+len);c.stroke()
  }
  if(rate<.3)return
  for(let i=0;i<64*rate;i++){
    const f=(t*2.7+r())%1
    const x=r()*1500-210-pan*95,y=H-250*r()
    c.strokeStyle='rgba(224,237,246,'+(.38*(1-f))+')'
    c.lineWidth=1.6
    c.beginPath();c.ellipse(x,y,28*f,3*f,0,.08,5.8);c.stroke()
  }
}
