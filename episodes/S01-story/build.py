"""Compile story drafts only. Run python episodes/S01-story/build.py."""
import csv,json,re
from pathlib import Path
D=Path(__file__).resolve().parent
E=D.parent
rig=E.parent/'creative/pose_rig'
def read(p):
    with p.open(encoding='utf-8-sig') as f:return list(csv.DictReader(f))
def write(p,fields,data):
    with p.open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(fields.split())
        w.writerows(data)
def text(p):return p.read_text(encoding='utf-8')
C={}
for l in text(D/'cast.txt').splitlines():
    k,p,label=l.split(' ',2)
    assert k not in C
    C[k]=(p,label)
assert len(C)==len(set(p for p,_ in C.values()))
valid={a['outfit']+'/'+a['head'] for a in read(rig/'p5_pairs.csv')}
assert all(p in valid for p,_ in C.values())
g4=E/'EP001/v1.4/g4'
for shot in json.loads(text(g4/'index.json')):
    for k,a in json.loads(text(g4/shot['stack']))['actors'].items():
        if k in C:assert a['pair']==C[k][0],k
assert [C[k][0] for k in 'G01 G02 G03 TAX JIM NUR FAH FAH2'.split()]==['26/26A','W08/T08','W16/T16','24/24A','10/10A','19/19A','09/09A','01/01A']
speakers=dict(x.split('=') for x in 'คนใต้รถ=BAG คนส่งข้าว=RID ผู้ดูแล=CARE ป้าจิ๋ม=JIM วิน=WIN พยาบาล=NUR อาสา=VOL ไรเดอร์=RID แม่ค้า=VEND เด็ก=KID คุณตา=GRAND อาสาบอร์ด=NEW แม่ครัว=FOOD ตำรวจ=COP เด็กชาย=BOY เพื่อนร่วมกะ=MATE คนงาน=WORK แม่=HOME รปภ.=GUARD ผู้โดยสาร=RUN'.split())
def time(t):return f'{t//60:02}:{t%60:02}'
def eid(n):return f'EP{n:03}'
def target(n):return E/eid(n)/'r01'
def ids(k):return k+' '+C[k][0]
entries={}
for block in text(D/'source.txt').strip().split('@')[1:]:
    h,*lines=block.strip().splitlines()
    n,d,t,title,place,hook,question,cast=h.split('|')
    assert len(lines)==10
    entries[int(n)]=(int(d),t,title,place,hook,question,cast.split(),lines)
assert list(entries)==list(range(4,31))
index=[]; mapping=[]; allrows=[]
def roster(n,cast):
    assert len(cast)==len(set(cast))
    for k in cast:mapping.append([eid(n),k,*C[k]])
roster(1,'G01 G02 G03 FAH JIM WIN DAN YUM TON Z01 Z02 ST01 ST02 MATE MOM'.split())
roster(2,'G01 G02 G03 FAH2 JIM TAX NUR'.split())
roster(3,'G03 GUARD WORK MATE HOME BUS RUN'.split())
def role(v):
    if v in ['เล่า','เว้นเสียงพูด','เงียบ']:return 'NARRATOR' if v=='เล่า' else '-'
    return speakers[v]
def collect(n,rows,cast):
    last=0
    for i,row in enumerate(rows,1):
        sc,b,a,z,v,s,pic=row
        k=role(v)
        assert k in cast+['NARRATOR','-'],(n,v,k)
        assert int(a)==last<int(z) and (s!='')==(k!='-')
        last=int(z)
        allrows.append([eid(n),i,k,C[k][0] if k in C else '',*row])
    assert 2880<=last<=3600 and int(rows[0][3])==72 and int(rows[2][3])==240
    assert rows[1][5].startswith('ถ้าเกิด') and rows[2][5].endswith('ล่ะครับ?')
    return last//24
