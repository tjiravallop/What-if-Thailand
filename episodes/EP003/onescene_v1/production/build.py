"""Offline EP003 review. Read the frozen story and local profiles only."""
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

SRC = OUT.parent/'EP003_STORY_V3_PROPOSAL.md'
RAW = SRC.read_bytes()
assert hashlib.sha256(RAW).hexdigest() == '458c74535efab4b7985f9814218b23d52f9b71c4658ec30ed9f11bbc895caf5b'
SERIES=dict(voiceSeries='what_if_thailand',fps=24,width=1080,height=1920)
PROFILES=tts.load_profiles()
CAST={r['actor']:r['pair'] for r in csv.DictReader((ROOT/'episodes/S01-story/r02/cast.csv').open(encoding='utf-8-sig')) if r['episode']=='EP003'}
CAST['LINE']='13/13A'  # EP003/r04/build.py
REASONS={'ยาม':'รอเสียงเดียวกับยาม EP002 S53','คนท้ายราง':'ไม่มี preset ยืนยันของ LINE',
         'แม่':'HOME แม่ของ WORK คนละคนกับป้าจิ๋ม','เสื้อครีม':'WORK ไม่ใช่ G03 หรือฟ้าใส',
         'ผู้โดยสาร':'RUN ต้องตรงกับ EP004'}
MOOD={'B':'conversational','C':'suspense','D':'deadpan'}
CHAR={'ยาม':'GUARD','คนท้ายราง':'LINE','แม่':'HOME','เสื้อครีม':'WORK','ผู้โดยสาร':'RUN'}
FILES={k:f'creative/environments/handoff/{k}/scene.json' for k in ('T26','T37','T47','T48')}
FILES.update(UI='episodes/EP002/art/overlays/village_chat_rumor.html',CARD='episodes/EP002/art/overlays/ep003_endcard.html')
REQUESTS={line.split('|')[0]:line.split('|')[1] for line in (ROOT/'episodes/S01-story/r02/review/assets.txt').read_text(encoding='utf-8-sig').splitlines() if re.match('^[NP]0[123][|]',line)}
ANCHORS={1:'F18 กริ๊กและกุญแจเล็ก',2:'F72–239 ชื่อช่อง',4:'22:30 ย้อน 15 นาที',6:'22:45 กลับโต๊ะเดิม EP002 S53',
    15:'F1080–1103 เครื่องหมุนต่อ • F1104–1121 เสียงห้อง • F1122–1151 สั่น',
    16:'F1152 G03 • F1162 WORK',18:'F1296 ฟองแรก • F1314 วงรอ • ค้าง 54f',
    22:'จบสายน้าอ้อยก่อนพ่อเข้า',24:'F1776–1789 งดพูด 14f • ช้อนกระทบ',
    31:'F2352 วางสาย',32:'F2376 หนึ่ง • F2400 สอง',33:'F2424/2448/2472 นับในใจ 3–5',
    34:'F2496/2520/2544 เลข 6–8',35:'F2568 เก้า • F2592 สิบและแชต • แตะ F2640',
    36:'F2696 กล่องพ้น • เว้น 16f',37:'F2712 เรียกซ้าย • F2784 B • F2880 C เมื่อส้นพ้น ดึงบานปิด',
    43:'ค้าง SMS 72f',45:'เคาะสองครั้งจากล่าง',46:'ยังไม่เคาะตอบ',47:'F3528–3575 เงียบ 48f'}
OLD={3:'ย้ำอย่าให้แม่โทรมา',4:'ทิ้งท้ายให้รับคำเข้างาน',5:'เล่าหน้านิ่งหลังบี๊บ',12:'ปล่อยท้ายก่อนคนตะโกน',
     14:'รับจาก S12',19:'เน้นบรรทัดแรก',23:'ผ่อนว่าเสียงปิดทัน',24:'เว้น 14f ก่อนคำว่าสเตนเลส',
     28:'ตัดน้ำเสียงระหว่างกลัวดังกับกลัวดังไม่พอ',37:'เสียงเรียกนำ 72f B โล่ง C ลงสั้นตรงรับ',
     38:'กดคำว่ายังล็อก',44:'ทิ้งวลีให้ดีเซลดับ'}
JOIN={2,9,41} # two consecutive shots with the same speaker
EXTRA={24:14}
def stamp(f):
    return f'{f//1440:02}:{f//24%60:02}+{f%24:02}'

