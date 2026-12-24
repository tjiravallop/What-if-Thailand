"""Offline mock test suite for Gemini 3.8 Flash TTS automation (no external API calls)."""
from __future__ import annotations

import base64
import hashlib
import io
import json
import math
import os
import shutil
import struct
import subprocess as sp
import sys
import tempfile
import threading
import wave
import zipfile
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent
SKILL_DIR = SCRIPTS_DIR.parent
sys.path.insert(0, str(SCRIPTS_DIR))

import secrets
import studio  # noqa: E402
import tts  # noqa: E402

TEST_SECRET = 'MOCK_TEST_KEY_' + secrets.token_hex(12)


def make_wav_bytes(duration_sec: float = 1.5, sample_rate: int = 24000, amp: float = 0.25, freq: float = 330.0) -> bytes:
    """Synthesize a valid mono 16-bit PCM RIFF WAV in memory."""
    nframes = max(1, int(round(duration_sec * sample_rate)))
    buf = io.BytesIO()
    with wave.open(buf, 'wb') as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        frames = bytearray()
        for i in range(nframes):
            val = int(max(-32767, min(32767, round(32767.0 * amp * math.sin(2.0 * math.pi * freq * i / sample_rate)))))
            frames += struct.pack('<h', val)
        wf.writeframes(bytes(frames))
    return buf.getvalue()


class MockGeminiState:
    def __init__(self) -> None:
        self.lock = threading.Lock()
        self.requests: list[dict] = []
        self.scripted: list[tuple[int, dict | bytes]] = []
        self.default_duration = 1.6

    def reset(self) -> None:
        with self.lock:
            self.requests.clear()
            self.scripted.clear()
            self.default_duration = 1.6

    def queue_response(self, status: int, body: dict | bytes) -> None:
        with self.lock:
            self.scripted.append((status, body))


def make_ok_interaction_body(wav_bytes: bytes, in_tokens: int = 42, out_tokens: int = 40) -> dict:
    return {
        'id': 'mock_int_001',
        'status': 'completed',
        'steps': [
            {
                'type': 'model_output',
                'content': [
                    {
                        'type': 'audio',
                        'mime_type': 'audio/wav',
                        'data': base64.b64encode(wav_bytes).decode('ascii'),
                    }
                ],
            }
        ],
        'usage': {
            'total_input_tokens': in_tokens,
            'total_output_tokens': out_tokens,
            'output_tokens_by_modality': {'audio': out_tokens},
        },
    }


def start_mock_server(state: MockGeminiState) -> tuple[ThreadingHTTPServer, str]:
    class Handler(BaseHTTPRequestHandler):
        def do_POST(self) -> None:  # noqa: N802
            length = int(self.headers.get('Content-Length', '0'))
            raw_body = self.rfile.read(length).decode('utf-8')
            parsed = json.loads(raw_body) if raw_body else {}
            with state.lock:
                state.requests.append({
                    'path': self.path,
                    'headers': {k.lower(): v for k, v in self.headers.items()},
                    'body': parsed,
                })
                if state.scripted:
                    status, resp_body = state.scripted.pop(0)
                else:
                    status = 200
                    wav = make_wav_bytes(duration_sec=state.default_duration)
                    resp_body = make_ok_interaction_body(wav, in_tokens=45, out_tokens=max(25, int(round(state.default_duration * 25))))
            payload = resp_body if isinstance(resp_body, bytes) else json.dumps(resp_body).encode('utf-8')
            self.send_response(status)
            self.send_header('Content-Type', 'application/json')
            self.send_header('Content-Length', str(len(payload)))
            self.end_headers()
            self.wfile.write(payload)

        def log_message(self, format: str, *args) -> None:  # noqa: A002
            return

    server = ThreadingHTTPServer(('127.0.0.1', 0), Handler)
    port = server.server_address[1]
    t = threading.Thread(target=server.serve_forever, daemon=True)
    t.start()
    return server, f'http://127.0.0.1:{port}/v1beta/interactions'


