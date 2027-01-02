"""Offline only. python -B build.py from any directory with openpyxl."""
import hashlib,json,re,sys,subprocess,textwrap,wave
from pathlib import Path
import openpyxl as xl
from openpyxl.styles import Alignment,Font,PatternFill
from openpyxl.utils import get_column_letter
out=Path(__file__).resolve().parent
root=out.parents[3]
tools=root/'.agents/skills/wit-production'
sys.path.insert(0,str(tools/'scripts'))
import tts
source=out.parent/'EP001_DIRECTION_V5_PROPOSAL.md'
raw=source.read_bytes()
assert raw==subprocess.check_output(['git','show','fda8474:'+str(source.relative_to(root))],cwd=root)
profiles=json.loads((tools/'voice_profiles.json').read_text())
voice=profiles['characters']['NARRATOR']['voice']
assert voice=='Charon'
assets=[
'บันไดอโศก ราวเปียก มือถือ','รปภ. G01 มือถือ','คลิปอโศก 17:50 มือถือ','ตัวเอก รถไฟ กระจก','ผังอโศก–พร้อมพงษ์',
'รถเมล์ เสา แม่ค้า ลูกชิ้น','รถเมล์ เสา ผู้โดยสาร','ถนน รถไฟฟ้า ราง','ชานชาลาอโศก ประตูรถ ฝูงชน','รปภ. ประตูรถ','วิทยุเทปชมพู สายบัตร','G01 วิทยุ','รปภ. G01 แขนซ้าย','มือถือ นิ้วบังเลนส์','ถนนสุขุมวิท รถติด','ฝูงชน ถนน','รถติด ผู้โดยสาร','ฝูงชน รถติด','G03 ฝูงชน บันได','G03 สายบัตร','G03 ทางขึ้นสถานี','มือถือ ฟีด คลิป S03','โพสต์เตือนอโศก','ผังเส้นทาง E5','บัตร ไฟ ไม้กั้น','ตัวเอก มือถือ','ตัวเอก มือถือ','ผังเส้นทาง','คลิปรถไฟ 17:33','วิทยุเทปชมพู','รปภ. ในรถไฟ','คลิปในรถไฟ','ห้องโดยสาร','ลำโพงรถไฟ ซับบางจาก','ผังหกสถานี','ผัง จุด 2–3','ผัง จุด 4–5','ผัง E5 พร้อมพงษ์','ตัวเอก','E5 ประตู 6/6','คิววิน G03','วิน รถ แถวคน','พื้นปูน ตัวเอก G03','G03 ตัวเอก','G03 สายบัตร','บัตร เทปเหลือง','ภาพคืน F736–742','G03 ตัวเอก','G03 เทปเหลือง ดำ']
modes={'B':('conversational','เล่าสบาย'),'C':('suspense','กดเสียง กระชับ'),'D':('deadpan','มุกหน้านิ่ง'),'F':('whisper','ชิดไมค์'),'PA':('normal','ประกาศเรียบ'),'คนในคลิป':('shocked','ตกใจ ไกล'),'—':('','เงียบพากย์')}
notes={3:'F72 เริ่ม ต่อ S04 ได้ ตรวจคู่ก่อนล็อก',4:'ถามสองทางเท่ากัน ต่อ S05',5:'จบก่อน F204 เว้น 12f ก่อนแตร',18:'จบมุกก่อนเห็นแรงเบียด',33:'งดพากย์ 24f',34:'บางจาก F2064 พร้อมซับ',48:'พัก F3120–3131 เริ่ม คุณ F3132 เน้น ยังยืนรอ',49:'งดพากย์ 48f'}
shots=[]
for i,block in enumerate(re.split('(?m)^### S',raw.decode())[1:],1):
    sid='S'+block[:2]
    assert sid==f'S{i:02}'
    head=block.splitlines()[0][2:].split('·')[0].strip()
    a,b=map(int,re.search(r'F(\d+)–(\d+)',block).groups())
    assert a==(shots[-1]['f1']+1 if shots else 0)
    d=dict(re.findall(r'^\*\*(.*?)\*\*\s+(.+)$',block,re.M))
    line=d['เสียงพูด']
    mode,_,words=line.partition(' ')
    emotion,delivery=modes[mode]
    instructions=re.findall(r'\((.*?)\)',words)
    text=re.sub(r'\([^)]*\) *','',words).strip()
    pause=('ตาม … ' if '…' in text else '')+notes.get(i,'')
    known=mode in ('B','C','D','F')
    n=b-a+1
    def tc(f):return f'{f//1440:02}:{f//24%60:02}+{f%24:02}'
    q=dict(id=sid,frames=n,f0=a,f1=b,tc=tc(a)+'–'+tc(b+1),visual=head,camera=d['กล้อง'],acting=d['การแสดง'],sfx=d['คิวเสียง / ภาพ'],assetNeeds=assets[i-1],sourceLine=line,spokenText=text,role=mode,delivery=' • '.join([delivery]+instructions),pause=pause,voiceBudgetFrames=n-(12 if i in (5,48) else 0) if text else 0,renderReady=False,cache='ไม่มีบท' if not text else 'รอระบุเสียง')
    if known:
        q.update(character='NARRATOR',voice=voice,emotion=emotion,speech=text)
    shots.append(q)
