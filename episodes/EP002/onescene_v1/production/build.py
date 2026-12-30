"""EP002 offline review. No TTS synthesis, rendering, or repository changes outside production/."""
import csv
import hashlib
import json
import re
import sys
import wave
from collections import defaultdict
from pathlib import Path

OUT = Path(__file__).resolve().parent
EP = OUT.parents[1]
ROOT = OUT.parents[3]
sys.path.insert(0,str(ROOT/'.agents/skills/wit-production/scripts'))
import tts

SRC = OUT.parent/'EP002_STORY_V4_PROPOSAL.md'
RAW = SRC.read_bytes()
assert hashlib.sha256(RAW).hexdigest() == 'db13826fe72860f94b7cf028169078e9dab95b1d78bc6b8aac61d1f2af1416f7'
SERIES = dict(voiceSeries='what_if_thailand', fps=24, width=1080, height=1920)
LEGACY = [EP/'audio/ep002_voice_plan.json', EP/'r03/audio/episode.json']
# Merge only the missing motorbike profile from the earlier cast.
PROFILES = tts.load_profiles(episode_dir=LEGACY[1].parent)
WIN = tts.load_profiles(episode_dir=LEGACY[0].parent)['characters']['WIN_MOTO']
OVERRIDES = {'characters': {'WIN_MOTO':WIN}}
PROFILES['characters'].update(OVERRIDES['characters'])
CAST = {'คนขับ A':'TAXI', 'ฟ้าใส':'FASAI', 'ป้าจิ๋ม':'AUNTIE_JIM',
        'วิน':'WIN_MOTO','เสื้อฟ้า':'G03_WORKER','PA':'HOSPITAL_PA',
        'พยาบาล':'NURSE', 'B':'NARRATOR','D':'NARRATOR','F':'NARRATOR'}
UNCAST = {'คนขับ B','ลูก','เสื้อเทา','เสื้อส้ม','เพื่อน','วิทยุ รปภ.'}
LABELS = {'B':'ผู้เล่า B','D':'ผู้เล่า D','F':'ผู้เล่า F','PA':'เสียงตามสาย',
          'เสื้อฟ้า':'G03 เสื้อฟ้า','เสื้อเทา':'G02 เสื้อเทา','เสื้อส้ม':'G01 เสื้อส้ม',
          'ลูก':'ลูกป้าจิ๋ม','เพื่อน':'เพื่อนร่วมกะ'}
ART = {'taxi':'episodes/EP002/art/props/taxi_green_yellow_clean.png',
       'pink':'creative/environments/handoff/b01/vehicles_v02/B02_taxi/props/taxi_pink_vios.png',
       'rain':'episodes/EP002/art/effects/rain_overlay.svg',
       'reader':'episodes/EP002/art/props/factory_badge_scanner.svg',
       'brake':'episodes/EP002/art/opening/brake_light_glow_overlay.svg'}
PREFS = {'taxi':[1,2,3,4,5,9,10,20,21,22,30,31,32,33,34,35,36],
         'pink':[5,6,7,8], 'rain':[1,2,3,4,5,6,7,8,9,10,30,31,34,35],
         'reader':[48,49,50,51], 'brake':[2,20,31]}
EXTRA_PAUSE={52:6}
GROUPS = {11:2,15:2,33:2,37:2}
ANCHORS = {1:'F36 เงาเงย • F60 เบาะยุบ • F71 ต่อ F1800',
           2:'F72–143 WHAT IF THAILAND • ถ้าใช้ Signature B ต้องตัดคำซ้ำ',
           15:'F816–827 = EP001 S49 F3227–3238 • หลัง F828 จึงเผยหน้า',
           17:'เสียงนำหน้าวิน 3f ภายในช็อต',18:'เว้นท้าย 8f',20:'ไฟเลี้ยวเริ่ม F1098',
           24:'F1440–1463 เลข 085 ชัด',29:'ไฟเลี้ยวเริ่ม F1794',30:'กลับระยะ F71',
           39:'081 ตรงคำว่า หนึ่ง',41:'ลมเบรกเข้าปลายวลี',
           43:'F2640–2651 ค้าง 084 • F2652 ปล่อยกระดาษ',
           46:'F2844–2855 เงียบ 12f',50:'F3108 บี๊บเดียวหลังเสียงพูด',
           52:'F3222–3227 พัก 6f • F3260–3263 ดำ',
           53:'F3270 ติ๊ง • F3272–3355 แชต • F3300 เงาวิ่ง • F3312–3355 วิทยุ • F3356–3359 ดำ'}
