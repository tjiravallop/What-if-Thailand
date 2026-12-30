"""Build editorial overlays only. Run with Python 3.10+."""
import json
import re
from pathlib import Path

here = Path(__file__).resolve().parent
root = here.parents[2]
lines = (here/'cues.txt').read_text().splitlines()
review = ['# OneScene • REF_004 | HOLD',
          'ข้อเสนอทับคิวเดิม 4d85d78 ที่ 24 fps ตาม REF_004 @3f4aeec และ Direction Phase 1 @0e122e9',
          'รัน `python3 build.py` เพื่อสร้างใหม่จากบทและ cues.txt ใช้ f0–f1 รวมปลายทั้งสองตาม OneScene ส่วน + นับจาก f0',
          'ไฟล์ JSON เป็นคิวเสริมเท่านั้น อ้างบทด้วย source และ id ช็อตที่ไม่มี events คงตามบท ห้ามใช้แทน scene.json หรือแผนที่ตรวจ ID และสิทธิ์แล้ว',
          'คงคัตเปิดเดิม โดยเฉพาะ EP002/003 ที่ใช้ 72f ต่อเนื่อง ทดลอง A/B เปลี่ยนอย่างเดียวที่ระบุ ดูแบบปิดเสียงก่อน แล้วเปิดลำโพงเดี่ยว ถามโดยไม่ใบ้ เก็บผลก่อนเลือกเทค ยังไม่ได้ฟังหรือเรนเดอร์']
used = 0
for i, version in enumerate([5,4,3,3,3,3],1):
    ep = f'EP00{i}'
    path, = (root/'episodes'/ep/'onescene_v1').glob(f'*V{version}_PROPOSAL.md')
    raw = path.read_text()
    matches = re.findall(r'(?m)^(?:### |\| \*\*)(S\d\d)[^\n]*?F(\d+)–(\d+)',raw)
    if i in (1,3):
        matches = re.findall(r'(?m)^### (S\d\d).*?\n\s*F(\d+)–(\d+)',raw)
    beats = []
    end = 0
    for j,(sid,start,last) in enumerate(matches,1):
        assert sid == f'S{j:02}' and int(start)==end<=int(last), (ep,sid,start,end)
        end = int(last)+1
        beats.append(dict(id=sid,f0=int(start),f1=int(last),events=[]))
    print(ep,len(beats),end)
    assert end == [3240,3360,3576,3192,3240,3576][i-1]
    source = str(path.relative_to(root))
    review.append(f'## [{ep} V{version}](../../../{source}) · {len(beats)} shots · {end//24}s')
    for line in lines:
        episode,shot,frame,note = line.split(' ',3)
        if int(episode)!=i:
            continue
        b = beats[int(shot)-1]
        assert b['id']=='S'+shot and b['f0']<=int(frame)<=b['f1'],line
        b['events'].append(dict(frame=int(frame),direction=note))
        review.append(f'**S{shot} · F{frame}** {note}')
        used += 1
    data = dict(source=source,gate='HOLD',fps=24,totalFrames=end,beats=beats)
    (here/f'{ep}.json').write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
assert used==len(lines)
(here/'README.md').write_text('\n\n'.join(review)+'\n')
