"""Annotate actual Chromium results with shot-specific review limits."""
from pathlib import Path
import csv
import json

here=Path(__file__).resolve().parent
out=here/'output'
costumes={o['id']:o for o in json.loads((here/'outfits.json').read_text())}
with (out/'P5_pairs.csv').open(encoding='utf-8-sig') as f:
    results=list(csv.DictReader(f))
assert len({(r['outfit'],r['head']) for r in results})==290
assert sum(int(r['frames_both_directions']) for r in results)==10440
with (here/'p5_pairs.csv').open('w',encoding='utf-8-sig',newline='') as f:
    writer=csv.DictWriter(f,fieldnames=[*results[0],'body_source','review_notes'],lineterminator='\n')
    writer.writeheader()
    for row in results:
        o=costumes[row['outfit']]
        notes=[]
        if row['head'].startswith('Z'):
            notes.append('ใช้เฉพาะท่าติดเชื้อ')
        else:
            notes.append('ตรวจมุมเหลียวและการเปลี่ยนสีหน้าเมื่อใช้ภาพใกล้')
        if o['style'] in ['sailor','student','nurse','dress','skirt','long','sarong','pleat']:
            notes.append('ตรวจชายกระโปรงเมื่อก้าวกว้าง นั่ง หรือล้ม')
        if o['style'] in ['courier','trek','school','plaid','wind']:
            notes.append('ตรวจเป้เมื่อพิงผนังหรือนอน')
        if row['outfit'] in ['03','06','07','09','10','14','18','28','30'] or row['outfit'].startswith('W'):
            notes.append('จัดของถือแยกตามบท')
        writer.writerow(dict(row,body_source='sprite' if o['style']=='native' else 'vector',review_notes=' / '.join(notes)))
