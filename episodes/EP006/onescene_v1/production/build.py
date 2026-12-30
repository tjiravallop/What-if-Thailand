"""Offline EP006 review. Read the frozen story and local profiles only."""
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

SRC = OUT.parent/'EP006_STORY_V3_PROPOSAL.md'
RAW = SRC.read_bytes()
assert hashlib.sha256(RAW).hexdigest() == 'edc6f40acd728a1e849006eaa7dcd164e3315922b6f0cfac94acddbfb3b77641'
SERIES=dict(voiceSeries='what_if_thailand',fps=24,width=1080,height=1920)
PROFILES=tts.load_profiles()
LEGACY=tts.load_profiles(episode_dir=ROOT/'episodes/EP002/r03/audio')
TAXI=LEGACY['characters']['TAXI']
PROFILES['characters']['TAXI']=TAXI
with (ROOT/'episodes/S01-story/r02/cast.csv').open(encoding='utf-8-sig') as f:
    CAST={r['actor']:r['pair'] for r in csv.DictReader(f)
          if r['episode']=='EP006' or (r['episode']=='EP007' and r['actor'] in ('G02','TAX'))}
CAST['ยายบัว']='MISSING'
REASONS={'RID':'รอเสียงไรเดอร์ EP005','LAUN':'ป้าซักรีดคนเดิม EP004–005',
         'CARE':'แม่คนขับ A เสียงลูกค้า B 501 ต่อจาก EP005 S44',
         'G02':'ใช้เสียงเดิม EP002 S09 • รอไฟล์และพรีเซ็ต ไม่พากย์ในปัจจุบัน'}
MOOD={'B':'conversational','C':'suspense','F':'whisper'}
FILES={k:f'creative/environments/handoff/{k}/scene.json' for k in ('T27','T31','T32','T34','T43')}
REQUESTS={line.split('|')[0]:line.split('|')[1] for line in (ROOT/'episodes/S01-story/r02/review/assets.txt').read_text(encoding='utf-8-sig').splitlines() if re.match('^N0[678][|]',line)}
REQUESTS['N07']+=' • ADAPT ยกเฉพาะตะกร้า ฐานล้ออยู่ใน A'
REQUESTS['N08']+=' • ADAPT ร้านติดทางเท้าที่รถ A จอด บานหลังซ้ายหันหารั้ว'
ANCHORS={
    1:'F0 ต่อ CARE กับแสงใต้คาง EP005 S44',2:'ดับไฟฉายครั้งเดียว ไม่เปิดอีก',
    3:'WHAT IF THAILAND F72–239',4:'จบชื่อช่อง F239',5:'A 501 • ไม่ตัดไป B',
    9:'ยังไม่กดยืนยัน',10:'ดอกไม้ • ไม่ใส่ต้นหอม',15:'ชามเปล่าก่อนเปลี่ยนใจ',
    16:'ออกจากหน้ายกเลิก สายยังอยู่',21:'หกถุง • จบสายก่อนเดิน',
    24:'เสนอ F1520 ล้อเอี๊ยด ตัดเพลงจนจบ S31',26:'ปลดตะกร้าก่อนยก',
    27:'ฐานอยู่ A • ป้าหน้า RID หลัง',28:'ZH อยู่ชานพัก A',30:'CARE รับหูหน้า • เสียงตรง',
    31:'กลอน B ก่อนโทรศัพท์สั่น',32:'23:55 หลังแจกห้าถาด • ดอกไม้ที่หก',
    34:'ช้อน F2276/2288 • สองครั้ง',37:'ช้อน F2468 • เว้น F2480',
    38:'เพลงจบพร้อมรอยยิ้ม',39:'งดเพลง F2580–3575',42:'ข้ามไปอโศกครั้งเดียว • 23:55',
    43:'18:01 EP002 S09 • มือซ้ายอยู่นอกบาน',44:'EP002 S10 → 23:55 มือกลับเข้าในรถ',
    45:'คนขับหลังรั้ว • ประตูหลังซ้ายปิด',47:'กระจก F3212 • เว้น F3224',
    49:'กระจก F3332/3344 • ครั้งหลังเบา ขวารั้งซ้าย',
    50:'นำ 8f • เสนอพัก F3456–3465 รวม 10f • ค้างท้าย 8f',
    51:'F3528–3575 ดำเงียบ 48f จบ'}
