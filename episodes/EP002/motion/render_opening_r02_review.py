#!/usr/bin/env python3
"""EP002 Opening R02 Audio-Synced Review Runner (SC01_SH01..SC01_SH03 only — 424 frames @ 24fps).

Features:
- Reads real waveform of SC01_SH02_R02_review.wav (stdlib wave+struct, no numpy required)
- Trims ONLY trailing silence cleanly to <= 6.75s (162f) without cutting speech or speeding up audio
- Detects speech pause after "ถ้าหากว่า…" and calibrates 6 Opening R02 beats -> sh02_r02_waveform_cues.json
- Renders SC01_SH01 + SC01_SH02 + SC01_SH03 at 1080x1920 24fps + 540x960 review MP4 with real voices + ducked SFX
- Never runs full EP002 render and never generates/overwrites TTS
"""
import argparse
import concurrent.futures as cf
import json
import math
import os
import shutil
import struct
import subprocess as sp
import sys
import tempfile
import time
import wave
from pathlib import Path

MOTION_DIR = Path(__file__).resolve().parent
EP_DIR = MOTION_DIR.parent
REPO_ROOT = EP_DIR.parent.parent
sys.path.insert(0, str(MOTION_DIR))
import render_ep002 as R  # noqa: E402

OPENING_SHOTS = ('SC01_SH01', 'SC01_SH02', 'SC01_SH03')
DEFAULT_SH02_R02_WAV = EP_DIR / 'audio' / 'SC01_SH02_R02_review.wav'
DEFAULT_VOICE_DIR = EP_DIR / 'audio' / 'voice'
OUT_DIR = MOTION_DIR / 'output' / 'opening_r02_review'


def analyze_sh02_waveform(wav_path: Path, target_trim_sec: float = 6.75):
    """Analyze PCM WAV RMS envelope (10ms windows), detect pauses & trim trailing silence safely."""
    with tempfile.TemporaryDirectory(prefix='.wav_norm_') as td:
        pcm_wav = Path(td) / 'pcm16.wav'
        sp.run([
            'ffmpeg', '-y', '-v', 'error', '-i', str(wav_path),
            '-ac', '1', '-ar', '24000', '-c:a', 'pcm_s16le', str(pcm_wav),
        ], check=True)
        with wave.open(str(pcm_wav), 'rb') as wf:
            sr = wf.getframerate()
            n_frames = wf.getnframes()
            raw = wf.readframes(n_frames)
        samples = struct.unpack(f'<{n_frames}h', raw)
        orig_sec = n_frames / sr

        win = int(sr * 0.01)  # 10ms
        rms = []
        for i in range(0, len(samples) - win + 1, win):
            chunk = samples[i:i + win]
            val = math.sqrt(sum(s * s for s in chunk) / len(chunk)) / 32768.0
            rms.append(val)

        peak = max(rms) if rms else 1e-6
        thresh = max(0.012, peak * 0.06)

        # Find speech onset & last active speech window (never cut speech!)
        speech_idx = [i for i, v in enumerate(rms) if v >= thresh]
        onset_sec = (speech_idx[0] * 0.01) if speech_idx else 0.0
        end_speech_sec = ((speech_idx[-1] + 1) * 0.01) if speech_idx else orig_sec
        safe_trim_sec = min(orig_sec, max(end_speech_sec + 0.08, min(orig_sec, target_trim_sec)))
        if end_speech_sec + 0.04 <= target_trim_sec:
            safe_trim_sec = min(orig_sec, target_trim_sec)

        # Detect interior pauses (>= 120ms quiet) after onset to anchor "ถ้าหากว่า…" -> "ซอมบี้"
        pauses = []
        q_start = None
        for i, v in enumerate(rms):
            t = i * 0.01
            if t < onset_sec + 0.35 or t > end_speech_sec - 0.35:
                continue
            if v < thresh * 0.85:
                if q_start is None:
                    q_start = i
            else:
                if q_start is not None:
                    dur = (i - q_start) * 0.01
                    if dur >= 0.12:
                        pauses.append((q_start * 0.01, i * 0.01, dur))
                    q_start = None

        # First pause in 0.45s..1.90s marks end of "ถ้าหากว่า…" -> onset of "ซอมบี้"
        first_pause = next((p for p in pauses if 0.45 <= p[0] <= 1.90), None)
        t_zombie = first_pause[1] if first_pause else (onset_sec + 0.92)
        span = max(3.5, end_speech_sec - t_zombie)

        # Calibrate all 6 beats in 24fps local frames inside SC01_SH02 (0..170)
        f_whatif = max(0, int(round(onset_sec * 24)))
        f_zombie = max(f_whatif + 12, min(42, int(round(t_zombie * 24))))
        f_thailand = min(64, f_zombie + max(14, int(round(span * 0.15 * 24))))
        # Look for mid pause around 2.6s..4.0s for "แค่ห้านาที"
        mid_pause = next((p for p in pauses if 2.4 <= p[0] <= 4.1 and p[0] > t_zombie + 0.9), None)
        f_fivemin = int(round((mid_pause[1] if mid_pause else (t_zombie + span * 0.38)) * 24))
        f_fivemin = max(f_thailand + 18, min(92, f_fivemin))
        f_surge = max(f_fivemin + 18, min(118, int(round((t_zombie + span * 0.56) * 24))))
        f_station = max(f_surge + 22, min(142, int(round((t_zombie + span * 0.80) * 24))))
        f_end = min(168, max(f_station + 24, int(round(safe_trim_sec * 24))))

        return {
            'source_wav': str(wav_path),
            'orig_sec': round(orig_sec, 4),
            'speech_onset_sec': round(onset_sec, 3),
            'speech_end_sec': round(end_speech_sec, 3),
            'trimmed_sec': round(safe_trim_sec, 4),
            'detected_pauses': [[round(a, 3), round(b, 3), round(d, 3)] for a, b, d in pauses],
            'cues': {
                'fWhatIf': f_whatif,
                'fZombie': f_zombie,
                'fThailand': f_thailand,
                'fFiveMin': f_fivemin,
                'fSurge': f_surge,
                'fStation': f_station,
                'fEnd': f_end,
            },
        }


