"""Make a stacked 5s comparison using the previous mobile cut and the new chase."""
from pathlib import Path
import subprocess
import sys

folder = Path(__file__).resolve().parent / "output"
old = Path(sys.argv[1]).resolve() if len(sys.argv)>1 else folder / 'F3_Motion_15_Mobile.mp4'
new = folder / 'F3_Run_v2.mp4'
mobile = folder / 'F3_Run_v2_Mobile.mp4'
cmd = ['ffmpeg','-hide_banner','-loglevel','error','-y']
video = ['-c:v','libx264','-crf','18','-preset','veryfast','-movflags','+faststart']
subprocess.run(cmd + ['-i',str(new),'-vf','scale=540:960:flags=lanczos','-c:a','copy'] + video + [str(mobile)],check=True)

def panel(n, text, color):
    return (f"[{n}:v]crop=540:600:0:208,pad=540:644:0:44:color=0x0f1721,"
            f"drawtext=font=DejaVu Sans Mono:text='{text}':fontsize=19:x=18:y=12:fontcolor={color}[v{n}];")

graph = panel(0,"01   /   BEFORE","0xe2b38a") + panel(1,"02   /   AFTER","0x66e9d3") + '[v0][v1]vstack=inputs=2[compare]'
subprocess.run(cmd + ['-ss','10','-i',str(old),'-i',str(mobile),'-filter_complex',graph,
    '-map','[compare]','-map','1:a','-c:a','copy'] + video + [str(folder / 'F3_Run_Compare.mp4')],check=True)
graph = ('[0:v]trim=end_frame=240,setpts=PTS-STARTPTS[first];'
         '[first][1:v]concat=n=2:v=1:a=0[out];'
         '[0:a]atrim=end=10,asetpts=PTS-STARTPTS[a];'
         '[a][1:a]concat=n=2:v=0:a=1,atrim=end=15[sound]')
subprocess.run(cmd + ['-i',str(old),'-i',str(mobile),'-filter_complex',graph,'-map','[out]',
    '-map','[sound]','-c:a','aac','-b:a','160k'] + video + [str(folder / 'F3_Motion_15_v2_Mobile.mp4')],check=True)