def parse():
    with (OUT/'direction.tsv').open(encoding='utf8') as f:
        guide=list(csv.DictReader(f,delimiter='\t'))
    shots=[]
    scenes=re.split(r'^## \d\d:\d\d +/ +(.+)$',RAW.decode(),flags=re.M)
    for scene,block in zip(scenes[1::2],scenes[2::2],strict=True):
        for part in re.split('^### ',block,flags=re.M)[1:]:
            if not re.match(r'S\d\d ',part):continue
            title,tc=part.splitlines()[0].split('·')
            sid,visual=title.split(None,1)
            n=len(shots)+1
            g=guide[n-1]
            assert sid==g['shot']==f'S{n:02}'
            a,b=map(int,re.search('^F([0-9]+)–([0-9]+)',part,re.M).groups())
            assert a==(shots[-1]['f1']+1 if shots else 0)
            assert tc.strip()==stamp(a)[:5]+'–'+stamp(b+1)[:5]
            d=dict(re.findall(r'^\*\*(.*?)\*\* +(.+)$',part,re.M))
            original=d['บทพูด']
            roles=[]; words=[]
            for phrase in original.split(' / '):
                if phrase=='—':continue
                role=next(k for k in (*MOOD,*CHAR) if phrase.startswith(k+' '))
                roles.append(role)
                words.append(re.sub(r'\([^)]*\) *','',phrase[len(role):]).strip())
            revised=words if g['revision']=='=' else g['revision'].split('|')
            assert len(roles)==len(revised)
            cast={k:CAST[k] for k in g['cast'].split() if k!='—'}
            keys=g['environment'].split()
            assert all(k in FILES or k in REQUESTS for k in keys)
            files=[FILES[k] for k in keys if k in FILES]
            if n in (4,5):files.append('episodes/EP002/art/props/factory_badge_scanner.svg')
            assert all((ROOT/p).is_file() for p in files)
            needs=[REQUESTS[k] for k in keys if k in REQUESTS]
            lead,tail=int(g['lead']),int(g['tail'])
            shots.append(dict(id=sid,scene=scene,visual=visual.strip(),tc=stamp(a)+'–'+stamp(b+1),f0=a,f1=b,frames=b-a+1,
                sourceLine=original,old=words,new=revised,roles=roles,lead=lead,tail=tail,
                camera=g['camera'],acting=d['ภาพและการแสดง'],sfx=d['เสียงและจุดตัด'],direction=g['delivery'],
                anchor=ANCHORS.get(n,''),environment=g['environment'],assetNeeds=g['assetNeeds'],cast=cast,
                candidateFiles=files,requestedAssets=needs,renderReady=False))
    assert len(guide)==len(shots)==47 and b==3575
    return shots

def speaker(role):
    return 'ผู้เล่า '+role if role in MOOD else role

