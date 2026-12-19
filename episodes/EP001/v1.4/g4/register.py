"""Publish the layered local review, provenance register, checksums and shot list."""
from build import D,R,H,rows,timing,csv,json
import hashlib
# Owner-approved frames at 9ea9f2e and SC02_SH03 at 3386d54.
approved_frames={
    "SC01_SH01": "cfce14bb391af306a3aaf489467d9625cc1aeead632d18ea454191782fc97e5c",
    "SC01_SH02": "fb0ccbfbb241965045941c7e7f4c127c406ce79fc4bbb2cecaa0c08af75ee9a7",
    "SC01_SH03": "f9ee737a88686548846d375d7619838775de06ba50818025bc9887c84e574be9",
    "SC02_SH03": "773c2de2fad856bf2e79d744d0f06434b4d6e64ed57860c0fdf44854853da8fc",
    "SC04_SH01": "af8d9eb964668a760850ab43491facea87b36acdfbbad57b565e5aa8b0cf876d",
    "SC11_SH01": "80ea31e98e9a31da1d62f4aed43c78d7be0276f4ceb303a3211d1d00b3be38f5"
}
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def write(file,data):(D/file).write_text(json.dumps(data,indent=2,ensure_ascii=False)+'\n')
def compact(p):return p.relative_to(R).as_posix()
def dump(file,items):
    with (D/file).open('w',encoding='utf-8-sig',newline='') as f:
        wr=csv.DictWriter(f,fieldnames=list(items[0]),lineterminator=chr(10))
        wr.writeheader();wr.writerows(items)
sources={}
for key in ('T09','T10','T12','T18'):
    f=H/'b01/revision3/r2'/key/'REFERENCES.json' if key!='T18' else H/'library/references.json'
    refs=json.loads(f.read_text())
    if key=='T18':refs=[refs['2']]
    for j,r in enumerate(refs):
        sources[key+'-'+str(j+1)]=dict(**{k:r[k] for k in ['page','author','photoDate','license','licenseURL']},record=compact(f),check='Commons page contains credit, photo date and license label',viewedForG4=key=='T10' and j==0)
