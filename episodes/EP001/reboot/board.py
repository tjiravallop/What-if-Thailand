"""Contact board for owner review. Notes describe direction for the next pass."""
from pathlib import Path
from cuts import LIVE
import sys, csv, os, shutil, base64, html
from playwright.sync_api import sync_playwright

script, folder=map(Path,sys.argv[1:])
rows=list(csv.DictReader((script/'EP001-shots.csv').open(encoding='utf-8-sig')))
gaps={r['cue'] for r in csv.DictReader((folder/'voice-audit.csv').open(encoding='utf-8-sig')) if r['source']=='VM'}
chapters=['วันที่รถไม่ติด','กลับบ้านช้าไปนิด','เมื่อคนหันมองพร้อมกัน','ประตูเดียว สองฝั่ง','มันไม่ได้มีแค่คลิป']
direction="""กล้องระดับผู้โดยสาร ดันเข้าให้เห็นแรงดึง ซ่อนจุดกัดที่แขนซ้ายหลังท่อนแขน
เลื่อนข้ามแนวเสา เผยอโศกที่ไม่มีคน คำว่า “ถ้าเกิดว่า…” เข้าที่วินาที 3
ถอยช้าขณะเงาคนเดินลากเท้าข้ามเลน ทิ้งปลายคำถามให้เสียงถนนตอบ
ค้างกลางถนน ปล่อยให้ไฟเขียวหมดรอบโดยไม่มีรถขยับ
ตัดใกล้ช่องม่าน ป้าจิ๋มแอบมองก่อนปิดม่านลงตรงคำว่า “บ้าน”
ทาบมุม Q04 แต่รถแน่นทุกเลน ใช้แตรนำคัตสี่เฟรม
จับวินค้างกลางช่องรถ ให้แตรรับมุกตรงคำว่า “ติด”
ต้นสะพายกระเป๋าแดง ก่อนออกประตูให้สายตาไปถึงลูกบิดก่อนมือ
ล็อกจอไว้ ให้ไฟล์แก้รอบที่สิบสองเด้งช้ากว่ารอบอื่นครึ่งจังหวะ
ตัดกลับหน้า ทิ้งช่วงหลัง “กี่ชั่วโมง” ให้คนดูอ่านอารมณ์ทัน
ตามหัวขบวนบนรางยกระดับที่อโศก ตัดเข้าในตู้เมื่อรถเข้ามาเต็มกรอบ
มองย้อนจากในตู้ เพิ่มคนหน้ากล้องให้ทางออกค่อย ๆ หาย
เบียดเฟรมเข้าหาต้น ปล่อยสีหน้าเล่ามุกปลากระป๋อง
ชะลอที่คนเซผิดจังหวะ ลดเสียงล้อให้ได้ยินห่วงกระทบ
ตัดใกล้สายตาที่ไม่โฟกัส ปล่อยคนในรถเดาไปก่อน
ส้มก้าวเข้าไปเองเพียงคนเดียว ตัดเสียงพูดก่อนถึงตัว
ย้อนฮุกจากอีกด้าน ให้เห็นแรงสะบัดแทนแผล
เปลี่ยนจุดสนใจเป็นเทา ติดตามมือขวาที่ยื่นเข้ามาดึง
ตัดเข้าซอมบี้ครึ่งตัว ผู้บรรยายพูดเรียบโดยไม่ขยี้เสียง
บังมือขวาของเทาด้วยแขนเสื้อ ให้คนดูเห็นตอนชักมือกลับ
บัตรเหลืองแกว่งหลังฟ้าถอยไม่ทัน ย้ำต้นแขนขวา
แผนผังตู้ แดงคุมทางออก เหลือช่องว่างเดียวที่หัวตู้
ย้อนจากท้ายขบวน คนไกลรู้ตัวช้ากว่าคนใกล้
กล้องนิ่ง มองตรง ต้นวิ่งจากลึกเข้าหาเลนส์
ตัดรับด้านหลัง 180° ตัวเล็กลงตลอด 7.6 ม. ติ๊ดหลัง “พ่อ”
ขึ้นป้ายสถานี ประกาศสุภาพสวนกับเสียงฝีเท้า
มองข้ามไหล่คนรอขึ้นรถ ให้ชานชาลาเงียบผิดกับในตู้
ย้อนฝั่งคนรอออก สบสายตาก่อนเสียงปลดล็อก
เปิดบานประตูจนสุดก่อนสองคนแรกเดินลงมา เว้นทางให้คนรอขึ้น
ตัดใกล้เจ้าหน้าที่ นกหวีดเบรกจังหวะฝูงชน
เปิดกว้างให้คนดูหายใจ คนถอยออกจากผู้บาดเจ็บ
ล็อกสามคน เทามือขวา ส้มท่อนแขนซ้าย ฟ้าต้นแขนขวา
ส้มปลอบปลายสาย มือขวาถือโทรศัพท์ เทาถอยไปทางถนน
จอมือถือเต็มเฟรม ให้คนดูเห็นกลุ่มแรกที่ได้รับคลิป
คงตำแหน่งมือถือ เปลี่ยนห้องแชตด้วยเสียงแจ้งเตือน
ดันใกล้แว่นป้าจิ๋ม อ่านชื่อหน้าที่เหมือนประกาศรางวัล
เปิดห้องกว้าง ข้อความขึ้นรอบขอบเฟรม เว้นหน้าป้าไว้
ตัดจากกดส่งมาที่มือขวาพันผ้าบนขอบรถ ห้ามเห็นหน้า
ถอยเห็นแท็กซี่ ปล่อยความเงียบก่อนเสียงปิดประตู
ตัดดำหนึ่งวินาที อย่าเฉลยผู้โดยสารก่อน EP002""".splitlines()
assert len(rows)==len(direction)==40
css="""
@page{size:1440px 1890px;margin:0}
*{box-sizing:border-box}body{margin:0;font:21px "Noto Sans Thai",sans-serif;color:#fff1d6;background:#102132}
section{padding:44px 52px;width:1440px;height:1890px;break-after:page}
header,footer,.bar{display:flex;align-items:center;justify-content:space-between}
header{border-top:4px solid #ffb452;padding-top:19px;margin-bottom:24px}
h1{font-size:49px;line-height:1.23;margin:8px 0 0}
b{color:#ffba55}small{font:700 18px sans-serif;letter-spacing:2px;color:#73d5c3}
.grid{display:grid;grid-template-columns:repeat(4,1fr);gap:23px 19px}
article{background:#1b3547;min-height:800px;border-radius:8px;overflow:hidden}
img{width:100%;display:block}.bar{font-size:19px;padding:11px 14px 0}
p{padding:0 14px;font-weight:bold;font-size:22px;line-height:1.32;margin:9px 0}
aside{padding:0 14px 13px;color:#c3d5df;font-size:19px;line-height:1.35}
footer{font-size:19px;color:#a6c2cc;margin-top:18px}
"""
def card(index):
    r=rows[index]
    cue=r['cue']
    image=base64.b64encode((folder/(cue+'.jpg')).read_bytes()).decode()
    seconds=int(r['start'])//24
    status='รอเสียง' if cue in gaps else 'โมชั่น' if index+1 in LIVE else 'บอร์ด'
    return f"""<article><img src="data:image/jpeg;base64,{image}"><div class="bar">
    <b>{cue}　{seconds//60:02}:{seconds%60:02}</b><span>{status}</span></div>
    <p>{html.escape(r['text'].replace('/',' '))}</p><aside>{direction[index]}</aside></article>"""
