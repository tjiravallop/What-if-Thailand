"""Isolated layout, blocking and SFX tests for the ten R1 test items."""
from pathlib import Path
import sys,json,math,wave,io,base64
from html import escape
import numpy as np
from playwright.sync_api import sync_playwright
D=Path(__file__).resolve().parent
out=Path(sys.argv[1])
out.mkdir(parents=True,exist_ok=True)
plans={i:json.loads(next((D/f'{i:02}').glob('*json')).read_text())['shots'] for i in range(1,6)}
def get(n,i):return plans[n][i-1]
def event(n,i,key):return next(f for f,k in get(n,i)['syncEvents'] if k==key)
# Direction in top view: wall-side road and canal share a scale, west is negative.
temple,market,pier=-1,0,1
assert temple<market<pier
assert get(1,39)['f1']<get(1,40)['f0'] and 'ดับเครื่อง' in get(1,39)['visual']
assert get(1,40)['frames']>=72 and 'ตัดข้าม' in get(1,40)['visual']
assert 'นอกเฟรม' in get(3,27)['visual'] and 'ราง' in get(3,10)['visual']
assert 'เสาคั่น' in get(4,20)['visual'] and 'เสาคั่น' in get(4,21)['camera']
assert 'ครึ่งเดียว' in get(5,1)['visual'] and 'ครึ่งเดียว' in get(5,26)['visual']
assert get(5,41)['voiceWindow'][1]<event(5,41,'cutBlack')
soft=event(2,22,'seatSoft')
assert soft>get(2,22)['voiceWindow'][1]
assert event(2,35,'seatSnap')==event(2,35,'cutBlack')
assert get(3,7)['sfx']==get(3,37)['sfx'] and not get(3,18)['spokenText']
# Temporary original sound effects, no voice or music.
rate=24000
rng=np.random.default_rng(77)
def transient(seconds,decay,peak,smooth):
    x=rng.normal(size=round(seconds*rate))
    x=np.convolve(x,np.ones(smooth),'same')*np.exp(-np.arange(len(x))/(rate*decay))
    return x*peak/max(abs(x))
snap=transient(.32,.042,.45,11)
quiet=transient(.30,.06,.085,52)
scrape=transient(.47,.27,.26,22)
chair=np.r_[scrape,np.zeros(3000),snap*.55]
def pcm(x):return (np.clip(x,-1,1)*32767).astype('<i2').tobytes()
def player(x):
    buf=io.BytesIO()
    with wave.open(buf,'wb') as wav:
        wav.setparams((1,2,rate,0,'NONE','NONE'))
        wav.writeframes(pcm(x))
    return '<audio controls preload="none" src="data:audio/wav;base64,'+base64.b64encode(buf.getvalue()).decode()+'"></audio>'
gap=np.zeros(rate)
db=20*math.log10(max(abs(snap))/max(abs(quiet)))
assert db>12
html="""<!doctype html><html lang=th><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1">
<title>Z05 V2 • แบบทดลอง</title><style>body{font:17px/1.55 'Noto Sans Thai',sans-serif;background:#edf2f3;color:#112d40;margin:auto;padding:14px;max-width:640px}
article{background:white;border-radius:12px;padding:18px;margin:12px 0}h2{font-size:20px}small{color:#42627a}audio{max-width:100%}
.map{background:#20394b;color:white;padding:12px;text-align:center;border-radius:8px;line-height:2.2}
.grid{display:grid;grid-template-columns:1fr 1fr;gap:8px}.grid div{background:#eee;border:2px solid #555;text-align:center;padding:10px}
svg{width:100%}.card{box-sizing:border-box;width:540px;height:960px;background:#132b39;color:white;padding:100px 48px 120px;position:relative;font-size:28px}
.card strong{display:block;background:#faf6ed;color:#16384c;padding:28px;border-radius:18px;margin-top:110px}
.card em{position:absolute;bottom:142px;left:48px;right:48px;font-size:24px;text-align:center}
.frame{width:100%;max-width:540px;overflow:hidden;margin:auto auto 18px}.card{transform-origin:top left}</style>
<h1>Z05 V2 • 10 จุดทดลอง</h1>ใช้ผังแทนฉากและเสียงสังเคราะห์ชั่วคราวสำหรับเทียบ ยังไม่มีเสียง Charon หรือภาพเรนเดอร์จริง"""
def box(item,title,body):
    return f'<article><small>R1 • {item}</small><h2>{title}</h2>{body}</article>'