OLD_NOTES={3:'เรียกคันแรกผ่านฝน',14:'บอกข้อเท็จจริงแบบเพื่อน',16:'ถามตัวเอก ไม่ได้ถามวินโดยตรง',22:'รับคำว่าเดิน เน้นแซง',31:'กดเสียงตอนเห็นตาขาว',20:'พักหลัง ข้างล่าง แล้วชี้คอขวด',
           37:'เปลี่ยนเป็นไฟเขียวท้ายวลี',38:'เว้นหลัง ไฟเขียว แล้วปล่อยเสียงเท้า',
           40:'ปลอบคนที่ลุกให้',41:'ลมเบรกเข้าท้ายคำว่า พี่',42:'ฝืนยิ้มหลัง อีกวันเดียว เว้นก่อนบอกเหตุผล'}
def read_json(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))

def history():
    old = defaultdict(list)
    for p in LEGACY:
        data=read_json(p)
        cs=tts.extract_cues(p.parent,data,data['series'],data['shots'],tts.load_profiles(episode_dir=p.parent))
        for c in cs:
            old[c['cache_key']].append(c['id'])
    return old

def parse():
    with (OUT/'direction.tsv').open(encoding='utf8') as f:
        guide=list(csv.DictReader(f,delimiter='\t'))
    src=RAW.decode().splitlines()
    rows=[]
    for line in src:
        if re.match(r'^## \d\d:',line):
            scene=line.split(' · ')[-1]
        if not line.startswith('| **S'):
            continue
        clock,place,script,cam,acting,sound=[s.strip() for s in line.split('|')[1:-1]]
        sid,tc,frames=clock.replace('**','').split('<br>')
        a,b=map(int,frames[1:].split('–'))
        n=len(rows)+1
        g=guide[n-1]
        assert sid==g['shot']==f'S{n:02d}' and a==(rows[-1]['f1']+1 if rows else 0)
        stamp=lambda f:f'{f//1440:02}:{f//24%60:02}+{f%24:02}'
        assert tc==stamp(a)+'–'+stamp(b+1)
        lead,tail=int(g['lead']),int(g['tail'])
        role='—' if script=='—' else next(k for k in CAST.keys()|UNCAST if script.startswith(k+' '))
        old=re.sub(r'\([^)]*\) *','',script[len(role):]).strip()
        new=g['revision'] if g['revision']!='=' else old
        assert bool(new)==bool(old) and not re.search(r'[()]',new)
        files=[ART[k] for k in ART if n in PREFS[k]]
        env=g['environment']
        if env!='—':
            files.insert(0,f'creative/environments/handoff/{env}/scene.json')
        assert all((ROOT/path).is_file() for path in files)
        fx,ref=sound.rsplit(' · ',1)
        rows.append(dict(id=sid,scene=scene,tc=tc,f0=a,f1=b,frames=b-a+1,visual=place,camera=cam,
            acting=acting,sfx=fx,ref=ref.strip('*'),sourceLine=script,role=role,speaker=LABELS.get(role,role),
            old=old,new=new,direction=g['delivery'],emotion=g['emotion'],lead=lead,tail=tail,
            anchor=ANCHORS.get(n,''),assetNeeds=g['assetNeeds'],environment=env,candidateFiles=files,
            renderReady=False))
    assert len(rows)==len(guide)==53 and rows[-1]['f1']==3359
    return rows

