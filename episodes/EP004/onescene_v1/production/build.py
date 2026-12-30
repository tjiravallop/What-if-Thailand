"""Offline EP004 review. Read the frozen story and local profiles only."""
import csv
import hashlib
import json
import re
import sys
from pathlib import Path

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[3]
sys.path.insert(0,str(ROOT/'.agents/skills/wit-production/scripts'))
import tts

SRC = OUT.parent/'EP004_STORY_V3_PROPOSAL.md'
RAW = SRC.read_bytes()
assert hashlib.sha256(RAW).hexdigest() == 'f5a05a00a61e55c41ca7b38b36b787091b3547580d9846ac90d0e9b48f4e80d8'
SERIES=dict(voiceSeries='what_if_thailand',fps=24,width=1080,height=1920)
PROFILES=tts.load_profiles()
with (ROOT/'episodes/S01-story/r02/cast.csv').open(encoding='utf-8-sig') as f:
    CAST={r['actor']:r['pair'] for r in csv.DictReader(f)
          if r['episode']=='EP004' or (r['episode']=='EP005' and r['actor']=='LAUN')}
REASONS={'RUN':'ยืนยันเสียงผู้โดยสาร EP003 S46','BAG':'รอเสียงหญิงรองเท้าดาว แยกจาก MATE',
         'FIX':'ยืนยันเสียงช่างก่อนใส่ฟิลเตอร์โทรศัพท์','LAUN':'ยืนยันเสียงป้าซักรีดร่วมกับ EP005'}
MOOD={'B':'conversational','C':'suspense','D':'deadpan'}
FILES={k:f'creative/environments/handoff/{k}/scene.json' for k in ('T19','T34')}
FILES['CARD']='episodes/EP002/art/overlays/ep003_endcard.html'
REQUESTS={line.split('|')[0]:line.split('|')[1] for line in (ROOT/'episodes/S01-story/r02/review/assets.txt').read_text(encoding='utf-8-sig').splitlines() if re.match('^(N0[3456]|P01)[|]',line)}
ANCHORS={1:'F0 ภาพขยับ • บน F3/13',2:'ล่าง F43/53 • งดฝนถึง F71',
         3:'F72 ฝนและ WHAT IF THAILAND ถึง F239',4:'ชื่อช่องจบ F239',
         8:'กุญแจมือขวา',16:'กล้องจำลอง 22:30 ถึง S21 • ติดป้ายเหตุการณ์สมมติ',
         19:'ย้อน 12f ในจอเท่านั้น',21:'ตัดตรงมือปิดฝา',24:'บน F1588/1598/1608 • ล่าง F1634/1644/1654',
         27:'รอท้ายพ้นเส้น',29:'จอดและดับเครื่องก่อนลง',33:'F2304–2315 เงียบ • เริ่ม F2316',
         36:'ผังเหตุการณ์สมมติ • อ้อมสองกิโล',38:'โทรออกสามเวลา • รอสายเดียว • เหตุการณ์สมมติ',
         39:'23:20 หอ A 501 • ล็อกมุมป้า',41:'ติ๊งสองเท่านั้น',43:'งดติ๊งสามและภาพในตู้',44:'F3144–3191 เงียบ 48f'}
EVENTS={1:[(0,'disclaimer'),(3,'knockAbove'),(13,'knockAbove')],
        2:[(43,'knockBelow'),(53,'knockBelow')],3:[(72,'rainReturn'),(72,'titleIn')],
        4:[(239,'titleLastFrame')],24:[(f,'knockAbove') for f in (1588,1598,1608)]+
        [(f,'knockBelow') for f in (1634,1644,1654)],33:[(2304,'silence'),(2316,'bagLine')],
        44:[(3144,'silence')]}
JOIN={5}  # One narrator take for the sentence spanning S05 and S06.

def stamp(f):
    return f'{f//1440:02}:{f//24%60:02}+{f%24:02}'

