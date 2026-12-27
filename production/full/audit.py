"""Verify final decoded audio, frame alignment, safe zones and visual cache isolation."""
from copy import deepcopy
import json
from pathlib import Path
import re
import subprocess
import time
import wave
import numpy as np
from PIL import Image
from production.lib.cache import compute_shot_cache_key, check_cache_hit
from production.lib.manifest import load_and_validate_manifest
from production.lib.overlay import render_overlay_segments
from production.lib.utils import ffprobe_media
from .director import OUT, read, save, sha256_file
from .master import CP2, MANIFEST
from .revision import delta


def require(ok, detail):
    if not ok:
        raise ValueError(detail)


def cache_test(m):
    def edits(change):
        alt = deepcopy(m)
        change(alt)
        return delta(m,alt)['render']
    start = time.monotonic()
    hits = []
    sizes = []
    for shot in m['shots']:
        key,_ = compute_shot_cache_key(shot,m,'ffv1')
        hit,path,_,meta = check_cache_hit(shot,key,'ffv1',24,[1080,1920],OUT/'cache')
        require(hit, 'Missing or invalid cache for '+shot['shot_id'])
        hits.append(shot['shot_id'])
        sizes.append(path.stat().st_size)
    elapsed = time.monotonic()-start
    render = dict(subtitle=edits(lambda v:v['subtitles'][0].update(text='เปลี่ยนคำ')),
                  audio=edits(lambda v:v['audio']['cues'][0].update(gain_db=-4)),
                  camera=edits(lambda v:v['shots'][1]['params']['camera'].update(y_to=20)),
                  seed=edits(lambda v:v['shots'][2].update(seed=944)))
    require(render==dict(subtitle=[],audio=[],camera=['S02'],seed=['S03']),render)
    return dict(verified=hits,bytes=sum(sizes),lookup_seconds=round(elapsed,3),
                would_render=render)


def stream_test(path, size, frames):
    info = ffprobe_media(path)
    video, = [s for s in info['streams'] if s['codec_type']=='video']
    audio, = [s for s in info['streams'] if s['codec_type']=='audio']
    require([video['width'],video['height']]==size, path)
    require(video['codec_name']=='h264' and video['pix_fmt']=='yuv420p',video['codec_name'])
    require(video['r_frame_rate']==video['avg_frame_rate']=='24/1', 'Non CFR')
    require(int(video['nb_read_frames'])==frames,video['nb_read_frames'])
    require(audio['codec_name']=='aac' and audio['sample_rate']=='48000' and audio['channels']==2,'AAC stereo')
    require(abs(float(audio['duration'])-frames/24)<1/24,audio['duration'])
    require(video.get('color_space')=='bt709',video.get('color_space'))
    return dict(file=path.name,sha256=sha256_file(path),resolution=size,frames=frames,
                fps=24,space=video['color_space'],audio_seconds=audio['duration'],bytes=path.stat().st_size)


def audio_test(report):
    wav = Path(report['outputs']['master_wav'])
    require(sha256_file(wav)==sha256_file(CP2/'review.wav'),'Reviewer audio differs from master')
    with wave.open(str(wav)) as source:
        pcm = np.frombuffer(source.readframes(source.getnframes()),dtype='<i2').reshape(-1,2)/32768.
    require(len(pcm)==2304000 and np.max(np.abs(pcm))<.99,'bad peak or length')
    require(not report['audio']['overruns'],'audio overrun')
    probe = subprocess.run(['ffmpeg','-hide_banner','-nostats','-i',report['outputs']['master_mp4'],
                            '-vn','-af','loudnorm=print_format=json','-f','null','-'],
                           capture_output=True,text=True,check=True)
    levels, _ = json.JSONDecoder().raw_decode(probe.stderr[probe.stderr.rfind('{'):])
    require(float(levels['input_tp'])<0,'clipped audio')
    return dict(lufs=float(levels['input_i']),true_peak_dbtp=float(levels['input_tp']),
                range_lu=float(levels['input_lra']),samples_per_channel=len(pcm),sample_rate=48000)


