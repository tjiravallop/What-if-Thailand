"""Build a contact sheet of identical frames without modifying either film."""
from pathlib import Path
import subprocess
from PIL import Image, ImageDraw, ImageFont
out=Path('output/v2')
panel=Image.new('RGB',(960,940),'#0b1220')
font=ImageFont.truetype('DejaVuSans-Bold.ttf',20)
pen=ImageDraw.Draw(panel)
for j,t in enumerate((12.7,28.5,51.8,104)):
    for i,video in enumerate((out.parent/'EP001_F3_TH.mp4',out/'EP001_V2_F3_TH.mp4')):
        frame=subprocess.check_output(['ffmpeg','-v','error','-ss',str(t),'-i',str(video),'-frames:v','1','-vf','scale=234:416','-pix_fmt','rgb24','-f','rawvideo','pipe:1'])
        x,y=(j%2)*480+i*240+3,j//2*470
        pen.text((x+5,y+7),f'V{i+1}   •   {int(t)//60:02}:{int(t)%60:02}',fill=['#e8dcc2','#55daca'][i],font=font)
        panel.paste(Image.frombytes('RGB',(234,416),frame),(x,y+43))
panel.save(out/'EP001_F3_V1_V2.jpg',quality=94)
