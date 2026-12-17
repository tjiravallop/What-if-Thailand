"""Editorial cut from timed F3 storyboard key poses, 24fps, 48kHz."""
from render import O,rows,THAI_FONT_PATH
from PIL import Image,ImageFont,ImageDraw
import subprocess as sp,os,json
from scipy.io import wavfile
import numpy as np
rate=48000
mix=np.zeros(145*rate)
srt=[];log=[]
def stamp(f):
 ms=round(f/24*1000)
 return f'00:{ms//60000:02}:{ms//1000%60:02},{ms%1000:03}'
def blip(pos,n,hz,vol=.095):
 t=np.arange(n)/rate
 mix[pos:pos+n]+=vol*np.sin(t*hz*2*np.pi)*np.minimum(1,np.minimum(t,t[-1]-t)*200)
def voice(p):
 sr,x=wavfile.read(p)
 assert sr==rate
 a=x.astype(float)/32768
 idx=np.flatnonzero(abs(a)>.008)
 a=a[max(0,idx[0]-1700):idx[-1]+2400]
 return .79*np.tanh(a*.195/np.std(a))
def caption(im,cc):
 lines=cc.split('\n')
 d=ImageDraw.Draw(im)
 for size in range(57,32,-1):
  font=ImageFont.truetype(str('/usr/share/fonts/truetype/noto/NotoLoopedThai-Bold.ttf'),size)
  width=max(d.textlength(l,font) for l in lines)
  if width<725:break
 assert width<735,cc
 y=1370-(len(lines)-1)*39
 d.rounded_rectangle((500-width/2-28,y-61,500+width/2+28,y+55+78*(len(lines)-1)),24,'#102235')
 for j,l in enumerate(lines):
  d.text((500,y+j*78),l,font=font,anchor='mm',fill='#ffda7c' if 'ติ๊ด' in l else 'white',stroke_width=0)
def split(cc):
 if 'เย็นวันศุกร์' in cc:return cc.replace(' ใคร','\nใคร')
 if 'คนอีกฝั่ง' in cc:return cc.replace('ว่าเกิด','\nว่าเกิด')
 if 'ข้างหน้าเป็น' in cc:return cc.replace(' ข้างหลัง','\nข้างหลัง')
 if len(cc)<25:return cc
 if 'กว่า[' in cc:return cc.replace('ยังมี','\nยังมี')
 if 'เห็นเขาวิ่ง' in cc:return cc.replace(' ใคร','\nใคร')
 spaces=[j for j,x in enumerate(cc) if x==' ']
 if not spaces:return cc
 j=min(spaces,key=lambda j:abs(j-len(cc)/2))
 return cc[:j]+'\n'+cc[j+1:]
for i,r in enumerate(rows):
 shift={16:-21,23:-12,24:-5,27:-2}
 f=int(r['start_frame'])+shift.get(i,0)
 stop=int(r['end_frame_exclusive'])+shift.get(i+1,0)
 n=stop-f
 data=dict(shot=r['shot_id'],start=f,end=stop)
 cc=split(r['cc_draft'])
 if cc:
  parts=[voice(O/f'{i}-{j}.wav') for j,key in enumerate(['vo_before','vo_after']) if r[key]]
  beep=int(r['bleep_frames'])*2000
  budget=n*2000-8000-beep
  ratio=max(1,sum(map(len,parts))/budget)
  if ratio>1:
   parts=[np.frombuffer(sp.check_output(['ffmpeg','-loglevel','error','-f','f32le','-ar','48000','-i','-','-af',f'atempo={ratio*1.012}','-f','f32le','-'],input=a.astype('<f4').tobytes()),dtype='<f4') for a in parts]
  pos=f*2000+4000
  data.update(tempo=round(ratio,3),voice_start=pos)
  for j,a in enumerate(parts):
   mix[pos:pos+len(a)]+=a
   pos+=len(a)
   if beep and not j:
    data.update(bleep_start=pos,bleep_samples=beep)
    if i==16:
     blip(pos,8000,1010,.163);blip(pos+12000,8000,1010,.163)
    else:blip(pos,beep,1010,.163)
    pos+=beep
  assert pos<=stop*2000
  data.update(voice_end=pos)
  srt.append(f'{len(srt)+1}\n{stamp(f)} --> {stamp(stop)}\n{cc}\n\n')
 if i in [7,32,33,34]:blip(f*2000,4200,660);blip(f*2000+4200,4100,880)
 if i in [15,18,19,28,36]:blip(f*2000,7700,74,.18)
 if i==27:blip(f*2000,7300,523);blip(f*2000+7900,8300,392)
 log.append(data)
 for key in range(2):
  im=Image.open(O/f'{i}-{key}.jpg')
  if cc:caption(im,cc)
  jpg=O/f'card{i}-{key}.jpg'
  im.save(jpg,quality=94)
  for t in range(n):
   # The insert returns to the original carriage before the next cut.
   use=int(n*.24<=t<n*.79) if i==11 else int(t>=n*.52)
   if key==use:
    link=O/f'f{f+t:04}.jpg'
    link.unlink(missing_ok=True);os.link(jpg,link)
(O/'EP001.srt').write_text(''.join(srt))
(O/'timing.json').write_text(json.dumps(log,indent=2)+'\n')
print('Max tempo',max(a.get('tempo',0) for a in log),flush=True)
wavfile.write(O/'guide.wav',rate,(np.clip(mix,-.98,.98)*32767).astype('<i2'))
sp.run(['ffmpeg','-loglevel','error','-y','-framerate','24','-i','f%04d.jpg','-i','guide.wav','-i','EP001.srt','-map','0:v','-map','1:a','-map','2:s','-c:s','mov_text','-metadata:s:s:0','language=tha','-disposition:s:0','0','-af','volume=3.5dB','-vf','scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p','-c:v','libx264','-preset','superfast','-crf','18','-threads','4','-colorspace','bt709','-color_trc','bt709','-color_primaries','bt709','-c:a','aac','-b:a','160k','-ac','2','-movflags','+faststart','EP001.mp4'],cwd=O,check=True)
