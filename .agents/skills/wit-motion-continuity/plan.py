"""Read-only preflight for pinned plans. No write path, render or TTS."""
import argparse
import csv
import hashlib
import io
import json
from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[3]
DATA = ROOT / 'episodes/continuity'
RULES = {
    'มือ/พร็อพ': 'นิ้ว|มือ|หยิบ|ยื่น|จับ|คว้า|ถือ|ตบ|แตะ|ปล่อย|ประคอง|กำแน่น|เคาะ',
    'จอ/ภาพซ้ำ': 'จอ|โทรศัพท์|มือถือ|แชต|ภาพค้าง|กระจก|สะท้อน|เงา|ภาพย้อน|รีเพลย์',
    'เท้า/พื้น': 'เท้า|ก้าว|วิ่ง|ปีน|ล้ม|เข่า|กระโดด|เดิน|ย่ำ|บันได',
    'แกน/สายตา': 'ซ้าย|ขวา|หัน|มอง|เลี้ยว|สวน|ย้อน|เหลือบ|ข้ามแกน',
    'การบัง': 'ฝูง|บัง|แถว|เบียด|แทรก|กรู|กลุ่ม|ซ้อน|สวนกัน|หลายคน',
}
PAIR = re.compile(r'(?<![A-Za-z0-9])(?:W?\d{2})/(?:[A-Z]?\d{2}[A-Z]?)(?![A-Za-z0-9])')
DEPS = {'S01':'S13','S02':'S13','S22':'S03','S23':'S03','S27':'S29','S47':'S14'}
INHERITED = {'S19','S21','S45','S46','S48','S49'}
# Local offsets from the locked shots, including the intentionally silent tap.
CONTACT = {
    ('EP006','S47'): [(8,'glass'),(20,'skipSecondTap')],
    ('EP006','S49'): [(8,'glass'),(20,'glassSoft')],
    ('S05_02','S27'): [(48,'kneeTap1'),(60,'kneeTap2')],
    ('S05_02','S31'): [(6,'kneeTap1'),(18,'kneeTap2')],
    ('S05_05','S44'): [(38,'tap1'),(46,'tap2')],
}
HEADER = ['เรื่อง','คิว','ต้น','ท้ายรวม','จุดเน้น','ตรวจท่า','คู่ชุด/หัวที่พบ','Motion ตามคลัง','จุดตรวจภาพ','เฟรมเหตุการณ์','อ้างภาพ','ผู้แสดงตามต้นทาง','พร็อพที่ระบุใน manifest','สถานะ Asset ที่ระบุ','ตรวจคัตเข้า']
BLOCK = re.compile(r'^## (\d\d:\d\d)–(\d\d:\d\d) \| (.+)$', re.M)


def require(ok, where):
    if not ok:
        raise ValueError(where)


def verify(data, digest, path):
    require(hashlib.sha256(data).hexdigest() == digest, 'source drift: '+path)
    return data


def read(pin, local=False):
    for path, digest in pin['sha256'].items():
        raw = ((ROOT/path).read_bytes() if local else
               subprocess.check_output(['git','show',pin['rev']+':'+path], cwd=ROOT))
        verify(raw, digest, path)
        if path == pin['path']:
            source = raw
    return json.loads(source) if pin['path'].endswith('.json') else source.decode()


def frame(t):
    m, s = map(int, t.split(':'))
    require(s < 60, t)
    return 24*(60*m+s)


def blocks(text):
    marks = list(BLOCK.finditer(text))
    require(len(marks) == 8, 'timed block count')
    for i, m in enumerate(marks):
        body = text[m.end():marks[i+1].start() if i+1 < len(marks) else None]
        start, end = map(frame, m.group(1,2))
        cues = re.findall(r'^\[(\d\d:\d\d)\] (.+)$', body, re.M)
        yield dict(id=f'B{i+1:02}', f0=start, f1=end-1, frames=end-start,
                   visual=m[3], acting=' '.join(v for _,v in cues),
                   syncEvents=[[frame(t),'ภาพ'] for t,_ in cues])


def validate(code, shots, total):
    pos, by_id = 0, {}
    for s in shots:
        key = s['id']
        require(key not in by_id and s['f0']==pos and s['frames']>0
                and s['f1']==pos+s['frames']-1, code+' timing '+key)
        for offset,event in CONTACT.get((code,key),[]):
            require([pos+offset,event] in s.get('syncEvents',[]),f'{code} {key} contact {event}')
        by_id[key] = s
        pos += s['frames']
        for f, name in s.get('syncEvents', []):
            require(s['f0']<=f<pos or (name=='cutBlack' and f==pos==total),
                    f'{code} {key} event {f}')
    require(pos==total, code+' duration')
    offsets = {'S05_01':[(36,40,168)], 'S05_03':[(a,b,240) for a,b in
               [(11,15),(18,21),(31,35),(32,36),(37,41)]]}
    for a,b,delta in offsets.get(code, []):
        require(by_id[f'S{b:02}']['f0']-by_id[f'S{a:02}']['f0']==delta, code+' lag')
    return by_id