pages=[]
for i,title in enumerate(chapters):
    pages.append(f"""<section><header><div><small>WHAT IF THAILAND　/　EP 001　　+　　2.5D</small>
    <h1>{title}</h1></div><b>G1　/　ผ่านภาพ · รอเรื่อง เสียง บท　　 {i+1:02}　—　05</b></header>
    <div class="grid">{''.join(card(j) for j in range(i*8,i*8+8))}</div>
    <footer><span>ภาพทดสอบกลางคิว　•　ข้อความใต้บทเป็นแนวกำกับขั้นถัดไป</span>
    <span>เหตุการณ์สมมติ　　 24 FPS　 /　 02:28</span></footer></section>""")
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path=os.getenv('CHROME') or shutil.which('chromium'))
    page=b.new_page(viewport={'width':1440,'height':1890})
    page.set_content('<html lang="th"><style>'+css+'</style>'+''.join(pages)+'</html>')
    page.evaluate('document.fonts.ready')
    assert page.evaluate('Array.from(document.querySelectorAll("footer")).every(el=>el.offsetTop+el.offsetHeight < 1890*(1+[...document.querySelectorAll("footer")].indexOf(el)))')
    page.pdf(path=folder/'EP001-Reboot-board.pdf',print_background=True,prefer_css_page_size=True)
    for i,el in enumerate(page.locator('section').all()):
        el.screenshot(path=folder/f'board-{i+1}.jpg',quality=91)
    b.close()
