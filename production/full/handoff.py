"""Collect the proof, storyboard, review and source delta for an owner checkpoint."""
from production.lib.utils import find_chromium
from html import escape
from zipfile import ZipFile, ZIP_DEFLATED
from playwright.sync_api import sync_playwright
from production.lib.utils import THAI_FONT_PATH
from .bundle import encode
from .director import OUT, ROOT, HERE, read, rel


def contact(board):
    font=encode(THAI_FONT_PATH.read_bytes())
    cards=[]
    for b in board:
        sid=escape(b['id'])
        images=''.join('<img src="data:image/jpeg;base64,'+encode(
            (OUT/'frames'/f'{sid}_{f:03}.jpg').read_bytes())+'">' for f in (0,72,143))
        cards.append(f"""<article><header><b>{sid}</b> {escape(b['title'])}
        <small>{b['start']//24:02}–{b['end']//24:02} s　 /　{b['resolved']}　·　{b['camera']['kind']}</small></header>
        <div>{images}</div><footer>{escape(b['line'])}</footer></article>""")
    body="""<!doctype html><html lang=th><meta charset=utf-8>
    <style>@font-face{font-family:F3;src:url(data:font/ttf;base64,"""+font+""")}
    body{margin:0;padding:35px;background:#0f181d;color:#efefdf;font:26px F3}
    main{display:grid;grid-template-columns:1fr 1fr;gap:25px}
    h1{margin:0 0 25px;font-size:40px}small{float:right;color:#9fbdc2;font:20px monospace;margin-top:9px}
    article{background:#1c2a30;border-radius:12px;padding:16px}
    b{color:#ffc167;font:700 25px monospace;margin-right:13px}
    div{display:flex;gap:5px;margin:12px 0}img{width:calc((100% - 10px)/3)}
    footer{font-size:24px;color:#c9d8de}strong{color:#71d6ca}
    </style><h1><strong>P8 FULL</strong>　 /　 ตรวจการจัดฉาก　·　01
    <small>DRAFT　 /　 24 FPS　 /　 000　·　072　·　143</small></h1><main>"""+''.join(cards)+'</main>'
    with sync_playwright() as api:
        browser=api.chromium.launch(headless=True, executable_path=find_chromium(),args=['--disable-gpu'])
        page=browser.new_page(viewport={'width':1720,'height':900},offline=True)
        page.set_content(body,timeout=90000)
        page.evaluate('document.fonts.ready')
        page.screenshot(path=OUT/'P8_storyboard.jpg',full_page=True,quality=94)
        browser.close()