EVENTS={1:[(0,'disclaimer')],3:[(72,'titleIn')],4:[(239,'titleLastFrame')],
        24:[(1520,'wheelSqueak')],34:[(2276,'spoon'),(2288,'spoon')],
        37:[(2468,'spoon'),(2480,'skipSecondTap')],39:[(2580,'musicOff')],
        47:[(3212,'glass'),(3224,'skipSecondTap')],49:[(3332,'glass'),(3344,'glassSoft')],
        50:[(3428,'question'),(3456,'pause'),(3466,'resume'),(3520,'hold')],
        51:[(3528,'blackSilence')]}
PROPOSED={'wheelSqueak','pause','resume','hold'}
MIX=[dict(mode='noMusic',f0=1520,f1=2087),dict(mode='noMusic',f0=2580,f1=3575),
     dict(mode='silence',f0=3528,f1=3575)]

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
            keys=g['environment'].split() if g['environment']!='—' else []
            assert all(k in FILES or k in REQUESTS for k in keys)
            files=[FILES[k] for k in keys if k in FILES]
            if 19<=n<=31:files.append('creative/environments/handoff/props_library/EP002_Furniture_Props/furn_laundry_basket_clothes.png')
            if 42<=n<=50:files.extend(['episodes/EP002/art/props/taxi_green_yellow_clean.png','episodes/EP002/art/effects/rain_overlay.svg'])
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
    assert len(guide)==len(shots)==51 and b==3575
    return shots

def speaker(role):
    labels={'CARE':'ผู้ดูแล B 501','LAUN':'ป้าซักรีด','RID':'ไรเดอร์','G02':'ชายเสื้อเทา','TAX':'คนขับรถ A'}
    return 'ผู้เล่า '+role if role in MOOD else labels.get(role,role)

