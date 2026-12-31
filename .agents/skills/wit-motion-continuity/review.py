"""Print self-contained Thai review HTML from the verified visual index."""
import json
from pathlib import Path
from plan import DATA, scan, output, require

rows, notes, stories = scan()
require(output(rows)==(DATA/'index.csv').read_text(),'stale index')
payload = json.dumps([rows,notes,stories],ensure_ascii=False,separators=(',',':'))
template = Path(__file__).with_name('review.html').read_text()
print(template.replace('/*PAYLOAD*/',payload.replace('<',r'\u003c')))
