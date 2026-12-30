from render import *
target=root/'shared/downloads'
target.mkdir(parents=True,exist_ok=True)
def tc(f):
 s=round(1000*f/24)
 return f'00:{s//60000:02}:{s//1000%60:02},{s%1000:03}'
total=216 if 'open' in sys.argv else 3240
sub=out/'story.srt'
script=json.loads((here.parent/'production/EP001_V5_1.json').read_text())
with sub.open('w') as h:
 i=0
 for s in script['shots']:
  a=s['f0'];b=s['f1']+1
  if a>=total:break
  text=s['spokenText']
  if text:
   lines=[text]
   if len(text)>28 and ' ' in text:
    j=min([j for j,l in enumerate(text) if l==' '],key=lambda j:abs(j-len(text)/2))
    lines=[text[:j],text[j+1:]]
   if s['id']=='S34':lines=['สถานีต่อไป…','บางจาก']
   if s['id']=='S48':lines=['ทีนี้เอาไงครับ…','คุณจะรอวิน หรือวิ่งเลย?']
   for j,l in enumerate(lines):
    i+=1;start=a+round((b-a)*j/len(lines));end=a+round((b-a)*(j+1)/len(lines))
    if s['id']=='S48':start,end=[(3072,3120),(3132,3192)][j]
    print(i,tc(start)+' --> '+tc(end),l,'',sep='\n',file=h)
if total>216 and 'cached' not in sys.argv:
 for n in reuse:
  s=shots[n-1]
  sp.run(['ffmpeg','-loglevel','error','-y','-ss',str(s['start']/24),'-i',str(src/'orig.mp4'),'-frames:v',str(s['end']-s['start']),'-q:v','1','-start_number',str(s['start']),str(out/'%04d.jpg')],check=True)
for j in range(12):
 if (out/f'{684+j:04}.jpg').exists():shutil.copyfile(out/f'{684+j:04}.jpg',out/f'{36+j:04}.jpg')
assert all((out/f'{j:04}.jpg').exists() for j in range(total))
name='EP001_V51_'+('Opening' if total==216 else 'VisualPass01')
vf="drawbox=x=0:y=826:w=540:h=71:color=0x10192a:t=fill:enable='between(n,62,119)',subtitles="+str(sub)+":force_style='Fontname=Noto Sans Thai,Fontsize=11,Outline=1.3,Shadow=0.5,Bold=1,MarginV=23,PrimaryColour=&H00FFFFFF,OutlineColour=&H0014110D'"
sp.run(['ffmpeg','-loglevel','error','-y','-framerate','24','-i',str(out/'%04d.jpg'),'-i',str(out/'internal.wav'),'-map','0:v','-map','1:a','-vf',vf,'-t',str(total/24),'-c:v','libx264','-crf','17','-preset','superfast','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-movflags','+faststart',str(target/(name+'.mp4'))],check=True)