def parse():
    with (OUT/'direction.tsv').open(encoding='utf8') as f:
        guide=list(csv.DictReader(f,delimiter='\t'))
    shots=[]
    scenes=re.split(r'^## \d\d:\d\d\+\d\d · (.+)$',RAW.decode(),flags=re.M)
    for scene,block in zip(scenes[1::2],scenes[2::2],strict=True):
        for part in re.split('^### ',block,flags=re.M)[1:]:
            sid,tc,dot,frames=part.splitlines()[0].split()
            n=len(shots)+1
            g=guide[n-1]
            assert sid==g['shot']==f'S{n:02}' and dot=='·'
            a,b=map(int,frames.removeprefix('F').split('–'))
            assert a==(shots[-1]['f1']+1 if shots else 0)
            assert tc==stamp(a)+'–'+stamp(b+1)
            d=dict(re.findall(r'^\*\*(.*?)\*\*　(.+)$',part,re.M))
            original=d['บทพูด']
            role,_,words=original.partition('　')
            revised=words if g['revision']=='=' else g['revision']
            assert bool(words)==bool(revised)==(role!='—')
            cast={k:CAST[k] for k in g['cast'].split() if k!='—'}
            assert role in MOOD or role in cast or role=='—'
            keys=g['environment'].split()
            assert all(k in FILES or k in REQUESTS for k in keys)
            files=[FILES[k] for k in keys if k in FILES]
            assert all((ROOT/p).is_file() for p in files)
            needs=[REQUESTS[k] for k in keys if k in REQUESTS]
            lead,tail=int(g['lead']),int(g['tail'])
            assert 0<=lead and 0<=tail and lead+tail<=b-a
            acting=d['ภาพและการแสดง']
            shots.append(dict(id=sid,scene=scene,visual=acting,tc=tc,f0=a,f1=b,frames=b-a+1,
                sourceLine=original,old=words,new=revised,role=role,roles=[role] if words else [],lead=lead,tail=tail,
                camera=g['camera'],acting=acting,sfx=d['เสียงและจุดตัด'],direction=g['delivery'],
                anchor=ANCHORS.get(n,''),environment=g['environment'],assetNeeds=g['assetNeeds'],cast=cast,
                candidateFiles=files,requestedAssets=needs,renderReady=False))
    assert len(guide)==len(shots)==44 and b==3191
    return shots

def speaker(role):
    return 'ผู้เล่า '+role if role in MOOD else role