def build(rows,revision):
    ver='V3.1' if revision else 'V3'
    shots=[]; takes=[]
    for n,r in enumerate(rows,1):
        s=r.copy()
        old,new=s.pop('old'),s.pop('new')
        text=new if revision else old
        role=s['role']
        voice='Charon' if role in MOOD else TAXI['voice'] if role=='TAX' else None
        label='แม่คนขับรถ A' if role=='CARE' and n>=39 else speaker(role)
        s.update(spokenText=text,speaker=label,voice=voice,
                 status='HOLD • ฉากและมิกซ์' if not text else ('HOLD • ฉากและ WAV' if voice else 'HOLD • รอเสียงและฉาก'),
                 timingNote='ตรวจเวลาจริงและช่องพัก' if n in (3,4,9,15,16,20,36,41,43,44,45,46,50) else '')
        start,end=s['f0']+s['lead'],s['f1']-s['tail']
        s['voiceWindow']=[start,end] if text else None
        s['voiceBudgetFrames']=end-start+1 if text else 0
        pauses=[]
        if s['lead']:pauses.append(f"ต้น {s['lead']}f")
        if '…' in text:pauses.append('พัก 10f หลังครับ' if n==50 else 'พักตาม …')
        if s['tail']:pauses.append(f"ท้าย {s['tail']}f")
        s['pause']=' • '.join(pauses) or ('ต่อเนื่อง' if text else f"งดพูด {s['frames']}f")
        s['syncEvents']=EVENTS.get(n,[])
        s['mixNotes']=[m['mode'] for m in MIX if m['f0']<=s['f1'] and m['f1']>=s['f0']]
        s['segments']=[dict(role=role,text=text,firstFrame=start,lastFrame=end)] if text else []
        if n==50:
            s['internalPauseFrames']=10
            s['speechOnlyFrames']=s['voiceBudgetFrames']-10
        if n in (43,44):
            s['reuseFrom']='EP002_'+('V41' if revision else 'V4')+('_S09' if n==43 else '_S10')
            s['status']='HOLD • ตรวจ WAV เดิม EP002 และภาพ'
        shots.append(s)
    for shot in shots:
        role=shot['role']
        line=shot['spokenText']
        tid='EP006_'+ver.replace('.','')+'_'+shot['id']
        t=dict(id=tid,shotIds=[shot['id']],role=role,speaker=shot['speaker'],spokenText=line,
               f0=shot['f0'],f1=shot['f1'],frames=shot['frames'],delay=shot['lead'],
               voiceBudgetFrames=shot['voiceBudgetFrames'],direction=shot['direction'],
               syncEvents=shot['syncEvents'])
        if role in MOOD:
            t.update(character='NARRATOR',voice='Charon',emotion=MOOD[role],speech=line)
        elif role=='TAX':
            t.update(character='TAXI',voice=TAXI['voice'],emotion='conversational' if shot['id'] in ('S44','S48') else 'suspense')
            if 'reuseFrom' not in shot:t['speech']=line
        elif role in REASONS:
            t['castRole']=role
        if 'reuseFrom' in shot:
            t.update(reuseFrom=shot['reuseFrom'],reuseOnly=True)
        if shot['id']=='S50':t['internalPauseFrames']=10
        shot['takeIds']=[tid]
        takes.append(t)
    cues=tts.extract_cues(OUT/ver,{},SERIES,takes,PROFILES)
    lookup={c['id']:c for c in cues}
    for t in takes:
        if t.get('reuseOnly') and t.get('voice'):
            # Recompute under the EP002 profile without making this a synthesis input.
            legacy_timeline=[dict(id='pre',frames=504),dict(t,speech=t['spokenText'])]
            ref=tts.extract_cues(OUT/ver,{},SERIES,legacy_timeline,LEGACY)[0]
            wav,meta=tts._cache_paths(tts.default_cache_dir(),ref['cache_key'])
            t.update(cacheKey=ref['cache_key'],normalizedPreview=ref['speech_text'],
                     cache='ตรวจ WAV และ metadata' if wav.exists() or meta.exists() else 'รอ WAV เดิม EP002 S10 จาก VM')
            continue
        if 'speech' not in t:
            t['cache']='รอยืนยันเสียง' if t['spokenText'] else 'งดพากย์'
            continue
        c=lookup[t['id']]
        assert c['shot_start']==t['f0'] and c['voice']==t['voice']
        key=c['cache_key']
        wav,meta=tts._cache_paths(tts.default_cache_dir(),key)
        t.update(normalizedPreview=c['speech_text'],cacheKey=key,cache='ตรวจไฟล์และ metadata' if wav.exists() or meta.exists() else 'ไม่พบในเครื่อง • ตรวจ VM')
    for s in shots:s['takeId']=' / '.join(s['takeIds'])
    return dict(id='EP006',version=ver,gate='HOLD',scriptStatus='PROPOSAL' if revision else 'REFERENCE_V3',
        source=str(SRC.relative_to(ROOT)),commit='4d85d78',sourceSHA256=hashlib.sha256(RAW).hexdigest(),
        series=SERIES,fps=24,totalFrames=3576,frameConvention='f0,f1 inclusive; tc end exclusive',
        tts=dict(enabled=False,input='takes',model=PROFILES['defaults']['model'],
                 profileOverrides={'characters':{'TAXI':TAXI}},
                 reuseOnly=[t['id'] for t in takes if t.get('reuseOnly')],
                 unresolved=[s['id'] for s in shots if s['spokenText'] and not s['voice']],
                 note='Only take.speech is eligible. Preserve silent entries for timing. No automatic signature splice.'),
        mixWindows=MIX,proposedEventNames=sorted(PROPOSED),
        syncNote='Absolute frames. Proposed event positions are provisional. skipSecondTap is a rest, never play a sound. Keep the 10-frame pause in S50.',
        shots=shots,takes=takes,
        beats=[{k:s[k] for k in ('id','f0','f1')} for s in shots])

def secs(n):
    return round(n/24,3)
def span(t):
    return '–'.join(dict.fromkeys([t['shotIds'][0],t['shotIds'][-1]]))