def build(rows,revision):
    ver='V3.1' if revision else 'V3'
    shots=[]; takes=[]
    for n,r in enumerate(rows,1):
        s=r.copy()
        old,new=s.pop('old'),s.pop('new')
        parts=new if revision else old
        if not revision:s['direction']=OLD.get(n,s['direction'])
        roles=s['roles']
        role=' → '.join(roles) or '—'
        voice='Charon' if roles and roles[0] in MOOD else None
        text=' '.join(parts)
        s.update(spokenText=text,role=role,speaker=' → '.join(map(speaker,roles)) or '—',voice=voice,
                 status='HOLD • ฉากและมิกซ์' if not text else ('HOLD • ฉากและ WAV' if voice else 'HOLD • รอเสียงและฉาก'),
                 timingNote='ตรวจเทคจริง' if n in (2,3,24,30,31,32,35,37,46) else '')
        start,end=s['f0']+s['lead'],s['f1']-s['tail']
        s['voiceWindow']=[start,end] if text else None
        s['voiceBudgetFrames']=end-start+1-EXTRA.get(n,0) if text else 0
        pauses=[]
        if s['lead']:pauses.append(f"ต้น {s['lead']}f")
        if '…' in text:pauses.append('พักตาม …')
        if s['tail']:pauses.append(f"ท้าย {s['tail']}f")
        if n==24:pauses.append('กลาง 14f ตามคิวช้อน')
        if n==37:pauses.append('B 96f / C 68f')
        s['pause']=' • '.join(pauses) or ('ต่อเนื่อง' if text else f"งดพูด {s['frames']}f")
        s['syncEvents']={
            15:[(1080,'motorTail'),(1104,'roomTone'),(1122,'vibrate')],
            16:[(1152,'G03'),(1162,'WORK')],18:[(1296,'sent'),(1314,'pending')],
            24:[(1776,'pause'),(1790,'resume')],32:[(2376,'หนึ่ง'),(2400,'สอง')],
            35:[(2568,'เก้า'),(2592,'สิบ'),(2592,'message')],
            36:[(2640,'call'),(2696,'boxClear')],
            37:[(2712,'ringLeft'),(2784,'B'),(2880,'C')],47:[(3528,'silence')]
        }.get(n,[])
        s['segments']=[dict(role=k,text=w,firstFrame=2880 if j else start,lastFrame=2879 if n==37 and j==0 else end)
                       for j,(k,w) in enumerate(zip(roles,parts,strict=True))]
        shots.append(s)
    i=0
    while i<len(shots):
        n=i+1
        group=shots[i:i+(2 if n in JOIN else 1)]
        head,last=group[0],group[-1]
        segments=head['segments'] if n==37 else [None]
        for j,segment in enumerate(segments):
            # S37 has one visual beat but two non-overlapping voice takes. Keep its first 72f silent.
            first=2880 if j else head['f0']
            end=2879 if n==37 and not j else last['f1']
            role=segment['role'] if segment else head['role']
            line=segment['text'] if segment else ' '.join(s['spokenText'] for s in group)
            assert segment or all(s['role']==role for s in group)
            tid='EP003_'+ver.replace('.','')+'_'+head['id']+('_'+role if segment else '')
            t=dict(id=tid,shotIds=[s['id'] for s in group],role=role,speaker=speaker(role),spokenText=line,
                   f0=first,f1=end,frames=end-first+1,delay=0 if j else head['lead'],
                   voiceBudgetFrames=segment['lastFrame']-segment['firstFrame']+1 if segment else sum(s['voiceBudgetFrames'] for s in group),
                   direction=' / '.join(s['direction'] for s in group))
            t['syncEvents']=[event for s in group for event in s['syncEvents'] if first<=event[0]<=end]
            if role in MOOD:
                t.update(character='NARRATOR',voice='Charon',emotion=MOOD[role],speech=line)
            elif role in CHAR:
                t['castRole']=CHAR[role]
            for s in group:s.setdefault('takeIds',[]).append(tid)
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
    return dict(id='EP003',version=ver,gate='HOLD',scriptStatus='PROPOSAL' if revision else 'REFERENCE_V3',
        source=str(SRC.relative_to(ROOT)),commit='fda8474',sourceSHA256=hashlib.sha256(RAW).hexdigest(),
        series=SERIES,fps=24,totalFrames=3576,frameConvention='f0,f1 inclusive; tc end exclusive',
        tts=dict(enabled=False,input='takes',model=PROFILES['defaults']['model'],
                 unresolved=[s['id'] for s in shots if s['spokenText'] and not s['voice']],
                 note='Only take.speech is eligible. Preserve silent entries for timing. No automatic signature splice.'),
        countdownFrames=list(range(2376,2593,24)),shots=shots,takes=takes,
        beats=[{k:s[k] for k in ('id','f0','f1')} for s in shots])

def secs(n):
    return round(n/24,3)
def span(t):
    return '–'.join(dict.fromkeys([t['shotIds'][0],t['shotIds'][-1]]))

