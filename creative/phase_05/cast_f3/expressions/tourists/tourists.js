// Fictional itineraries. The origin is part of the brief, not a classification of artwork.
const looks=[
 'ฝรั่งเศส · 29 ปี','สหรัฐฯ · 34 ปี','จีน · 60 ปี','ญี่ปุ่น · 19 ปี','เกาหลีใต้ · 25 ปี',
 'เยอรมนี · 64 ปี','จีน · 21 ปี','ญี่ปุ่น · 39 ปี','จีน · 27 ปี','เวียดนาม · 19 ปี',
 'อิตาลี · 33 ปี','อินเดีย · 45 ปี','เลบานอน · 26 ปี','อินโดนีเซีย · 40 ปี','ฟิลิปปินส์ · 23 ปี',
 'กานา · 27 ปี','เคนยา · 37 ปี','อินเดีย · 31 ปี','อินเดีย · 19 ปี','โอมาน · 55 ปี'
]
const labels=[
 'เดรสเหลือง · กล้อง','เสื้อกล้าม · เครื่องดื่ม','คาร์ดิแกน · กระเป๋าล้อลาก','เชิ้ตตาราง · เป้','กระโปรงขาว · แผนที่',
 'เสื้อฮาวาย · กล้อง','เอี๊ยม · ถุงผ้า','สูทเทา · กระเป๋าเอกสาร','เสื้อฮาวาย · มือถือ','เสื้อกันลม · เป้',
 'กางเกงขายาว · หมวกสาน','โปโล · กระเป๋าล้อลาก','เป้เดินป่า · กางเกงขาสั้น','เสื้อตัวยาว · กระเป๋าถือ','เสื้อกีฬา · กระเป๋าคาดอก',
 'เสื้อฟ้า · กล้อง','สูทสีทราย · แฟ้ม','เสื้อแดง · กระเป๋าล้อลาก','ฮู้ด · เป้เดินป่า','เสื้อคลุม · กระเป๋าถือ'
]
const code=i=>'T'+String(i+1).padStart(2,'0')
const defaults=()=>[2,0,4,3,1,4,0,2,0,1,2,4,2,3,4,0,2,1,3,4].map((r,b)=>({r,b,a:0}))
const groups=[[0,15,7,3,11,1,13,8,18,17],[10,4,16,2,19,12,5,14,9,6]]
const compatible=(i,b)=>Math.floor(i/5)===Math.floor(b/5)
const outfits=labels.map((label,b)=>({id:'W'+code(b).slice(1),label}))

// Neck centres use original sheet coordinates. Preserve the shoes' baseline
// and centre the whole cutout, including suitcases that extend to the left.
async function buildBases(){
  const result=[]
  for(const url of src.bodies){
    const frames=splitComponents(await loadImage(url),1)[0]
    for(const {img,width,height,left,top} of frames){
      const i=result.length
      const [x,y,h]=src.necks[i]
      const k=Math.min(h/height,382/width),dx=(400-k*width)/2,dy=1032-k*height
      const cv=canvas(400,1080),c=cv.getContext('2d')
      c.imageSmoothingQuality='high'
      c.drawImage(img,dx-2*k,dy-2*k,k*img.width,k*img.height)
      const ear=[Math.round(dx+(x-left)*k),Math.round(dy+(y-top)*k)]
      Object.assign(outfits[i],{cx:200,ear,offset:[0,-32]})
      result.push(cv)
    }
  }
  return result
}

function lineup(start=0){
  const cv=canvas(1900,1760),c=cv.getContext('2d')
  c.fillStyle='#0d2225';c.fillRect(0,0,1900,1760)
  c.fillStyle='#ffd9a1';c.font='bold 40px Arial';c.fillText('WHAT IF THAILAND',48,66)
  c.fillStyle='#76dccc';c.font='bold 28px Arial';c.fillText('F3   /   ASOK    +    TOURISTS     '+code(start)+' – '+code(start+9),48,113)
  c.font='bold 36px Thai';c.textAlign='right';c.fillStyle='#fff4dc'
  c.fillText('นักท่องเที่ยว   /   อโศก',1844,81)
  for(let j=0;j<10;j++){
    const i=j+start,x=40+(j%5)*366,y=150+Math.floor(j/5)*798
    c.fillStyle='#f6ead4';c.fillRect(x,y,355,706)
    c.drawImage(actor(i),x+47,y,261,705)
    c.textAlign='left';c.font='bold 28px Arial';c.fillStyle='#ffb26f'
    c.fillText(code(i),x+5,y+751)
    c.font='bold 23px Thai';c.fillStyle='#fff4dc';c.fillText(looks[i],x+82,y+751,265)
  }
  return cv
}