def caption_test(report, manifest):
    blocks = Path(report['outputs']['srt']).read_text().strip().split('\n\n')
    cues = [c for c in report['audio']['cues'] if c['stem']=='narration']
    require(len(blocks)==len(cues)==len(manifest['shots'])==8,'missing cues')
    times = []
    for cue,sub,block in zip(cues,manifest['subtitles'],blocks,strict=True):
        lines=block.splitlines()
        require(lines[2:]==[sub['text']],lines)
        numbers=re.findall(r'(\d+):(\d+):(\d+),(\d+)',lines[1])
        ts=[int(h)*3600+int(m)*60+int(s)+int(ms)/1000 for h,m,s,ms in numbers]
        require(len(ts)==2 and abs(ts[0]*24-sub['start_frame'])<.025 and
                abs(ts[1]*24-sub['end_frame'])<.025,ts)
        require(sub['start_frame']<=cue['start_frame']<cue['end_frame_exact']<=sub['end_frame'],cue['id'])
        times.append(dict(id=cue['id'],start=sub['start_frame'],end=sub['end_frame'],
                          speech_start=cue['start_frame'],speech_end=cue['end_frame_exact']))
    return times


def bounds(manifest):
    """The bottom edge of the phone notice is at y=1538 in S08."""
    from playwright.sync_api import sync_playwright
    from production.lib.utils import find_chromium
    with sync_playwright() as api:
        browser=api.chromium.launch(executable_path=find_chromium(),args=['--disable-gpu'])
        segments=render_overlay_segments(manifest,browser,cache_dir=OUT/'cache')
        browser.close()
    boxes=[]
    for seg in segments:
        if not seg['state']['subtitles']:
            continue
        with Image.open(seg['png_path']) as img:
            x1,y1,x2,y2=img.getchannel('A').crop((0,1100,1080,1920)).getbbox()
        box=[x1,y1+1100,x2,y2+1100]
        require(x1>=72 and x2<=1008 and box[3]<=1700,box)
        boxes.append(box)
    require(len(boxes)==8 and boxes[7][1]>1538,boxes)
    return boxes


def visual_test(master):
    # Compare approved frames against the final decoded master, excluding overlays.
    samples = CP2/'comparison'
    samples.mkdir(exist_ok=True)
    subprocess.run(['ffmpeg','-loglevel','error','-y','-i',str(master),'-vf',
                    r"select=eq(mod(n\,144)\,0)+eq(mod(n\,144)\,72)+eq(mod(n\,144)\,143)",
                    '-fps_mode','vfr','-q:v','2',str(samples/'%02d.jpg')],check=True)
    scores = []
    for i in range(24):
        path = OUT/'frames'/f'S{i//3+1:02}_{(0,72,143)[i%3]:03}.jpg'
        def rgb(p):
            with Image.open(p) as img:
                return np.array(img.convert('RGB'),dtype=np.int16)[140:1490]
        err=np.abs(rgb(path)-rgb(samples/f'{i+1:02}.jpg'))
        scores.append(dict(frame=path.stem,rgb_mae=round(float(err.mean()),3)))
    require(max(s['rgb_mae'] for s in scores)<12,scores)
    return scores


def audit():
    manifest=load_and_validate_manifest(MANIFEST).normalized_manifest
    report=read(CP2/'build_report.json')
    require(report['qc']['passed'],report['qc']['defects'])
    require(not report['core_engine_touched'],'Rig baseline changed')
    require(not load_and_validate_manifest(MANIFEST,mode_override='release').ok,'release was allowed')
    master=Path(report['outputs']['master_mp4'])
    mobile=Path(report['mobile_preview']['mobile_mp4'])
    result=dict(cache=cache_test(manifest),sound=audio_test(report),captions=caption_test(report,manifest),
                master=stream_test(master,[1080,1920],1152),mobile=stream_test(mobile,[540,960],1152),
                subtitle_boxes=bounds(manifest),images=visual_test(master))
    save(CP2/'audit.json',result)
    print(result['sound'],result['cache'])


if __name__=='__main__':
    audit()
