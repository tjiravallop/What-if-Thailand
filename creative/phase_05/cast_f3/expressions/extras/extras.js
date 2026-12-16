// Order also pairs each head with a different initial costume, regardless of screen order.
const outfits=[
 [14,'เชิ้ตขาว · แก้วชา'],[1,'เชิ้ตครีม · แฟ้มแดง'],[27,'เสื้อลายดอก'],[10,'ผ้าซิ่น · ร่มแดง'],[8,'ผ้ากันเปื้อน'],
 [13,'เชิ้ตผูกไท'],[3,'เชิ้ตลายตาราง'],[9,'แจ็กเก็ต · กล้อง'],[2,'เชิ้ตเขียวเข้ม'],[26,'โปโลเหลือง']
].map(([n,label])=>({...cast[n-1],label}))
const looks=['บ๊อบกิ๊บแดง','มวยต่ำ แว่นตาแมว','ผมสั้นสีน้ำตาลแดง','ผมลอนแซมเงิน','หางม้าผูกยางสีเหลือง',
 'แสกกลาง แว่นเหลี่ยม','ผมเกรียน เคราเต็ม','ผมหยักศกสีน้ำตาล','ผมเสยแซมเงิน หนวดบาง','ผมหยิกสั้น']
const code=i=>'C'+String(i+1).padStart(2,'0')
const defaults=()=>[2,0,1,4,3,2,3,0,4,2].map((r,b)=>({r,b,a:0}))
const groups=[looks.map((_,i)=>i)]
const compatible=()=>true
async function buildBases(){
  const art={}
  for(const [n,url] of Object.entries(src.bodies))art[n]=await loadImage(url)
  return outfits.map(p=>drawBase(art[p.set||0],p))
}
