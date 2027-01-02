"""Contact sheets for the V5.1 still review. No video or audio output."""
from stills import *
from PIL import Image,ImageDraw,ImageFont
from reportlab.pdfgen import canvas
from reportlab.lib.utils import ImageReader
import zipfile
dest=root/'shared/downloads/EP001_Hands'
dest.mkdir(parents=True,exist_ok=True)
ink='#0c1624';light='#f3efe6';muted='#98aec2';peach='#ffb17c';jade='#67dbbf'
def label(d,xy,s,sz,col=light,thai=False,align='la'):
 face='noto/NotoSansThai-Bold' if thai else 'dejavu/DejaVuSans-Bold'
 font=ImageFont.truetype('/usr/share/fonts/truetype/'+face+'.ttf',sz)
 d.text(xy,s,font=font,fill=col,anchor=align)
def card(d,page,i,x,y,w,small):
 s=rows[i-1];id=s['id'];f=frames[i-1];color=jade if i in locked else peach
 with Image.open(out/(id+'.png')) as pic:
  assert pic.size==(540,960)
  h=w*16//9
  page.paste(pic.resize((w,h),Image.Resampling.LANCZOS),(x,y))
 d.rectangle([x,y+h,x+w-1,y+h+5],fill=color)
 if small:
  label(d,(x,y+h+13),id,23,color)
  label(d,(x+w,y+h+14),f'F{f:04}',19,muted,align='ra')
 else:
  label(d,(x,y+h+18),id,31,color)
  label(d,(x+86,y+h+9),s['visual'],27,light,True)
  label(d,(x,y+h+67),f'F{f:04}    /    {f//1440:02}:{f//24%60:02}.{f%24:02}',22,muted)
  label(d,(x+w,y+h+63),'ภาพเดิม' if i in locked else 'จัดภาพใหม่',22,color,True,'ra')
def sheet(ids,cols,w,small=False):
 gap=18 if small else 28;pad=34 if small else 46;top=135 if small else 142
 row=w*16//9+(65 if small else 126)
 width=pad*2+cols*(w+gap)-gap;height=top+((len(ids)+cols-1)//cols)*row+70
 page=Image.new('RGB',(width,height),ink);d=ImageDraw.Draw(page)
 label(d,(pad,21),'EP001    /    V5.1',33,peach)
 label(d,(width-pad,25),f'S{ids[0]:02} – S{ids[-1]:02}',29,light,align='ra')
 label(d,(pad,65),'หกโมงเย็นที่อโศก     ภาพตรวจมุมกล้องก่อนเรนเดอร์',21 if width<800 else 29,light,True)
 for k,i in enumerate(ids):card(d,page,i,pad+k%cols*(w+gap),top+k//cols*row,w,small)
 label(d,(pad,height-60),'จัดภาพใหม่',24,peach,True)
 label(d,(pad+227,height-60),'ภาพเดิม',24,jade,True)
 label(d,(width-pad,height-57),'INTERNAL    /    24 FPS',19,muted,align='ra')
 return page
overview=sheet(list(range(1,50)),7,270,True)
overview.save(dest/'EP001_V51_Hands_Contact49.jpg',quality=94,subsampling=0)
pdf=canvas.Canvas(str(dest/'EP001_V51_Hands_Boards.pdf'))
pdf.setTitle('EP001 V5.1 | 49 shot previews')
def jpeg(page):
 from io import BytesIO
 b=BytesIO()
 page.save(b,format='JPEG',quality=93,subsampling=0)
 b.seek(0)
 return b
def add(page):
 w,h=page.size;pdf.setPageSize((w/2,h/2));pdf.drawImage(ImageReader(jpeg(page)),0,0,w/2,h/2);pdf.showPage()
before=root/'beforeHands'
if before.is_dir():
 for part,ids in enumerate([[2,4,7,9],[10,12,13,20],[29,30,32,33],[22,27,36,38]],1):
  page=Image.new('RGB',(1520,1490),ink);d=ImageDraw.Draw(page)
  label(d,(30,18),'EP001   /   V5.1     +     HANDS',28,light)
  label(d,(1488,18),f'{part:02}   /   04',28,peach,align='ra')
  for k,num in enumerate(ids):
   x=30+(k%2)*750;y=71+k//2*702
   for j,folder in enumerate([before,out]):
    xx=x+j*365
    label(d,(xx,y),f'S{num:02}    '+('BEFORE' if j==0 else 'AFTER'),23,muted if j==0 else jade)
    with Image.open(folder/f'S{num:02}.png') as pic:
     page.paste(pic.resize((360,640),Image.Resampling.LANCZOS),(xx,y+38))
  page.save(dest/f'EP001_V51_Hands_Compare{part}.jpg',quality=95,subsampling=0)
  add(page)
add(overview)
for a in range(1,50,4):
 ids=list(range(a,min(a+4,50)))
 page=sheet(ids,min(2,len(ids)),540)
 page.save(dest/f'{a:02}-{ids[-1]:02}.jpg',quality=94)
 add(page)
pdf.save()
with zipfile.ZipFile(dest/'EP001_V51_Hands_Frames.zip','w',zipfile.ZIP_DEFLATED) as z:
 for i,f in enumerate(frames,1):z.write(out/f'S{i:02}.png',f'S{i:02}_F{f:04}.png')