def _render_shot_with_cues(job):
    from playwright.sync_api import sync_playwright
    shot_id, total_frames, width, height, scale_out, out_mp4_str, cues = job
    out_mp4 = Path(out_mp4_str)
    out_mp4.parent.mkdir(parents=True, exist_ok=True)
    srv, port = R.start_repo_server()
    try:
        chrome = R.get_chrome_executable()
        with sync_playwright() as pw:
            browser = pw.chromium.launch(headless=True, args=['--disable-gpu'], executable_path=chrome)
            page = browser.new_page(viewport={'width': width, 'height': height})
            page.goto(f'http://127.0.0.1:{port}/episodes/EP002/motion/ep002_stage.html', wait_until='load')
            if cues:
                page.evaluate('(c) => { window.__SH02_R02_CUES = c; }', cues)
            page.evaluate('([sid, sc]) => window.EP002Stage.init(sid, sc)', [shot_id, scale_out])
            page.evaluate('([sid, f, tot]) => window.EP002Stage.renderFrame(sid, f, tot)', [shot_id, 0, total_frames])
            page.evaluate('() => new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)))')

            cmd = [
                'ffmpeg', '-y', '-v', 'error',
                '-f', 'image2pipe', '-vcodec', 'png', '-r', '24', '-i', '-',
                '-c:v', 'libx264', '-crf', '17', '-preset', 'fast', '-pix_fmt', 'yuv420p',
                '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709',
                '-movflags', '+faststart', str(out_mp4),
            ]
            with sp.Popen(cmd, stdin=sp.PIPE) as enc:
                for f_idx in range(total_frames):
                    page.evaluate('([sid, f, tot]) => window.EP002Stage.renderFrame(sid, f, tot)', [shot_id, f_idx, total_frames])
                    enc.stdin.write(page.screenshot(type='png'))
                enc.stdin.close()
                if enc.wait() != 0:
                    raise RuntimeError(f'ffmpeg failed on {shot_id}')
            browser.close()
        R.probe_video(out_mp4, total_frames, width, height)
        return shot_id, str(out_mp4)
    finally:
        srv.shutdown()
        srv.server_close()


