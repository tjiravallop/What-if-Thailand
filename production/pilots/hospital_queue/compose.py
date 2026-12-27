"""Combine clean P1-B plates and P1-C audio, burn the pilot overlays once."""
import argparse
import hashlib
import json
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


def apply_sync(ep, report, dest, config):
    captions = []
    for q in ep['shots']:
        line, = q['lines']
        cid = line['id']
        w = report['voice'][cid]
        timing = config['takes'][cid]
        wav = dest/'voice'/(cid+'.wav')
        p.require(hashlib.sha256(wav.read_bytes()).hexdigest()==timing['sha256'],cid+' take mismatch')
        a,b,c,d = [timing[k] for k in ('delay','first_end','second','end')]
        p.require(0<=a<b<=c<d<=w['end']-w['start'],cid+' caption range')
        p.require(w['samples']+a*p.SPF<=w['max_samples'],cid+' delay overflow')
        line.update(delay=a,gain=10**(timing['gain_db']/20))
        w['mix_start'] = w['start']+a
        for sub,(lo,hi) in zip(q['captions'],[(a,b),(c,d)]):
            sub[:2]=[lo,hi]
            times = ' --> '.join(p.studio.stamp(w['start']+v) for v in (lo,hi))
            captions.append(f'{len(captions)+1}\n{times}\n{sub[2]}\n')
    for tr in ep['tracks']:
        tr['gain'] *= 10**(config['bed_db'][Path(tr['file']).stem]/20)
    p.save(dest/'episode.json',ep)
    report['preview']='VOICE_REVIEW'
    p.save(dest/'sources.json',report)
    (dest/'pilot-sync.srt').write_text('\n'.join(captions)+'\n',encoding='utf8')
    shutil.copyfile(dest/'pilot-sync.srt', dest/'pilot.srt')


def compose(video, dest, takes, sync=None):
    p.studio.verify(video,576,540)
    ep, report = p.build(dest,preview=True,takes=takes)
    shutil.copyfile(dest/'pilot.srt', dest/'pilot-plan.srt')
    track = dest/'bed_only.wav'
    name = 'Hospital-noVO.mp4'
    if takes:
        p.require(not report['missing_vo'],str(report['missing_vo']))
        (dest/'voice').mkdir()
        for cid in report['voice']:
            shutil.copyfile(takes/(cid+'.wav'),dest/'voice'/(cid+'.wav'))
        if sync:
            apply_sync(ep, report, dest, json.loads(sync.read_text()))
        track = dest/'mix.wav'
        p.sound.assemble(dest,ep,lambda path:p.studio.local(dest,path),track,576)
        # Resampling in loudnorm can place 1 LSB of pre-ringing just
        # before H07. Only clear quantization noise at the rest boundary.
        rate, pcm = p.wavfile.read(track)
        rest = pcm[p.REST[0]*p.SPF:p.REST[1]*p.SPF]
        if rest.any():
            p.require(not rest[:-32].any() and rest.min() >= -1 and rest.max() <= 1,
                      'unexpected audio in dramatic silence')
            rest[:] = 0
            p.wavfile.write(track, rate, pcm)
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
    parser.add_argument('--sync',type=Path)
    args=parser.parse_args()
    if args.sync and not args.takes:
        parser.error('--sync requires --takes')
    compose(args.video.resolve(),args.out.resolve(),args.takes,args.sync)
