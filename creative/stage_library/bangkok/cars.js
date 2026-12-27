// EP001 front three-quarter study. Coordinates in a 540 x 360 design space.
function drawCar(id,view='quarter') {
  const canvas=document.createElement('canvas')
  canvas.width=1080;canvas.height=720
  const g=canvas.getContext('2d'), ink='#101c30'
  g.scale(2,2);g.lineJoin=g.lineCap='round'
  const taxi=id==='taxi'||id==='pink', suv=['white','lime'].includes(id)
  const paint={taxi:'#00885c',pink:'#ed2276',red:'#c93831',blue:'#35567d',
    silver:'#b1bfcc',white:'#e3e6e8',lime:'#bdcc35'}[id]
  const top=id==='taxi'?'#ffbe09':paint
  function grad(a,b,...colors){
    const v=g.createLinearGradient(0,a,0,b)
    colors.forEach((c,i)=>v.addColorStop(i/(colors.length-1),c))
    return v
  }
  function path(d,c,w=0,line=ink){
    const p=new Path2D(d)
    if(c){g.fillStyle=c;g.fill(p)}
    if(w){g.strokeStyle=line;g.lineWidth=w;g.stroke(p)}
  }
  function oval(x,y,a,b,c){
    g.fillStyle=c;g.beginPath();g.ellipse(x,y,a,b,0,0,Math.PI*2);g.fill()
  }
  if(view==='front'){
    g.translate(270,0)
    for(const s of [-1,1]){
      g.save();g.scale(s,1)
      path('M138 251H191V326Q191 341 176 341H153Q138 341 138 325Z','#192232',4)
      path('M137 142L211 122Q232 121 224 145L158 154Z',ink,3)
      path('M171 138Q169 112 209 117Q231 118 225 138Z',top,3)
      path('M0 36Q111 34 127 55L165 144Q202 175 203 212L199 302Q195 316 0 315',grad(142,315,paint,paint,'#1d3241'),4)
      path('M-1 37Q108 35 126 56L164 144L191 181L0 212Z',grad(38,210,'#ffdb9b',top,top,'#fff2ce',top))
      path('M-1 50Q105 48 115 62L151 139L-1 137',grad(53,143,'#1c314b','#637f96','#162941'),4)
      path('M6 132L47 55H68L28 132ZM75 132L100 61H110L90 132Z','#ffe2bb55')
      path('M10 139L148 139M47 135L95 126',null,4)
      path('M155 146L99 187L0 202L113 190Z','#ffffff88')
      path('M-1 195L184 173L174 213L79 223L0 237',ink,3)
      path('M78 199L178 179L167 207L91 214Z','#daeeff',2)
      for(const x of [112,145]){
        oval(x,207-(x-76)*.15,12,11,ink)
        oval(x,207-(x-76)*.15,8,7,'#fff4ca')
      }
      path('M-1 220L99 207L82 218L0 230Z','#b3c8d5')
      path(suv?'M-1 245H116L126 301H-1Z':'M-1 241H86L132 302H-1Z',ink)
      for(let i=0;i<6;i++)path('M0 '+(250+i*9)+'H'+(86+i*6),null,3,'#405269')
      path('M125 244L182 236L176 293L152 294Z',ink,2)
      oval(161,272,12,12,'#8095ab');oval(161,272,8,8,'#fff9ce')
      path('M0 310L191 303L183 313L0 319Z',ink)
      g.restore()
    }
    oval(0,216,19,15,'#cdd4dd');oval(0,216,14,11,ink)
    path('M-46 240H46V282H-46Z',taxi?'#ffbb18':'#e8e7d7',3)
    g.textAlign='center';g.fillStyle=ink;g.font='bold 20px "Noto Sans Thai"'
    g.fillText(taxi?'ทศ 4837':'กท 205',0,264)
    g.font='bold 10px "Noto Sans Thai"';g.fillText('กรุงเทพมหานคร',0,277)
    if(taxi){
      path('M-86 37L-71 12H71L86 37Z','#fff4dc',4)
      g.fillStyle='#b72a30';g.font='italic bold 18px sans-serif';g.fillText('TAXI-METER',0,31)
    }
    return {image:canvas,bounds:[84,taxi?20:68,996,686]}
  }
  function wheel(x,y,r){
    g.save();g.translate(x,y);g.scale(r*.51,r)
    oval(-.36,0,1.42,1.02,'#111625')
    oval(0,0,1,1,'#2a3342');oval(0,0,.79,.81,'#bbc5ce');oval(0,0,.69,.72,ink)
    for(let i=0;i<10;i++){
      g.rotate(Math.PI/5)
      path('M-.12 0L-.1 -.74L.09 -.74L.05 -.2Z',i%2?'#8393a2':'#e7eff0')
    }
    oval(0,0,.22,.22,'#536276');oval(0,0,.12,.12,ink);g.restore()
  }
  oval(74,288,44,44,ink)
  wheel(490,247,50);wheel(365,285,58)
  if(suv)g.transform(1,0,0,1.055,0,-13)
  const body='M15 298L22 222Q25 181 110 135Q180 39 232 38Q343 25 400 47Q433 57 481 107L514 134Q527 157 523 263L514 269Q520 188 489 192Q461 195 458 278L399 304Q403 214 363 218Q322 220 319 313Q157 331 15 308Z'
  path(body,grad(140,322,paint,paint,'#152e42'),4)
  g.save();g.clip(new Path2D(body))
  path('M0 0H540V119L346 185Q172 229 0 188Z',grad(37,207,'#ffedbc',top,top,'#fff2bf',top))
  path('M14 209L156 164L104 140L315 145L226 161L330 154L177 198Z','#fff9df55')
  path('M320 311L348 184L524 116V255L400 298Z','#08183738')
  path('M328 206L519 133L401 193L391 225L366 206Z','#e0ffec54')
  path('M395 282L466 246L458 266L399 297Z','#061d3488')
  path('M22 232L310 233L326 219L309 242L38 239Z','#fff9d854')
  path('M395 149L404 286L458 261L469 167L459 119M437 135L446 266',null,1.6)
  for(const [x,y] of [[418,161],[456,147]]){
    path('M'+x+' '+y+'l15 -5v5l-15 5Z','#dae6e0',1.5)
  }
  g.restore()
  const glass=grad(49,141,'#1c314b','#6482a0','#182c40')
  path('M112 134Q187 43 234 49Q339 42 378 60L356 137Q223 130 112 134Z',glass,5)
  path('M131 128L190 73L200 74L183 111L231 52H262L207 130ZM263 128L316 54L338 56L284 130Z','#ffdbad66')
  path('M147 129L172 99L179 101L183 86L196 84L194 118L235 112L244 88L270 90L266 125L324 105L345 123L353 136Z','#13203999')
  path('M377 136L392 66Q411 55 469 112Z',glass,4)
  path('M413 69L426 123M118 134L358 137',null,5)
  path('M379 137Q396 94 432 122Q446 140 386 143Z',top,3)
  path('M392 122Q411 111 429 126L391 128Z','#fffddeaa')
  path('M109 131Q86 129 106 117L123 118Z',top,3)
  path('M43 187Q158 228 342 171L319 216L173 238L49 218Z',ink,2)
  path('M43 193L154 219L284 200L163 233Z','#c7d9e1')
  for(const d of ['M43 188L84 201L96 218L41 208Z','M226 214L249 198L340 173L319 204Z']){
    path(d,grad(181,218,'#f5ffff','#567190','#fffac8'),3)
  }
  for(const [x,y] of [[56,201],[75,207],[275,201],[307,193]]){
    oval(x,y,10,8,ink);oval(x,y,7,6,'#fbf8dc')
  }
  if(id==='red'||id==='blue'){
    path('M83 207Q166 234 249 206L218 263L157 280L111 266Z',ink,3,'#bccbd2')
    for(let x=115;x<220;x+=11)path('M'+x+' 223v26',null,3,'#405269')
  }
  if(suv){
    path('M39 192L151 215L330 183L315 200L151 226L46 207Z','#eaffff',4)
  }
  oval(161,222,16,13,'#c7ced2');oval(161,222,11,8,ink)
  path(suv?'M68 251H250L268 303H56Z':'M96 252H232L270 307H66Z',ink,3)
  for(let i=0;i<5;i++)path('M'+(92-i*4)+' '+(261+i*9)+'h'+(142+i*9),null,2,'#425161')
  for(const x of [47,286]){
    path('M'+(x-19)+' 248l35 5 -1 39 -31 1Z',ink)
    oval(x,278,10,10,'#76899b');oval(x,278,6,6,'#fff7d2')
  }
  path('M17 302Q163 322 318 306L315 316Q158 333 17 310Z',ink)
  if(taxi){
    path('M222 43L242 16Q297 10 377 17L393 43Z','#fff4dc',4)
    g.fillStyle='#c42c2f';g.font='italic bold 19px sans-serif';g.fillText('TAXI-METER',248,35)
    g.save();g.transform(.66,-.26,.05,1,409,207)
    g.fillStyle='white';g.font='bold 15px "Noto Sans Thai"'
    g.fillText('แท็กซี่บุคคล',0,0,70);g.fillText('ทศ 4837',6,20,60);g.restore()
  }
  path('M108 243H190V284H108Z',taxi?'#ffbb18':'#e8e7d7',3)
  g.fillStyle=ink;g.font='bold 18px "Noto Sans Thai"';g.fillText(taxi?'ทศ 4837':'กท 205',115,265)
  g.font='bold 9px "Noto Sans Thai"';g.fillText('กรุงเทพมหานคร',117,277)
  return {image:canvas,bounds:[30,taxi?26:suv?42:64,1050,686]}
}
