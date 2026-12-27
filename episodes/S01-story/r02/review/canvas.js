// Illustrative timings only. Both channels of EP011 use the same source frame offset.
const $ = id => document.getElementById(id);
const g = document.querySelector('canvas').getContext('2d');
const {smoothstep, drawCalloutCard} = F3CameraScale;
const imgs = {};
let raf;
function label(text, x, y, size=54, color='#fff') {
  g.fillStyle=color;
  g.font='bold '+size+'px "Noto Sans Thai",sans-serif';
  g.textAlign='center';
  g.fillText(text,x,y,840);
}
function card(text, y, pointer) {
  const c=drawCalloutCard(g,{x:100,y,w:760,h:150,pointer});
  label(text,c.x+c.w/2,c.y+95,52,'#132e39');
}
function draw() {
  const k=$('mode').value, f=+$('pos').value;
  $('read').textContent=f;
  g.fillStyle='#122e3a';
  g.fillRect(0,0,1080,1920);
  if (plates[k]) {
    const img=imgs[k];
    const z=1+smoothstep(Math.min(1,f/22))*(+$('zoom').value/100-1);
    // Center crop at 1x, pin the selected point under the camera during the push.
    const cx=800+Number($('pan').value);
    g.save();
    g.translate(540,680);
    g.scale(z,z);
    if(img.naturalWidth) g.drawImage(img,-cx,-680,1600,1920);
    g.restore();
    if($('safe').checked) {
      g.strokeStyle='#ffe181'; g.lineWidth=6; g.setLineDash([22,12]);
      g.strokeRect(60,260,840,1180); g.setLineDash([]);
      g.fillStyle='#122e3ac9'; g.fillRect(0,1490,1080,205);
      label('พื้นที่ซับอยู่นอกกล้อง',505,1600,48);
    }
    $('desc').textContent=k+' • '+z.toFixed(2)+'× · จุดสนใจ x '+cx+' · ดัน 22 เฟรม จากนั้นหยุด ลองปิดเส้นประเพื่อดูขอบภาพ';
  } else if(k==='loop') {
    const second=f>=1072, offset=f-(second?1072:832);
    label('EP011   /   REC',480,335,48,'#ffc45c');
    label(second?'02:25:20':'02:25:10',480,535,108);
    label('เวลาเริ่มเสียงล่าสุด',480,630,44);
    const x=n=>100+760*(n-832)/460;
    for(const start of [832,1072]) {
      g.fillStyle='#59c9b5'; g.fillRect(x(start),820,x(start+82)-x(start),75);
      g.fillStyle='#ffcb56'; g.fillRect(x(start+82),820,x(start+106)-x(start+82),75);
      label(start+'f',x(start)+40,780,40);
    }
    g.fillStyle='white';g.fillRect(x(f),797,6,130);
    const line=offset<82?'ประตูเปิดอยู่ครับ':offset<106?'[เสียงไอจากลำโพง]':second?'สิบวิเป๊ะ ไอยังตรงกันเลยครับ':f<1033?'แกบอกว่ารั้วล็อกอยู่พี่':'…';
    card(line,1110,[x(f),920]);
    $('desc').textContent=(second?'รอบสอง':'รอบแรก')+' • '+line+' • สีเขียวคือเสียงพูด สีเหลืองคือไอ เว้น 39 เฟรมก่อนเสียงรอบสอง';
  } else {
    const off=f>=18, corrected=f>=84;
    label('EP025   /   เทียบภาพ',480,345,52,'#ffcb56');
    for(const [y,text] of [[520,'มือถือบนขบวน   17:50'],[940,f<66?'กล้องรถ   17:42':corrected?'กล้องรถแก้แล้ว   17:54':'กล้องรถ   17:46']]) {
      label(text,480,y,63);
      for(let i=0;i<3;i++) {
        g.fillStyle=off?'#48636b':'#ffcb56';
        g.fillRect(235+i*174,y+50,140,95);
      }
    }
    const msg=corrected?'17:54 • หลังเปิดประตู 4 นาที':f>=66?'ภาพกระเป๋า 17:46 + 8 นาที':off?'ไฟดับพร้อมกัน • รถช้า 8 นาที':'มองไฟทั้งสองจอ';
    card(msg,1260,[480,1100]);
    $('desc').textContent=msg+' • ตัวอย่างย่อเพื่อทดสอบลำดับกราฟิก ยังไม่เฉลยคนถือกระเป๋า';
  }
}
function stop() { cancelAnimationFrame(raf); raf=0; $('play').textContent='เล่น'; }
function reset() {
  stop();
  const k=$('mode').value;
  $('camera').hidden=!plates[k];
  const pos=$('pos');
  pos.min=k==='loop'?832:0;
  pos.max=k==='loop'?1291:k==='sync'?143:71;
  pos.value=pos.min;
  draw();
}
$('play').onclick=()=>{
  if(raf) return stop();
  const p=$('pos');
  if(p.value===p.max) p.value=p.min;
  const start=performance.now(), first=+p.value;
  function tick(now) {
    p.value=first+Math.floor((now-start)*24/1000);
    draw();
    if(p.value===p.max) stop();
    else raf=requestAnimationFrame(tick);
  }
  $('play').textContent='พัก';
  raf=requestAnimationFrame(tick);
};
$('mode').onchange=reset;
$('again').onclick=reset;
for(const id of ['pan','zoom','safe','pos']) $(id).oninput=()=>{stop();draw();};
for (const k of Object.keys(plates)) {
  imgs[k]=new Image(); imgs[k].onload=draw; imgs[k].src=plates[k];
}
reset();
document.fonts.ready.then(draw);