def report(board):
    checks=read(OUT/'checks.json')
    assets=read(OUT/'assets.json')
    proof=read(OUT/'proof.json')
    missing=[k for k,v in assets['backgrounds'].items() if v['status']=='MISSING']
    assert len(proof['samples'])==len(board)==8 and checks['draft'] and not checks['release']
    lines=['# P8 Full · Checkpoint 1 · '+board[0]['revision'].split('-')[0],
           '', 'ชุดทดลองการจัดฉากแยกจาก EP001 • 1080 × 1920 • 24 fps • 1,152 เฟรม • ไม่มีเสียง',
           '', '## บทบรรยายและช็อต', '',
           '| ช็อต / วินาที | บทบรรยาย | ฉาก / กล้อง | คิวเสียงในแผน | เฟรมในคลิปสั้น |',
           '|---|---|---|---|---|']
    for b,p in zip(board,proof['samples']):
        lines.append(f"| {b['id']} · {b['start']//24}–{b['end']//24} | {b['line']} | {b['resolved']} v{b['version']} / {b['camera']['kind']} | {b['sound']} | {p['first']}–{p['last']} |")
    lines+=['','## ความต่อเนื่อง', '',
            'ตรวจคู่ชุดและหัว ตำแหน่งโทรศัพท์ สภาพบาดเจ็บ สถานะติดเชื้อ ท่าตามประเภท และตัวละครในแม่แบบ P6 ที่ใช้แล้ว ชุดนี้ไม่มีเลือดหรือซอมบี้วิ่ง',
            '', '| ตัวละคร | ช็อต | ชุด / หัว | ของในมือ | สถานะ | เหตุผลที่เปลี่ยน |','|---|---|---|---|---|---|']
    for b in board:
        for n,r in b['states'].items():
            lines.append(f"| {n} | {b['id']} | {r['pair']} | {r.get('hand','empty')} | {r['infection']} · {r.get('injury','none')} | {b.get('change',{}).get(n,{}).get('reason','—')} |")
    lines+=['','## ขอบเขตที่ต้องดูด้วยตา','',
        '- S02 เดินสวนข้ามหน้าเครื่องแตะบัตร มีช่วงเข้าและออกนอกกรอบ',
        '- S03 มีตัวละครหลัก 3 คนและตัวประกอบ 18 คนเรียงซ้อนตามระยะ ตรวจว่ามองเห็นซอมบี้ชัดพอก่อนตัดเข้า S04 ภาพด้านข้าง',
        '- S05 ดูเสาบังขณะวิ่งที่เฟรม 25–27 แล้วตรวจ S06 ในตู้รถไฟที่กล้องตามด้านหลัง ช่วงขึ้นรถเว้นไว้ระหว่างสองช็อต',
        '- S07–S08 ใช้คนชุด 02 คนเดียวกัน เว้นจังหวะหยิบโทรศัพท์หลังลุก ตรวจมือขวาและสีหน้าหลังรับข้อความ',
        '- ระบบตรวจข้อมูลที่กำหนดในแผน การบังกัน ระยะข้ามคัต และทิศทางสายตายังให้คนตรวจจากภาพ',
        '', '## สินทรัพย์และข้อจำกัด', '',
        f"- ฉากที่ขาดในทะเบียน {', '.join(missing) or 'ไม่มีใน T01–T24'}",
        '- ภาพทดแทน '+(' / '.join(str(v) for v in checks['missing']) or 'ไม่มีในแผนนี้'),
        '- ฉากยังเป็น DRAFT_ONLY รอตรวจความถูกต้องของสถานที่ ช่วงเวลา และสิทธิ์ ระงับ release ทั้ง 8 ช็อต',
        '- ยังขาดเสียงไกด์ เพลง และเอฟเฟกต์สำหรับชุดทดลอง รอบต่อไปจึงจัดคิวเสียงและซับ SRT หลังรับผลตรวจ',
        '- ภาพในหน้ารีวิวใช้ WebP ย่อขนาดไฟล์ ต้นฉบับ P8 ใช้ PNG จึงอาจต่างกันเล็กน้อยที่ผิวภาพ',
        '', '## วิธีส่งผลตรวจ', '',
        'เปิด P8_Review.html ในเบราว์เซอร์ เลือกช็อต เลื่อนเฟรมแล้วแตะภาพเพื่อปักหมุด พิมพ์และบันทึกคอมเมนต์ เลือกผลตรวจ แล้วส่งออก JSON ก่อนปิดหน้า ส่งไฟล์นั้นกลับมาในแชต หรือตอบเป็นรหัสช็อตและเลขเฟรม',
        '', 'รอเจ้าของตรวจ Checkpoint 1 ยังไม่เริ่มรอบเสียง เรนเดอร์มาสเตอร์ หรือผลิต EP001']
    (OUT/'P8_report.md').write_text('\n'.join(lines)+'\n',encoding='utf8')


def package():
    board=read(OUT/'board.json')
    contact(board)
    report(board)
    with ZipFile(OUT/'P8_CP1.zip','w',ZIP_DEFLATED,compresslevel=4) as z:
        for name in ('P8_Review.html','P8_motion.mp4','P8_storyboard.jpg','P8_report.md','review.png'):
            z.write(OUT/name,name)
        for path in sorted((OUT/'frames').glob('S*.jpg')):
            z.write(path,'frames/'+path.name)
        for path in sorted(OUT.glob('*.json')):
            z.write(path,'data/'+path.name)
        for path in [*sorted(HERE.glob('*.*')),ROOT/'production/producers/f3_rig.py',
                     ROOT/'production/lib/cache.py',THAI_FONT_PATH.parent/'Noto_font_license.txt']:
            if path.is_file():
                z.write(path,'source/'+rel(path))


if __name__=='__main__':
    package()