fields='scene beat beat_start beat_end_exclusive speaker script picture'
r3=[list(x.values()) for x in read(target(3)/'beats.csv')]
index.append(['EP003',1,'22:45','คืนที่ไม่มีใครหลับ','โรงงาน',collect(3,r3,[r[1] for r in mapping if r[0]=='EP003']),r3[0][5]])
last=(1,'22:45')
for n,(day,tm,title,place,hook,q,cast,lines) in entries.items():
    assert last<(day,tm);last=day,tm
    roster(n,cast)
    first=lines[0].split('|')[0]
    cues=[(1,3,'เล่า',hook,first+' · WHAT IF • เหตุการณ์สมมติ'),(1,3,'เล่า','ถ้าเกิดซอมบี้ระบาดในประเทศไทย…','WHAT IF THAILAND บนภาพต่อเนื่อง · '+place),(1,4,'เล่า',q,f'{title} · วันที่ {day} เวลา {tm}')]
    for j,line in enumerate(lines):
        pic,words=line.split('|')
        bits=words.split('/')
        assert len(bits)==2
        for i,s in enumerate(bits):
            v,s=s[1:].split('>',1) if s.startswith('!') else ('เล่า',s)
            seconds=max(3,min(9,round(len(s)/8.9)+1))
            cues.append((j+2,seconds,v,s,pic if i==0 else 'ต่อภาพเดิม · '+pic))
        if j in (2,5,8):cues.append((j+2,2,'เว้นเสียงพูด','','ค้างจังหวะ · '+pic))
    cues.append((12,2,'เงียบ','',f'{eid(n+1)} • {entries[n+1][2]}' if n<30 else 'จบซีซัน 1 • ถึงบ้านแล้วครับ'))
    duration=max(122,min(149,sum(x[1] for x in cues)))
    variable=[i for i,x in enumerate(cues) if i>=3 and x[3]]
    times=[x[1] for x in cues]
    while sum(times)!=duration:
        sign=1 if sum(times)<duration else -1
        idx=max((i for i in variable if sign>0 or times[i]>3),key=lambda i:sign*len(cues[i][3])/times[i])
        times[idx]+=sign
    t=0;rows=[]
    for (sc,_,v,s,pic),dt in zip(cues,times):
        rows.append([sc,time(t)+'–'+time(t+dt),t*24,(t+dt)*24,v,s,pic]);t+=dt
    assert collect(n,rows,cast)==duration
    index.append([eid(n),day,tm,title,place,duration,hook])
    out=target(n);out.mkdir(exist_ok=True,parents=True)
    write(out/'beats.csv',fields,rows)
    review_status = 'ยกเลิกแล้ว • ประวัติเท่านั้น • [ซีรีส์จบที่ EP006](../../README.md)' if n > 6 else 'รอเจ้าของรีวิว'
    body=f'# {eid(n)} · {title}\n\n**G1 R01 · {review_status}** · วันที่ {day} เวลา {tm} · {place} · เป้า {time(t)} ที่ 24 fps รวมการ์ดท้าย\n\n[ทะเบียน F3](../../S01-story/README.md) · [คิวบท](beats.csv) · Charon B+C · ซับตามเสียงทุกคำ · ภาพเหตุการณ์สมมติ งดเลือด\n\n'
    body+=' · '.join(ids(k) for k in cast)+'\n'
    for sc,b,a,z,v,s,pic in rows:
        if a in (0,240,rows[5][2],rows[-3][2]):
            label={0:'เปิดเรื่อง',240:'บริบท',rows[5][2]:'เหตุการณ์',rows[-3][2]:'ท้ายตอน'}[a]
            body+=f'\n## {label}\n\n| เวลา | เสียง | ภาพ |\n|---|---|---|\n'
        body+=f'| {b} | **{v}** {s} | {pic} |\n'
    (out/'README.md').write_text(body)
write(D/'cast.csv','episode actor pair character',mapping)
write(D/'season.csv','episode day time title place seconds hook',index)
write(D/'dialogue.csv','episode cue actor pair '+fields,allrows)
print(len(index),len(allrows),len(C),sum(x[5] for x in index),min(x[5] for x in index),max(x[5] for x in index))
print('Fastest',sorted([(round(len(x[-2])*24/(int(x[7])-int(x[6])),1),x[0],x[-2]) for x in allrows],reverse=True)[:4])
