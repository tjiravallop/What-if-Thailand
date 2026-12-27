"""Generate only the seven pinned hospital cues, or inspect locally with no key."""
import argparse
import getpass
import os
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
import plan as p


def package(folder, report):
    archive = folder/'Hospital-Charon.zip'
    over = []
    with ZipFile(archive, 'w', ZIP_DEFLATED) as z:
        for cid, w in report['voice'].items():
            src = folder/'voice'/(cid+'.wav')
            n = p.inspect_pcm(src, 60*48000)
            w['samples'] = n
            print(f"{cid}: {n/48000:.3f}s / {w['max_samples']/48000:.3f}s")
            if n > w['max_samples']:
                over.append(cid)
            z.write(src, src.name)
        p.save(folder/'durations.json', dict(voice=report['voice'], overflow=over))
        for name in ['durations.json','pilot.srt']:
            z.write(folder/name,name)
    print('UPLOAD', archive, flush=True)
    return over


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('out', type=Path)
    parser.add_argument('--execute', action='store_true')
    args = parser.parse_args()
    dest = args.out.resolve()
    ep, report = p.build(dest)
    ids = [f'H{i:02}' for i in range(1,8)]
    lock = ep['tts_lock']
    p.require(list(lock['cues']) == ids and all(c['voice']=='Charon' for c in lock['cues'].values()), 'cast')
    # Local to this invocation only. Stored plan and camera fixture stay locked.
    lock['allow_generate'] = ids
    inputs = dest, ep, ep['series'], ep['shots'], p.tts.load_profiles(episode_dir=dest)
    check, rc = p.tts.run_tts(*inputs, dry_run=True)
    p.tts.print_tts_summary(check)
    if rc or not args.execute:
        return rc
    key = os.getenv('GEMINI_API_KEY','').strip()
    if check['run']['pending_api_calls'] and not key:
        key = getpass.getpass('GEMINI_API_KEY (hidden): ').strip()
    result, rc = p.tts.run_tts(*inputs,execute=True, api_key=key, max_requests=7,
                               max_retries=0, concurrency=1, rpm=6)
    p.tts.print_tts_summary(result)
    if rc or result['run']['stopped_reason']:
        return rc or 1
    over = package(dest,report)
    if over:
        print('Keep complete WAVs for review. Overflow:', ', '.join(over))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
