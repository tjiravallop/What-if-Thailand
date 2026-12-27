// Each location owns its daylight and skyline, continuous across adjacent cuts.
const citySkies={
  morning:['#599cce','#a7def2','#fff2bd','#9cbcd0','#69859b',3],
  haze:['#726f89','#ddab96','#f7d4ac','#ac8f88','#685e70',8],
  office:['#506da0','#cc9ec4','#ffcd8d','#82748b','#465877',5],
  rail:['#8183ad','#f49374','#ffe194','#94697c','#354769',12],
  station:['#62649b','#dc7981','#ffbf80','#865977','#364267',15],
  home:['#424979','#aa70a2','#f09b88','#694c77','#333458',23],
  dusk:['#171f51','#574f93','#f38372','#473e69','#242940',31]
}
function citySky(g,w,h,key,offset=0){
  const [a,b,c,far,near,seed]=citySkies[key]
  const sky=g.createLinearGradient(0,0,0,h)
  sky.addColorStop(0,a);sky.addColorStop(.36,b);sky.addColorStop(.7,c)
  g.fillStyle=sky;g.fillRect(0,0,w,h)
  const rand=i=>Math.abs(Math.sin(i*7.197+seed*3.18))
  for(let j=0;j<17;j++){
    const x=(rand(j+8)*1.3-.2)*w,y=rand(j)*h*.51
    g.fillStyle=j%3?'#ffe6cd40':'#ffffff55'
    g.beginPath();g.ellipse(x,y,w*(.03+rand(j+2)*.13),h*(.002+.013*rand(j+3)),0,0,7);g.fill()
  }
  if(key==='office'||key==='morning'){
    g.fillStyle='#fff5c8';g.beginPath();g.arc(w*(key==='office'?.63:.41),h*.39,h*.095,0,7);g.fill()
  }
  for(let layer=0;layer<2;layer++){
    const step=w/(layer?17:31)
    for(let i=-2;i<34;i++){
      const x=(i+offset)*step,y=h*(.38+.22*layer+rand(i+layer*105)*.32)
      g.fillStyle=layer?near:far
      g.fillRect(x,y,step+1,h)
      if(i%4===0)g.fillRect(x+step*.18,y-h*.059,step*.43,h*.06)
      for(let k=0;k<11;k++){
        g.fillStyle=key!=='morning'&&rand(i*9+k)>.68?'#ffd395':'#91a9c166'
        g.fillRect(x+step*.13,y+h*(.018+k*.04),step*.61,h*.012)
      }
    }
  }
}
