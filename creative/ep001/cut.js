const ink='#090f1c',cream='#ffefc1',fire='#ff5623',sea='#44ede0'
function txt(s,x,y,n,col=cream,align='center',max=510){
 c.font='bold '+n+'px Thai';c.textAlign=align;c.fillStyle=col;c.fillText(s,x,y,max)
}
function disk(x,y,r,col){
 c.fillStyle=col;c.beginPath();c.arc(x,y,r,0,6.284);c.fill()
}
function line(col,w,...a){
 c.strokeStyle=col;c.lineWidth=w;c.beginPath();c.moveTo(a[0],a[1])
 for(let n=2;n<a.length;n+=2)c.lineTo(a[n],a[n+1])
 c.stroke()
}
function box(x,y,w,h,r,col){
 c.beginPath();c.roundRect(x,y,w,h,r);c.fillStyle=col;c.fill()
}
function crop(x,y,w,h){c.beginPath();c.rect(x,y,w,h);c.clip()}
function zoom(x,y,k,r=0){enter(270,445,r,k);c.translate(-x,-y)}
function finish(t){
 b(grad(0,0,0,960,'#030917ad','#04112800','#07092400','#05091520','#03101dc9'),0,0,540,960)
 enter();c.globalCompositeOperation='overlay';c.globalAlpha=.41;b(print,0,0,540,960);exit()
 b('#080e19e3',22,63,209,31);b(fire,22,63,6,31)
 txt('WHAT IF',38,85,15,paper,'left');txt('THAILAND',114,85,14,'#ff9454','left')
 txt('01',215,85,14,sea)
 txt('เรื่องสมมติ',461,85,15,'#ffeccdc9')
 let sub=subs.findLast(a=>a[0]<=t)
 if(sub&&t<134.93){
  let [a,lines]=sub,n=lines.length
  enter(253,687+5*(1-e(t,a,a+.1)))
  c.font='bold 30px Thai'
  let w=Math.min(437,Math.max(...lines.map(s=>c.measureText(s).width))+34)
  box(-w/2,-n*21-7,w,n*42+14,11,'#050c19ef')
  for(let j=0;j<n;j++)txt(lines[j],0,(j-(n-1)/2)*42+10,30,j===1||[25.24,62.46,110.22,125.61].includes(a)?'#ffd06a':'#fffaf0','center',w-26)
  exit()
 }
}
function episode(i){
 let t=i/24,r=cv.width/540;c.setTransform(r,0,0,r,0,0)
 b(ink,0,0,540,960);enter()
 if(t===135)audition();else if(t<27||t>=127)opening(t)
 else story(t)
 exit();finish(t)
 return cv.toDataURL('image/jpeg',.941).split(',')[1]
}