assert len(shots)==49 and b==3239
cues=tts.extract_cues(out.parent,{},dict(id='what_if_thailand'),shots,profiles)
assert len(cues)==sum('speech' in q for q in shots)
for c in cues:
    q=next(x for x in shots if x['id']==c['id'])
    assert c['voice']==voice
    q['cacheKey']=c['cache_key']
    q['normalizedPreview']=c['speech_text']
    wav,meta=tts._cache_paths(tts.default_cache_dir(),c['cache_key'])
    q['cache']='ตรวจ WAV และ metadata' if wav.exists() and meta.exists() else 'ไม่พบในเครื่อง • เช็ก VM'
print(len(cues),len(shots))
for i,name in {3:'มือถือ วิทยุ ประตู',12:'ตัวเอก มือถือ G01',13:'T15 วิทยุ G01 รปภ.',14:'T15 G01 G02 G03 เทปเหลือง',15:'เสา รถเมล์เดิม',16:'แท็กซี่ ทางลอด ฝูงชน',17:'แท็กซี่ กระจก รถข้างกัน',28:'ตัวเอก มือถือ คิววิน',32:'T17 รปภ. ลำโพง',33:'ตัวเอก มือถือ ชายคา ฝน',34:'T17 ห่วงจับ ลำโพง ซับบางจาก',38:'ผัง E5 ป้ายจริง คิววิน'}.items():
    shots[i-1]['assetNeeds']=name
book=xl.Workbook()
book.remove(book.active)
def page(name,widths,headers):
    w=book.create_sheet(name)
    w.append(headers)
    for i,width in enumerate(widths,1):w.column_dimensions[get_column_letter(i)].width=width
    w.freeze_panes='B2'
    w.sheet_view.showGridLines=False
    return w
info=page('00 อ่านก่อน',[28,100],['EP001 • V5','ตรวจรายช็อตก่อนผลิต'])
for row in [
('ล็อกโดย 00','fda8474 • 24 fps • 135 วินาที • F0–3239 รวมปลาย ส่วน TC จบที่จุดเริ่มช็อตถัดไป'),
('วิธีอ่าน','เปิดแผ่น 49 Shots กรองผู้พูดหรือสถานะ ลงผลในช่อง 00 • เวลาพากย์คือกรอบสูงสุดที่วางไว้ ยังไม่ได้วัดเสียงใหม่'),
('เสียงเดิม','G6 R2 Voice mono และ Mix stereo 48 kHz ยาว 145 วินาทีทั้งคู่ • scratch v1.3 ใช้ espeak จึงยังไม่ผูกแทน V5'),
('Cache','ไม่พบแคชหรือ manifest รายคิว V5 ในเครื่องนี้ ตรวจ VM ก่อนสั่งเสียง ใช้คีย์จาก JSON เทียบทั้ง WAV และ metadata'),
('Google TTS','Charon • B/C/D/F เป็นแนวอ่านของผู้เล่า emotion เป็นค่าจับคู่เสนอให้ตรวจ เทียบข้อความผ่านพจนานุกรมในแผ่น TTS ห้ามส่งคำกำกับไปอ่าน'),
('ต้องยืนยัน','S02 คนในคลิป และ S34 PA ขาดชื่อ preset • S03 อาจกินเข้า S04 คงคำเต็ม S05 ไม่ใช้ประโยคย่อ • S48 ต้องตรวจ waveform ให้พักตรงเฟรม'),
('OneScene','HOLD ทุกช็อตจนตรวจฉาก V5 และเสียงรวม รายการ asset คือสิ่งที่ต้องใช้ ยังไม่ยืนยันไฟล์หรือสิทธิ์ อย่าใช้คัต V2 แทน V5'),
('ตรวจซ้ำ','JSON เป็นแผนส่งต่อเท่านั้น shots สำหรับตรวจด้วย extract_cues และ beats สำหรับจับช่วงเวลา ไม่ใช่ scene.json สำเร็จ')]:
    info.append(row)