def transcript(plan):
    lines=['EP006  ส่งผิดตึก   /   '+plan['version']+'   /   00 ตรวจคำอ่าน',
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
    info=page('00 เริ่มที่นี่',[('EP006 • 24 fps',30),('ส่งผิดตึก    /    51 ช็อต    /    02:29    /    HOLD',96)])
    notes=[
        ('ฐานเทียบ','OneScene V3 @4d85d78 ตามบทเสนอเดิม เปรียบเทียบกับ V3.1 ที่เกลาเฉพาะคำและจังหวะ ทั้งสองฉบับรอ 00 ตรวจ'),
        ('รีวิว','อ่านต่อเนื่องใน 01 ลงผลรายภาพใน 02 จากนั้นตรวจคิวฉบับเกลาใน 03 กับฐานใน 04 ผล Excel ยังไม่เปลี่ยน JSON'),
        ('เวลา','149 วินาที • F0–3575 รวมปลาย TC สิ้นสุดที่เฟรมเข้าช็อตถัดไป เวลาพูดรวมช่วงพัก ยังไม่วัด WAV'),
        ('เสียง','35 ช็อตพูด 16 งดพากย์ • 7 Charon กับ 5 Fenrir ตรวจคีย์ใหม่ได้ • 2 คิวคืนจาก EP002 • 21 คิวรอเสียง RID LAUN CARE'),
        ('เสียงต่อเนื่อง','S01 รับเสียง CARE จาก EP005 S44 • S21 วางสาย • S30 CARE พูดตรงหน้า • S39 แม่โทรหาลูกชายคนขับรถ A'),
        ('เทคเก่า','S03 เทียบ EP005 • S43–44 คืน EP002 S09–10 ใช้ V4.1 ในแผนเกลา รอ WAV จริงจาก VM ห้ามเจนซ้ำ'),
        ('การข้ามตึก','S24 ตัดเพลงพร้อมล้อ • S27 ทิ้งฐานล้อใน A • S30 CARE รับหูหน้า • S31 ปิดกลอน B ก่อนแจกข้าว'),
        ('ช้อน','สองที F2276/2288 • ทีเดียว F2468 เว้น F2480 • ดูการตอบด้วยสีหน้ายายบัว'),
        ('กระจก','ทีเดียว F3212 เว้น F3224 • สองที F3332/3344 • ขวาพันผ้ารั้งซ้าย ไม่เฉลยคำตอบด้วยซับ'),
        ('ภาพ','T27 T43 T34 ต้องดัดแปลง • N06–08 เป็นคำขอ • รอเลือกยายบัว • ดูรายการในชีต 06'),
        ('คำถามท้าย','เว้น 8f ก่อนพูด พักกลาง 10f เสนอค้างท้าย 8f • F3528–3575 ดำเงียบ ไม่ขึ้นการ์ด'),
        ('ก่อน Render','HOLD รอ 00 เลือกคำ ตรวจ WAV แคช สิทธิ์ ซับ ฉากจริง และการจับตะกร้า')]
    for v in notes:info.append(v)
    read=page('01 อ่านต่อเนื่อง',[('ช็อต',16),('ผู้พูด',20),('V3.1 • คำอ่าน',60),('วิธีเล่าและจุดหยุด',60),('กรอบเสียง s',14)])
    for t in new['takes']:
        read.append([span(t),t['speaker'],t['spokenText'] or '—',t['direction'],secs(t['voiceBudgetFrames'])])
    compare=page('02 เทียบและตรวจ',[('ID',10),('TC',22),('ผู้พูด',18),('V3 ต้นฉบับรวมคำกำกับ',48),('V3.1 คำพูด',44),('การแก้',15),('ผล 00',19),('หมายเหตุ 00',35)],'C2')
    for a,b in zip(base['shots'],new['shots'],strict=True):
        compare.append([a['id'],a['tc'],a['speaker'],a['sourceLine'],b['spokenText'] or '—','เกลา' if a['spokenText']!=b['spokenText'] else 'คงเดิม','รอตรวจ',''])
    dv=DataValidation(type='list',formula1='"รอตรวจ,ใช้ V3,ใช้ V3.1,ขอแก้"',allow_blank=False)
    compare.add_data_validation(dv)
    dv.add('G2:G52')
    for num,plan in [(3,new),(4,base)]:
        ws=page(f"0{num} Shot List {plan['version']}",list(zip(
            ['ID','TC @24','เฟรม','ช็อต s','ภาพ • สถานที่','คำพูดเท่านั้น','ผู้พูด','Voice','อารมณ์และจังหวะ','เว้นวรรค','กรอบเสียง s','เฟรมเสียง','Motion / Expression','Camera','Sound Effect','Asset ที่ต้องใช้','BG เสนอ','คิวซิงก์','เทค','พร้อม Render'],
            [10,22,16,11,33,44,18,19,45,23,13,17,52,50,45,49,14,42,22,29])), 'C2')
        for s in plan['shots']:
            ws.append([s['id'],s['tc'],f"{s['f0']}–{s['f1']}",secs(s['frames']),s['scene'],
                       s['spokenText'] or '—',s['speaker'],s['voice'] or ('รอยืนยัน' if s['spokenText'] else '—'),
                       s['direction'],s['pause'],secs(s['voiceBudgetFrames']),'–'.join(map(str,s['voiceWindow'] or [])) or '—',
                       s['acting'],s['camera'],s['sfx'],s['assetNeeds'],s['environment']+(' • ปรับผัง ดู 06' if any(k in s['environment'] for k in ('N07','N08')) else ''),' '.join([s['anchor'],s['timingNote']]).strip(),s['takeId'],s['status']])
    voices=page('05 เสียงและแคช',[('ช็อต',16),('บท',18),('เสียง',19),('Character',22),('อารมณ์',18),('V3.1 คำอ่าน',50),('หลังพจนานุกรม',50),('เทคเดิม',28),('สถานะ • รายการรอ',48),('Cache key',76)])
    for t in new['takes']:
        if not t['spokenText']:continue
        voices.append([span(t),t['speaker'],t.get('voice','รอยืนยัน'),t.get('character',t.get('castRole','—')),t.get('emotion','—'),t['spokenText'],
                       t.get('normalizedPreview','—'),'เทียบ EP005 S03' if t['shotIds'][0]=='S03' else t.get('reuseFrom','—'),REASONS.get(t['role'],t['cache']),t.get('cacheKey','—')])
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
    wb.save(OUT/'EP006_V3_1.xlsx')

def mobile(base,new):
    from html import escape as h
    page=['''<!doctype html><html lang="th"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>EP006 • ส่งผิดตึก</title><style>
*{box-sizing:border-box}body{background:#f2f6f5;color:#143049;margin:0 auto;max-width:790px;
font:17px/1.6 Tahoma,system-ui,sans-serif;padding:16px}header{background:#10334a;color:white;
border-radius:18px;padding:22px}h1{font-size:1.6em;margin:4px 0}h2{font-size:1.15em;margin-top:32px}
nav{display:flex;gap:7px;overflow:auto;position:sticky;top:0;padding:10px 0;background:#f2f6f5}
nav a{white-space:nowrap;color:white;text-decoration:none;background:#09665f;padding:6px 14px;border-radius:30px}
details{border:1px solid #dce5e6;background:white;border-radius:12px;margin:9px 0;padding:12px 15px}
summary{cursor:pointer}summary strong{display:block;font-size:1.15em;margin-top:5px}
small{color:#506377;font-size:14px}b{color:#036458}section{scroll-margin-top:75px}
p{margin:8px 0}aside{background:#fff2dd;color:#61411f;border-radius:8px;padding:10px;margin:12px 0}
</style><header>WHAT IF THAILAND　/　EP006　/　V3.1<h1>ส่งผิดตึก</h1>
51 ช็อต　•　02:29　•　24 fps　•　รอ 00 ตรวจ</header>
<p>อ่านคำเกลาต่อเนื่องด้านล่าง แตะช็อตเพื่อเทียบ V3 และดูคิวผลิต เฟรมรวมปลายทั้งสอง เวลาพูดคือกรอบเป้าหมาย ยังไม่ได้วัด WAV จริง</p>
<aside>ลองอ่านให้จบก่อนเปิดคำกำกับ แล้วเทียบจังหวะ S34 กับ S49 และ S37 กับ S47 ดูว่าคำถามสุดท้ายทำให้คุณลังเลตรงไหน</aside>''']
    page.append('<nav>'+''.join(f'<a href="#{s["id"]}">{s["tc"][:5]} {h(s["scene"].split(" • ")[0])}</a>'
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
                          ('SFX',b['sfx']),('ซิงก์',b['anchor']),('มิกซ์',' • '.join({'noMusic':'งดดนตรี','silence':'เงียบตามเฟรมที่ระบุ'}[v] for v in b['mixNotes'])),('ฉาก / พร็อพ',b['environment']+' '+b['assetNeeds']),('รอไฟล์',', '.join(b['requestedAssets'])),
                          ('สถานะ',b['status']),('เทคเดิม',b.get('reuseFrom')),('ตรวจเพิ่ม',REASONS.get(b['role']))]:
            if val:page.append(f'<p><b>{label}</b>　{h(val)}</p>')
        page.append('</details>')
    (OUT/'EP006_V3_1.html').write_text('\n'.join(page)+ '</section></html>\n',encoding='utf8')

def main():
    rows=parse()
    base,new=[build(rows,v) for v in (False,True)]
    for d,stem in [(base,'EP006_V3'),(new,'EP006_V3_1')]:
        (OUT/(stem+'.json')).write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
    (OUT/'EP006_V3_1.txt').write_text(transcript(new),encoding='utf8')
    excel(base,new)
    mobile(base,new)

if __name__=='__main__':
    main()
