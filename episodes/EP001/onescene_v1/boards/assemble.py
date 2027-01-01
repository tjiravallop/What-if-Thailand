"""Assemble and verify the internal EP001 motion pass, with a timed effects guide."""
from rig_guard import require_clip
from stills import here,root,rows
import sys
import json,subprocess

def probe(path,decode=False):
 cmd=['ffprobe','-v','error']
 if decode:cmd+=['-count_frames']
 return json.loads(subprocess.check_output(cmd+['-show_streams','-of','json',path]))['streams']

def assemble(folder=None,target=None):
 folder=folder or root/'motion_pass04'
 check=[sys.executable,here.parents[3]/'.agents/skills/wit-motion-continuity/check.py',here.parent/'production/EP001_V5_1.json']
 subprocess.run(check+['--clips',folder],check=True)
 listing=folder/'order.txt'
 paths=[]
 for i,row in enumerate(rows,1):
  p=folder/f'S{i:02}.mp4'
  require_clip(p,i)
  v,=probe(p)
  assert (v['width'],v['height'],v['avg_frame_rate'],int(v['nb_frames']))==(540,960,'24/1',row['frames']),p
  paths.append(f"file '{p.name}'")
 assert len(paths)==49 and sum(s['frames'] for s in rows)==3240
 listing.write_text('\n'.join(paths)+'\n')
 target=target or root/'shared/downloads/EP001_V51_MotionPass04_Guide.mp4'
 temp=folder/'review.mp4'
 subprocess.run(['ffmpeg','-v','error','-xerror','-y','-threads','2','-f','concat','-safe','1','-i',listing,
  '-i',folder/'effects.wav','-map','0:v','-map','1:a:0','-t','135','-vf','scale=in_range=auto:out_range=tv,format=yuv420p,drawbox=enable=eq(n\\,3239):color=black:t=fill',
  '-c:v','libx264','-threads','2','-preset','veryfast','-crf','17','-color_range','tv','-c:a','aac','-b:a','160k',
  '-movflags','+faststart','-metadata','title=EP001 V5.1 | Motion Pass 04 | Internal - guide audio',temp],check=True)
 v,a=probe(temp,True)
 assert int(v['nb_read_frames'])==3240 and v['avg_frame_rate']=='24/1'
 assert v['duration']=='135.000000' and abs(float(a['duration'])-135)<.025
 subprocess.run(check+['--video',temp,'--opening'],check=True)
 target.parent.mkdir(parents=True,exist_ok=True)
 temp.replace(target)
 print(target,target.stat().st_size,v['nb_read_frames'],v['duration'],a['codec_name'],a['duration'],flush=True)
if __name__=='__main__':assemble()