sources['HANDOFF']={'page':'creative/environments/handoff/README_T14_T48.md','record':'creative/environments/handoff/props_library/manifest.json','check':'166 transparent props catalogued; no per-item license or creator recorded; commercial use pending owner evidence'}
sources['BTS']={'page':'https://www.bts.co.th/btsroutes/btsroutes.pdf','check':'E4 Asok to E5 Phrom Phong. Route only, map not reproduced.'}
groups={
'T09':('creative/environments/handoff/b01/work/T09/','T09-1','ตรวจรุ่นรถและฝั่งประตูปัจจุบัน รวมถึงที่มาชั้นภาพเดิม'),
'T10':('creative/environments/handoff/b01/work/T10/ + b01/revision3/r2/T10/','T10-1 T10-2','ทางเท้าข้างสถานีจำลอง ยังไม่ยืนยันทางออก 3 และตำแหน่งคิววิน'),
'T12':('creative/environments/handoff/b01/work/T12/ + b01/revision3/r2/T12/','T12-1 T12-2','ตรวจแนวทางเชื่อมและทิศถนนอโศกปัจจุบัน รวมสิทธิ์รถและฉาก'),
'T15':('creative/environments/handoff/pilots/still.js','T12-1 BTS','ภาพทดลองอโศก E4 ผ่านตัวอย่าง ต้องตรวจผังและทิศทางจริง'),
'T17':('creative/environments/handoff/pilots/train.js','T09-1','ภาพทดลองในรถ ตรวจรุ่นรถและตำแหน่งประตูก่อนปล่อย'),
'T18':('creative/environments/handoff/library/station.js','T18-1 BTS','ภาพจำลองมองออก E4 ตรวจช่องว่างและระดับธรณีจริง'),
'E5':('art.js · platform','T10-1 BTS','ตรวจรูปชานชาลาปี 2023 แล้ว ยังไม่ยืนยันผัง เสา แนวประตู รุ่นรถ และป้ายปัจจุบัน'),
'CAR-TOP':('art.js · topView + ../../mapping/BTS_Train_Blocking.md','T09-1','มุมสูงวาดใหม่ ตรวจตำแหน่งคนและเบาะกับผังรุ่นรถจริง'),
'OFFICE':('art.js · office, interior','','ฉากสมมติ ตรวจข้อความข่าวและ UI ก่อนเผยแพร่'),
'SARDINE':('art.js · sardine + T09','T09-1','วาดมุกใหม่โดยใช้ฉาก T09 ต้องปิดสิทธิ์ฉาก'),
'CHAT':('art.js · chatShell, home, interior','','UI กลุ่มสมมติ ตรวจ OPEN-54 และข้อความก่อนเผยแพร่'),
'END':('art.js · endCard','','ตรวจข้อความกับชื่อ EP002 ขั้นสุดท้าย')}
write('sources.json',dict(refs=sources,groups=groups,original='art.js in this directory, no new external photo pixels included',cast='creative/pose_rig/p5_pairs.csv · verify upstream character art before release',font='creative/phase_05/f3_v3/art/Thai.ttf + Noto_font_license.txt · SIL OFL 1.1',decision='DRAFT_ONLY / RIGHTS_PENDING'))
items=json.loads((D/'index.json').read_text())
review=[];rights=[];parts=[]
for i,e in enumerate(items,1):
    file=D/e['stack'];a=json.loads(file.read_text());key=e['key']
    group=e['plan'].split('-D')[0]
    where,refs,missing=groups[group]
    if i==33:
        where+=' + p0/FAH-POV.jpg'
        refs='T09-1';missing+=' · เปลี่ยนภาพทดสอบเป็น POV เฉพาะปฏิกิริยาจากไทม์ไลน์จริงก่อนปล่อย'
    if i in (1,2,3):
        vehicles={'vehicle_white':'hatchback_white','vehicle_maroon':'sedan_maroon','vehicle_taxi':'taxi_pink'}
        for layer in a['layers']:
            if layer['id'] in vehicles:
                path='creative/environments/handoff/props_library/T19_HighAngle_Front/t19_front_'+vehicles[layer['id']]+'.png'
                assert (R/path).is_file()
                where += ' + '+path
        refs += ' HANDOFF'
        missing += ' · รถคลังใหม่ยังไม่พบใบอนุญาตและผู้สร้างรายชิ้น ต้องยืนยันสิทธิ์'
    if i==6:
        where += ' + creative/environments/handoff/props_library/T19_HighAngle_Front/t19_front_ambulance_rescue.png'
        refs += ' HANDOFF'
        missing += ' · เจ้าของอนุมัติใช้ assets ตามข้อความในแชต แต่ยังไม่พบใบอนุญาตและผู้สร้างรายชิ้น'
    if i==10:
        where += ' + creative/environments/handoff/props_library/Thai_Props_BTS/bts_trash_bin.png'
        refs += ' HANDOFF'
        missing += ' · ถังขยะคลังใหม่ยังไม่พบหลักฐานสิทธิ์รายชิ้น'
    if i==33:
        where += ' + camera-ui/{record,guides,focus}.svg'
        missing += ' · Camera UI วาดใหม่ในงานนี้ ป้ายและหน้าจอสมมติ'
    ls=[]
    for entry in a['layers']:
        l=dict(id=entry,x=0,y=0,w=1080,h=1920,file=entry+'.png') if e['p0'] else entry.copy()
        p=file.parent/l['file']
        l['file']=p.relative_to(D).as_posix()
        ls.append(l)
        parts.append(dict(shot=key,asset=e['id']+'-'+l['id'],path=l['file'],x=l['x'],y=l['y'],width=l['w'],height=l['h'],sha256=sha(p)))
    approved=e['p0'] or approved_frames.get(key)==e['sha256']
    review.append(dict(**e,parts=ls,approved=approved))
    rights.append(dict(shot=key,asset=e['id'],frames=f"{e['start']}..{e['endExclusive']-1}",background=e['plan'],source=where,reference=refs,cast=' '.join(k+'='+v['pair'] for k,v in a['actors'].items()),stack=e['stack'],visual='OWNER_APPROVED_STILL' if approved else 'OWNER_PENDING',release='DRAFT_ONLY / RIGHTS_PENDING',pending=missing))
assert len(rights)==38 and len({p['asset'] for p in parts})==len(parts)
dump('rights.csv',rights);dump('layers.csv',parts)
(D/'review.html').write_text((D/'viewer.html').read_text().replace('/*INDEX*/[]',json.dumps(review,ensure_ascii=False)))
print(len(items),'shots',len(parts),'layers')
