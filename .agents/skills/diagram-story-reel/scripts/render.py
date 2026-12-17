"""Render a vertical story as animated diagrams on dotted paper."""
import argparse
from bisect import bisect_right
import json, math, os
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
from xml.sax.saxutils import escape
from PIL import Image, ImageDraw

W,H,FPS=540,960,30
PAPER=(250,248,236); INK=(33,39,44); MINT=(159,221,196)
GOLD=(255,213,107); CORAL=(247,163,151); WHITE=(255,255,250)

def write_text(text, xy, size, color, image, directory, bold=False, width=445):
    path=Path(directory)/'type.png'
    subprocess.run(['pango-view','--no-display','--pixels','--margin=0',
                    '--background=transparent','--wrap=word-char','--width',str(width),
                    '--foreground','#%02x%02x%02x'%color,'--font',f"Noto Sans Thai {'Bold ' if bold else ''}{size}",
                    '--markup','--text',escape(text),'--output',str(path)],check=True)
    with Image.open(path) as file:
        layer=file.convert('RGBA')
    box=layer.getbbox()
    if box:
        image.paste(layer.crop(box),xy,layer.crop(box))


def build_card(text, color, folder, selected=False):
    card=Image.new('RGB',(412,93),color)
    d=ImageDraw.Draw(card)
    d.rounded_rectangle((1,1,410,91),15,fill=color,outline=INK,width=3)
    d.line((27,48,36,57,53,35) if selected else (26,47,52,47),fill=INK,width=4,joint='curve')
    write_text(text,(76,33),27,INK,card,folder,True,323)
    return card

def build_base(scene, folder):
    page=Image.new('RGB',(W,H),PAPER)
    draw=ImageDraw.Draw(page)
    for y in range(18,H,19):
        for x in range(19,W,19):
            draw.ellipse((x,y,x+1,y+1),fill=(200,197,177))
    draw.rounded_rectangle((41,124,500,267),13,fill=GOLD)
    write_text(scene['title'],(59,153),43,INK,page,folder,True,423)
    draw.rounded_rectangle((41,749,500,823),13,fill=WHITE,outline=INK,width=2)
    write_text(scene['caption'],(55,774),25,INK,page,folder,True,435)
    write_text('',(222,885),18,(88,91,87),page,folder,True)
    return page

def draw_arrow(draw, x, start, end):
    draw.line((x,start,x,end),fill=INK,width=3)
    draw.line((x-7,end-8,x,end,x+7,end-8),fill=INK,width=3,joint='curve')

def draw_icon(draw, scene, progress):
    center = 270
    lift = round(14*(1-min(1, progress*10))**2)
    y = 306 + lift
    if scene.get('icon') == 'mail':
        draw.rounded_rectangle((center-50,y,center+50,y+56),9,fill=CORAL,outline=INK,width=3)
        draw.line((center-47,y+4,center,y+34,center+47,y+4),fill=INK,width=3,joint='curve')
    elif scene.get('icon') == 'cloud':
        draw.ellipse((center-44,y+19,center+11,y+49),fill=MINT,outline=INK,width=3)
        draw.ellipse((center-17,y,center+24,y+48),fill=MINT,outline=INK,width=3)
        draw.rounded_rectangle((center-41,y+25,center+47,y+51),13,fill=MINT,outline=INK,width=3)
        draw.rectangle((center-28,y+24,center+26,y+42),fill=MINT)
    elif scene.get('icon') == 'lock':
        draw.arc((center-19,y,center+19,y+44),180,360,fill=INK,width=4)
        draw.rounded_rectangle((center-36,y+20,center+36,y+64),9,fill=CORAL,outline=INK,width=3)
        draw.ellipse((center-4,y+32,center+4,y+41),fill=INK)
        draw.line((center,y+39,center,y+50),fill=INK,width=3)
    elif scene.get('icon') == 'person':
        draw.ellipse((center-20,y,center+20,y+36),fill=MINT,outline=INK,width=3)
        draw.rounded_rectangle((center-42,y+34,center+42,y+65),14,fill=MINT,outline=INK,width=3)
    else:
        draw.rounded_rectangle((center-43,y,center+43,y+55),8,fill=CORAL,outline=INK,width=3)
        draw.line((center-29,y+18,center+26,y+18),fill=INK,width=4)
        draw.line((center-29,y+33,center+7,y+33),fill=INK,width=4)

def render(script, voice, output, folder):
    scenes=json.loads(script.read_text())
    starts=json.loads(voice.with_suffix('.marks.json').read_text())
    assert len(starts)==len(scenes) and starts[0]==0 and starts==sorted(set(starts))
    duration=float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',str(voice)],text=True))+1.0
    ends=[*starts[1:],duration]
    for scene in scenes:
        wanted={'file':2,'flow':3,'contrast':2}
        if len(scene['items'])!=wanted[scene['type']]:
            raise ValueError('Use 2 items for file and contrast; 3 for flow')
    layers=[(build_base(s,folder),[build_card(t,(MINT,WHITE,CORAL)[j],folder,j==2)
                                   for j,t in enumerate(s['items'])]) for s in scenes]
    command=['ffmpeg','-v','error','-y','-f','rawvideo','-pixel_format','rgb24',
             '-video_size',f'{W}x{H}','-framerate',str(FPS),'-i','pipe:0','-i',str(voice),
             '-map','0:v','-map','1:a','-af','apad=pad_dur=1','-vf','scale=1080:1920',
             '-c:v','libx264','-preset','veryfast','-threads','4','-crf','18','-pix_fmt','yuv420p',
             '-c:a','aac','-movflags','+faststart',str(output)]
    with subprocess.Popen(command,stdin=subprocess.PIPE) as encode:
        for frame in range(math.ceil(duration*FPS)):
            seconds=frame/FPS
            i=bisect_right(starts,seconds)-1
            phase=(seconds-starts[i])/(ends[i]-starts[i])
            base, cards=layers[i]
            current=base.copy()
            d=ImageDraw.Draw(current)
            draw_icon(d, scenes[i], phase)
            y_start=389 if len(cards)==3 else 414
            for j,card in enumerate(cards):
                progress=min(1,max(0,(phase-(.03+.21*j))/.065))
                if progress==0:
                    continue
                y=y_start+(111 if len(cards)==3 else 127)*j
                if j and scenes[i]['type']=='flow':
                    draw_arrow(d,270,y-24,y-4)
                elif j and scenes[i]['type']=='contrast':
                    d.line((260,y-17,280,y-17),fill=INK,width=2)
                    d.line((260,y-11,280,y-11),fill=INK,width=2)
                    d.line((264,y-5,277,y-23),fill=INK,width=2)
                d.rounded_rectangle((68,y+6,481,y+100),15,fill=(204,207,192))
                current.paste(card,(63+round((1-progress)**2*23),y))
            encode.stdin.write(current.tobytes())
        encode.stdin.close()
        if encode.wait():
            raise RuntimeError('Video encode failed')

if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('story', type=Path)
    parser.add_argument('voice', type=Path, help='Narrated WAV with adjacent .marks.json')
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    with TemporaryDirectory() as folder:
        fonts=Path(__file__).resolve().parents[1]/'fonts'
        config=Path(folder)/'fontconfig.xml'
        config.write_text(f'<fontconfig><dir>{escape(str(fonts))}</dir><cachedir>{escape(folder)}</cachedir></fontconfig>')
        os.environ['FONTCONFIG_FILE']=str(config)
        render(args.story, args.voice, args.output, folder)
