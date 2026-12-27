"""P2-I offline EP002 rehearsal. Render once, replace one line in a new directory."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess as sp
import sys
import time

import numpy as np
from scipy.io import wavfile

import check_delivery as qc
import studio
import qc_checks
from stage_25d import check_mask

HERE = Path(__file__).resolve().parent
DIRECTOR = 'r03_director.js'
PREVIEW = 'EP002_R03_preview_540p.mp4'
ALT = 'SC04_SH12_L02.wav'
HASH = {
    DIRECTOR: 'd7a618eeb76bb7ab251cbaa063095424e273feb5bd3d7c7a5715542c93f4bfe7',
    PREVIEW: '88734ad0d5c95c03ae718b0960d2b8311927386e5b618c64fc97dc248be1ba30',
    ALT: '6dfadf3ac963d920a52c47ad84f18ec7423dba856cc04f053c8bfa849e106e6d',
    'T37.png': '2fa45fb4341b95c567e7ee535be8e08577e66908367bce0366a68bbc0b755f9c',
    'T44.png': 'c59dcf30be0693884c9438e615a07286aadd5d5d5c75d74ece5ffc92aa22edfc',
    'sky.png': 'f2388b3189e6612a205f39d1a932e61cb663394d89987aabcbb397790dde008d',
    'EP002_R03.srt': '9a040a99ea6f6e6b6d55299b46e506f22ed7a9b0ef4c525d87a3606c7bae6718',
}
CUTS = [96,132,192]
ALT_DELAY = 4  # Frames. Keep the first syllable of "สอง" behind the cut at f132.
N = 288
FPS = 24
SPF = 2000
START, STOP = 96*SPF, 162*SPF  # 4.000–6.750 s, including the transition to room tone


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verify(path, digest):
    if sha(path) != digest:
        raise ValueError(f'Wrong version: {path.name}')


def save(path, obj):
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2)+'\n',encoding='utf8')


def board():
    # Original SH19–21 (96 frames each). The nurse has one continuous line across the insert.
    def f3(num, start, assets, captions):
        return dict(id=f'SH{num}', frames=96-start, hook='r03.js', captions=captions,
                    props=[dict(file=name,layer='source') for name in assets])
    insert = dict(id='SH20_stage', mode='stage_25d', frames=36,
                  stage=dict(preset='corridor_v1',style=dict(material='unlit',ink='#0B1C29'),
                             fog=dict(near=5.6,far=28,color='#9ac1c5'),
                             camera=dict(preset='dolly',target='nurse',framing='medium',
                                         yaw=15, **{'from':1.65,'to':1.30})),
                  actors=[dict(id='nurse',pair='19/19A',rig='p9',motion='look',
                               at=[.22,0,-2.3],yaw=325,height=1.64,face='worry')],
                  captions=[[0,36,'คิวตรวจเบื้องต้น\nรอประมาณ']])
    return dict(series=dict(width=1080,height=1920,fps=24,font='Noto Sans Thai',
                            colorPreset='clean_neutral',burnSubs=False),
                status='P2I_REHEARSAL_ONLY',shots=[
        f3(19,0,['sky.png','T44.png'],[[0,39,'หกโมงสี่สิบห้า'],[42,81,'คนแรกไปถึง\nโรงพยาบาลแล้วครับ']]),
        insert,
        f3(20,36,['T37.png'],[[0,29,'สองชั่วโมงนะคะคุณพี่']]),
        f3(21,0,['T37.png'],[[0,31,'ตอนพี่เขานั่งลง'],[34,64,'มีคนลุกให้ครับ']])])


def prepare(inputs, dest):
    for name in HASH:
        if name != ALT:
            verify(inputs/name, HASH[name])
    ep = board()
    # Reuse the pinned director through Studio's own hook. Only bind the local canvas and
    # preloaded bitmaps. This adapter never calls the director's network-based init().
    source = (inputs/DIRECTOR).read_text(encoding='utf8')
    marker = 'window.EP002R03Stage = {'
    if source.count(marker) != 1:
        raise ValueError('Director interface changed')
    js = source.replace(marker,marker+"""
      bindCanvas(canvasCtx, id, images) {
        ctx = canvasCtx;
        SHOT_ASSETS[id].forEach((name,i) => imgCache.set('/'+name+'__resolved', images['prop_'+i]));
      },""")
    hook = 'if (!window.EP002R03Stage) {\n'+(HERE/'camera_scale.js').read_text(encoding='utf8')
    hook += '\n;'+js+"""
    }
    const id = 'R03_SC04_' + state.shot.id;
    const stage = window.EP002R03Stage;
    stage.bindCanvas(ctx, id, state.pics);
    stage.renderFrame(id, state.f + 96 - state.shot.frames, 96);
    """
    dest.mkdir(parents=True,exist_ok=False)
    for name in ('sky.png','T44.png','T37.png'):
        shutil.copyfile(inputs/name,dest/name)
    (dest/'r03.js').write_text(hook,encoding='utf8')
    save(dest/'episode.json',ep)
    return ep


def render(inputs, dest, workers):
    t = time.monotonic()
    ep = prepare(inputs,dest)
    for mode in ('plan','video'):
        args=[sys.executable,'-B',str(HERE/'studio.py'),mode,str(dest),'--workers',str(workers)]
        with (dest/(mode+'.log')).open('w') as log:
            sp.run(args,check=True,stdout=log)
    result = dest/'output/540'
    clip, = result.glob('silent-*.mp4')
    count = sum(line.startswith('render ') for line in (dest/'video.log').read_text().splitlines())
    if count != len(ep['shots']):
        raise ValueError('Expected cold render')
    save(dest/'plates.json',dict(seconds=time.monotonic()-t,rendered=count,sha256=sha(clip)))
    return clip


def check_captions(inputs, result):
    srt = (result/'captions.srt').read_text(encoding='utf8')
    source = qc_checks.parse_srt((inputs/'EP002_R03.srt').read_text(encoding='utf-8-sig'))[18:21]
    cues = qc_checks.parse_srt(srt)
    normalize = lambda text: ''.join(text.split())
    if len(cues) != 6 or len(source) != 3:
        raise ValueError('Expected three original lines split into six cues')
    for i,line in enumerate(source):
        a,b = cues[2*i:2*i+2]
        if (normalize(a['text']+b['text']) != normalize(line['text']) or
                round((line['t0']-60)*FPS) != round(a['t0']*FPS) or
                round((line['t1']-60)*FPS) != round(b['t1']*FPS)):
            raise ValueError(f'R03 SH{19+i} caption or timing mismatch')
    if [round(c['t0']*FPS) for c in cues] != [0,42,96,132,192,226]:
        raise ValueError('Unexpected reveal frame')
    timeline = json.loads((result/'timeline.json').read_text())
    warnings = qc_checks.check_subtitles(srt,timeline)
    if warnings:
        raise ValueError(warnings)
    return cues


def render_subs(cues, path, qa):
    # 540p coordinates within the half-size Reels box. Centiseconds round down
    # so the first visible frame is the requested CFR frame.
    def ts(t):
        cs = round(t*FPS)*100//FPS
        return f'0:00:{cs//100:02}.{cs%100:02}'
    lines = ['''[Script Info]
ScriptType: v4.00+
PlayResX: 540
PlayResY: 960
WrapStyle: 2
ScaledBorderAndShadow: yes
[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Sub,Noto Sans Thai,35,&H00FFFFFF,&H00FFFFFF,&H0022170B,&H800F0802,-1,0,0,0,100,100,0,0,1,2.5,1,5,0,0,0,1
[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text''']
    for cue in cues:
        body = r'\N'.join(cue['lines'])
        # Keep the second cue clear of the animated ticket 085 at screen left.
        ticket = round(cue['t0'] * FPS) == 42
        x, size = (299,30) if ticket else (225,35)
        tail = rf',Sub,,0,0,0,,{{\pos({x},568)\fs{size}}}' + body
        mask = lines[0] + '\nDialogue: 0,0:00:00.00,0:00:01.00' + tail + '\n'
        check_mask(path.parent,mask,540,cue,qa)
        lines.append(f"Dialogue: 0,{ts(cue['t0'])},{ts(cue['t1'])}" + tail)
    path.write_text('\n'.join(lines)+'\n',encoding='utf8')


def ff(directory, *args):
    sp.run(['ffmpeg','-nostdin','-v','error','-xerror','-n',*args],check=True,cwd=directory)


def pcm(path):
    rate,x = wavfile.read(path)
    if rate != 48000 or x.dtype != np.int16 or x.ndim!=2 or x.shape[1]!=2:
        raise ValueError('Expected PCM16 48 kHz stereo')
    return x


def splice(base, take):
    if base.shape != (N*SPF,2) or take.shape != (115200,2):
        raise ValueError('Audio duration mismatch')
    # The source is a mix. Fill the nurse window with adjacent room tone from
    # the same scene. Preserve every original sample outside [96,162).
    ambience = base[330000:376000].astype(float)
    x = np.linspace(0,np.pi/2,2400)[:,None]
    room = ambience
    while len(room) < STOP-START:
        join = room[-len(x):]*np.cos(x) + ambience[:len(x)]*np.sin(x)
        room = np.vstack([room[:-len(x)],join,ambience[len(x):]])
    patch = room[:STOP-START].copy()
    def rms(x):
        return np.sqrt(np.mean(np.square(x.astype(float))))
    gain = min(rms(base[START:START+len(take)])/rms(take),
               29100/np.abs(take.astype(float)).max())
    voice = take.astype(float)*gain
    voice[:96] *= np.linspace(0,1,96)[:,None]
    voice[-480:] *= np.linspace(1,0,480)[:,None]
    offset = ALT_DELAY * SPF
    patch[offset:offset+len(voice)] += voice
    fade = np.linspace(0,1,960)[:,None]
    patch[:960] = base[START:START+960]*(1-fade) + patch[:960]*fade
    patch[-960:] = patch[-960:]*(1-fade) + base[STOP-960:STOP]*fade
    if np.abs(patch).max() >= 32767:
        raise ValueError('Insufficient peak headroom')
    y = base.copy()
    y[START:STOP] = np.rint(patch)
    return y, float(20*np.log10(gain))


def mux(dest, picture, wav, name):
    ff(dest,'-i',picture,'-i',wav,'-map','0:v','-map','1:a','-c:v','copy',
       '-c:a','aac','-b:a','192k','-movflags','+faststart',name)


def first(inputs,dest,clip):
    result = dest/'output/540'
    cues = check_captions(inputs,result)
    qa = json.loads((result/'qa.json').read_text())
    render_subs(cues,dest/'trial.ass',qa)
    verify(inputs/PREVIEW,HASH[PREVIEW])
    ff(dest,'-ss','60','-i',inputs/PREVIEW,'-t','12','-vn','-ar','48000','-ac','2','A.wav')
    ff(dest,'-i',clip,'-vf','ass=trial.ass','-an','-c:v','libx264','-threads','2',
       '-preset','veryfast','-crf','15','-pix_fmt','yuv420p','-colorspace','bt709',
       '-color_primaries','bt709','-color_trc','bt709','picture.mp4')
    mux(dest,'picture.mp4','A.wav','A.mp4')
    save(dest/'lock.json',{k:sha(dest/k) for k in ('A.mp4','A.wav','episode.json','trial.ass')})


def replace(base, take, dest):
    # All version checks precede any output. No Studio/Chromium call on this path.
    verify(take,HASH[ALT])
    locks = json.loads((base/'lock.json').read_text())
    for name in ('A.mp4','A.wav','episode.json','trial.ass'):
        verify(base/name,locks[name])
    if json.loads((base/'episode.json').read_text()) != board():
        raise ValueError('Unexpected rehearsal board')
    original = pcm(base/'A.wav')
    edited,gain = splice(original,pcm(take))
    changed = np.flatnonzero(np.any(original != edited,axis=1))
    if not changed.size or changed[0]<START or changed[-1]>=STOP:
        raise ValueError('Wrong audio change interval')
    dest.mkdir(parents=True,exist_ok=False)
    wavfile.write(dest/'B.wav',48000,edited)
    mux(dest,base/'A.mp4','B.wav','B.mp4')
    return dict(rendered=0,video_codec_action='copy',gain_db=gain,delay_frames=ALT_DELAY,
                changed_samples=int(changed.size),window_samples=[START,STOP])


def audit(base, alt, report):
    before,after = base/'A.mp4',alt/'B.mp4'
    for path in (before,after):
        qc.check_clock(path,FPS,audio=True)
        streams = studio.probe(path)
        v, = [s for s in streams if s['codec_type']=='video']
        a, = [s for s in streams if s['codec_type']=='audio']
        if (v['width'],v['height'],v['nb_frames'],v['avg_frame_rate'],a['codec_name'],
            a['sample_rate'],a['channels']) != (540,960,'288','24/1','aac','48000',2):
            raise ValueError('Unexpected preview format')
    qa = qc.inspect_delivery(after,board(),alt,reference=before,inspect=[58,96,132,144,192,226])
    if qa['cuts'] != CUTS:
        raise ValueError('Unexpected cuts')
    # AAC has transform overlap. Check exact sample boundaries on the two PCM files.
    x,y = pcm(base/'A.wav'),pcm(alt/'B.wav')
    if (not np.array_equal(x[:START],y[:START]) or not np.array_equal(x[STOP:],y[STOP:])
            or np.array_equal(x[START:STOP],y[START:STOP])):
        raise ValueError('PCM outside edit or unchanged')
    # Negative control uses the same entry point and an existing, good destination.
    locks = [sha(p) for p in (before,after,base/'A.wav',alt/'B.wav')]
    try:
        replace(base,base/'A.wav',alt)
    except ValueError as exc:
        if str(exc) != 'Wrong version: A.wav':
            raise
    else:
        raise ValueError('Wrong take accepted')
    if locks != [sha(p) for p in (before,after,base/'A.wav',alt/'B.wav')]:
        raise ValueError('Negative test modified outputs')
    qa.update(report, wrong_take='rejected; existing movies and PCM untouched',sha256=dict(zip(('A.mp4','B.mp4','A.wav','B.wav'),locks)),
              scope='EP002 R03 SH19–21 rehearsal. Source preview mix, not isolated stems.',
              manual_frames=[58,96,132,144,192,226], release=False)
    save(alt/'delivery.json',qa)
    if qa['errors']:
        raise ValueError(qa['errors'])
    return qa


def second(base, take, dest):
    dest = dest.resolve()
    start = time.monotonic()
    report = replace(base,take,dest)
    report['seconds'] = time.monotonic()-start
    qa = audit(base,dest,dict(first=json.loads((base/'timing.json').read_text()),second=report))
    print('PASS',qa['first'],qa['second'],qa['reference'],dest/'delivery.json')


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    commands = cli.add_subparsers(dest='action',required=True)
    trial = commands.add_parser('run')
    trial.add_argument('inputs',type=Path)
    trial.add_argument('output',type=Path)
    trial.add_argument('--workers',type=int,default=2)
    edit = commands.add_parser('replace')
    edit.add_argument('base',type=Path)
    edit.add_argument('take',type=Path)
    edit.add_argument('output',type=Path)
    args = cli.parse_args()
    if args.action == 'replace':
        second(args.base.resolve(),args.take.resolve(),args.output)
        return
    inputs,root = args.inputs.resolve(),args.output.resolve()
    verify(inputs/ALT,HASH[ALT])
    base = root/'first'
    root.mkdir(parents=True,exist_ok=False)
    start = time.monotonic()
    clip = render(inputs,base,args.workers)
    first(inputs,base,clip)
    metrics = json.loads((base/'plates.json').read_text())
    save(base/'timing.json',dict(rendered=metrics['rendered'],studio_seconds=metrics['seconds'],
                                 seconds=time.monotonic()-start,workers=args.workers))
    second(base,inputs/ALT,root/'edit')


if __name__ == '__main__':
    main()
