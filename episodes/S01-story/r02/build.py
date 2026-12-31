"""Compile standalone G1 R02 drafts. No network, voice generation or animation."""
import csv,json,re,math
from pathlib import Path
D=Path(__file__).resolve().parent
E=D.parents[1]
def read(p):
    with p.open(encoding='utf-8-sig') as f:return list(csv.DictReader(f))
def write(p,fields,rows):
    with p.open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(fields.split())
        w.writerows(rows)
def stamp(f):
    s,f=divmod(f,24)
    return f'{s//60:02}:{s%60:02}'+(f'+{f:02}f' if f else '')
def ep(i):return f'EP{i:03}'
def read_cast():
    valid={r['outfit']+'/'+r['head'] for r in read(E.parent/'creative/pose_rig/p5_pairs.csv')}
    base={}
    for line in (D/'pairs.txt').read_text().splitlines():
        key,pair,name=line.split(' ',2)
        assert pair in valid and key not in base
        base[key]=(pair,name)
    assert len(base)==len(set(x[0] for x in base.values()))
    if (D.parent/'cast.csv').exists():
        for a in read(D.parent/'cast.csv'):
            if a['actor'] in base:assert a['pair']==base[a['actor']][0]
    g=E/'EP001/v1.4/g4'
    for shot in json.loads((g/'index.json').read_text()):
        for key,x in json.loads((g/shot['stack']).read_text())['actors'].items():
            if key in base:assert x['pair']==base[key][0]
    assert [base[x][0] for x in ('G01','G02','G03','FAH','NUR','TAX','JIM')]==['26/26A','W08/T08','W16/T16','09/09A','19/19A','24/24A','10/10A']
    return base
cast=read_cast()
# These are presentation roles. The pair and actor key stay immutable.
role={'VOL':'อาสาส่งกล่องอาหาร','SOM':'สมชายแว่น · เตียงริมประตู','DAD':'พ่อบ้านสองซอย · สมชายคนที่มารับยา','MOM':'ภรรยาเจ้าของโทรศัพท์','SIS':'หญิงวัยทำงานเสื้อกันฝน','SON':'ลูกชายวัยทำงานของสมชายที่พักฟื้น','MATE':'เพื่อนร่วมกะเคสแดง','HOME':'แม่พนักงานเสื้อครีม','WORK':'พนักงานเสื้อครีม','GIRL':'น้องวาดรูป','BOY':'น้องคัดลายมือ','KID':'หลานกอดไดโน','GRAND':'คุณตาไม้เท้า','NEW':'อาสาประจำศูนย์','GUARD':'ยามโรงงาน','FOOD':'แม่ครัววัด','G01':'เสื้อส้ม','FAH':'ฟ้าใส · เสียงหรือฟุตเทจ EP001 เท่านั้น'}
safe={(26,6):('GIRL','NEW'),(27,4):('BOY','NEW'),(27,5):('BOY','NEW'),(30,7):('KID','GRAND')}
minor={k for k,v in cast.items() if v[0].split('/')[0] in ('04','11','12','28')}
safe_note='เฉพาะพื้นที่ปลอดภัย มีผู้ใหญ่ในเฟรม งดภาพภัย เสียงขู่ และคัตสลับไล่ล่า'
sig='ถ้าเกิดซอมบี้ระบาดในประเทศไทย…'
def parse(word):
    if word.startswith('~b'):return ('BEEP','','[ติ๊ด!]',8)
    if word.startswith('~'):
        note,sub=word[2:].split('#')
        return ('SFX','','['+sub+']' if sub else '',int(word[1])*24)
    who,s=word[1:].split('>',1) if word.startswith('!') else ('NARRATOR',word)
    assert s.strip() and '[' not in s and 'ติ๊ด' not in s and '~' not in s
    return (who,s,s,None)
def timing(cues):
    # Estimate only. Keep first 20 s, reactions, beep and end card independent of text rate.
    weights=[len(re.sub('[ .…!?,]','',x[1][1]))+4+3*x[1][1].count('…') for x in cues]
    ticks=[x[1][3] or 0 for x in cues]
    def portion(idx,budget):
        assert idx and budget>0
        free=budget-36*len(idx)
        w=sum(weights[i] for i in idx)
        assert free>=0
        for i in idx:ticks[i]=36+round(free*weights[i]/w)
        ticks[idx[-1]]+=budget-sum(ticks[i] for i in idx)
    portion([i for i,x in enumerate(cues) if x[0]==2 and not ticks[i]],240-sum(ticks[i] for i,x in enumerate(cues) if x[0]==2))
    idx=[i for i,x in enumerate(ticks) if not x]
    seconds=max(122,min(149,round(sum(ticks)/24+sum(weights[i] for i in idx)/7.9)))
    portion(idx,seconds*24-sum(ticks))
    return ticks
data={}
for part in (D/'source.txt').read_text().strip().split('@')[1:]:
    h,*lines=part.strip().splitlines()
    n,day,time,place,keys,title,hook,q,p1,p2=h.split('|')
    assert int(n) not in data
    data[int(n)]=(int(day),time,place,keys.split(),title,hook,q,p1,p2,lines)
