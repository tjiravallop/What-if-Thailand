"""Derive the review sheet and phone copy from the exact master frames."""
import subprocess
import sys
from pathlib import Path

root = Path(__file__).resolve().parent / 'output'
master = root / 'F3_Motion_15_v2.mp4'
frames = [3, 21, 78, 99, 129, 159, 196, 232, 263, 280, 306, 349]
select = '+'.join(f'eq(n,{i})' for i in frames)
vf = (f"select='{select}',scale=342:608,pad=342:652:0:0:color=0x101e26,"
      "drawtext=font=DejaVu Sans Mono:text='F3   /   %{pts\\:hms}':"
      "x=15:y=617:fontsize=21:fontcolor=0xffce8f,"
      "tile=4x3:padding=6:margin=6:color=0x09151c")
cmd = ['ffmpeg', '-v', 'error', '-y', '-i', str(master)]
subprocess.run(cmd + ['-vf', vf, '-frames:v', '1', '-q:v', '2',
                      str(root / 'F3_Key_Poses_v2.jpg')], cwd=root.parent, check=True)
if "--sheet-only" in sys.argv:
    raise SystemExit(0)
subprocess.run(cmd + ['-vf', 'scale=540:960:flags=lanczos', '-c:v', 'libx264', '-crf', '19',
                      '-preset', 'fast', '-c:a', 'copy', '-movflags', '+faststart',
                      str(root / 'F3_Motion_15_v2_Mobile.mp4')], check=True)
