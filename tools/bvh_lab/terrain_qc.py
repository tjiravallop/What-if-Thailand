"""Reuse Terrain Phase 2 thresholds and validate the delivered review stream."""
import json
from pathlib import Path
import subprocess
import sys


def frames(video):
    cmd = ['ffprobe','-v','error','-count_frames','-select_streams','v:0',
           '-show_entries','stream=nb_read_frames,avg_frame_rate','-of','json',video]
    stream = json.loads(subprocess.check_output(cmd))['streams'][0]
    if stream['avg_frame_rate']!='24/1':
        raise ValueError('Expected 24 fps')
    return int(stream['nb_read_frames'])


def check(lib,folder):
    sys.path.insert(0,str(lib/'creative/library/terrain'))
    from run_terrain import summarize_telemetry
    from run_terrain_p2 import audit_seams
    reports = {}
    total = 0
    for key in ('p01','p02','p03','p04','p05'):
        data = json.loads((folder/(key+'.json')).read_text())
        rows = data['rows']
        report = summarize_telemetry(rows)
        report['seams'] = audit_seams(rows,data['meta']['seamFrames'])
        report['sources'] = sorted({r['source'] for r in rows})
        report['startFrame'] = total
        report['contacts'] = len(data['events']['events'])
        if (not report['pass'] or report['maxIkResidualMm']>1 or
                any(r['palms']!=2 or r['frame']!=i for i,r in enumerate(rows)) or
                len(rows)!=frames(folder/(key+'.mp4')) or len(rows)!=data['meta']['totalFrames']):
            raise ValueError((key,report))
        total += len(rows)
        reports[key] = report
    playlist = folder/'paths.txt'
    playlist.write_text(''.join(f"file '{k}.mp4'\n" for k in reports))
    video = folder/'RigF_C_Terrain.mp4'
    subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-i',playlist,
                    '-c','copy','-movflags','+faststart',video],check=True)
    if frames(video)!=total:
        raise ValueError('Combined frame count mismatch')
    video.with_suffix('.json').write_text(json.dumps(reports,indent=2))
    print('PASS',total,'frames',total/24,'seconds')


if __name__=='__main__':
    check(Path(sys.argv[1]),Path(sys.argv[2]))