for a,b,note in re.findall(r'^\| S(\d+)–(\d+) \| (.*?) \|',raw.decode(),re.M):
    info.append([f'S{a}–{b}',note])
w=page('49 Shots',[10,22,16,12,32,43,19,18,28,31,15,52,48,45,32,27,26,21],['Shot','TC @24','Frame','ช็อต (วิ)','ภาพ','คำพูดเท่านั้น','ผู้พูด','Preset','อารมณ์ / จังหวะ','จุดพัก / ซิงก์','พากย์ (วิ)','Motion / Expression','Camera','SFX / ภาพ','Asset ที่ต้องใช้','แคช','Render','00 ตรวจ'])
v=page('TTS',[10,48,48,48,29],['Shot','บรรทัดต้นฉบับ','คำพูด','หลังใช้พจนานุกรม • ตรวจเทียบ','สถานะ'])
for q in shots:
    sid=q['id']
    state='HOLD • ตรวจภาพและมิกซ์' if not q['spokenText'] else ('HOLD • ภาพและ WAV' if 'voice' in q else 'HOLD • ขาด preset และภาพ')
    q['status']=state
    q['speaker']='ผู้เล่า '+q['role'] if 'voice' in q else q['role']
    w.append([sid,q['tc'],f"{q['f0']}–{q['f1']}",q['frames']/24,q['visual'],q['spokenText'] or '—',q['speaker'],q.get('voice','รอยืนยัน' if q['spokenText'] else '—'),q['delivery'],q['pause'] or '—',round(q['voiceBudgetFrames']/24,3),q['acting'],q['camera'],q['sfx'],q['assetNeeds'],q['cache'],state,''])
    if q['spokenText']:
        v.append([sid,q['sourceLine'],q['spokenText'],q.get('normalizedPreview','รอ preset'),q['cache']])
assert v.max_row==40
for sheet in book:
    sheet.auto_filter.ref=sheet.dimensions
    for r,row in enumerate(sheet.rows,1):
        sheet.row_dimensions[r].height=36 if r==1 else (82 if sheet==info else 128)
        for cell in row:
            cell.font=Font(name='Tahoma',size=11,bold=r==1 or cell.column==1,color='FFFFFF' if r==1 else '153451')
            cell.alignment=Alignment(wrap_text=True,vertical='center')
            cell.fill=PatternFill('solid',fgColor='123650' if r==1 else 'FFE0A8' if str(cell.value).startswith('HOLD') else ('E4F4F3' if r%2==0 else 'F7FAFD'))
book.save(out/'EP001_V5.xlsx')
data=dict(id='EP001',version='V5',source=str(source.relative_to(root)),sha256=hashlib.sha256(raw).hexdigest(),commit='fda8474',fps=24,totalFrames=3240,gate='HOLD',tts=dict(enabled=False,model=profiles['defaults']['model'],pending=['S02','S34']),shots=shots,beats=[{k:q[k] for k in ('id','f0','f1')} for q in shots],review=list(info.values)[1:])
(out/'EP001_V5.json').write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