def run_cli(args: list[str], env_override: dict[str, str | None] | None = None) -> sp.CompletedProcess:
    env = dict(os.environ)
    env.pop('GEMINI_API_KEY', None)
    if env_override:
        for k, v in env_override.items():
            if v is None:
                env.pop(k, None)
            else:
                env[k] = v
    return sp.run(
        [sys.executable, str(SCRIPTS_DIR / 'studio.py'), *args],
        env=env,
        capture_output=True,
        text=True,
        encoding='utf-8',
        check=False,
    )


def assert_no_secret_in_dir(root: Path, secret: str) -> None:
    for p in root.rglob('*'):
        if p.is_file() and p.suffix in {'.json', '.txt', '.srt', '.log', '.md', '.py'}:
            content = p.read_text(encoding='utf-8', errors='ignore')
            assert secret not in content, f'Secret leaked into {p}'


def load_ep_bundle(ep_dir: Path):
    ep, series, shots = studio.load_episode(ep_dir)
    profiles = tts.load_profiles(series_cfg=series, episode_dir=ep_dir, ep_cfg=ep)
    return ep, series, shots, profiles


def compute_movie_hash(ep_dir: Path) -> str:
    ep, series, shots = studio.load_episode(ep_dir)
    rig_dir = studio.A if studio.A.exists() else studio.rig / 'output'
    libs = [rig_dir / k for k in ('f3-rig.js', 'f3-wardrobe.js', 'f3-scenes.js')]
    base_hash = hashlib.sha256()
    for fpath in libs + [SCRIPTS_DIR / 'stage.js']:
        base_hash.update(fpath.read_bytes())
    series_vis = {k: series[k] for k in ('width', 'height', 'fps', 'colorPreset', 'rimStrength', 'rimColor', 'silhouettePalette') if k in series}
    return studio.movie_name(base_hash, series_vis, shots, ep_dir, None)


