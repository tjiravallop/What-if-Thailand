const painters={14:river,16:concourse,18:doorway,19:landing,20:bangChak,21:onNut,22:phraKhanong,23:ekkamai,24:thongLo}
const canvas=document.createElement('canvas')
canvas.width=1600;canvas.height=1920
function paint([id,key]){
 begin(canvas)
 c.clearRect(0,0,1600,1920)
 ctx();painters[id](key);end()
 // Keep alpha unaltered. Offset the print grain for each plate.
 ctx()
 c.globalCompositeOperation='source-atop'
 if(key==='far'){
  rect(grad(40,0,1570,0,'#04092466','#1d385100','#1d385100','#04092466'),0,0,1600,1920)
  rect(fade(0,1920,'#0b0c2338','#0b0c2300','#0b0c2300','#0a112349'),0,0,1600,1920)
 }
 const paper=document.createElement('canvas')
 paper.width=paper.height=461
 const pen=paper.getContext('2d'),grain=pen.createImageData(461,461)
 for(let i=0;i<grain.data.length;i+=4){
  grain.data[i]=grain.data[i+1]=grain.data[i+2]=rnd(i+id)>.51?250:8
  grain.data[i+3]=rnd(i+13)*24
 }
 pen.putImageData(grain,0,0)
 rect(c.createPattern(paper,'repeat'),0,0,1600,1920)
 end()
 return canvas.toDataURL().split(',')[1]
}
