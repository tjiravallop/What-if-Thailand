"""Check the three G1 tables and export review material without touching production."""
import argparse
import csv
import json
import re
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
EP = HERE.parents[1]
AUDIO = EP / 'EP002/r03/audio'
FPS = 24
VOICES = {'TAXI':'Fenrir', 'JIM':'Gacrux', 'FASAI':'Aoede', 'PA':'Sulafat',
          'SIDE':'Orus', 'G03':'Autonoe', 'NURSE':'Laomedeia'}
TOTAL = {1:3552, 2:3360, 3:3576}


def check(ok, reason):
    if not ok:
        raise ValueError(reason)


def frame(stamp):
    h, m, s, ms = map(int, re.split('[:,]', stamp))
    return round((((h*60+m)*60+s)*1000+ms)*FPS/1000)


def stamp(f):
    ms = round(1000*f/FPS)
    return f'00:{ms//60000:02}:{ms//1000%60:02},{ms%1000:03}'


def clock(f):
    return f'{f//1440:02}:{f//24%60:02}+{f%24:02}'


def source(path):
    cues = {}
    for block in path.read_text(encoding='utf-8-sig').strip().split('\n\n'):
        n, times, *lines = block.splitlines()
        a, b = map(frame, times.split(' --> '))
        cues[int(n)] = (a, b, '/'.join(lines))
    return cues


def table(k):
    rows = []
    last = 0
    for line in (HERE/f'EP00{k}.md').read_text().splitlines():
        if not line.startswith('| Q'):
            continue
        fields = [v.strip() for v in line.strip('|').split('|')]
        cue, time, span, who, take, text, delivery, art, picture, fx = fields
        a, b = map(int, span.split('–'))
        check(all(fields) and cue == f'Q{len(rows)+1:02}' and a == last < b, (k, cue, span))
        check(time == clock(a)+'–'+clock(b), (k, cue, time))
        check((who in ('CARD','FX')) == (take == '—'), (k, cue, who))
        rows.append(dict(cue=cue, start=a, end=b, role=who, take=take, text=text,
                         delivery=delivery, art=art, picture=picture, fx=fx))
        last = b
    check(len(rows)==40 and last==TOTAL[k], k)
    check(rows[0]['end']==72 and rows[2]['end']==240 and
          rows[1]['text'].startswith('ถ้าเกิดว่า…'), f'EP00{k} opening')
    return rows


def timings(k, n, r, src):
    a, b, t, ref = r['start'], r['end'], r['text'], r['take']
    if t == '—':
        return []
    if ref not in ('ใหม่','—'):
        ids = [int(i) for i in ref.removeprefix('EP002#').split('-')]
        group = [src[j] for j in range(ids[0], ids[-1]+1)]
        check('/'.join(x[2] for x in group)==t, f'EP00{k} Q{n} source {ref}')
        offset = a-group[0][0] if k==1 else 0
        parts = [(i+offset, j+offset, s) for i,j,s in group]
        # Reference subtitle spans are not measured WAV tails.
        if k==2 and n in (29,38):
            split = 2342 if n==29 else 3169
            head, tail = t.split('/')
            return [(parts[0][0],split,head),(split,parts[0][1],tail)]
        if k==1 and n==39:
            first, second = t.split('คลิป')
            return [(a,a+62,first+'คลิป'),(a+68,a+100,second)]
        return parts
    if k==3:
        if n in (16,21,25):
            spans = {16:((1356,1436),(1436,1476)),21:((1794,1816),(1830,1866)),
                     25:((2100,2140),(2140,2196))}[n]
            first, second = t.split('/')
            return [(*spans[0],first),(*spans[1],second)]
        b = {1:66,3:228,28:2480,30:2696,39:3520}.get(n,b)
    if k==3 and n==13:
        return [(1128,1152,'[เครื่องดับ]'),(1170,1200,'[มือถือสั่น]')]
    if k==3 and n==31:
        b=2792
    if k==2 and n==39:
        a=3288
    if k==2 and n==28:
        a,b = 2246,2274
    return [(a,b,t)]