html+=box('03 / 21','01 • ทันกันที่ท่าทราย','''<div class=map>ถนน　 ฝูง → → รถแห่ ■<br>ท่าวัด　 ← ตลาด → ท่าทราย<br>คลอง　 เรือกลับ → → ●</div>ย้อน S39 ให้เห็นเรือถึงท่าก่อนเสียงดับ S40 กลับปัจจุบัน เฟรมท้องถิ่น 0–17 มือดึงบาน • 18–41 ตัดข้ามไปมือป้ารับแขน • 42–77 เห็นรถคั่นฝูงกับเรือ''')
html+=box('08 / 24','02 • เบาะเปล่าเทียบกับเบาะรองผ้า',player(np.r_[snap,gap,quiet])+f'<p>ยอดเสียงตัวอย่างต่างกัน {db:.1f} dB • หน้าต่างพากย์จบ F{soft-1} ฟุ่บเริ่ม F{soft} เล่นหางข้ามคัตได้ ทดสอบอีกครั้งกับคำว่า “ดู” จริง</p>')
html+=box('11','03 • จานเดิมเมื่อไม่มีสี','''<svg viewBox="0 0 320 170"><defs><g id="both"><circle cx="95" cy="40" r="34" fill="#eee" stroke="#444" stroke-width="3"/><circle cx="225" cy="40" r="34" fill="#eee" stroke="#444" stroke-width="3"/><circle cx="95" cy="40" r="4"/><circle cx="219" cy="40" r="4"/><circle cx="231" cy="40" r="4"/></g></defs><use href="#both"/><use href="#both" y="88"/><path stroke="#222" stroke-width="4" d="M80 17v10m10 -12v10m10 -10v10m110 -8v10m10 -12v10m10 -10v10"/><path d="M82 115Q84 99 108 103Q98 118 82 115M212 115Q214 99 238 103Q228 118 212 115"/></svg>บน • ขีดของลูก　ล่าง • ใบไม้ของแม่　จุดบนฝาบอกวัน จานเช้าที่สามอยู่นอกตู้ทั้งสองใบ''')
html+=box('12','03 • เก้าอี้ลูกและอาสา',player(np.r_[chair,gap,gap,chair])+'<p>S07 และ S37 ใช้เสียงเดียวกัน คั่นเงียบแทนเก้าอี้ว่าง S18 ย่อเวลาเพื่อฟังเทียบ</p>')
html+=box('26','03 • รางแยกโถง','<div class=grid><div>โถง • มือผู้เฝ้า</div><div>ครัว • แม่และอาสา</div></div>ปูแนวราง S10 ปิดกั้น S27 เห็นหน้าอาสาคนเดียว')
html+=box('28','04 • ช่องกระจก','<div class=grid><div>รับตัว • พี่หมึก</div><div>ปิงปอง • ฝูง</div></div>ไฟเคลื่อนข้ามเสาคั่นกลางจากซ้ายไปขวา เสื้อม่วงอยู่ฝั่งรับตัวเท่านั้น')
html+=box('20','05 • กลอนฝั่งนนท์','''<svg viewBox="0 0 340 135"><rect x="220" y="5" width="90" height="120" fill="#ccdae1"/><path stroke="#273f51" stroke-width="18" d="M60 32H285 M25 97H250"/><path stroke="#ab3520" stroke-width="18" d="M202 97H220"/><rect x="220" y="5" width="28" height="120" fill="#607582"/></svg>บน S07 ลงสุด • ล่าง S01/26/35/41 เห็นแถบแดงครึ่งเดียว ปลายยังคา ไม่มีเสียงปลดบนดำ''')
html+=box('16','04 • ทดสอบข้อความจอ 540 × 960','ตัวอย่างขนาดตัวอักษรและพื้นที่ซับ ตรวจการอ่านตามเวลาจริงอีกครั้งเมื่อมีภาพ')
for i,text in [(23,'เจอพี่หมึกที่คลับครับ'),(24,'ไหนว่าไม่มีไงครับ'),(26,'ในเขตบ้านพักอาศัย ยังไม่พบผู้ติดเชื้อค่ะ'),(30,'ขอใช้บ้านที่ไม่มีคนอยู่ เป็นส่วนกลางชั่วคราว'),(33,'เจ้าของบ้าน 1 • ผู้พักอาศัย 0'),(35,'ส่งคำขอแล้ว • รออนุมัติ 3–5 วันทำการ')]:
    s=get(4,i)
    assert text in s['visual']
    html+=f'<div class=frame><div class=card>04 • S{i}　{ s["frames"]/24:g} วิ รวมช็อต<strong>{escape(text)}</strong><em>{escape(s["spokenText"])}</em></div></div>'
html+='''<script>function fit(){for(let el of document.querySelectorAll(".frame")){let z=el.clientWidth/540;el.style.height=960*z+"px";el.firstChild.style.transform="scale("+z+")"}}fit();window.onresize=fit</script></html>'''
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
    p=b.new_page()
    p.set_content(html)
    p.evaluate('document.fonts.ready')
    for width in [568,390]:
        p.set_viewport_size({'width':width,'height':960})
        p.evaluate('fit()')
        assert p.evaluate('''document.documentElement.scrollWidth<=innerWidth && [...document.querySelectorAll(".card")].every(c=>c.scrollWidth<=540 && c.firstElementChild.getBoundingClientRect().bottom<c.lastElementChild.getBoundingClientRect().top)''')
    b.close()
(out/'Z05_PROOF_V2.html').write_text(html)
print('layout + timing + scratch SFX checks passed')
