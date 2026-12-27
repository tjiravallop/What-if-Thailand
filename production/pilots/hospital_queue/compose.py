"""Combine clean P1-B plates and P1-C audio, burn the pilot overlays once."""
import argparse
from pathlib import Path
import shutil
import subprocess
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent/'audio'))
import plan as p


def overlays(ep):
    ass = """[Script Info]
ScriptType: v4.00+
PlayResX: 540
PlayResY: 960
WrapStyle: 2
ScaledBorderAndShadow: yes
[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Caption,Noto Sans Thai,39,&H00FFFFFF,&H00FFFFFF,&H00251B10,&H70251B10,-1,0,0,0,100,100,0,0,1,3,1,5,0,0,0,1
Style: Brand,DejaVu Sans,24,&H0067D8FF,&H00FFFFFF,&H00251B10,&H70251B10,-1,0,0,0,100,100,0,0,3,4,0,5,0,0,0,1
[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    def stamp(f):
        cs=f*100//24
        return f"0:00:{cs//100:02}.{cs%100:02}"

    def line(a,b,style,text,x,y):
        return f"Dialogue: 0,{stamp(a)},{stamp(b)},{style},,0,0,0,,{{\\pos({x},{y})}}{text}\n"

    ass += line(0,240,'Caption',r'{\fs25\bord2}เหตุการณ์สมมติ',256,104)
    ass += line(72,240,'Brand','WHAT IF THAILAND',256,146)
    for q,start,y in zip(ep['shots'],p.CUTS,[727,700,774,360,738,733,731]):
        for a,b,text in q['captions']:
            ass += line(start+a,start+b,'Caption',text,248,y)
    return ass


def compose(video, dest, takes):
    p.studio.verify(video,576,540)
    ep, report = p.build(dest,preview=True,takes=takes)
    track = dest/'bed_only.wav'
    name = 'Hospital-noVO.mp4'
    if takes:
        p.require(not report['missing_vo'],str(report['missing_vo']))
        (dest/'voice').mkdir()
        for cid in report['voice']:
            shutil.copyfile(takes/(cid+'.wav'),dest/'voice'/(cid+'.wav'))
        track = dest/'mix.wav'
        p.sound.assemble(dest,ep,lambda path:p.studio.local(dest,path),track,576)
        p.inspect_pcm(track,1152000,master=True)
        name = 'Hospital-VO-review.mp4'
    (dest/'pilot.ass').write_text(overlays(ep), encoding='utf8')
    subprocess.run(['ffmpeg','-v','error','-xerror','-i',str(video),'-i',str(track),
                    '-map','0:v:0','-map','1:a:0','-vf','ass=pilot.ass','-c:v','libx264',
                    '-pix_fmt','yuv420p','-crf','16','-af','volume=-0.4dB','-c:a','aac','-b:a','192k',
                    '-movflags','+faststart',name],cwd=dest,check=True)
    p.studio.verify(dest/name,576,540,final=True)
    print(dest/name)


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('video',type=Path)
    parser.add_argument('out',type=Path)
    parser.add_argument('--takes',type=Path)
    args=parser.parse_args()
    compose(args.video.resolve(),args.out.resolve(),args.takes)