assert list(data)==list(range(3,31))
sheet=[];mapping=[];index=[];table=[];last=(1,'22:44')
fields='scene beat beat_start beat_end_exclusive speaker script picture actor pair caption'
for n,(day,time,place,keys,title,hook,q,p1,p2,lines) in data.items():
    assert last<(day,time) and q.endswith('ล่ะครับ?')
    last=day,time
    assert len(keys)==len(set(keys)) and 'FAH2' not in keys
    allowed={a for (i,s),(a,b) in safe.items() if i==n}
    assert set(keys)&minor==allowed
    for k in keys:
        pair,name=cast[k]
        mapping.append((ep(n),k,pair,role.get(k,name),','.join(str(sc) for (i,sc),v in safe.items() if n==i and v[0]==k)))
    cue=[(1,('NARRATOR',hook,hook,72),p1+' · WHAT IF • เหตุการณ์สมมติ'),(1,('NARRATOR',sig,sig,72),'WHAT IF THAILAND · '+p2),(1,('NARRATOR',q,q,96),f'{title} · {place} · วันที่ {day} เวลา {time}')]
    for scene,line in enumerate(lines,2):
        image,words=line.split('|')
        actors=re.findall(r'\b[A-Z]{2,}\d*\b',image)
        assert not set(actors)-set(keys)-{'D','EP','ID','EP001','EP002','EP020','EP022','EP003','D30'},(n,scene,actors)
        ref=safe.get((n,scene))
        if ref:
            assert set(ref)<=set(keys) and not re.search('ซอมบี้|ทำร้าย|เลือด|หนี|ไล่|ขู่|กัด|กระแทก',line)
            image+=f' · {ref[0]} + {ref[1]} · '+safe_note
        for token in words.split('/'):
            action=parse(token)
            if action[0] in minor:assert ref and ref[0]==action[0]
            assert action[0] in keys+['NARRATOR','SFX','BEEP'],(n,action)
            direction=image
            if action[0] in ('SFX','BEEP'):
                direction+=' · '+token[2:].split('#')[0]
            cue.append((scene,action,direction))
    card=ep(n+1)+' • '+data[n+1][4] if n<30 else 'จบซีซัน 1 • ถึงบ้านแล้วครับ'
    cue.append((len(lines)+2,('CARD','','',48),card))
    ticks=timing(cue)
    rows=[];t=0;group={}
    for j,((scene,(k,s,caption,_),pic),dt) in enumerate(zip(cue,ticks,strict=True),1):
        if k=='BEEP':assert cue[j-2][1][0]==cue[j][1][0] and dt==8
        who={'SFX':'เว้นเสียงพูด','BEEP':'เซนเซอร์','NARRATOR':'เล่า','CARD':'เงียบ'}.get(k,role.get(k,cast.get(k,('',''))[1].split('·')[0]))
        pair=cast[k][0] if k in cast else ''
        row=[scene,stamp(t)+'–'+stamp(t+dt),t,t+dt,who,s,pic,k,pair,caption]
        sheet.append([ep(n),j,*row])
        rows.append(row)
        group.setdefault(scene,[]).append(row)
        t+=dt
    assert rows[0][3]==72 and rows[2][3]==240 and group[2][-1][3]==480 and 2880<=t<=3600
    index.append([ep(n),day,time,title,place,t//24,len(rows),hook])
    out=E/ep(n)/'r02';out.mkdir(parents=True,exist_ok=True)
    write(out/'beats.csv',fields,rows)
    review_status = 'ยกเลิกแล้ว • ประวัติเท่านั้น • [ซีรีส์จบที่ EP006](../../README.md)' if n > 6 else 'รอเจ้าของรีวิว'
    md=[f'# {ep(n)} · {title}',f'**G1 R02 · {review_status}** · วันที่ {day} {time} · {place} · เป้า {stamp(t)} ที่ 24 fps · [คิวเสียงและซับ](beats.csv) · [ทะเบียน](../../S01-story/r02/README.md)',' · '.join(k+' '+cast[k][0] for k in keys),'Charon B+C เล่าเป็นหลัก ขึ้นป้ายเหตุการณ์สมมติบนภาพข่าวและแชต ซับคำพูดจริง ไม่อ่านคิวเสียงในวงเล็บ งดเลือด ไม่มีภาพหรือเสียงเด็กถูกคุกคาม']
    for sc,g in group.items():
        if sc in (1,2,3,len(lines)+1):
            name={1:'เปิดปมและ Signature',2:'บริบท',3:'เหตุการณ์',len(lines)+1:'ท้ายตอน'}[sc]
            md+=['## '+name,'| เวลา | เสียงและซับ | ภาพและมุมกล้อง |\n|---|---|---|']
        words=' '.join(('**'+x[4]+'** ' if x[7] in keys else '')+x[9] for x in g)
        if sc!=1 and sc!=len(lines)+2:
            terms=lines[sc-2].split('|')[1].split('/')
            chunks=[]
            for term,x in zip(terms,g,strict=True):
                if x[7] in ('BEEP','SFX'):
                    dur='8f' if x[7]=='BEEP' else term[1]+' วิ'
                    chunks.append('〔'+term[2:].split('#')[0]+' · '+dur+'〕')
                else:
                    chunks.append(('**'+x[4]+'** ' if x[7] in keys else '')+x[9])
            words=' '.join(chunks)
        if sc==1:
            pic=' → '.join(x[6] for x in g)
        elif sc==len(lines)+2:
            pic=g[0][6]
        else:
            pic=lines[sc-2].split('|')[0]
            if (n,sc) in safe:pic+=' · '+safe_note
        span=stamp(g[0][2])+'–'+stamp(g[-1][3])
        md[-1]+=f'\n| {span} | {words or "เงียบ"} | {pic} |'
        table.append([ep(n),sc,span,words,pic])
    (out/'README.md').write_text('\n\n'.join(md)+'\n')
write(D/'cast.csv','episode actor pair role safe_scene',mapping)
write(D/'season.csv','episode day time title place seconds cues hook',index)
write(D/'dialogue.csv','episode cue '+fields,sheet)
write(D/'direction.csv','episode scene time dialogue camera',table)
print(len(index),'episodes',len(sheet),'cues',len(table),'beats',len(set(a[1] for a in mapping)),'pairs')
