from render import O,rows,sync_playwright,shutil,base64,Image
import io,json
from html import escape
times=json.loads((O/'timing.json').read_text())
def tc(f):return '%02d:%02d:%02d'%(f//1440,f//24%60,f%24)
def picture(i,k):
 b=io.BytesIO()
 Image.open(O/f'{i}-{k}.jpg').resize((432,768),Image.Resampling.LANCZOS).save(b,'JPEG',quality=87)
 return '<img src="data:image/jpeg;base64,'+base64.b64encode(b.getvalue()).decode()+'">'
html='''<html lang=th><meta charset=utf-8><title>EP001 • G2 Storyboard</title>
<style>@page{size:900px 1200px;margin:0}body{font:20px "Noto Sans Thai",sans-serif;margin:0;color:#132a3e}
section:last-child{break-after:auto}section{box-sizing:border-box;break-after:page;height:1193px;padding:37px}
header{color:#117068;font:bold 17px sans-serif;letter-spacing:2px}h1{margin:8px 0 18px}
article{display:flex;gap:18px;padding:26px 0;border-top:3px solid #92b7be;height:424px}
img{width:209px;height:372px;border-radius:10px}div{flex:1}strong{color:#116758}
p{margin:12px 0}aside{color:#59687b;font-size:17px}
footer{border-top:1px solid #91b9bd;padding-top:14px;font-size:17px}
</style>'''
for i,(r,t) in enumerate(zip(rows,times)):
 if i%2==0:html+=f'<section><header>WHAT IF THAILAND &nbsp; / &nbsp; EP001 &nbsp; • &nbsp; G2 &nbsp; / &nbsp; {1+i//2:02} OF 19</header><h1>ขบวนที่พาเชื้อไปด้วย</h1>'
 html+='<article>'+picture(i,0)+picture(i,1)+'<div><strong>'+r['shot_id'][10:]+' · '+r['bg_plan']+'</strong><aside>'+tc(t['start'])+' – '+tc(t['end'])+' &nbsp; / &nbsp; 24 fps</aside><p>'+escape(r['visual'])+'</p><b>'+escape((r['speaker']+'  '+r['cc_draft']).strip() or 'เว้นเสียงพูด')+'</b><p><aside>'+escape(r['sound'])+'</aside></p></div></article>'
 if i%2:html+='<footer>ภาพหลัก F3 สำหรับตรวจจังหวะ · ข้อความกำกับเป็นเป้าหมายการแสดงสำหรับ G4–G5<br>เวลา นาที : วินาที : เฟรม &nbsp; • &nbsp; ภาพร่าง ฉากและเสียงชั่วคราว &nbsp; • &nbsp; v1.4</footer></section>'
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path=shutil.which('chromium'))
 p=b.new_page()
 p.set_content(html)
 p.evaluate('document.fonts.ready')
 print('Overflow',p.evaluate('Array.from(document.querySelectorAll("article div")).filter(a=>a.scrollHeight>a.clientHeight).length'))
 p.pdf(path=str(O/'EP001_G2.pdf'),prefer_css_page_size=True,print_background=True)
 b.close()