def mix_opening_audio(ep, out_wav: Path, voice_dir: Path, sh02_wav: Path, trim_sec: float, total_frames: int, cues=None):
    """Mix SC01_SH01 + trimmed SC01_SH02_R02 + SC01_SH03 real voices + voice-ducked ambience/SFX (-14 LUFS)."""
    total_sec = total_frames / 24.0
    sh01_wav = voice_dir / 'SC01_SH01.wav'
    sh03_wav = voice_dir / 'SC01_SH03.wav'
    for p in (sh01_wav, sh02_wav, sh03_wav):
        if not p.is_file():
            raise FileNotFoundError(f'Missing real voice WAV: {p}')

    f_zombie = (cues or {}).get('fZombie', 22)
    f_surge = (cues or {}).get('fSurge', 96)
    sh01_rush_ms = int(round(66 / 24 * 1000))
    sh02_ms = int(round(133 / 24 * 1000))
    sh02_imp_ms = int(round((133 + f_zombie) / 24 * 1000))
    sh02_surge_ms = int(round((133 + f_surge) / 24 * 1000))
    sh03_ms = int(round(304 / 24 * 1000))

    with tempfile.TemporaryDirectory(prefix='.op_audio_') as td:
        T = Path(td)
        sh02_trim = T / 'SC01_SH02_trim.wav'
        # Trim ONLY trailing silence cleanly with tiny 25ms fade-out so speech is untouched
        fade_st = max(0.1, trim_sec - 0.025)
        sp.run([
            'ffmpeg', '-y', '-v', 'error', '-i', str(sh02_wav),
            '-af', f'atrim=0:{trim_sec:.4f},afade=t=out:st={fade_st:.4f}:d=0.025',
            '-ar', '48000', '-ac', '2', str(sh02_trim),
        ], check=True)

        # Voices at exact locked offsets + subtle city dusk ambience + 3 subtle voice-ducked SFX beats
        sp.run([
            'ffmpeg', '-y', '-v', 'error',
            '-i', str(sh01_wav),
            '-i', str(sh02_trim),
            '-i', str(sh03_wav),
            '-f', 'lavfi', '-t', f'{total_sec:.4f}', '-i', 'anoisesrc=c=pink:r=48000:a=0.012',
            '-f', 'lavfi', '-t', '0.42', '-i', 'anoisesrc=c=pink:r=48000:a=0.14',
            '-f', 'lavfi', '-t', '0.32', '-i', 'sine=f=68:r=48000',
            '-f', 'lavfi', '-t', '0.55', '-i', 'anoisesrc=c=pink:r=48000:a=0.11',
            '-filter_complex', (
                f'[0:a]aresample=48000,aformat=channel_layouts=stereo,apad=whole_dur={total_sec:.4f}[v1];'
                f'[1:a]aresample=48000,aformat=channel_layouts=stereo,adelay={sh02_ms}|{sh02_ms},apad=whole_dur={total_sec:.4f}[v2];'
                f'[2:a]aresample=48000,aformat=channel_layouts=stereo,adelay={sh03_ms}|{sh03_ms},apad=whole_dur={total_sec:.4f}[v3];'
                f'[v1][v2][v3]amix=inputs=3:normalize=0:duration=first,asplit=2[voice][voice_sc];'
                f'[3:a]aformat=channel_layouts=stereo,lowpass=f=620,highpass=f=85,volume=0.40[amb];'
                f'[4:a]aformat=channel_layouts=stereo,bandpass=f=480:w=360,afade=t=in:d=0.08,afade=t=out:st=0.22:d=0.20,volume=0.35,adelay={sh01_rush_ms}|{sh01_rush_ms},apad=whole_dur={total_sec:.4f}[sfx1];'
                f'[5:a]aformat=channel_layouts=stereo,lowpass=f=180,afade=t=in:d=0.015,afade=t=out:st=0.08:d=0.24,volume=0.18,adelay={sh02_imp_ms}|{sh02_imp_ms},apad=whole_dur={total_sec:.4f}[sfx2];'
                f'[6:a]aformat=channel_layouts=stereo,bandpass=f=560:w=420,afade=t=in:d=0.08,afade=t=out:st=0.30:d=0.25,volume=0.22,adelay={sh02_surge_ms}|{sh02_surge_ms},apad=whole_dur={total_sec:.4f}[sfx3];'
                f'[amb][sfx1][sfx2][sfx3]amix=inputs=4:normalize=0:duration=first[bed];'
                f'[bed][voice_sc]sidechaincompress=threshold=0.025:ratio=4:attack=15:release=180[bed_duck];'
                f'[voice][bed_duck]amix=inputs=2:normalize=0:duration=first,atrim=0:{total_sec:.4f},'
                f'loudnorm=I=-14:TP=-1.0:LRA=11[out]'
            ),
            '-map', '[out]', '-ar', '48000', '-ac', '2', str(out_wav),
        ], check=True)


