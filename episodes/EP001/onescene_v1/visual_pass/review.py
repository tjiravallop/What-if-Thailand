from render import *
from PIL import Image,ImageDraw,ImageFont
import hashlib, numpy as np
target=root/'shared/downloads'
path=target/'EP001_V51_VisualPass01.mp4'
data=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(path)]))
v,a=data['streams']
assert (v['width'],v['height'],v['nb_frames'],v['r_frame_rate'],v['duration'])==(540,960,'3240','24/1','135.000000')
assert a['channels']==2 and a['sample_rate']=='48000'
sheet=Image.new('RGB',(7*218,7*416),'#111827')
draw=ImageDraw.Draw(sheet)
font=ImageFont.truetype('/usr/share/fonts/truetype/noto/NotoSansThai-Bold.ttf',16)
label=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',15)
script=json.loads((here.parent/'production/EP001_V5_1.json').read_text())
assert len(shots)==49 and all(x['start']==s['f0'] and x['end']==s['f1']+1 for x,s in zip(shots,script['shots']))
mid=[(s['start']+s['end'])//2 for s in shots]
p=sp.Popen(['ffmpeg','-v','error','-i',str(path),'-vf','scale=216:384','-pix_fmt','rgb24','-f','rawvideo','-'],stdout=sp.PIPE)
count=0
for f in range(3240):
 frame=p.stdout.read(216*384*3)
 assert len(frame)==216*384*3
 if f in mid:
  j=mid.index(f);x=j%7*218;y=j//7*416
  sheet.paste(Image.frombytes('RGB',(216,384),frame),(x,y))
  draw.text((x+6,y+391),shots[j]['id'],font=label,fill='#f6e8c4')
  draw.text((x+51,y+387),script['shots'][j]['visual'],fill='#f6e8c4',font=font)
  count+=1
assert p.wait()==0 and count==49
sheet.save(target/'EP001_V51_Sheet.jpg',quality=93)
insert=[3,5,11,18,23,24,25,27,30,34,35,36,37,38,40]
notes={1:'มุม POV และมือจับราวยังต้องเก็บระยะ',2:'ตรวจมือจับแขนและจังหวะโทรศัพท์',3:'วิทยุตกเป็นการจำลอง',4:'ปรับสายตา 02A',6:'ตรวจมือรับไม้',7:'จังหวะกลับขึ้นรถ',8:'รถไฟด้านบนเป็นภาพประกอบ',9:'ตรวจการซ้อนตัว',10:'ตรวจมือกับวิทยุ',11:'ปรับจุดกระแทกขอบประตู',12:'ตรวจทิศมอง',13:'ตรวจมือและแขนซ้าย',16:'ตรวจมือพันผ้า',17:'ประตูและการขึ้นรถยังหยาบ',18:'เส้นทางแสดงแบบย่อ',20:'ยังเป็นฉากเดิมก่อนเพิ่มป้ายคู่',25:'ตรวจการแตะบัตร',29:'ตรวจมือจับเสาและยกวิทยุ',30:'มือกับปุ่มวิทยุ',32:'ตรวจทิศมองลำโพง',41:'ตรวจระยะคิว',42:'ตรวจตำแหน่งรถวิน',43:'ตรวจเท้าและแกนภาพ',44:'ตรวจการเหลือบมอง'}
rows=[]
for i,s in enumerate(shots,1):
 kind='REAL_3D' if i in reuse else 'FINISHED_INSERT' if i in insert and i not in notes else 'PARTIAL'
 rows.append((s['id'],kind,s['end']-s['start'],notes.get(i,'ตรวจความต่อเนื่อง'+('กับคัตเดิม' if i in reuse else 'และเสียงพากย์'))))
with (target/'EP001_V51_QA.md').open('w') as h:
 print('# EP001 V5.1 · Visual Pass 01\n\nสำหรับตรวจภายใน • internalOnly true • commercialLicenseApproved false\n\n540×960 · 24 fps · 3,240 เฟรม · 135 วินาที · เสียงเดิมและเอฟเฟกต์ทดลอง ยังไม่มีเสียงพากย์ Google TTS V5.1\n\nตรวจจากไฟล์ MP4 ที่ถอดรหัสครบทุกเฟรม สุ่มภาพกลางช็อตครบ 49 ช็อต เฟรมสุดท้ายมีค่า RGB สูงสุด',max(frame),file=h)
 print('\nREAL_3D คือช็อตเดิมที่เก็บไว้ตามแผน OneScene ส่วน FINISHED_INSERT คือภาพแทรกที่ประกอบแล้วในรอบพรีวิว PARTIAL มีแอนิเมชันหรือภาพแทรกจริงและยังต้องตรวจการแสดงหรือการสัมผัส PLACEHOLDER หมายถึงภาพการ์ดอธิบายฉากแทนการแสดง\n',file=h)
 for k in ['REAL_3D','FINISHED_INSERT','PARTIAL','PLACEHOLDER']:
  a=[r[2] for r in rows if r[1]==k];print('-',k,len(a),'ช็อต',sum(a)/24,'วินาที',file=h)
 print('\nSHA-256',hashlib.sha256(path.read_bytes()).hexdigest(),'\n\n|ช็อต|กลุ่มภาพ|เฟรม|ตรวจต่อ|\n|---|---|---|---|',file=h)
 for row in rows:print('|'+'|'.join(map(str,row))+'|',file=h)
