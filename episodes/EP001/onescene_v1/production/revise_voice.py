"""Build V5.1 for review using the frozen V5 shot list. No network or synthesis."""
import csv
import hashlib
import json
from pathlib import Path
import sys

import openpyxl
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

HERE = Path(__file__).resolve().parent
TOOLS = HERE.parents[3] / '.agents/skills/wit-production'
sys.path.insert(0, str(TOOLS / 'scripts'))
import tts

base = json.loads((HERE / 'EP001_V5.json').read_text())
source = HERE / 'EP001_V5_1.tsv'
profiles = json.loads((TOOLS / 'voice_profiles.json').read_text())
modes = {'B': 'conversational', 'C': 'suspense', 'D': 'deadpan', 'F': 'whisper'}
shots, takes, paragraphs = [], [], []
# Only the spoken take is continuous. Timing per shot remains a subtitle guide.
with source.open(encoding='utf8') as f:
    rows = csv.reader(f, delimiter='\t')
    next(rows)
    for start, role, text, delivery in rows:
        assert int(start) == len(shots)+1
        parts = text.split('|')
        group = base['shots'][len(shots):len(shots)+len(parts)]
        assert len(group)==len(parts)
        first, last = group[0], group[-1]
        line = ' '.join(parts).strip()
        assert (role == '—') == (not line)
        sid = first['id']
        tid = 'V51_'+sid
        name = 'ผู้เล่า' if role in modes else role
        preset = 'Charon' if role in modes else ('รอยืนยัน' if line else '—')
        reserved = {'S03':12,'S27':5,'S48':12}.get(sid,0)
        length = last['f1']-first['f0']+1
        take = dict(id=tid, first=sid, last=last['id'], f0=first['f0'], f1=last['f1'],
                    frames=length, voiceBudgetFrames=length-reserved if line else 0,
                    role=role, speaker=name, delivery=delivery, spokenText=line, preset=preset)
        if role in modes:
            take.update(speech=line,character='NARRATOR',voice=preset,emotion=modes[role])
        if line:
            paragraphs.append((name+' • ' if role not in modes else '')+line)
        takes.append(take)
        for original,part in zip(group,parts):
            shot={k:original[k] for k in ('id','frames','f0','f1','tc','visual','camera','acting','sfx','assetNeeds')}
            if shot["id"] == "S07":
                shot["sfx"] = "ประตูพับหลังคำว่า ที่เดิมเลย"
            shot.update(takeId=tid,spokenText=part,role=role,speaker=name,delivery=delivery,
                        renderReady=False,status='HOLD',previousText=original['spokenText'])
            assert bool(part)==bool(original['spokenText'])
            shots.append(shot)

assert len(shots)==49 and sum(t['frames'] for t in takes)==3240
assert all(s['f0']==sum(x['frames'] for x in shots[:i]) and s['f1']==s['f0']+s['frames']-1
           for i,s in enumerate(shots))
assert [t['first'] for t in takes if t['preset']=='รอยืนยัน']==['S02','S34']
assert shots[32]['frames']==24 and shots[33]['f0']==2016 and shots[47]['f0']==3072
cues=tts.extract_cues(HERE/'V51',{},dict(id='what_if_thailand'),takes,profiles)
lookup={c['id']:c for c in cues}
assert set(lookup)=={t['id'] for t in takes if t.get('speech')}
cache=tts.default_cache_dir()
for t in takes:
    if t['id'] in lookup:
        c=lookup[t['id']]
        assert c['shot_start']==t['f0'] and c['voice']=='Charon'
        wav,meta=tts._cache_paths(cache,c['cache_key'])
        t.update(normalizedPreview=c['speech_text'],cacheKey=c['cache_key'],
                 cache='ตรวจไฟล์ก่อนใช้' if wav.exists() and meta.exists() else 'ไม่พบในเครื่อง • ตรวจ VM')

plan=dict(id='EP001',version='V5.1',gate='HOLD',base='fe8b323',source=source.name,
          sha256=hashlib.sha256(source.read_bytes()).hexdigest(),fps=24,totalFrames=3240,
          tts=base['tts']|dict(input='takes',enabled=False),takes=takes,shots=shots,beats=base['beats'],
          anchors={'stopBeforeHorn':204,'paBangChak':2064,'pauseInclusive':[3120,3131],'resumeKhun':3132})
(HERE/'EP001_V5_1.json').write_text(json.dumps(plan,ensure_ascii=False,indent=2)+'\n')
(HERE/'EP001_V5_1.txt').write_text('EP001 • หกโมงเย็นที่อโศก — V5.1 รอรีวิว\n\n'+'\n\n'.join(paragraphs)+'\n')