def export(k, rows, out):
    src = source(EP/'EP001/v1.4/g6/r2/EP001-G6-R2-TH.srt' if k==1 else AUDIO/'EP002_R03.srt')
    captions, voice, ranges = [], [], []
    last = 0
    for n, r in enumerate(rows,1):
        parts = timings(k,n,r,src)
        ranges.append([(a,b,t.replace('/', '\n')) for a,b,t in parts])
        for a,b,txt in parts:
            check(last<=a and r['start']<=a<b<=r['end'] and txt.count('/')<2,
                  (k,n,last,a,b,txt))
            last = b
            captions.append(f'{len(captions)+1}\n{stamp(a)} --> {stamp(b)}\n'+txt.replace('/','\n')+'\n')
        if r['take']=='—':
            continue
        who = r['role']
        speaker = 'Charon' if who in ('B','C','D','E','F') else VOICES.get(who,'เทียบเสียงเดิม / รอเลือก')
        words = r['text'].replace('/',' ')
        # The censor occupies a gap in the existing take. Never synthesize its label.
        left, mark, right = words.partition('[ติ๊ด!]')
        voice.append([r['cue'],parts[0][0],parts[-1][1],who,speaker,r['take'],
                      left.strip(),bool(mark),right.strip(),r['delivery']])
    print(f'EP00{k} • {len(rows)} cues • {last}/{TOTAL[k]} last caption / frames • '
          f'{len(voice)} voice ({sum(v[5]=="ใหม่" for v in voice)} new) • {len(captions)} captions')
    if out:
        (out/f'EP00{k}.srt').write_text('\n'.join(captions)+'\n')
        with (out/f'EP00{k}-voice.csv').open('w',encoding='utf-8-sig',newline='') as f:
            w = csv.writer(f,lineterminator='\n')
            w.writerow('cue in_frame out_exclusive role voice source_srt speech_before censor speech_after delivery'.split())
            w.writerows(voice)
        with (out/f'EP00{k}-shots.csv').open('w',encoding='utf-8-sig',newline='') as f:
            w = csv.DictWriter(f, fieldnames=rows[0], lineterminator='\n')
            w.writeheader()
            w.writerows(rows)
    return ranges


def validate_cast(episode):
    # Compare only the synthesis inputs, independently of existing VM wave files.
    scripts = str(EP.parent/'.agents/skills/wit-production/scripts')
    sys.path.insert(0, scripts)
    try:
        import tts
    finally:
        sys.path.remove(scripts)
    profiles = tts.load_profiles(AUDIO/'voice_profiles.json')
    with tempfile.TemporaryDirectory() as tmp:
        def keys(data):
            cues = tts.extract_cues(Path(tmp),data,data['series'],data['shots'],profiles)
            return {c['id']:c['cache_key'] for c in cues}
        before = keys(json.loads((AUDIO/'episode.json').read_text()))
        after = keys(episode)
    allowed = {'R03_SC01_SH01', 'R03_SC01_SH04'}
    check(before.keys()==after.keys() and len(after)==36, 'EP002 TTS cue IDs')
    check({cid for cid in before if before[cid]!=after[cid]}==allowed, 'EP002 unexpected cache drift')
    check(set(episode['tts_lock']['allow_generate'])==allowed, 'EP002 generation list')