def main():
    p = argparse.ArgumentParser(description='EP002 Opening R02 Sync & Review Renderer (SH01..SH03 only)')
    p.add_argument('--sh02-wav', default=str(DEFAULT_SH02_R02_WAV), help='Path to SC01_SH02_R02_review.wav')
    p.add_argument('--voice-dir', default=str(DEFAULT_VOICE_DIR), help='Directory with SC01_SH01.wav & SC01_SH03.wav')
    p.add_argument('--workers', type=int, default=3, help='Parallel Chromium workers (max 3 for SH01..SH03)')
    p.add_argument('--video-only', action='store_true', help='Skip audio mux (Dev offline test when WAVs are on VM)')
    p.add_argument('--review-only', action='store_true', help='Render 540x960 only (fast Dev check)')
    p.add_argument('--target-trim-sec', type=float, default=6.75, help='Max trimmed duration for SH02 R02 WAV (default 6.75s = 162f)')
    args = p.parse_args()

    ep, _, srt_text, _ = R.load_locked_episode()
    R.ensure_rig_bundles()
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    # 1. Waveform analysis on real SH02 R02 WAV if present
    sh02_wav = Path(args.sh02_wav).resolve()
    cues = None
    trim_sec = args.target_trim_sec
    if sh02_wav.is_file():
        wf_info = analyze_sh02_waveform(sh02_wav, args.target_trim_sec)
        cues = wf_info['cues']
        trim_sec = wf_info['trimmed_sec']
        (OUT_DIR / 'sh02_r02_waveform_cues.json').write_text(json.dumps(wf_info, indent=2, ensure_ascii=False), encoding='utf-8')
        print(f"[waveform] {sh02_wav.name}: orig={wf_info['orig_sec']}s -> trim={trim_sec}s | cues={cues}", flush=True)
    else:
        print(f'[waveform] WAV not found locally ({sh02_wav}); using calibrated default Thai cues.', flush=True)

    # 2. Build Opening-only SRT (SC01_SH01..SC01_SH03 = 424 frames) synced to waveform split if available
    opening_shots = [s for s in ep['shots'] if s['id'] in OPENING_SHOTS]
    total_open_f = sum(s['frames'] for s in opening_shots)
    sub_style = ep['series'].get('subStyle', {'FontSize': 13, 'Bold': -1, 'Outline': 2, 'Shadow': 0, 'MarginV': 54, 'MarginL': 16, 'MarginR': 34})
    font_name = ep['series'].get('font', 'Noto Sans Thai')
    style_parts = [f'FontName={font_name}'] + [f'{k}={sub_style[k]}' for k in ('FontSize', 'Bold', 'Outline', 'Shadow', 'MarginV', 'MarginL', 'MarginR') if k in sub_style]

    srt_lines, idx = [], 1
    for sh in opening_shots:
        caps = list(sh.get('captions', []))
        if sh['id'] == 'SC01_SH02' and cues and len(caps) == 2:
            f_split = max(48, min(100, int(cues['fFiveMin'])))
            f_cap_end = max(f_split + 40, min(sh['frames'] - 4, int(cues['fEnd'])))
            caps = [[0, f_split, caps[0][2]], [f_split, f_cap_end, caps[1][2]]]
        for c0, c1, txt in caps:
            srt_lines.append(f'{idx}\n{R.stamp_srt(sh["start_frame"] + c0)} --> {R.stamp_srt(sh["start_frame"] + c1)}\n{txt}\n')
            idx += 1
    srt_path = OUT_DIR / 'EP002_opening_R02.srt'
    srt_path.write_text('\n'.join(srt_lines), encoding='utf-8')

    # 3. Render video clips (1080p full + 540p review, or 540p only on Dev)
    w, h, sc = (540, 960, 0.5) if args.review_only else (1080, 1920, 1.0)
    parts_dir = OUT_DIR / f'parts_{w}'
    jobs = [(s['id'], s['frames'], w, h, sc, str(parts_dir / f"{s['id']}.mp4"), cues) for s in opening_shots]
    t0 = time.perf_counter()
    workers = max(1, min(args.workers, len(jobs)))
    print(f'[opening] Rendering {len(jobs)} shots ({total_open_f}f = {total_open_f/24:.3f}s) at {w}x{h} with {workers} workers ...', flush=True)
    with cf.ProcessPoolExecutor(max_workers=workers) as pool:
        results = dict(pool.map(_render_shot_with_cues, jobs))
    print(f'[opening] Video shots rendered in {time.perf_counter() - t0:.2f}s', flush=True)

    # 4. Concat + optional real audio mix + burn locked Thai subtitles
    mix_wav = OUT_DIR / 'EP002_opening_R02_mix.wav'
    has_audio = False
    if not args.video_only:
        mix_opening_audio(ep, mix_wav, Path(args.voice_dir).resolve(), sh02_wav, trim_sec, total_open_f, cues=cues)
        has_audio = True

    with tempfile.TemporaryDirectory(dir=OUT_DIR, prefix='.op_mux_') as td:
        T = Path(td)
        lst = T / 'list.txt'
        lst.write_text(''.join(f"file '{Path(results[s['id']]).resolve()}'\n" for s in opening_shots), encoding='utf-8')
        raw_mp4 = T / 'raw.mp4'
        sp.run(['ffmpeg', '-y', '-v', 'error', '-f', 'concat', '-safe', '0', '-i', str(lst), '-c', 'copy', str(raw_mp4)], check=True)

        audio_in = ['-i', str(mix_wav)] if has_audio else []
        audio_enc = ['-c:a', 'aac', '-b:a', '224k'] if has_audio else ['-an']

        if not args.review_only:
            out_1080 = OUT_DIR / 'EP002_opening_R02_1080p.mp4'
            sp.run([
                'ffmpeg', '-y', '-v', 'error', '-i', str(raw_mp4), *audio_in,
                '-vf', f"subtitles={srt_path.resolve()}:force_style='{','.join(style_parts)}'",
                '-c:v', 'libx264', '-crf', '17', '-preset', 'fast', '-pix_fmt', 'yuv420p',
                '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709',
                *audio_enc, '-movflags', '+faststart', str(out_1080),
            ], check=True)
            R.probe_video(out_1080, total_open_f, 1080, 1920, check_audio=has_audio)
            print(f'[DONE] 1080p -> {out_1080} ({out_1080.stat().st_size/1024:.1f} KB)', flush=True)

            out_540 = OUT_DIR / 'EP002_opening_R02_review_540p.mp4'
            sp.run([
                'ffmpeg', '-y', '-v', 'error', '-i', str(out_1080),
                '-vf', 'scale=540:960:flags=lanczos',
                '-c:v', 'libx264', '-crf', '20', '-preset', 'fast', '-pix_fmt', 'yuv420p',
                *(('-c:a', 'copy') if has_audio else ('-an',)), '-movflags', '+faststart', str(out_540),
            ], check=True)
            R.probe_video(out_540, total_open_f, 540, 960, check_audio=has_audio)
            print(f'[DONE] 540p  -> {out_540} ({out_540.stat().st_size/1024:.1f} KB)', flush=True)
        else:
            out_540 = OUT_DIR / 'EP002_opening_R02_review_540p.mp4'
            sp.run([
                'ffmpeg', '-y', '-v', 'error', '-i', str(raw_mp4), *audio_in,
                '-vf', f"subtitles={srt_path.resolve()}:force_style='{','.join(style_parts)}'",
                '-c:v', 'libx264', '-crf', '19', '-preset', 'fast', '-pix_fmt', 'yuv420p',
                '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709',
                *audio_enc, '-movflags', '+faststart', str(out_540),
            ], check=True)
            R.probe_video(out_540, total_open_f, 540, 960, check_audio=has_audio)
            print(f'[DONE] 540p  -> {out_540} ({out_540.stat().st_size/1024:.1f} KB)', flush=True)


if __name__ == '__main__':
    main()
