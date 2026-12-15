// Side-by-side examples exported by export.py on a fresh page.
() => {
  const cv=document.createElement('canvas')
  cv.width=1280;cv.height=1212
  const c=cv.getContext('2d')
  c.fillStyle='#0e2528';c.fillRect(0,0,cv.width,cv.height)
  const text=(t,x,y,size,col,align='left')=>{
    c.font='bold '+size+'px Thai, sans-serif'
    c.fillStyle=col;c.textAlign=align;c.fillText(t,x,y)
  }
  text('F3   /   อโศก     •     เทียบมุมหน้า',40,65,43,'#fcf2dd')
  text('WHAT IF THAILAND    /    CAST STUDY',1240,62,22,'#72dbcd','right')
  ;['A   ต้นฉบับ','B   มุมเดิม','B   ก้มเพิ่ม 10°','Z   ติดเชื้อ'].forEach((t,i)=>text(t,185+303*i,128,29,i===2?'#ffba70':'#72dbcd','center'))
  ;[7,9,23].forEach((k,row)=>{
    const y=152+343*row
    const original=pitch[k]
    for(const [col,mode] of ['A','B','B','Z'].entries()){
      const x=34+303*col
      c.fillStyle=col===2?'#ffdeae':'#f5eddb'
      c.fillRect(x,y,294,292)
      pitch[k]=col===2?10:0
      faceIcon(c,cast[k],mode,x+4,y+3,286)
    }
    pitch[k]=original
    text(cast[k].id+'     /     '+cast[k].label,36,y+326,23,'#fcf2dd')
  })
  return cv
}