def audio_draft(rows, ranges, out):
    episode = json.loads((AUDIO/'episode.json').read_text())
    plan = json.loads((AUDIO/'sfx_plan.json').read_text())
    check(len(episode['shots'])==len(plan['shots'])==39, 'R03 shot count')
    plan['episode'] = 'EP002_DC_V2_G1'
    episode.update(title=plan['episode'],status='G1 REVIEW',note='a455418 • ตรวจ WAV ก่อนล็อก')
    # SH08 has two speakers, one shot. Preserve the original production IDs.
    for i,(s,p) in enumerate(zip(episode['shots'],plan['shots']),1):
        group = rows[7:9] if i==8 else [rows[i-1 if i<8 else i]]
        r = group[0]
        check(s['id']==p['shot'] and s['target_start_frame']==p['start_frame']==r['start']
              and s['target_end_frame_exclusive']==p['end_frame_exclusive']==group[-1]['end'],i)
        s['sfx_note']=p['sfx_note']=' • '.join(q['fx'] for q in group)
        if i in (1,4):
            words = r['text'].replace('/',' ')
            s.update(text=words,speech=words)
            if i==1:
                s.update(character='TAXI',emotion='normal',
                         style='Casual Bangkok taxi driver announcing arrival. Unaware of danger. Finish within 2.5 seconds.')
            else:
                s['title']='ย้อน 17:50 พร้อมพงษ์'
        # One source for SRT and Studio. SH08 joins two independent dialogue windows.
        parts = ranges[7:9] if i==8 else [ranges[i-1 if i<8 else i]]
        s['captions'] = [[a-r['start'],b-r['start'],text] for span in parts for a,b,text in span]
        check(all(0<=a<b<=s['frames'] for a,b,_ in s['captions']), s['id'])
    episode['tracks']=[t for t in episode['tracks'] if (t['at'],t['fx'])!=(2288,'beep')]
    plan['special_cues']=[c for c in plan['special_cues'] if c['id']!='CENSOR_BEEP_SH28']
    question,growl,yell=episode['shots'][25:28]
    for part,idx in ((question,26),(yell,28)):
        check(part['character']=='TAXI' and not part.get('lines') and
              part['text'].split()==rows[idx]['text'].replace('/',' ').split(),idx)
    check(growl['lines'][0]['delay']==38 and growl['lines'][0]['character']=='ZOMBIE','SH27')
    check(not any(t['fx']=='beep' and 2280<=t['at']<2376 for t in episode['tracks']), 'SH28')
    check(any(t['id']=='CARD_READER_SH36' for t in plan['special_cues']), 'SH36')
    episode['series'].setdefault('subStyle', {}).update(MarginL=32, MarginR=32)
    episode['tts_lock'] = json.loads((HERE/'EP002-tts-lock.json').read_text())
    validate_cast(episode)
    if out:
        bundle = out/'EP002'
        bundle.mkdir(exist_ok=True)
        check(bundle.resolve()!=AUDIO.resolve(), 'Do not overwrite R03')
        profile = (AUDIO/'voice_profiles.json').read_bytes()
        (bundle/'voice_profiles.json').write_bytes(profile)
        (bundle/'captions.srt').write_bytes((out/'EP002.srt').read_bytes())
        for name,data in [('episode',episode),('sfx_plan',plan)]:
            text = json.dumps(data,ensure_ascii=False,indent=2)+'\n'
            (bundle/f'{name}.json').write_text(text)
            (out/f'EP002-{name}.json').write_text(text)


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--out',type=Path)
    out=parser.parse_args().out
    if out:
        out.mkdir(parents=True,exist_ok=True)
    review=[]
    for k in TOTAL:
        rows=table(k)
        ranges=export(k,rows,out)
        header=(HERE/f'EP00{k}.md').read_text().splitlines()
        review.append([header[0][2:],header[4],rows])
        if k==2:
            audio_draft(rows,ranges,out)
        if k==3:
            with (EP/'EP003/r04/script.psv').open() as f:
                check([int(r['end']) for r in csv.DictReader(f,delimiter='|')]==[r['end'] for r in rows],'R04')
            check(rows[30]['start']==2728+16 and rows[31]['start']>2848,'กล่อง / ส้นเท้า')

    if out:
        template=(HERE/'review.template.html').read_text()
        data=json.dumps(review,ensure_ascii=False)
        data=data.replace('&', '&amp;').replace('<','&lt;').replace('>','&gt;')
        (out/'Directors-Cut-V2.html').write_text(template.replace('/*DATA*/[]',data))