def transcript(plan):
    lines=['EP003  แม่ อย่าเพิ่งโทร   /   '+plan['version']+'   /   00 ตรวจคำอ่าน',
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
    info=page('00 เริ่มที่นี่',[('EP003 • 24 fps',30),('แม่ อย่าเพิ่งโทร    /    47 ช็อต    /    02:29    /    HOLD',96)])
    notes=[
        ('ฐานเทียบ','OneScene V3 @fda8474 ตามบทเสนอเดิม เปรียบเทียบกับ V3.1 ที่เกลาเฉพาะคำและจังหวะ ทั้งสองฉบับรอ 00 ตรวจ'),
        ('รีวิว','อ่านต่อเนื่องใน 01 ลงผลรายภาพใน 02 จากนั้นตรวจคิวฉบับเกลาใน 03 กับฐานใน 04 ผล Excel ยังไม่เปลี่ยน JSON'),
        ('เวลา','149 วินาที • F0–3575 รวมปลาย TC จบก่อนช็อตถัดไป ตัวเลขเป็นกรอบทดลอง ยังไม่ได้วัดเสียงผลิต'),
        ('เสียง','32 ช็อตมีบท 15 ช็อตงดพูด รวม 30 เทค • อ่านข้าม S02–03, S09–10, S41–42 • S37 ภาพเดียวแยก B และ C'),
        ('TTS','Charon 22 เทค • 8 เทครอเสียงของยาม คนท้ายราง แม่ เสื้อครีมและผู้โดยสาร ใช้ takes ตามลำดับรวมช่วงเงียบ อย่าอ่าน shots ซ้ำ'),
        ('S02–03','R03_SC01_SH02.wav ของ EP002 มีวลี S02 ตรงกันแต่ยาว 3.62 วิ เกิน S02 ประมาณ 15f ไม่ใช้แทนเทคใหม่อัตโนมัติ ทดสอบอ่านสองช็อตในกรอบเดียว 7 วิ'),
        ('แคช','ไม่พบ WAV รายคิว EP003 ในเครื่องนี้ ตรวจ VM ก่อนเจน Signature B 1.125 วิเป็นเรฟเท่านั้น ห้ามซ้อนกับคำต้นของเทคเต็ม'),
        ('สามเครื่อง','เครื่องอ่อนของ WORK ตกขวา • เคสแดงของ MATE ท้าย 42 ไปซ้ายในกล่อง • เครื่องเข้มของยามใช้ส่ง SMS นอกรั้ว • G03 ไม่มีมือถือ'),
        ('นับสิบ','วาง F2352 แม่พูด 1, 2, 9, 10 เท่านั้น • นิ้วโทร F2640 กล่องพ้น F2696 เรียก F2712 • ไม่ใส่เสียงติ๊ก'),
        ('S37','คงภาพ 240f เสียงเรียกซ้าย 72f แรก ผู้เล่า B เริ่ม F2784 แล้ว C เริ่ม F2880 หลังส้นพ้นประตู กลุ่มออกขวา'),
        ('ภาพ','T26 บ้านแม่คนละบ้านกับป้าจิ๋ม • N01–03 และ P01–02 เป็นคำขอในแผนฉาก ต้องตรวจไฟล์จริง • UI และ CARD เป็นแม่แบบเก่า ต้องเปลี่ยนข้อความ'),
        ('ก่อน Render','HOLD ตรวจเสียง ซับ สิทธิ์ และการผูกฉากจริง ไม่เผยใต้รถหรือเคาะตอบก่อน EP004 • S47 เงียบเต็ม 48f')]
    for v in notes:info.append(v)
    read=page('01 อ่านต่อเนื่อง',[('ช็อต',16),('ผู้พูด',20),('V3.1 • คำอ่าน',60),('วิธีเล่าและจุดหยุด',60),('กรอบเสียง s',14)])
    for t in new['takes']:
        read.append([span(t),t['speaker'],t['spokenText'] or '—',t['direction'],secs(t['voiceBudgetFrames'])])
    compare=page('02 เทียบและตรวจ',[('ID',10),('TC',22),('ผู้พูด',18),('V3 ต้นฉบับรวมคำกำกับ',48),('V3.1 คำพูด',44),('การแก้',15),('ผล 00',19),('หมายเหตุ 00',35)],'C2')
    for a,b in zip(base['shots'],new['shots'],strict=True):
        compare.append([a['id'],a['tc'],a['speaker'],a['sourceLine'],b['spokenText'] or '—','เกลา' if a['spokenText']!=b['spokenText'] else 'คงเดิม','รอตรวจ',''])
    dv=DataValidation(type='list',formula1='"รอตรวจ,ใช้ V3,ใช้ V3.1,ขอแก้"',allow_blank=False)
    compare.add_data_validation(dv)
    dv.add('G2:G48')
    for num,plan in [(3,new),(4,base)]:
        ws=page(f"0{num} Shot List {plan['version']}",list(zip(
            ['ID','TC @24','เฟรม','ช็อต s','ภาพ • สถานที่','คำพูดเท่านั้น','ผู้พูด','Voice','อารมณ์และจังหวะ','เว้นวรรค','กรอบเสียง s','เฟรมเสียง','Motion / Expression','Camera','Sound Effect','Asset ที่ต้องใช้','BG เสนอ','คิวซิงก์','เทค','พร้อม Render'],
            [10,22,16,11,33,44,18,19,45,23,13,17,52,50,45,49,14,42,22,29])), 'C2')
        for s in plan['shots']:
            ws.append([s['id'],s['tc'],f"{s['f0']}–{s['f1']}",secs(s['frames']),s['scene']+' • '+s['visual'],
                       s['spokenText'] or '—',s['speaker'],s['voice'] or ('รอยืนยัน' if s['spokenText'] else '—'),
                       s['direction'],s['pause'],secs(s['voiceBudgetFrames']),'–'.join(map(str,s['voiceWindow'] or [])) or '—',
                       s['acting'],s['camera'],s['sfx'],s['assetNeeds'],s['environment'],' '.join([s['anchor'],s['timingNote']]).strip(),s['takeId'],s['status']])
    voices=page('05 เสียงและแคช',[('ช็อต',16),('บท',18),('เสียง',19),('Character',22),('อารมณ์',18),('V3.1 คำอ่าน',50),('หลังพจนานุกรม',50),('เทคเดิม',28),('สถานะ • รายการรอ',48),('Cache key',76)])
    for t in new['takes']:
        if not t['spokenText']:continue
        voices.append([span(t),t['speaker'],t.get('voice','รอยืนยัน'),t.get('character',t.get('castRole','—')),t.get('emotion','—'),t['spokenText'],
                       t.get('normalizedPreview','—'),'R03 • เทียบ S02 เท่านั้น' if t['shotIds'][0]=='S02' else '—',REASONS.get(t['role'],t['cache']),t.get('cacheKey','—')])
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
    wb.save(OUT/'EP003_V3_1.xlsx')

def mobile(base,new):
    from html import escape as h
    page=['''<!doctype html><html lang="th"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>EP003 • แม่ อย่าเพิ่งโทร</title><style>
*{box-sizing:border-box}body{background:#f2f6f5;color:#143049;margin:0 auto;max-width:790px;
font:17px/1.6 Tahoma,system-ui,sans-serif;padding:16px}header{background:#10334a;color:white;
border-radius:18px;padding:22px}h1{font-size:1.6em;margin:4px 0}h2{font-size:1.15em;margin-top:32px}
nav{display:flex;gap:7px;overflow:auto;position:sticky;top:0;padding:10px 0;background:#f2f6f5}
nav a{white-space:nowrap;color:white;text-decoration:none;background:#09665f;padding:6px 14px;border-radius:30px}
details{border:1px solid #dce5e6;background:white;border-radius:12px;margin:9px 0;padding:12px 15px}
summary{cursor:pointer}summary strong{display:block;font-size:1.15em;margin-top:5px}
small{color:#506377;font-size:14px}b{color:#036458}section{scroll-margin-top:75px}
p{margin:8px 0}aside{background:#fff2dd;color:#61411f;border-radius:8px;padding:10px;margin:12px 0}
</style><header>WHAT IF THAILAND　/　EP003　/　V3.1<h1>แม่ อย่าเพิ่งโทร</h1>
47 ช็อต　•　02:29　•　24 fps　•　รอ 00 ตรวจ</header>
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
                          ('ภาพ',b['visual']),('นักแสดง',', '.join(k+' '+v for k,v in b['cast'].items())),('การแสดง',b['acting']),('กล้อง',b['camera']),
                          ('SFX',b['sfx']),('ซิงก์',b['anchor']),('ฉาก / พร็อพ',b['environment']+' '+b['assetNeeds']),('รอไฟล์',', '.join(b['requestedAssets'])),
                          ('สถานะ',b['status']),('ตรวจเพิ่ม',REASONS.get(b['role']))]:
            if val:page.append(f'<p><b>{label}</b>　{h(val)}</p>')
        page.append('</details>')
    (OUT/'EP003_V3_1.html').write_text('\n'.join(page)+ '</section></html>\n',encoding='utf8')

def main():
    rows=parse()
    base,new=[build(rows,v) for v in (False,True)]
    for d,stem in [(base,'EP003_V3'),(new,'EP003_V3_1')]:
        (OUT/(stem+'.json')).write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
    (OUT/'EP003_V3_1.txt').write_text(transcript(new),encoding='utf8')
    excel(base,new)
    mobile(base,new)

if __name__=='__main__':
    main()