def build(rows, revision, previous):
    ver='V4.1' if revision else 'V4'
    shots=[]
    for i,row in enumerate(rows,1):
        s=row.copy()
        old,new=s.pop('old'),s.pop('new')
        text=new if revision else old
        if not revision:
            s['direction']=OLD_NOTES.get(i,s['direction'])
        s['spokenText']=text
        if not revision and i==14:
            s['emotion']='conversational'
        if i==52:
            s['pauseFrames']=[[3222,3227]]
        s['pause']=pause(s)
        if i==52:
            s['pause']+=' • F3222–3227'
        if i==53:
            s['pause']+=' • พูดใน 44f'
        s['timingNote']='ตรวจจาก WAV จริงที่ 1×' if i in (1,2,3,5,7,13,26,33,34,38,42,45,46,50,52,53) else ''
        s['voiceBudgetFrames']=s['frames']-s['lead']-s['tail']-EXTRA_PAUSE.get(i,0) if text else 0
        s['voiceWindow']=[s['f0']+s['lead'],s['f1']-s['tail']] if text else None
        assert not text or s['voiceBudgetFrames']>0
        shots.append(s)
    takes=[]
    i=0
    while i<len(shots):
        span=shots[i:i+GROUPS.get(i+1,1)]
        head,last=span[0],span[-1]
        role=head['role']
        assert all(s['role']==role for s in span)
        text=' '.join(s['spokenText'] for s in span)
        ident='EP002_'+ver.replace('.','')+'_'+head['id']
        t=dict(id=ident,shotIds=[s['id'] for s in span],f0=head['f0'],f1=last['f1'],
               frames=sum(s['frames'] for s in span),delay=head['lead'],speaker=head['speaker'],role=role,
               spokenText=text,voiceBudgetFrames=sum(s['voiceBudgetFrames'] for s in span),
               direction=' / '.join(s['direction'] for s in span))
        if role in CAST:
            t.update(character=CAST[role],speech=text,emotion=head['emotion'],
                     voice=PROFILES['characters'][CAST[role]]['voice'])
        for s in span:
            s['takeId']=ident
            s['character']=t.get('character')
            s['voice']=t.get('voice')
            s['status']='HOLD • ฉากและมิกซ์' if not text else ('HOLD • ฉากและ WAV' if 'voice' in t else 'HOLD • รอระบุเสียงและฉาก')
        takes.append(t)
        i+=len(span)
    cues=tts.extract_cues(OUT/ver,{},SERIES,takes,PROFILES)
    found={c['id']:c for c in cues}
    for t in takes:
        if 'speech' not in t:
            t['cache']='รอยืนยันเสียง' if t['spokenText'] else 'เว้นพากย์'
            continue
        c=found[t['id']]
        assert c['shot_start']==t['f0'] and c['voice']==t['voice'] and c['raw_text']==t['spokenText']
        key=c['cache_key']
        wav,meta=tts._cache_paths(tts.default_cache_dir(),key)
        t.update(cacheKey=key,legacyIds=previous.get(key,[]),normalizedPreview=c['speech_text'])
        t['cache']='ไม่พบในเครื่อง • ตรวจ VM'
        if wav.exists() or meta.exists():
            t['cache']='พบไม่ครบ • ตรวจ VM'
            if wav.exists() and meta.exists():
                try:
                    with wave.open(str(wav)) as w:
                        t['cachedSeconds']=w.getnframes()/w.getframerate()
                    t['cache']='พบไฟล์ • ตรวจ metadata และฟัง' if t['cachedSeconds'] else 'ไฟล์ว่าง'
                except (wave.Error,EOFError):
                    t['cache']='ตรวจ WAV'
    assert len(cues)==sum('speech' in t for t in takes)
    return dict(id='EP002',version=ver,gate='HOLD',scriptStatus='PROPOSAL' if revision else 'OWNER_SELECTED_BASE',
        source=str(SRC.relative_to(ROOT)),commit='fda8474',sourceSHA256=hashlib.sha256(RAW).hexdigest(),
        series=SERIES,fps=24,totalFrames=3360,frameConvention='f0,f1 inclusive; tc end exclusive',
        tts=dict(enabled=False,input='takes',model=PROFILES['defaults']['model'],
                 profiles='episodes/EP002/r03/audio/voice_profiles.json',
                 unresolved=[s['id'] for s in shots if s['spokenText'] and not s['voice']],
                 note='Only take.speech is eligible. Pending roles have no speech key. Preserve silent entries for timing.'),
        voice_overrides=OVERRIDES,shots=shots,takes=takes,beats=[{k:s[k] for k in ('id','f0','f1')} for s in shots])