def focus():
    notes, lookup = {}, {}
    for i, line in enumerate((DATA/'focus.psv').read_text().splitlines(),1):
        code, keys, note = line.split('|')
        ref = f'C{i:02}'
        notes[ref] = (code, keys, note)
        for key in keys.split():
            lookup.setdefault((code,key),[]).append(ref)
    return notes, lookup


def catalogue(s, actors, pairs, library):
    cast = set(PAIR.findall(str(s.get('cast',''))))
    cast.update(a['pair'] for a in actors if a.get('pair'))
    require(not cast-pairs, f"{s['id']} unknown pair {cast-pairs}")
    motion = set(s.get('motionByActor',{}).values()) | {s.get('motion')}
    motion.update(m for a in actors for m in a['motionIds'])
    states = []
    for m in sorted(filter(None, motion)):
        mid = 'f3.'+m if m not in library and 'f3.'+m in library else m
        states.append(mid+'='+library.get(mid,'UNLISTED'))
    return ' '.join(sorted(cast)), ' '.join(states)


def scan():
    pins = json.loads((DATA/'sources.json').read_text())
    pairs = set(json.loads(verify((DATA/'pairs.json').read_bytes(),pins['pairs'],'Rig F')))
    library = {m['id']:m['status'] for m in read(pins['motion'])['motions']}
    manifest = read(pins['manifest'])
    require(manifest['source']==pins['stories']['EP001']['rev'] and
            manifest['library']==pins['motion']['rev'],'manifest drift')
    ms = {m['id']:m for m in manifest['shots']}
    probe = json.loads((DATA/'ep001-probe.json').read_text())
    notes, lookup = focus()
    rows, summary, seen = [], {}, set()
    for code, pin in pins['stories'].items():
        p = read(pin, pin['rev']==pins['base'])
        timed = isinstance(p,str)
        if timed:
            shots = list(blocks(p))
            total, takes = shots[-1]['f1']+1, None
        else:
            require(p['fps']==24 and p['id']==code and p['gate']=='HOLD', code+' basis')
            shots, total = p['shots'], p['totalFrames']
            takes = sum(bool(t.get('spokenText')) for t in p['takes'])
        by_id = validate(code,shots,total)
        summary[code] = (pin['title'],total,len(shots),takes)
        if code=='EP001':
            require(set(by_id)==set(ms)==set(probe['coverage'])|set(DEPS)|INHERITED,
                    'EP001 coverage')
        for key,s in by_id.items():
            seen.add((code,key))
            first, last = s['f0'], s['f1']
            m, status, source = {}, 'PLAN', ''
            events = [f'{f} {name}' for f,name in s.get('syncEvents',[])]
            if code=='EP001':
                m = ms[key]
                require((first,last+1)==(m['start'],m['end']), key+' manifest')
                events += [f"{e['frame']} {e['event']}" for e in m['audioEvents']]
                if key in probe['coverage']:
                    require(probe['coverage'][key]==s['frames'],key+' partial')
                    status = 'PROBE'
                else:
                    source = DEPS.get(key,'orig.mp4')
                    status = 'REPLAY' if key in DEPS else 'INHERITED'
                for w in probe['issues']:
                    if key==f"S{w['shot']:02}":
                        require(first<=w['first']<=w['last']<=last,key+' warning')
                        status = f"{w['code']} {w['actor']} F{w['first']}–{w['last']} ({w['count']})"
            cast, motion = catalogue(s,m.get('actors',[]),pairs,library)
            text = ' '.join(str(s.get(k,'')) for k in ('visual','acting','camera','assetNeeds'))
            flags = [label for label,pat in RULES.items() if re.search(pat,text)]
            owners = s.get('cast') or [a['actorId'] for a in m.get('actors',[])]
            who = (' · '.join(f'{k} {v}' for k,v in owners.items()) if isinstance(owners,dict)
                   else ' · '.join(owners))
            assets = ' '.join(sorted(set(re.findall(r'ADAPT|MISSING',str(s.get('assetNeeds'))))))
            cut = '' if first==0 else f'{first-1}/{first}/{first+1}'
            refs = ' '.join(lookup.get((code,key),[]))
            rows.append([code,key,first,last,refs,'BLOCK' if timed else status,cast,motion,
                         ' · '.join(flags) or 'เทียบคัต',' / '.join(events),source,who,' '.join(m.get('props',[])),assets,cut])
    require(not set(lookup)-seen, str(set(lookup)-seen))
    require({x[0] for x in lookup}==set(summary),'story missing focus')
    return rows, notes, summary


def output(rows):
    f = io.StringIO()
    writer = csv.writer(f,lineterminator='\n')
    writer.writerow(HEADER)
    writer.writerows(rows)
    return f.getvalue()


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--csv',action='store_true', help='write index to stdout')
    args = cli.parse_args()
    rows, notes, summary = scan()
    result = output(rows)
    if args.csv:
        sys.stdout.write(result)
    else:
        require(result==(DATA/'index.csv').read_text(),'stale index.csv')
        print(len(summary),'stories,',len(rows),'rows,',len(notes),'notes,',
              sum(x[3] or 0 for x in summary.values()),'spoken takes, HOLD')