wb=openpyxl.Workbook()
wb.remove(wb.active)
def sheet(name, widths, headers):
    ws=wb.create_sheet(name)
    ws.append(headers)
    for i,w in enumerate(widths,1):
        ws.column_dimensions[get_column_letter(i)].width=w
    ws.freeze_panes='B2'
    ws.sheet_view.showGridLines=False
    return ws

a=sheet('อ่านต่อเนื่อง',[16,19,62,44,15,20],['V5.1 • HOLD','ผู้พูด / โทน','คำอ่านทั้งเทค','กำกับและเว้นจังหวะ','กรอบเสียง (วิ)','00 ตรวจ'])
b=sheet('เทียบ 49 ช็อต',[11,22,17,12,36,40,16,17,16,42,50,50,46,34,15,20],
        ['Shot','TC ออกไม่รวม','เฟรมรวมปลาย','ช็อต (วิ)','V5 เดิม','V5.1 • แนวซับ','เทค','ผู้พูด','เสียง','วิธีอ่านทั้งเทค','ภาพและกล้อง','การแสดง','SFX / ภาพ','Asset','Render','00 ตรวจ'])
v=sheet('TTS',[17,18,17,54,54,17,26,43],['เทค','Frame','Preset','คำพูด','พจนานุกรม TTS','กรอบเสียง (วิ)','Cache','กำกับ'])
for t in takes:
    span=t['first'] if t['first']==t['last'] else t['first']+'–'+t['last']
    sec=round(t['voiceBudgetFrames']/24,3)
    a.append([span,'ผู้เล่า '+t['role'] if t['role'] in modes else t['speaker'],t['spokenText'] or '—',t['delivery'],sec])
    if t['spokenText']:
        v.append([t['id'],f"{t['f0']}–{t['f1']}",t['preset'],t['spokenText'],t.get('normalizedPreview','รอยืนยันเสียง'),sec,t.get('cache','รอระบุเสียง'),t['delivery']])
byid={t['id']:t for t in takes}
for s in shots:
    t=byid[s['takeId']]
    b.append([s['id'],s['tc'],f"{s['f0']}–{s['f1']}",s['frames']/24,s['previousText'] or '—',s['spokenText'] or '—',
              t['id'],t['speaker'],t['preset'],s['delivery'],s['visual']+' • '+s['camera'],s['acting'],s['sfx'],s['assetNeeds'],'HOLD'])
notes=sheet('ส่งต่อ',[23,90],['EP001 • 24 fps','135 วินาที • 49 ช็อต • รอตรวจคำอ่านและทดสอบเทคจริง'])
for row in [('บท','แก้คำเล่าจาก V5 เท่านั้น คงภาพและเฟรมเดิม ช่องคำอ่านต่อเนื่องใช้ฟังจังหวะในใจ ขอบซับรายช็อตยังต้องปรับตาม WAV'),
            ('เสียง','ใช้ takes รวมช่วงเงียบกับ extract_cues เพื่อรักษาเวลา ไม่อ่านซ้ำจาก shots ช่องกรอบเสียงคือเพดานต่อเทค ยังไม่มีความยาวจริง'),
            ('ก่อนผลิต','ตรวจ cache บน VM ก่อนเจนทุกครั้ง แยกโฟลเดอร์เสียง V51 ห้ามแทน WAV เดิมตามเลขช็อต ยืนยันเสียงคนในคลิปกับ PA ก่อนส่งจริง'),
            ('ภาพ','ปรับซับและข้อความโพสต์ S23 ให้ตรงบทใหม่ ไม่สปอยล์บางจากก่อน F2064 ใช้คิวใหม่ S07 ที่เดิมเลย และ S45 คุ้นไหมครับ'),
            ('คิว S48','F3072–3119 ถามสั้น หยุด F3120–3131 ต่อคำว่า คุณ F3132 จบก่อน F3192 ปล่อย 48f ท้ายให้ภาพทำงาน'),
            ('สถานะ','แผนตรวจรับ ไม่ใช่ scene.json สำเร็จ ตรวจเสียง ภาพ สิทธิ์และซิงก์ก่อนผลิต')]:
    notes.append(row)
for ws in wb:
    ws.auto_filter.ref=ws.dimensions
    for i,row in enumerate(ws.rows):
        ws.row_dimensions[i+1].height=36 if not i else (126 if ws==b else 85)
        for cell in row:
            cell.font=Font(name='Tahoma',size=11,bold=not i or cell.column==1,color='FFFFFF' if not i else '173448')
            cell.alignment=Alignment(wrap_text=True,vertical='center')
            bg='154659' if not i else ('FFF2CE' if cell.value in ('HOLD','รอยืนยัน') else ('E6F4EF' if i%2 else 'F6FAFB'))
            cell.fill=PatternFill('solid',fgColor=bg)
wb.save(HERE/'EP001_V5_1.xlsx')
print(len(shots),'shots',len(paragraphs),'spoken takes',len(cues),'Charon')