REASONS={
 'คนขับ B':'รถชมพู ต้องต่างจาก TAXI รถ A ไม่มี preset ยืนยันของ B',
 'เสื้อเทา':'G02 ยังเป็นคนตอนขอขึ้นรถ ห้ามใช้เสียงขู่แทน',
 'ลูก':'R03 ใช้ SIDE_DRIVER กับคนขับข้างรถ ยังไม่ยืนยันว่าเป็นลูกป้าจิ๋มใน V4',
 'เสื้อส้ม':'G01 ผู้สูงวัย ไม่มี preset เจาะจงกับบทนี้',
 'เพื่อน':'ผู้ช่วยแตะบัตรเป็นอีกคน ห้ามใช้ G03_WORKER ซ้ำ',
 'วิทยุ รปภ.':'ยามโรงงานต่อ EP003 เสียงผ่านวิทยุ ไม่ใช่เสียงอ่านข้อความ LINE'}
def pause(s):
    if not s['spokenText']:
        return f"เว้นคำพูด {s['frames']}f"
    p=[]
    if s['lead']:p.append(f"ต้น {s['lead']}f")
    if '…' in s['spokenText']:p.append('พักตาม …')
    if s['tail']:p.append(f"ท้าย {s['tail']}f")
    return ' • '.join(p) or 'ต่อเนื่อง'
def secs(n):
    return round(n/24,3)
def span(t):
    return '–'.join(dict.fromkeys([t['shotIds'][0],t['shotIds'][-1]]))