def build(rows,revision):
    ver='V3.1' if revision else 'V3'
    shots=[]; takes=[]
    for n,r in enumerate(rows,1):
        s=r.copy()
        old,new=s.pop('old'),s.pop('new')
        text=new if revision else old
        role=s['role']
        voice='Charon' if role in MOOD else None
        s.update(spokenText=text,speaker=speaker(role),voice=voice,
                 status='HOLD • ฉากและมิกซ์' if not text else ('HOLD • ฉากและ WAV' if voice else 'HOLD • รอเสียงและฉาก'),
                 timingNote='ตรวจเวลาจริงและช่องพัก' if n in (3,4,6,14,15,16,23,25,31,37,39,43) else '')
        start,end=s['f0']+s['lead'],s['f1']-s['tail']
        s['voiceWindow']=[start,end] if text else None
        s['voiceBudgetFrames']=end-start+1 if text else 0
        pauses=[]
        if s['lead']:pauses.append(f"ต้น {s['lead']}f")
        if '…' in text:pauses.append('พักตาม …')
        if s['tail']:pauses.append(f"ท้าย {s['tail']}f")
        s['pause']=' • '.join(pauses) or ('ต่อเนื่อง' if text else f"งดพูด {s['frames']}f")
        s['syncEvents']=EVENTS.get(n,[])
        s['segments']=[dict(role=role,text=text,firstFrame=start,lastFrame=end)] if text else []
        shots.append(s)
    i=0
    while i<len(shots):
        group=shots[i:i+(2 if i+1 in JOIN else 1)]
        head,last=group[0],group[-1]
        role=head['role']
        line=' '.join(s['spokenText'] for s in group)
        assert all(s['role']==role for s in group)
        tid='EP004_'+ver.replace('.','')+'_'+head['id']
        t=dict(id=tid,shotIds=[s['id'] for s in group],role=role,speaker=speaker(role),spokenText=line,
               f0=head['f0'],f1=last['f1'],frames=last['f1']-head['f0']+1,delay=head['lead'],
               voiceBudgetFrames=sum(s['voiceBudgetFrames'] for s in group),
               direction=' / '.join(s['direction'] for s in group))
        t['syncEvents']=[event for s in group for event in s['syncEvents']]
        if role in MOOD:
            t.update(character='NARRATOR',voice='Charon',emotion=MOOD[role],speech=line)
        elif role in REASONS:
            t['castRole']=role
        for s in group:s['takeIds']=[tid]
        takes.append(t)
        i+=len(group)
    cues=tts.extract_cues(OUT/ver,{},SERIES,takes,PROFILES)
    lookup={c['id']:c for c in cues}
    for t in takes:
        if 'speech' not in t:
            t['cache']='รอยืนยันเสียง' if t['spokenText'] else 'งดพากย์'
            continue
        c=lookup[t['id']]
        assert c['shot_start']==t['f0'] and c['voice']=='Charon'
        key=c['cache_key']
        wav,meta=tts._cache_paths(tts.default_cache_dir(),key)
        t.update(normalizedPreview=c['speech_text'],cacheKey=key,cache='ตรวจไฟล์และ metadata' if wav.exists() or meta.exists() else 'ไม่พบในเครื่อง • ตรวจ VM')
    for s in shots:s['takeId']=' / '.join(s['takeIds'])
    return dict(id='EP004',version=ver,gate='HOLD',scriptStatus='PROPOSAL' if revision else 'REFERENCE_V3',
        source=str(SRC.relative_to(ROOT)),commit='4d85d78',sourceSHA256=hashlib.sha256(RAW).hexdigest(),
        series=SERIES,fps=24,totalFrames=3192,frameConvention='f0,f1 inclusive; tc end exclusive',
        tts=dict(enabled=False,input='takes',model=PROFILES['defaults']['model'],
                 unresolved=[s['id'] for s in shots if s['spokenText'] and not s['voice']],
                 note='Only take.speech is eligible. Preserve silent entries for timing. No automatic signature splice.'),
        shots=shots,takes=takes,
        beats=[{k:s[k] for k in ('id','f0','f1')} for s in shots])

def secs(n):
    return round(n/24,3)
def span(t):
    return '–'.join(dict.fromkeys([t['shotIds'][0],t['shotIds'][-1]]))

def transcript(plan):
    lines=['EP004  รถรับส่ง   /   '+plan['version']+'   /   00 ตรวจคำอ่าน',
           'ชื่อผู้พูดและข้อความในวงเล็บเหลี่ยมไม่ต้องอ่าน']
    index={s['id']:s for s in plan['shots']}
    last=None
    for t in plan['takes']:
        s=index[t['shotIds'][0]]
        if s['scene']!=last:
            lines+=['',f"[{s['tc'].split('–')[0]}  {s['scene']}]"]
            last=s['scene']
        if t['spokenText']:
            lines.append(f"{t['speaker']}  —  {t['spokenText']}")
        else:
            lines.append(f"[{s['id']}  {s['sfx']}]")
    return '\n'.join(lines)+'\n'