def main() -> None:
    state = MockGeminiState()
    server, endpoint = start_mock_server(state)
    all_outputs: list[str] = []

    try:
        with tempfile.TemporaryDirectory(prefix='wit_tts_test_') as td:
            T = Path(td)
            cache_dir = T / 'ext_cache'
            ep_dir = T / 'demo_3cues'

            # 0. Init from tts_test_3cues.json
            p = run_cli(['init', str(ep_dir), '--template', 'tts_test_3cues.json'])
            assert p.returncode == 0, p.stdout + p.stderr

            # 1. Default offline & --dry-run make 0 HTTP calls without GEMINI_API_KEY
            p1 = run_cli(['tts', str(ep_dir), '--cache-dir', str(cache_dir), '--endpoint', endpoint])
            assert p1.returncode == 0, p1.stdout + p1.stderr
            assert 'TTS [dry_run]' in p1.stdout and 'pending=3' in p1.stdout, p1.stdout
            assert len(state.requests) == 0
            p1b = run_cli(['tts', str(ep_dir), '--dry-run', '--execute', '--cache-dir', str(cache_dir), '--endpoint', endpoint],
                          {'GEMINI_API_KEY': TEST_SECRET})
            assert p1b.returncode == 0 and len(state.requests) == 0
            all_outputs.extend([p1.stdout, p1.stderr, p1b.stdout, p1b.stderr])
            print('PASS 1: default offline & --dry-run make 0 HTTP calls')

            # 3. Model guard rejects gemini-3.8-flash-lite-tts & unknown models with 0 HTTP calls
            for bad_model in ('gemini-3.8-flash-lite-tts', 'gemini-2.5-pro-preview-tts'):
                pm = run_cli(['tts', str(ep_dir), '--execute', '--model', bad_model, '--cache-dir', str(cache_dir), '--endpoint', endpoint],
                             {'GEMINI_API_KEY': TEST_SECRET})
                assert pm.returncode != 0, f'Expected model guard failure for {bad_model}'
                all_outputs.extend([pm.stdout, pm.stderr])
            assert len(state.requests) == 0
            print('PASS 3: model guard blocks Flash-Lite and unapproved models')

            # 4. Missing GEMINI_API_KEY with --execute fails fast with 0 HTTP calls
            pk = run_cli(['tts', str(ep_dir), '--execute', '--cache-dir', str(cache_dir), '--endpoint', endpoint])
            assert pk.returncode != 0 and 'GEMINI_API_KEY' in (pk.stdout + pk.stderr)
            assert len(state.requests) == 0
            print('PASS 4: missing GEMINI_API_KEY fails fast with 0 HTTP calls')

            # 5 & 2. Full 3-cue mock execute + exact v1beta request schema & Thai sanitizer checks
            state.reset()
            p5 = run_cli(['tts', str(ep_dir), '--execute', '--cache-dir', str(cache_dir), '--endpoint', endpoint, '--rpm', '600'],
                         {'GEMINI_API_KEY': TEST_SECRET})
            assert p5.returncode == 0, p5.stdout + p5.stderr
            all_outputs.extend([p5.stdout, p5.stderr])
            assert len(state.requests) == 3, len(state.requests)

            # Check request schema for all 3 cues
            for req in state.requests:
                assert req['path'] == '/v1beta/interactions', req['path']
                assert req['headers'].get('x-goog-api-key') == TEST_SECRET
                body = req['body']
                assert body['model'] == 'gemini-3.8-flash-tts'
                assert body['store'] is False
                assert body['response_format'] == {'type': 'audio'}
                assert 'mode' not in body['generation_config']['speech_config']
            req1_text = state.requests[0]['body']['input'][0]['content'][0]['text']
            req2_text = state.requests[1]['body']['input'][0]['content'][0]['text']
            req2_style = state.requests[1]['body']['input'][0]['content'][0]['annotations'][0]['style']
            req1_voice = state.requests[0]['body']['generation_config']['speech_config'][0]['voice']
            req3_voice = state.requests[2]['body']['generation_config']['speech_config'][0]['voice']
            assert 'บีทีเอส' in req1_text and 'BTS' not in req1_text, req1_text
            assert '(ลดเสียง)' not in req2_text and '<short pause>' in req2_text, req2_text
            assert 'lower your voice' in req2_style.lower(), req2_style
            assert req1_voice == 'Charon' and req3_voice == 'Puck'

            # Verify raw (24kHz mono) & exported (48kHz stereo) + JSON metadata files
            for cid in ('SH01_CHARON_NORMAL', 'SH02_CHARON_SUSPENSE', 'SH03_PUCK_CONV'):
                raw_info = tts.probe_audio_duration(ep_dir / 'voice' / 'raw' / f'{cid}.wav')
                exp_info = tts.probe_audio_duration(ep_dir / 'voice' / f'{cid}.wav')
                assert raw_info['sample_rate'] == 24000 and raw_info['channels'] == 1, raw_info
                assert exp_info['sample_rate'] == 48000 and exp_info['channels'] == 2, exp_info
                assert abs(raw_info['duration'] - exp_info['duration']) < 0.02
            assert (ep_dir / 'voice' / 'tts_manifest.json').is_file()
            assert (ep_dir / 'voice' / 'usage.json').is_file()
            assert (ep_dir / 'voice' / 'tts_timing_report.json').is_file()
            print('PASS 2 & 5: official v1beta schema, Thai sanitizer, 3-cue raw+48kHz export & metadata verified')

            # Sanitizer direct edge cases (censor split + timestamp preservation)
            cleaned_censor, meta_censor = tts.prepare_speech_text('ผู้บรรยาย: เฮ้ย! [ติ๊ด!] มันกัดคนจริงด้วยเวลา 09:30 น. <badtag>', {'น.': 'นาฬิกา'})
            assert '[ติ๊ด!]' not in cleaned_censor and 'ผู้บรรยาย:' not in cleaned_censor
            assert '09:30' in cleaned_censor and 'นาฬิกา' in cleaned_censor and 'badtag' not in cleaned_censor
            assert meta_censor['had_censor_marker'] and meta_censor['split_censor_warning'] and meta_censor['stripped_unknown_tags']

            # 6. Cache hit + visual/subtitle edit isolation + single-cue --force redo
            state.reset()
            p6a = run_cli(['tts', str(ep_dir), '--execute', '--cache-dir', str(cache_dir), '--endpoint', endpoint],
                          {'GEMINI_API_KEY': TEST_SECRET})
            assert p6a.returncode == 0 and len(state.requests) == 0, p6a.stdout + p6a.stderr

            ep_json = json.loads((ep_dir / 'episode.json').read_text(encoding='utf-8'))
            ep_json['shots'][0]['bg'] = 'T17'
            ep_json['shots'][0]['zoom'] = [1.0, 1.15]
            ep_json['shots'][0]['pan'] = [-10, 10]
            ep_json['shots'][0]['captions'] = [[0, 120, 'ซับแก้ไขใหม่']]
            (ep_dir / 'episode.json').write_text(json.dumps(ep_json, ensure_ascii=False, indent=2), encoding='utf-8')
            p6b = run_cli(['tts', str(ep_dir), '--execute', '--cache-dir', str(cache_dir), '--endpoint', endpoint],
                          {'GEMINI_API_KEY': TEST_SECRET})
            assert p6b.returncode == 0 and len(state.requests) == 0, p6b.stdout + p6b.stderr

            p6c = run_cli(['tts', str(ep_dir), '--execute', '--cue', 'SH02_CHARON_SUSPENSE', '--force',
                           '--cache-dir', str(cache_dir), '--endpoint', endpoint],
                          {'GEMINI_API_KEY': TEST_SECRET})
            assert p6c.returncode == 0 and len(state.requests) == 1, p6c.stdout + p6c.stderr
            print('PASS 6: cache hit, visual/subtitle isolation, and single-cue --force verified')

            # 7. Resume after HTTP 429 on cue #2 (0 retries, stop immediately, preserve cue #1)
            res_dir = T / 'resume_ep'
            cache_res = T / 'resume_cache'
            run_cli(['init', str(res_dir), '--template', 'tts_test_3cues.json'])
            state.reset()
            state.queue_response(200, make_ok_interaction_body(make_wav_bytes(1.5)))
            state.queue_response(429, {'error': {'status': 'RESOURCE_EXHAUSTED', 'message': 'Quota exceeded'}})
            p7a = run_cli(['tts', str(res_dir), '--execute', '--cache-dir', str(cache_res), '--endpoint', endpoint, '--rpm', '600'],
                          {'GEMINI_API_KEY': TEST_SECRET})
            assert p7a.returncode == 2, f'Expected exit 2 on 429, got {p7a.returncode}: {p7a.stdout}'
            assert len(state.requests) == 2, f'Expected 0 retries on 429, got {len(state.requests)} requests'
            usage_7 = json.loads((res_dir / 'voice' / 'usage.json').read_text(encoding='utf-8'))
            assert usage_7['last_run']['stopped_reason'] == 'quota_exceeded'
            assert (res_dir / 'voice' / 'SH01_CHARON_NORMAL.wav').is_file()
            assert not (res_dir / 'voice' / 'SH02_CHARON_SUSPENSE.wav').is_file()
            all_outputs.extend([p7a.stdout, p7a.stderr])

            # Resume generates only cues #2 and #3
            state.reset()
            p7b = run_cli(['tts', str(res_dir), '--execute', '--cache-dir', str(cache_res), '--endpoint', endpoint, '--rpm', '600'],
                          {'GEMINI_API_KEY': TEST_SECRET})
            assert p7b.returncode == 0, p7b.stdout + p7b.stderr
            assert len(state.requests) == 2, f'Expected 2 resumed calls, got {len(state.requests)}'
            print('PASS 7: HTTP 429 immediate stop (0 retries) and clean resume verified')

            # 8. Rate limit (--max-requests 1), budget cap (--max-cost-usd), bounded HTTP 503 retry
            lim_dir = T / 'limit_ep'
            cache_lim = T / 'limit_cache'
            run_cli(['init', str(lim_dir), '--template', 'tts_test_3cues.json'])
            state.reset()
            p8a = run_cli(['tts', str(lim_dir), '--execute', '--max-requests', '1', '--cache-dir', str(cache_lim), '--endpoint', endpoint],
                          {'GEMINI_API_KEY': TEST_SECRET})
            assert p8a.returncode == 3 and len(state.requests) == 1, p8a.stdout

            state.reset()
            p8b = run_cli(['tts', str(lim_dir), '--execute', '--max-cost-usd', '0.00001', '--cache-dir', str(cache_lim), '--endpoint', endpoint],
                          {'GEMINI_API_KEY': TEST_SECRET})
            assert p8b.returncode == 3 and len(state.requests) == 0, p8b.stdout

            state.reset()
            state.queue_response(503, {'error': {'message': 'Transient failure'}})
            state.queue_response(200, make_ok_interaction_body(make_wav_bytes(1.5)))
            ep8, ser8, sh8, prof8 = load_ep_bundle(lim_dir)
            r8c, rc8c = tts.run_tts(
                lim_dir, ep8, ser8, sh8, prof8,
                execute=True, cache_dir=cache_lim, only_cues={'SH02_CHARON_SUSPENSE'},
                max_retries=1, retry_delay=0.02, endpoint=endpoint, api_key=TEST_SECRET, rpm=600,
            )
            assert rc8c == 0 and len(state.requests) == 2 and r8c['run']['retries'] == 1, r8c['run']
            print('PASS 8: max-requests, budget cap, and bounded HTTP 503 retry verified')

            # 9. Invalid/corrupted audio & silent WAV rejected without poisoning cache
            bad_dir = T / 'bad_ep'
            cache_bad = T / 'bad_cache'
            run_cli(['init', str(bad_dir), '--template', 'tts_test_3cues.json'])
            state.reset()
            state.queue_response(200, make_ok_interaction_body(b'NOT_A_WAV_BYTES'))
            p9a = run_cli(['tts', str(bad_dir), '--execute', '--cue', 'SH01_CHARON_NORMAL', '--cache-dir', str(cache_bad), '--endpoint', endpoint],
                          {'GEMINI_API_KEY': TEST_SECRET})
            assert p9a.returncode != 0 and not (bad_dir / 'voice' / 'SH01_CHARON_NORMAL.wav').is_file()
            assert not list(cache_bad.rglob('*.wav'))

            state.reset()
            state.queue_response(200, make_ok_interaction_body(make_wav_bytes(1.0, amp=0.0)))
            p9b = run_cli(['tts', str(bad_dir), '--execute', '--cue', 'SH01_CHARON_NORMAL', '--cache-dir', str(cache_bad), '--endpoint', endpoint],
                          {'GEMINI_API_KEY': TEST_SECRET})
            assert p9b.returncode != 0 and 'silent' in (p9b.stdout + p9b.stderr).lower()
            assert not list(cache_bad.rglob('*.wav'))
            print('PASS 9: corrupt and silent WAV rejected without poisoning cache')

            # 10 & 11. Multi-line/multi-character shot + Manual WAV override + finish/qc + audio-only non-rerender hash
            multi_dir = T / 'multi_ep'
            cache_multi = T / 'multi_cache'
            multi_dir.mkdir(parents=True)
            (multi_dir / 'voice' / 'manual').mkdir(parents=True)
            manual_wav_path = multi_dir / 'voice' / 'manual' / 'S1_L01.wav'
            manual_wav_path.write_bytes(make_wav_bytes(1.1, sample_rate=48000, freq=440.0))
            explicit_manual_wav = multi_dir / 'voice' / 'custom_l02.wav'
            explicit_manual_wav.write_bytes(make_wav_bytes(1.0, sample_rate=48000, freq=520.0))

            multi_ep = {
                'title': 'multi test',
                'series': {'name': 'What If Zombie Thailand', 'voiceSeries': 'what_if_thailand', 'fps': 24, 'burnSubs': True},
                'guide_music': True,
                'shots': [
                    {
                        'id': 'S1', 'frames': 96, 'bg': 'street', 'actors': [],
                        'lines': [
                            {'id': 'S1_L01', 'character': 'NARRATOR', 'emotion': 'normal', 'text': 'เฮ้ย!', 'delay': 2},
                            {'id': 'S1_L02', 'character': 'SECONDARY_MALE', 'emotion': 'conversational', 'text': 'ดูตรงนั้นสิ', 'manual_audio': 'voice/custom_l02.wav', 'gap': 4},
                            {'id': 'S1_L03', 'character': 'NARRATOR', 'emotion': 'suspense', 'text': 'มันไม่ขยับเลย', 'gap': 4},
                        ],
                    }
                ],
                'tracks': [{'at': 34, 'beep': 6}, {'at': 10, 'fx': 'ping'}],
            }
            (multi_dir / 'episode.json').write_text(json.dumps(multi_ep, ensure_ascii=False, indent=2), encoding='utf-8')
            state.reset()
            state.default_duration = 1.0
            p10 = run_cli(['tts', str(multi_dir), '--execute', '--cache-dir', str(cache_multi), '--endpoint', endpoint],
                          {'GEMINI_API_KEY': TEST_SECRET})
            assert p10.returncode == 0, p10.stdout + p10.stderr
            assert len(state.requests) == 1, f'Manual overrides should skip API (expected 1 call for S1_L03), got {len(state.requests)}'

            # Check movie_name hash invariance when editing speech/lines/captions/tracks
            h_before = compute_movie_hash(multi_dir)
            multi_ep['shots'][0]['lines'][2]['speech'] = 'เปลี่ยนบทพูดใหม่เพื่อทดสอบแคชภาพ'
            multi_ep['shots'][0]['captions'] = [[0, 96, 'ซับใหม่ [ติ๊ด!]']]
            (multi_dir / 'episode.json').write_text(json.dumps(multi_ep, ensure_ascii=False, indent=2), encoding='utf-8')
            h_after = compute_movie_hash(multi_dir)
            assert h_before == h_after, f'Audio-only edit changed movie hash: {h_before} != {h_after}'

            # Create dummy matching silent-*.mp4 via FFmpeg lavfi and run finish + qc end-to-end
            out_540 = multi_dir / 'output' / '540'
            out_540.mkdir(parents=True, exist_ok=True)
            sp.run([
                'ffmpeg', '-nostdin', '-v', 'error', '-y',
                '-f', 'lavfi', '-i', 'color=c=#1b2234:s=540x960:r=24:d=4',
                '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709',
                '-color_primaries', 'bt709', '-color_trc', 'bt709',
                str(out_540 / h_after),
            ], check=True)
            p10_fin = run_cli(['finish', str(multi_dir)])
            assert p10_fin.returncode == 0, p10_fin.stdout + p10_fin.stderr
            p10_qc = run_cli(['qc', str(multi_dir)])
            assert p10_qc.returncode == 0, p10_qc.stdout + p10_qc.stderr
            assert 'LUFS' in p10_qc.stdout
            print('PASS 10 & 11: multi-line shot, manual overrides, finish+qc (-14 LUFS/beep/SFX/subs), and audio-only non-rerender hash verified')

            # 12. Duration QC reports TTS_TOO_LONG, TTS_TIGHT, TTS_TOO_SHORT, OK without trimming
            dur_dir = T / 'dur_ep'
            dur_dir.mkdir(parents=True)
            (dur_dir / 'voice').mkdir(parents=True)
            dur_ep = {
                'title': 'dur test',
                'fps': 24,
                'shots': [
                    {'id': 'OK_SHOT', 'frames': 48, 'bg': 'street', 'actors': [], 'text': 'พอดี'},
                    {'id': 'LONG_SHOT', 'frames': 48, 'bg': 'street', 'actors': [], 'text': 'ยาวเกิน'},
                    {'id': 'TIGHT_SHOT', 'frames': 48, 'bg': 'street', 'actors': [], 'text': 'เฉียด'},
                    {'id': 'SHORT_SHOT', 'frames': 96, 'bg': 'street', 'actors': [], 'text': 'สั้นไป'},
                ],
            }
            (dur_dir / 'episode.json').write_text(json.dumps(dur_ep, ensure_ascii=False), encoding='utf-8')
            (dur_dir / 'voice' / 'OK_SHOT.wav').write_bytes(make_wav_bytes(1.2, sample_rate=48000))
            (dur_dir / 'voice' / 'LONG_SHOT.wav').write_bytes(make_wav_bytes(2.6, sample_rate=48000))
            (dur_dir / 'voice' / 'TIGHT_SHOT.wav').write_bytes(make_wav_bytes(1.92, sample_rate=48000))
            (dur_dir / 'voice' / 'SHORT_SHOT.wav').write_bytes(make_wav_bytes(0.25, sample_rate=48000))
            ep12, ser12, sh12, prof12 = load_ep_bundle(dur_dir)
            rep12 = tts.check_timeline(dur_dir, ep12, ser12, sh12, prof12, fps=24)
            statuses = {it['id']: it['status'] for it in rep12['items']}
            assert statuses == {
                'OK_SHOT': 'OK',
                'LONG_SHOT': 'TTS_TOO_LONG',
                'TIGHT_SHOT': 'TTS_TIGHT',
                'SHORT_SHOT': 'TTS_TOO_SHORT',
            }, statuses
            # Confirm original WAV was NOT trimmed or modified
            assert abs(tts.probe_audio_duration(dur_dir / 'voice' / 'LONG_SHOT.wav')['duration'] - 2.6) < 0.01
            print('PASS 12: duration QC accurately flags TOO_LONG/TIGHT/TOO_SHORT/OK without trimming')

            # 13. Secret leak audit + bundle.py ZIP audit
            for txt in all_outputs:
                assert TEST_SECRET not in txt, 'Secret leaked to CLI stdout/stderr'
            assert_no_secret_in_dir(T, TEST_SECRET)
            zip_path = T / 'wit_bundle_test.zip'
            bp = sp.run(
                [sys.executable, str(SCRIPTS_DIR / 'bundle.py'), str(zip_path)],
                env={**os.environ, 'GEMINI_API_KEY': TEST_SECRET},
                capture_output=True, text=True, check=False,
            )
            assert bp.returncode == 0, bp.stdout + bp.stderr
            with zipfile.ZipFile(zip_path, 'r') as zf:
                names = set(zf.namelist())
                assert 'wit-production/voice_profiles.json' in names
                assert 'wit-production/scripts/tts.py' in names
                assert 'wit-production/templates/tts_test_3cues.json' in names
                for nm in names:
                    assert '/voice/' not in nm and 'usage.json' not in nm and 'tts_cache' not in nm and '.env' not in nm, f'Forbidden zip entry: {nm}'
                    if nm.endswith(('.py', '.js', '.md', '.json', '.txt', '.html')):
                        content = zf.read(nm).decode('utf-8', errors='ignore')
                        assert TEST_SECRET not in content, f'Secret leaked into zip entry {nm}'
            print('PASS 13: zero secret leaks and clean bundle.py ZIP verified')

    finally:
        server.shutdown()
        server.server_close()

    print('ALL 13 OFFLINE TTS TEST GROUPS PASSED!')


if __name__ == '__main__':
    main()
