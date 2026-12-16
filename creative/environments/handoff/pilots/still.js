// An additional oblique view toward the stair landing. Build the train in
// uninterrupted elevation, then project each vertical strip into this lens.
function platformStill(layer){
 const horizon=815,vp=1320
 const sheet=surface(11800,1410),target=c
 begin(sheet);ctx(1080,0)
 if(layer==='far'){
  for(let i=-1;i<=4;i++){ctx(i*2472);carriage(i);end()}
  rect(ink,-1080,1278,11800,51)
  rect(gold,-1080,1330,11800,43)
  for(let i=-54;i<535;i++)el('#945123',i*20,1350,6,4)
 }
 if(layer==='mid')for(let i=-1;i<=4;i++){ctx(i*2472);gates(i);end()}
 end();c=target
 if(layer==='far'){
  sky(1470)
  rect(fade(403,916,'#738394','#ffac69','#ffdda0'),0,392,1600,532)
  rect(fade(815,1920,petrol,'#3d6372',night),0,815,1600,1130)
  for(let x=-2250;x<2950;x+=404)l(ink,3,vp,horizon,x,1920)
  for(let i=0;i<12;i++){
   let y=815+1090/(1+.36*i)
   l('#172738',4,0,y,1600,y);l('#7c9391',1,0,y+3,1600,y+3)
  }
  for(let i=0;i<370;i++){
   let x=rnd(i+6)*1600,y=940+rnd(i+70)*956
   rect(i%2?'#6bdac32e':'#12243f55',x,y,15+rnd(i)*100,2+rnd(i+35)*5)
  }
  p('#f6a4474f',175,1455,548,1268,27,1920,0,1920)
  p(ink,0,0,1600,0,1600,651,1064,562,0,65)
  p('#284156',105,0,1201,0,1457,614,1109,541)
  for(let j=0;j<11;j++){
   let k=1/(1+j*.29)
   l('#0d1930',42*k,1460-k*1520,815-k*814,1600,815-k*814)
   l('#518181',6*k,1460-k*1520,826-k*814,1600,826-k*814)
  }
  p(cream,304,0,426,0,1351,621,1287,589)
  p('#ffac4673',269,0,474,0,1377,646,1249,588)
  p(ink,1325,667,1600,503,1600,950,1325,889)
  for(let j=0;j<11;j++){
   let x=1170+j*22,y=1110-j*37
   rect(night,x,y,331,40);rect('#8ea7a0',x,y,331,8);rect('#d58642',x,y+9,331,6)
  }
  for(let i=0;i<6;i++)l(ink,9,1140+i*46,1110-i*78,1140+i*46,945-i*78)
  l(ink,30,1075,945,1141,945,1406,494);l('#c7d7c4',8,1075,935,1141,935,1406,484)
 }
 if(layer!=='near'){
  for(let x=0;x<1138;x++){
   const scale=(vp-x)/1000
   const source=720+1350*(1/scale-1)
   const sw=1350/(1000*scale*scale)
   c.drawImage(sheet,source,0,sw,1410,x,horizon*(1-scale),1,1410*scale)
  }
 }
 if(layer==='mid'){
  ctx(283,68,.83);stationSign(0);end()
 }
 if(layer==='near'){
  column(181)
  ctx(1550,0,.88,.68);column(0);end()
  p(ink,1457,1299,1643,1299,1666,1328,1433,1328)
 }
 if(layer==='far')finish()
}
function still(i,layer){
 let canvas=surface()
 begin(canvas)
 if(i===0)platformStill(layer)
 else render(2,21,{[layer]:true},canvas,true)
 return canvas.toDataURL().split(',')[1]
}