def excel(base,new):
    import openpyxl
    from openpyxl.styles import PatternFill,Font,Alignment
    from openpyxl.utils import get_column_letter
    from openpyxl.worksheet.datavalidation import DataValidation
    wb=openpyxl.Workbook()
    wb.remove(wb.active)
    def page(title, cols, freeze='B2'):
        ws=wb.create_sheet(title)
        ws.freeze_panes=freeze
        ws.sheet_view.showGridLines=False
        ws.sheet_view.zoomScale=85
        ws.sheet_properties.pageSetUpPr.fitToPage=True
        ws.page_setup.orientation='landscape'
        ws.page_setup.paperSize=ws.PAPERSIZE_A3
        ws.page_setup.fitToWidth=1
        ws.page_setup.fitToHeight=0
        ws.print_title_rows='1:1'
        ws.append([c for c,_ in cols])
        for j,(_,width) in enumerate(cols,1):
            ws.column_dimensions[get_column_letter(j)].width=width
        return ws
    info=page('00 เริ่มที่นี่',[('EP004 • 24 fps',30),('รถรับส่ง    /    44 ช็อต    /    02:13    /    HOLD',96)])
    notes=[
        ('ฐานเทียบ','OneScene V3 @4d85d78 ตามบทเสนอเดิม เปรียบเทียบกับ V3.1 ที่เกลาเฉพาะคำและจังหวะ ทั้งสองฉบับรอ 00 ตรวจ'),
        ('รีวิว','อ่านต่อเนื่องใน 01 ลงผลรายภาพใน 02 จากนั้นตรวจคิวฉบับเกลาใน 03 กับฐานใน 04 ผล Excel ยังไม่เปลี่ยน JSON'),
        ('เวลา','133 วินาที • F0–3191 รวมปลาย TC สิ้นสุดก่อนช็อตถัดไป กรอบเสียงรวมพักกลาง ยังไม่ได้วัด WAV'),
        ('เสียง','32 ช็อตมีบท 12 ช็อตงดพูด รวม 31 เทค • อ่าน S05–06 ต่อเนื่องในเทคเดียว'),
        ('TTS','Charon 7 เทค • 24 เทครอยืนยัน RUN BAG FIX LAUN • ใช้ takes รวมช่วงเงียบเพื่อรักษาเวลา'),
        ('S03','Signature B เฉพาะถ้าเกิดว่า 27f ใช้เป็นเรฟ ไม่วางซ้อนกับเสียงเต็ม R03 ของ EP002 คำต่างกันและยาวเกิน'),
        ('แคช','ไม่พบ WAV รายคิว EP004 ในเครื่องจัดทำ ตรวจไฟล์จริงกับ metadata บน VM ก่อนเจน'),
        ('คนบนรถ','RUN กับผู้ใหญ่อีกห้าคน ไม่นับ BUS หรือ FIX • BAG คนที่เจ็ด แยกจาก MATE ตอนสาม • แตะซ้ายคาขั้น ขวาติดเท้า'),
        ('ฟังเสียงเคาะ','บน F3/13 ล่าง F43/53 • S24 บน F1588/1598/1608 ล่าง F1634/1644/1654 • ยังไม่มีรหัสใช่หรือไม่'),
        ('ความต่อเนื่อง','กุญแจขวา เคาะซ้าย • ท้ายพ้นเส้นจึงปิดอู่ • รถจอดสนิทก่อนลง • S33 พัก 12f'),
        ('ภาพ','T19/T34 ใช้เทียบผังและหน้าร้าน • N03–06 P01 เป็นคำขอ • CARD ต้องเปลี่ยนข้อความ • ติดเหตุการณ์สมมติตอนเปิด ภาพกล้อง ผังและจอจำลอง'),
        ('ก่อน Render','HOLD ตรวจเสียง สิทธิ์ ซับและฉากจริง • S39–43 อยู่ฝั่งป้า • S44 เงียบ 48f เก็บติ๊งสามไว้เปิด EP005')]
    for v in notes:info.append(v)
    read=page('01 อ่านต่อเนื่อง',[('ช็อต',16),('ผู้พูด',20),('V3.1 • คำอ่าน',60),('วิธีเล่าและจุดหยุด',60),('กรอบเสียง s',14)])
    for t in new['takes']:
        read.append([span(t),t['speaker'],t['spokenText'] or '—',t['direction'],secs(t['voiceBudgetFrames'])])
    compare=page('02 เทียบและตรวจ',[('ID',10),('TC',22),('ผู้พูด',18),('V3 ต้นฉบับรวมคำกำกับ',48),('V3.1 คำพูด',44),('การแก้',15),('ผล 00',19),('หมายเหตุ 00',35)],'C2')
    for a,b in zip(base['shots'],new['shots'],strict=True):
        compare.append([a['id'],a['tc'],a['speaker'],a['sourceLine'],b['spokenText'] or '—','เกลา' if a['spokenText']!=b['spokenText'] else 'คงเดิม','รอตรวจ',''])
    dv=DataValidation(type='list',formula1='"รอตรวจ,ใช้ V3,ใช้ V3.1,ขอแก้"',allow_blank=False)
    compare.add_data_validation(dv)
    dv.add('G2:G45')
    for num,plan in [(3,new),(4,base)]:
        ws=page(f"0{num} Shot List {plan['version']}",list(zip(
            ['ID','TC @24','เฟรม','ช็อต s','ภาพ • สถานที่','คำพูดเท่านั้น','ผู้พูด','Voice','อารมณ์และจังหวะ','เว้นวรรค','กรอบเสียง s','เฟรมเสียง','Motion / Expression','Camera','Sound Effect','Asset ที่ต้องใช้','BG เสนอ','คิวซิงก์','เทค','พร้อม Render'],
            [10,22,16,11,33,44,18,19,45,23,13,17,52,50,45,49,14,42,22,29])), 'C2')
        for s in plan['shots']:
            ws.append([s['id'],s['tc'],f"{s['f0']}–{s['f1']}",secs(s['frames']),s['scene'],
                       s['spokenText'] or '—',s['speaker'],s['voice'] or ('รอยืนยัน' if s['spokenText'] else '—'),
                       s['direction'],s['pause'],secs(s['voiceBudgetFrames']),'–'.join(map(str,s['voiceWindow'] or [])) or '—',
                       s['acting'],s['camera'],s['sfx'],s['assetNeeds'],s['environment'],' '.join([s['anchor'],s['timingNote']]).strip(),s['takeId'],s['status']])
    voices=page('05 เสียงและแคช',[('ช็อต',16),('บท',18),('เสียง',19),('Character',22),('อารมณ์',18),('V3.1 คำอ่าน',50),('หลังพจนานุกรม',50),('เทคเดิม',28),('สถานะ • รายการรอ',48),('Cache key',76)])
    for t in new['takes']:
        if not t['spokenText']:continue
        voices.append([span(t),t['speaker'],t.get('voice','รอยืนยัน'),t.get('character',t.get('castRole','—')),t.get('emotion','—'),t['spokenText'],
                       t.get('normalizedPreview','—'),'Signature B • เฉพาะถ้าเกิดว่า' if t['shotIds'][0]=='S03' else '—',REASONS.get(t['role'],t['cache']),t.get('cacheKey','—')])
    art=page('06 ฉากและตัวละคร',[('ID',10),('อุปกรณ์และคน',55),('ไฟล์อ้างอิง / ฉากที่ต้องตรวจ',88)])
    for s in new['shots']:
        art.append([s['id'],s['assetNeeds']+' • '+', '.join(k+' '+v for k,v in s['cast'].items()),'\n'.join(s['candidateFiles']+['รอไฟล์ '+x for x in s['requestedAssets']])])
    for sheet in wb:
        sheet.auto_filter.ref=sheet.dimensions
        sheet.sheet_properties.tabColor='D48A21' if sheet==compare else '077772'
        for i,row in enumerate(sheet.rows):
            sheet.row_dimensions[i+1].height=38 if not i else (175 if sheet.title.startswith(('03','04')) or sheet==art else 84)
            for c in row:
                shade='11394F' if i==0 else ('EDF6F7' if i%2 else 'FAFCFF')
                if i and (c.value in ('รอตรวจ','รอยืนยัน') or str(c.value).startswith('HOLD')):shade='FFE4BF'
                if i and sheet==compare and c.column==5 and row[5].value=='เกลา':shade='CFF2E6'
                c.fill=PatternFill('solid',fgColor=shade)
                c.font=Font(name='Tahoma',size=11,bold=not i or c.column==1,color='FFFFFF' if not i else '16344A')
                c.alignment=Alignment(vertical='center',wrap_text=True)
    wb.save(OUT/'EP004_V3_1.xlsx')