def transcript(plan):
    lines=['EP002  วันนี้ห้ามขาดงาน   /   '+plan['version']+'   /   00 ตรวจคำอ่าน',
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
    info=page('00 เริ่มที่นี่',[('EP002 • 24 fps',30),('วันนี้ห้ามขาดงาน    /    53 ช็อต    /    02:20    /    HOLD',96)])
    notes=[
        ('บทที่ 00 ระบุ','V4 @fda8474 คงคำเดิม แยกผู้พูดกับวงเล็บออกจากคำอ่าน เก็บบรรทัดต้นฉบับไว้ใน JSON และชีตเทียบ'),
        ('ข้อเสนอ V4.1','แก้เฉพาะคำพูด คงภาพ เฟรม และเหตุการณ์ เปิด 01 เพื่ออ่านต่อเนื่อง ลงผลที่ 02 ทีละช็อต ค่าใน Excel ยังไม่เปลี่ยน JSON'),
        ('กรอบเวลา','TC นาที:วินาที+เฟรม จบก่อนจุดถัดไป • F รวมปลายทั้งสอง • ตัวเลขเป็นกรอบเป้าหมาย ยังไม่มี WAV วัดจริง • สองคำสั่งพักตรงกันให้เว้นครั้งเดียว'),
        ('เสียง','45 ช็อตมีบท อีก 8 ช็อตเว้นพูด รวมเป็น 41 เทค ใช้ takes ทั้งชุดรวมช่วงเงียบ ห้ามเจนแยกจาก shots ซ้ำ • S11–12, 15–16, 33–34, 37–38 อ่านข้ามคัต'),
        ('โปรไฟล์','ใช้โปรไฟล์ R03 ทับค่าเริ่มต้น ดึงเฉพาะ WIN_MOTO จากแผนเก่า 33 เทคระบุเสียงได้ อีก 8 เทคเก็บคำพูดแต่กันระบบเลือกเสียงอัตโนมัติ ดูชีต 05'),
        ('แคช','ตรวจแผนเสียงเดิม 23+36 คิว พบคีย์ R03 ตรง S03–04 ของ V4.1 ยังไม่พบ WAV ในเครื่องนี้ ให้ตรวจไฟล์ VM ก่อนเจน ห้ามนำเสียงมาวางด้วยเลขช็อตอย่างเดียว'),
        ('S02 • Signature','Charon B เดิม 1.125s เป็นไฟล์อ้างอิงเท่านั้น ถ้าเลือกใช้จะเหลือ 45f สำหรับส่วนท้าย ห้ามซ้อน “ถ้าเกิดว่า” ห้ามยกประโยคเก่า R03 ทั้งก้อน'),
        ('รอยต่อ','S15 ต่อ EP001 S49 12f • S32 เสียงขู่ครั้งเดียว • S43 ทิ้ง 084 เท่านั้น • S50 ไฟและบี๊บ F3108 • S53 ให้ EP003 เปิดด้วยเสียงโซ่'),
        ('ภาพและสิทธิ์','ไฟล์ฉากและพร็อพที่ตรวจพบเป็นตัวเลือก ยังต้องตรวจภาพจริง การจัดชั้น สิทธิ์ และตำแหน่งมือ T47 ปรับเวลาเป็น 22:30–22:45 ป้ายเหตุการณ์สมมติ S01, S11–13, S53'),
        ('ก่อน Render','รอ 00 ตรวจบท ตรวจ preset/แคช ซิงก์ WAV ซับ ฉากและการแสดง ยังไม่ได้เรียกบริการหรือ Render ไฟล์ JSON เป็นแผนส่งต่อเท่านั้น')]
    for v in notes:info.append(v)
    read=page('01 อ่านต่อเนื่อง',[('ช็อต',16),('ผู้พูด',20),('V4.1 • คำอ่าน',60),('วิธีเล่าและจุดหยุด',60),('กรอบเสียง s',14)])
    for t in new['takes']:
        read.append([span(t),t['speaker'],t['spokenText'] or '—',t['direction'],secs(t['voiceBudgetFrames'])])
    compare=page('02 เทียบและตรวจ',[('ID',10),('TC',22),('ผู้พูด',18),('V4 ต้นฉบับรวมคำกำกับ',48),('V4.1 คำพูด',44),('การแก้',15),('ผล 00',19),('หมายเหตุ 00',35)],'C2')
    for a,b in zip(base['shots'],new['shots'],strict=True):
        compare.append([a['id'],a['tc'],a['speaker'],a['sourceLine'],b['spokenText'] or '—','เกลา' if a['spokenText']!=b['spokenText'] else 'คงเดิม','รอตรวจ',''])
    dv=DataValidation(type='list',formula1='"รอตรวจ,ใช้ V4,ใช้ V4.1,ขอแก้"',allow_blank=False)
    compare.add_data_validation(dv)
    dv.add('G2:G54')
    for num,plan in [(3,new),(4,base)]:
        ws=page(f"0{num} Shot List {plan['version']}",list(zip(
            ['ID','TC @24','เฟรม','ช็อต s','ภาพ • สถานที่','คำพูดเท่านั้น','ผู้พูด','Voice','อารมณ์และจังหวะ','เว้นวรรค','กรอบเสียง s','เฟรมเสียง','Motion / Expression','Camera','Sound Effect','Asset ที่ต้องใช้','BG เสนอ','คิวซิงก์','เทค','พร้อม Render'],
            [10,22,16,11,33,44,18,19,45,23,13,17,52,50,45,49,14,42,22,29])), 'C2')
        for s in plan['shots']:
            ws.append([s['id'],s['tc'],f"{s['f0']}–{s['f1']}",secs(s['frames']),s['scene']+' • '+s['visual'],
                       s['spokenText'] or '—',s['speaker'],s['voice'] or ('รอยืนยัน' if s['spokenText'] else '—'),
                       s['direction'],pause(s),secs(s['voiceBudgetFrames']),'–'.join(map(str,s['voiceWindow'] or [])) or '—',
                       s['acting'],s['camera'],s['sfx'],s['assetNeeds'],s['environment'],' '.join([s['anchor'],s['timingNote']]).strip(),s['takeId'],s['status']])
    voices=page('05 เสียงและแคช',[('ช็อต',16),('บท',18),('เสียง',19),('Character',22),('อารมณ์',18),('V4.1 คำอ่าน',50),('หลังพจนานุกรม',50),('พบคีย์ตรง',28),('สถานะ • รายการรอ',48),('Cache key',76)])
    for t in new['takes']:
        if not t['spokenText']:continue
        voices.append([span(t),t['speaker'],t.get('voice','รอยืนยัน'),t.get('character','—'),t.get('emotion','—'),t['spokenText'],
                       t.get('normalizedPreview','—'),', '.join(t.get('legacyIds',[])) or '—',REASONS.get(t['role'],t['cache']),t.get('cacheKey','—')])
    art=page('06 ฉากและตัวละคร',[('ID',10),('อุปกรณ์และคน',55),('ไฟล์ที่พบ • ต้องตรวจความเหมาะสมก่อนใช้',88)])
    for s in new['shots']:
        art.append([s['id'],s['assetNeeds'],'\n'.join(s['candidateFiles']) or 'รอกราฟิกหน้าจอ'])
    for sheet in wb:
        sheet.auto_filter.ref=sheet.dimensions
        sheet.sheet_properties.tabColor='D48A21' if sheet==compare else '077772'
        for i,row in enumerate(sheet.rows):
            sheet.row_dimensions[i+1].height=38 if not i else (126 if sheet.title.startswith(('03','04')) or sheet==art else 84)
            for c in row:
                shade='11394F' if i==0 else ('EDF6F7' if i%2 else 'FAFCFF')
                if i and (c.value in ('รอตรวจ','รอยืนยัน') or str(c.value).startswith('HOLD')):shade='FFE4BF'
                if i and sheet==compare and c.column==5 and row[5].value=='เกลา':shade='CFF2E6'
                c.fill=PatternFill('solid',fgColor=shade)
                c.font=Font(name='Tahoma',size=11,bold=not i or c.column==1,color='FFFFFF' if not i else '16344A')
                c.alignment=Alignment(vertical='center',wrap_text=True)
    wb.save(OUT/'EP002_V4_1.xlsx')

def mobile(base,new):
    from html import escape as h
    page=['''<!doctype html><html lang="th"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>EP002 • วันนี้ห้ามขาดงาน</title><style>
*{box-sizing:border-box}body{background:#f2f6f5;color:#143049;margin:0 auto;max-width:790px;
font:17px/1.6 Tahoma,system-ui,sans-serif;padding:16px}header{background:#10334a;color:white;
border-radius:18px;padding:22px}h1{font-size:1.6em;margin:4px 0}h2{font-size:1.15em;margin-top:32px}
nav{display:flex;gap:7px;overflow:auto;position:sticky;top:0;padding:10px 0;background:#f2f6f5}
nav a{white-space:nowrap;color:white;text-decoration:none;background:#09665f;padding:6px 14px;border-radius:30px}
details{border:1px solid #dce5e6;background:white;border-radius:12px;margin:9px 0;padding:12px 15px}
summary{cursor:pointer}summary strong{display:block;font-size:1.15em;margin-top:5px}
small{color:#506377;font-size:14px}b{color:#036458}section{scroll-margin-top:75px}
p{margin:8px 0}aside{background:#fff2dd;color:#61411f;border-radius:8px;padding:10px;margin:12px 0}
</style><header>WHAT IF THAILAND　/　EP002　/　V4.1<h1>วันนี้ห้ามขาดงาน</h1>
53 ช็อต　•　02:20　•　24 fps　•　รอ 00 ตรวจ</header>
<p>อ่านคำเกลาต่อเนื่องด้านล่าง แตะช็อตเพื่อเทียบ V4 และดูคิวผลิต เฟรมรวมปลายทั้งสอง เวลาพูดคือกรอบเป้าหมาย ยังไม่ได้วัด WAV จริง</p>''']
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
<aside>V4　{h(a["sourceLine"])}</aside>
<p>F{b["f0"]}–{b["f1"]}　•　ช็อต {secs(b["frames"])} วิ　•　คำพูด {secs(b["voiceBudgetFrames"])} วิ</p>''')
        for label,val in [('เสียง',voice+' • '+b['takeId']),('จังหวะ',b['direction']),('พัก',b['pause']),
                          ('ภาพ',b['visual']),('การแสดง',b['acting']),('กล้อง',b['camera']),
                          ('SFX',b['sfx']),('ซิงก์',b['anchor']),('ฉาก / พร็อพ',b['environment']+' '+b['assetNeeds']),
                          ('สถานะ',b['status']),('ตรวจเพิ่ม',REASONS.get(b['role']))]:
            if val:page.append(f'<p><b>{label}</b>　{h(val)}</p>')
        page.append('</details>')
    (OUT/'EP002_V4_1.html').write_text('\n'.join(page)+ '</section></html>\n',encoding='utf8')

def main():
    previous=history()
    rows=parse()
    base,new=[build(rows,r,previous) for r in (False,True)]
    for plan,name in [(base,'EP002_V4'),(new,'EP002_V4_1')]:
        (OUT/(name+'.json')).write_text(json.dumps(plan,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
    (OUT/'EP002_V4_1.txt').write_text(transcript(new),encoding='utf8')
    excel(base,new)
    mobile(base,new)

if __name__=='__main__':
    main()