def mobile(base,new):
    from html import escape as h
    page=['''<!doctype html><html lang="th"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>EP004 • รถรับส่ง</title><style>
*{box-sizing:border-box}body{background:#f2f6f5;color:#143049;margin:0 auto;max-width:790px;
font:17px/1.6 Tahoma,system-ui,sans-serif;padding:16px}header{background:#10334a;color:white;
border-radius:18px;padding:22px}h1{font-size:1.6em;margin:4px 0}h2{font-size:1.15em;margin-top:32px}
nav{display:flex;gap:7px;overflow:auto;position:sticky;top:0;padding:10px 0;background:#f2f6f5}
nav a{white-space:nowrap;color:white;text-decoration:none;background:#09665f;padding:6px 14px;border-radius:30px}
details{border:1px solid #dce5e6;background:white;border-radius:12px;margin:9px 0;padding:12px 15px}
summary{cursor:pointer}summary strong{display:block;font-size:1.15em;margin-top:5px}
small{color:#506377;font-size:14px}b{color:#036458}section{scroll-margin-top:75px}
p{margin:8px 0}aside{background:#fff2dd;color:#61411f;border-radius:8px;padding:10px;margin:12px 0}
</style><header>WHAT IF THAILAND　/　EP004　/　V3.1<h1>รถรับส่ง</h1>
44 ช็อต　•　02:13　•　24 fps　•　รอ 00 ตรวจ</header>
<p>อ่านคำเกลาต่อเนื่องด้านล่าง แตะช็อตเพื่อเทียบ V3 และดูคิวผลิต เฟรมรวมปลายทั้งสอง เวลาพูดคือกรอบเป้าหมาย ยังไม่ได้วัด WAV จริง</p>''']
    page.append('<nav>'+''.join(f'<a href="#{s["id"]}">{s["tc"][:5]} {h(s["scene"])}</a>'
                for i,s in enumerate(new['shots']) if i==0 or new['shots'][i-1]['scene']!=s['scene'])+'</nav>')
    last=None
    for a,b in zip(base['shots'],new['shots'],strict=True):
        if b['scene']!=last:
            if last:page.append('</section>')
            page.append(f'<section id="{b["id"]}"><h2>{b["tc"][:5]}　{h(b["scene"])}</h2>')
            last=b['scene']
        flag='เกลา' if a['spokenText']!=b['spokenText'] else 'คงเดิม'
        voice=b['voice'] or ('รอเลือกเสียง' if b['spokenText'] else 'เว้นพากย์')
        page.append(f'''<details><summary><b>{b["id"]} • {b["speaker"]}</b>　<small>{flag}　{b["tc"]}</small>
<strong>{h(b["spokenText"] or "〔"+b["sfx"]+"〕")}</strong></summary>
<aside>V3　{h(a["sourceLine"])}</aside>
<p>F{b["f0"]}–{b["f1"]}　•　ช็อต {secs(b["frames"])} วิ　•　คำพูด {secs(b["voiceBudgetFrames"])} วิ</p>''')
        for label,val in [('เสียง',voice+' • '+b['takeId']),('จังหวะ',b['direction']),('พัก',b['pause']),
                          ('นักแสดง',', '.join(k+' '+v for k,v in b['cast'].items())),('ภาพและการแสดง',b['acting']),('กล้อง',b['camera']),
                          ('SFX',b['sfx']),('ซิงก์',b['anchor']),('ฉาก / พร็อพ',b['environment']+' '+b['assetNeeds']),('รอไฟล์',', '.join(b['requestedAssets'])),
                          ('สถานะ',b['status']),('ตรวจเพิ่ม',REASONS.get(b['role']))]:
            if val:page.append(f'<p><b>{label}</b>　{h(val)}</p>')
        page.append('</details>')
    (OUT/'EP004_V3_1.html').write_text('\n'.join(page)+ '</section></html>\n',encoding='utf8')

def main():
    rows=parse()
    base,new=[build(rows,v) for v in (False,True)]
    for d,stem in [(base,'EP004_V3'),(new,'EP004_V3_1')]:
        (OUT/(stem+'.json')).write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
    (OUT/'EP004_V3_1.txt').write_text(transcript(new),encoding='utf8')
    excel(base,new)
    mobile(base,new)

if __name__=='__main__':
    main()
