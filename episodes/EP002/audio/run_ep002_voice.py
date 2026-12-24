#!/usr/bin/env python3
"""EP002 Voice Production Runner (Gemini 3.8 Flash TTS).

Scoped strictly to episodes/EP002/audio/ without modifying the shared Engine.
Imports .agents/skills/wit-production/scripts/tts.py directly (Python 3.12 stdlib + FFmpeg/ffprobe).

Modes:
  Default (no --execute) : Offline dry-run + 2026/2027+ cost estimate (no API call, no key needed).
  --execute              : Generate voices via Gemini 3.8 Flash TTS (cache/resume), measure real
                           per-cue durations, and package EP002_voice_pack.zip for handoff.
  --measure-only         : Re-measure existing WAV durations and regenerate reports (no API call).
  --zip-only             : Package existing voice outputs + reports into ZIP with secret guard.
  --check-offline        : Run full offline validation + end-to-end mock transport + cache/resume + ZIP test.
"""
from __future__ import annotations

import argparse
import base64
import datetime as dt
import hashlib
import io
import json
import math
import os
import re
import shutil
import sys
import tempfile
import wave
import zipfile
from pathlib import Path
from typing import Any

AUDIO_DIR = Path(__file__).resolve().parent
REPO_ROOT = AUDIO_DIR.parents[2]
TTS_SCRIPTS_DIR = REPO_ROOT / '.agents' / 'skills' / 'wit-production' / 'scripts'
if str(TTS_SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(TTS_SCRIPTS_DIR))

import tts as tts_mod  # noqa: E402

PLAN_FILE = AUDIO_DIR / 'ep002_voice_plan.json'
PROFILES_FILE = AUDIO_DIR / 'voice_profiles.json'
SFX_PLAN_FILE = AUDIO_DIR / 'sfx_plan.json'
DEFAULT_ZIP_PATH = AUDIO_DIR / 'EP002_voice_pack.zip'

PROFANITY_DENYLIST = (
    'เหี้ย', 'เชี่ย', 'สัส', 'สัตว์', 'ควย', 'เย็ด', 'มึง', 'กู', 'ชิบหาย', 'แม่ง',
)
SECRET_RE = re.compile(r'AIza[A-Za-z0-9_-]{20,}')
THB_PER_USD_REF = 35.0


def load_ep002_plan(plan_path: Path = PLAN_FILE) -> tuple[dict, dict, list[dict]]:
    ep = json.loads(plan_path.read_text(encoding='utf-8-sig'))
    series = ep.get('series') or {}
    shots = ep.get('shots') or []
    return ep, series, shots


def compute_dual_period_cost(cues: list[dict], profiles: dict) -> dict[str, Any]:
    p_2026 = tts_mod.current_pricing(profiles, when=dt.date(2026, 12, 24))
    p_2027 = tts_mod.current_pricing(profiles, when=dt.date(2027, 1, 15))
    total_in = 0
    total_out = 0
    total_est_sec = 0.0
    per_cue: list[dict[str, Any]] = []
    for c in cues:
        if c['skipped_empty'] or c['manual_src']:
            continue
        in_tok, out_tok = tts_mod.estimate_tokens(c['speech_text'], c['style'])
        est_sec = round(out_tok / 25.0, 2)
        c26 = tts_mod.estimate_cost_usd(in_tok, out_tok, p_2026)
        c27 = tts_mod.estimate_cost_usd(in_tok, out_tok, p_2027)
        total_in += in_tok
        total_out += out_tok
        total_est_sec += est_sec
        per_cue.append({
            'id': c['id'],
            'shot_id': c['shot_id'],
            'character': c['character'],
            'voice': c['voice'],
            'emotion': c['emotion'],
            'est_in_tokens': in_tok,
            'est_out_tokens': out_tok,
            'est_audio_sec': est_sec,
            'est_usd_2026': round(c26, 6),
            'est_usd_2027': round(c27, 6),
        })
    usd_2026 = tts_mod.estimate_cost_usd(total_in, total_out, p_2026)
    usd_2027 = tts_mod.estimate_cost_usd(total_in, total_out, p_2027)
    return {
        'cue_count': len(per_cue),
        'total_est_in_tokens': total_in,
        'total_est_out_tokens': total_out,
        'total_est_audio_sec': round(total_est_sec, 2),
        'rate_2026': {
            'input_usd_per_1m': p_2026['input_per_1m'],
            'output_usd_per_1m': p_2026['output_per_1m'],
            'est_usd': round(usd_2026, 6),
            'est_thb_ref_35': round(usd_2026 * THB_PER_USD_REF, 2),
        },
        'rate_2027_plus': {
            'input_usd_per_1m': p_2027['input_per_1m'],
            'output_usd_per_1m': p_2027['output_per_1m'],
            'est_usd': round(usd_2027, 6),
            'est_thb_ref_35': round(usd_2027 * THB_PER_USD_REF, 2),
        },
        'per_cue': per_cue,
    }


def measure_durations(
    work_dir: Path,
    ep: dict,
    series: dict,
    shots: list[dict],
    profiles: dict,
    fps: int = 24,
) -> dict[str, Any]:
    """Measure real WAV duration for every cue and compare against unlocked G1 v1.4 draft estimates."""
    timing = tts_mod.check_timeline(work_dir, ep, series, shots, profiles, fps=fps)
    cues = tts_mod.extract_cues(work_dir, ep, series, shots, profiles)
    by_id = {it['id']: it for it in timing.get('items', [])}
    cues_by_shot: dict[str, list[dict]] = {}
    for c in cues:
        cues_by_shot.setdefault(c['shot_id'], []).append(c)

    shot_rows: list[dict[str, Any]] = []
    total_draft_sec = 0.0
    total_measured_voice_sec = 0.0
    total_suggested_sec = 0.0
    measured_count = 0
    missing_count = 0

    for q in shots:
        sid = q['id']
        draft_sec = round(int(q['frames']) / float(fps), 3)
        total_draft_sec += draft_sec
        scues = cues_by_shot.get(sid, [])
        cue_rows: list[dict[str, Any]] = []
        shot_voice_end = 0.0
        shot_voice_sum = 0.0
        shot_missing = False

        for c in scues:
            item = by_id.get(c['id'], {})
            status = item.get('status', 'TTS_MISSING')
            if status == 'TTS_MISSING':
                missing_count += 1
                shot_missing = True
                cue_rows.append({
                    'id': c['id'],
                    'character': c['character'],
                    'voice': c['voice'],
                    'emotion': c['emotion'],
                    'status': status,
                    'duration_sec': None,
                })
            else:
                measured_count += 1
                dur = float(item.get('duration_sec', 0.0))
                end_sec = round(item.get('end_frame', 0) / float(fps), 3)
                shot_voice_sum += dur
                shot_voice_end = max(shot_voice_end, end_sec)
                total_measured_voice_sec += dur
                cue_rows.append({
                    'id': c['id'],
                    'character': c['character'],
                    'voice': c['voice'],
                    'emotion': c['emotion'],
                    'status': status,
                    'duration_sec': round(dur, 3),
                    'start_frame': item.get('start_frame'),
                    'end_frame': item.get('end_frame'),
                    'margin_sec': item.get('margin_sec'),
                    'out_rel': c['out_rel'],
                })

        if not scues:
            suggested_sec = draft_sec
        elif shot_missing:
            suggested_sec = draft_sec
        else:
            # Suggest keeping at least draft_sec, or voice end + 0.35s breathing room (NOT locked).
            suggested_sec = round(max(draft_sec, shot_voice_end + 0.35), 3)
        total_suggested_sec += suggested_sec

        shot_rows.append({
            'shot_id': sid,
            'scene': q.get('scene', ''),
            'draft_est_sec': draft_sec,
            'measured_voice_sum_sec': round(shot_voice_sum, 3) if not shot_missing else None,
            'measured_voice_end_sec': round(shot_voice_end, 3) if not shot_missing else None,
            'suggested_unlocked_sec': suggested_sec,
            'delta_vs_draft_sec': round(suggested_sec - draft_sec, 3),
            'cues': cue_rows,
        })

    report = {
        'schema': 'wit-ep002-duration-report/v1',
        'generated_at': dt.datetime.now(dt.timezone.utc).isoformat(),
        'timeline_locked': False,
        'fps': fps,
        'total_shots': len(shots),
        'total_cues': len(cues),
        'measured_cues': measured_count,
        'missing_cues': missing_count,
        'total_draft_est_sec': round(total_draft_sec, 3),
        'total_measured_voice_sec': round(total_measured_voice_sec, 3),
        'total_suggested_unlocked_sec': round(total_suggested_sec, 3),
        'within_120_150s_window': 120.0 <= total_suggested_sec <= 150.0,
        'warning_count': timing.get('warningCount', 0),
        'warnings': timing.get('warnings', []),
        'shots': shot_rows,
    }

    voice_dir = work_dir / 'voice'
    voice_dir.mkdir(parents=True, exist_ok=True)
    tts_mod.write_atomic_text(
        voice_dir, 'duration_report.json', json.dumps(report, ensure_ascii=False, indent=2)
    )
    tts_mod.write_atomic_text(
        voice_dir, 'duration_report.md', render_duration_markdown(report)
    )
    return report


def render_duration_markdown(report: dict[str, Any]) -> str:
    lines = [
        '# EP002 Voice Duration Report (Unlocked Timeline)',
        '',
        f"- Generated: `{report['generated_at']}`",
        f"- Timeline locked: `{report['timeline_locked']}` *(ต้องฟังเสียงจริงครบก่อนล็อก Timeline)*",
        f"- Measured cues: `{report['measured_cues']}/{report['total_cues']}` (missing: `{report['missing_cues']}`)",
        f"- Draft G1 v1.4 total: `{report['total_draft_est_sec']:.2f} s`",
        f"- Measured pure voice sum: `{report['total_measured_voice_sec']:.2f} s`",
        f"- Suggested unlocked episode span: `{report['total_suggested_unlocked_sec']:.2f} s` (in 120–150s window: `{report['within_120_150s_window']}`)",
        f"- Timing warnings: `{report['warning_count']}`",
        '',
        '| Shot | Draft (s) | Voice End (s) | Suggested (s) | Cue Details |',
        '|---|---:|---:|---:|---|',
    ]
    for sh in report['shots']:
        ve = f"{sh['measured_voice_end_sec']:.2f}" if sh['measured_voice_end_sec'] is not None else '-'
        if not sh['cues']:
            detail = '*(silent end card)*'
        else:
            parts = []
            for c in sh['cues']:
                d_str = f"{c['duration_sec']:.2f}s" if c['duration_sec'] is not None else 'MISSING'
                parts.append(f"`{c['id']}` ({c['voice']}/{c['emotion']}: {d_str}, {c['status']})")
            detail = '<br>'.join(parts)
        lines.append(
            f"| `{sh['shot_id']}` | {sh['draft_est_sec']:.2f} | {ve} | {sh['suggested_unlocked_sec']:.2f} | {detail} |"
        )
    if report['warnings']:
        lines.append('')
        lines.append('## Warnings')
        for w in report['warnings']:
            lines.append(f"- **[{w['code']}]** {w['message']}")
    lines.append('')
    return '\n'.join(lines)


def _assert_no_secrets_in_file(path: Path) -> None:
    name_low = path.name.lower()
    if name_low.startswith('.env') or name_low.endswith('.key') or name_low.endswith('.pem'):
        raise RuntimeError(f'Refusing to package secret-like file: {path}')
    if path.suffix.lower() in ('.json', '.md', '.txt', '.csv', '.py', '.log'):
        txt = path.read_text(encoding='utf-8', errors='replace')
        if SECRET_RE.search(txt):
            raise RuntimeError(f'Secret API key pattern detected in {path}; aborting ZIP creation.')


def build_return_zip(work_dir: Path, zip_path: Path) -> dict[str, Any]:
    """Package generated voice WAVs, raw WAVs, manifest, usage, and duration reports with SHA256SUMS."""
    voice_dir = work_dir / 'voice'
    if not voice_dir.is_dir():
        raise FileNotFoundError(f'Voice output directory not found: {voice_dir}')

    candidates: list[tuple[Path, str]] = []
    # Core reports & manifests in voice/
    for fname in (
        'tts_manifest.json',
        'usage.json',
        'tts_timing_report.json',
        'duration_report.json',
        'duration_report.md',
    ):
        fp = voice_dir / fname
        if fp.is_file():
            candidates.append((fp, f'voice/{fname}'))

    # 48kHz stereo WAVs + raw API WAVs
    for fp in sorted(voice_dir.glob('*.wav')):
        candidates.append((fp, f'voice/{fp.name}'))
    raw_dir = voice_dir / 'raw'
    if raw_dir.is_dir():
        for fp in sorted(raw_dir.glob('*.wav')):
            candidates.append((fp, f'voice/raw/{fp.name}'))

    # Plan reference files (if present in work_dir)
    for fname in ('ep002_voice_plan.json', 'voice_profiles.json', 'sfx_plan.json'):
        fp = work_dir / fname
        if fp.is_file():
            candidates.append((fp, fname))

    if not candidates:
        raise RuntimeError('No voice files or reports found to package into ZIP.')

    sha_lines: list[str] = []
    for fp, arcname in candidates:
        _assert_no_secrets_in_file(fp)
        digest = tts_mod.sha256_file(fp)
        sha_lines.append(f'{digest}  {arcname}')

    sha_content = '\n'.join(sha_lines) + '\n'
    zip_path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp_zip = tempfile.mkstemp(dir=zip_path.parent, prefix='.tmp_', suffix='.zip')
    os.close(fd)
    tmp_path = Path(tmp_zip)
    try:
        with zipfile.ZipFile(tmp_path, 'w', compression=zipfile.ZIP_DEFLATED, compresslevel=6) as zf:
            for fp, arcname in candidates:
                zf.write(fp, arcname)
            zf.writestr('SHA256SUMS', sha_content.encode('utf-8'))
        tmp_path.replace(zip_path)
    except Exception:
        tmp_path.unlink(missing_ok=True)
        raise

    return {
        'zip_path': str(zip_path),
        'zip_bytes': zip_path.stat().st_size,
        'zip_sha256': tts_mod.sha256_file(zip_path),
        'file_count': len(candidates) + 1,  # + SHA256SUMS
    }


def _make_mock_wav_bytes(duration_sec: float = 1.6, freq_hz: float = 220.0, rate: int = 24000) -> bytes:
    n_frames = max(int(rate * duration_sec), int(rate * 0.25))
    buf = io.BytesIO()
    with wave.open(buf, 'wb') as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(rate)
        # Generate clean non-silent 16-bit PCM sine wave
        samples = bytearray()
        for i in range(n_frames):
            val = int(12000 * math.sin(2.0 * math.pi * freq_hz * (i / float(rate))))
            samples += val.to_bytes(2, 'little', signed=True)
        wf.writeframes(bytes(samples))
    return buf.getvalue()


def run_offline_checks() -> int:
    """Comprehensive offline verification: schema, casting, censor split, no profanity/secrets, mock E2E."""
    print('=== EP002 Voice Production Offline Verification ===')
    ep, series, shots = load_ep002_plan()
    profiles = tts_mod.load_profiles(PROFILES_FILE, series_cfg=series, episode_dir=AUDIO_DIR, ep_cfg=ep)
    cues = tts_mod.extract_cues(AUDIO_DIR, ep, series, shots, profiles)

    errors: list[str] = []

    # 1. Timeline must remain unlocked
    if ep.get('timeline_locked', True) is not False:
        errors.append('ep002_voice_plan.json must have timeline_locked=false')

    # 2. Shot & cue counts
    if len(shots) != 20:
        errors.append(f'Expected 20 shots from G1 v1.4, got {len(shots)}')
    if len(cues) != 23:
        errors.append(f'Expected 23 speakable cues (including split SH16 and SH19), got {len(cues)}')

    # 3. 7 characters mapped to 7 distinct Voice IDs matching G1 v1.4 & Casting 01-02
    expected_voices = {
        'NARRATOR': 'Charon',
        'FASAI': 'Aoede',
        'TAXI': 'Fenrir',
        'WIN_MOTO': 'Orus',
        'AUNTIE_JIM': 'Gacrux',
        'NURSE': 'Laomedeia',
        'FACTORY_WORKER': 'Iapetus',
    }
    seen_char_voice: dict[str, str] = {}
    for c in cues:
        cid = c['character']
        v = c['voice']
        seen_char_voice[cid] = v
        if cid not in expected_voices:
            errors.append(f"Unexpected character '{cid}' in cue {c['id']}")
        elif expected_voices[cid] != v:
            errors.append(f"Character '{cid}' voice mismatch: expected {expected_voices[cid]}, got {v}")
        if not c['style'].strip():
            errors.append(f"Cue {c['id']} has empty style prompt")
        if not c['speech_text'].strip():
            errors.append(f"Cue {c['id']} has empty speech_text")
        if c['text_meta'].get('had_censor_marker') or c['text_meta'].get('split_censor_warning'):
            errors.append(f"Cue {c['id']} still contains censor marker in speech input")
        if '[ติ๊ด' in c['speech_text'] or 'ติ๊ด' in c['speech_text']:
            errors.append(f"Cue {c['id']} contains censor token in speech_text")
        for bad in PROFANITY_DENYLIST:
            if bad in c['speech_text']:
                errors.append(f"Cue {c['id']} contains denylisted profanity token '{bad}'")

    if set(seen_char_voice.keys()) != set(expected_voices.keys()):
        errors.append(f'Missing characters: {set(expected_voices.keys()) - set(seen_char_voice.keys())}')
    if len(set(seen_char_voice.values())) != 7:
        errors.append(f'Duplicate Voice IDs detected: {seen_char_voice}')

    # 4. Censor split verification on SC05_SH16
    sh16_cues = [c for c in cues if c['shot_id'] == 'SC05_SH16']
    if [c['id'] for c in sh16_cues] != ['SC05_SH16_L01', 'SC05_SH16_L02']:
        errors.append(f'SC05_SH16 must be split into L01 and L02, got {[c["id"] for c in sh16_cues]}')
    else:
        if sh16_cues[0]['speech_text'] != 'เฮ้ย!':
            errors.append(f"SC05_SH16_L01 unexpected text: {sh16_cues[0]['speech_text']!r}")
        if sh16_cues[1]['speech_text'] != 'พี่ไม่ได้หลับใช่มั้ย?!':
            errors.append(f"SC05_SH16_L02 unexpected text: {sh16_cues[1]['speech_text']!r}")
    beep_tracks = [t for t in ep.get('tracks', []) if 'beep' in t]
    if len(beep_tracks) != 1:
        errors.append(f'Expected exactly 1 censor beep track for EP002, got {len(beep_tracks)}')

    # 5. Pronunciation check (อโศก -> อะโศก, กรุงเทพฯ -> กรุงเทพ)
    sh01 = next(c for c in cues if c['id'] == 'SC01_SH01')
    sh15 = next(c for c in cues if c['id'] == 'SC05_SH15')
    if 'กรุงเทพฯ' in sh01['speech_text'] or 'กรุงเทพ' not in sh01['speech_text']:
        errors.append(f"Pronunciation normalization failed on SC01_SH01: {sh01['speech_text']!r}")
    if 'อะโศก' not in sh15['speech_text']:
        errors.append(f"Pronunciation normalization failed on SC05_SH15: {sh15['speech_text']!r}")

    # 6. SFX plan coverage check
    sfx = json.loads(SFX_PLAN_FILE.read_text(encoding='utf-8-sig'))
    sfx_shots = [s['shot_id'] for s in sfx.get('shot_sfx_list', [])]
    plan_shots = [s['id'] for s in shots]
    if sfx_shots != plan_shots:
        errors.append('sfx_plan.json shot_sfx_list does not match all 20 shots in ep002_voice_plan.json')

    # 7. Secret scan on episodes/EP002/audio/
    for fp in AUDIO_DIR.rglob('*'):
        if fp.is_file() and fp.suffix.lower() in ('.json', '.md', '.py', '.txt', '.csv'):
            _assert_no_secrets_in_file(fp)

    if errors:
        for e in errors:
            print(f'[FAIL] {e}')
        return 1

    print('[PASS] Schema, 20 shots, 23 cues, 7 distinct voices, Casting 01-02 styles, censor split, pronunciation, SFX plan, secret scan')

    # 8. End-to-end mock transport test (generate -> cache/resume -> measure -> ZIP) in isolated temp dir
    with tempfile.TemporaryDirectory(prefix='ep002_voice_test_') as tmp_root:
        tmp_dir = Path(tmp_root) / 'ep002_audio'
        tmp_cache = Path(tmp_root) / 'tts_cache'
        tmp_dir.mkdir(parents=True, exist_ok=True)
        for src in (PLAN_FILE, PROFILES_FILE, SFX_PLAN_FILE):
            (tmp_dir / src.name).write_bytes(src.read_bytes())

        api_calls = 0

        def mock_transport(url: str, data: bytes, headers: dict, timeout: float) -> tuple[int, str]:
            nonlocal api_calls
            api_calls += 1
            payload = json.loads(data.decode('utf-8'))
            txt = payload['input'][0]['content'][0]['text']
            est_sec = max(0.5, min(3.2, len(txt) / 14.0))
            wav_b = _make_mock_wav_bytes(duration_sec=est_sec)
            resp = {
                'steps': [{
                    'type': 'model_output',
                    'content': [{'type': 'audio', 'mime_type': 'audio/wav', 'data': base64.b64encode(wav_b).decode('ascii')}],
                }],
                'usage': {'total_input_tokens': 40, 'total_output_tokens': math.ceil(est_sec * 25)},
            }
            return 200, json.dumps(resp)

        # Pass 1: mock execute all 23 cues
        res1, rc1 = tts_mod.run_tts(
            tmp_dir, ep, series, shots, profiles,
            execute=True, cache_dir=tmp_cache, rpm=0, concurrency=1,
            max_requests=30, max_cost_usd=0.25,
            api_key='MOCK_OFFLINE_TEST_KEY', transport=mock_transport, fps=24,
        )
        assert rc1 == 0, f'Mock execute failed with rc={rc1}: {res1["run"]}'
        assert res1['run']['generated'] == 23 and api_calls == 23, f'Expected 23 generated, got {res1["run"]}'

        # Pass 2: resume / cache hit verification (0 API calls)
        res2, rc2 = tts_mod.run_tts(
            tmp_dir, ep, series, shots, profiles,
            execute=True, cache_dir=tmp_cache, rpm=0, concurrency=1,
            max_requests=30, max_cost_usd=0.25,
            api_key='MOCK_OFFLINE_TEST_KEY', transport=mock_transport, fps=24,
        )
        assert rc2 == 0 and res2['run']['cache_hits'] == 23 and api_calls == 23, (
            f'Cache/resume failed: hits={res2["run"]["cache_hits"]}, api_calls={api_calls}'
        )

        # Measure real WAV durations + build return ZIP
        report = measure_durations(tmp_dir, ep, series, shots, profiles, fps=24)
        assert report['measured_cues'] == 23 and report['missing_cues'] == 0
        zip_info = build_return_zip(tmp_dir, Path(tmp_root) / 'EP002_voice_pack.zip')
        with zipfile.ZipFile(zip_info['zip_path'], 'r') as zf:
            names = set(zf.namelist())
            assert 'SHA256SUMS' in names
            assert 'voice/duration_report.json' in names
            assert 'voice/duration_report.md' in names
            assert 'voice/tts_manifest.json' in names
            assert 'voice/usage.json' in names
            assert sum(1 for n in names if n.startswith('voice/') and n.endswith('.wav') and '/raw/' not in n) == 23
            assert sum(1 for n in names if n.startswith('voice/raw/') and n.endswith('.wav')) == 23

    print('[PASS] Mock E2E test: 23/23 cues generated, 23/23 cache hits on resume (0 extra calls), duration report & ZIP verified')
    return 0


def backup_existing_cues(work_dir: Path, cue_ids: list[str]) -> list[str]:
    """Back up existing voice/<cue>.wav and voice/raw/<cue>.wav before overwriting."""
    ts = dt.datetime.now(dt.timezone.utc).strftime('%Y%m%dT%H%M%SZ')
    backed_up: list[str] = []
    for cid in cue_ids:
        backup_dir = work_dir / 'voice' / 'backup' / f'{cid}_{ts}'
        for rel in (Path('voice') / f'{cid}.wav', Path('voice') / 'raw' / f'{cid}.wav'):
            src = work_dir / rel
            if src.is_file():
                dst_name = 'raw_' + src.name if rel.parts[1] == 'raw' else src.name
                tts_mod.write_atomic_bytes(backup_dir, dst_name, src.read_bytes())
                backed_up.append(str(backup_dir / dst_name))
    return backed_up


def export_single_cue_review(
    work_dir: Path,
    cue_id: str,
    dest_path: Path,
    max_duration_sec: float | None = None,
    fps: int = 24,
) -> dict[str, Any]:
    """Measure real WAV duration for a single cue and export a review copy for owner listening."""
    src = work_dir / 'voice' / f'{cue_id}.wav'
    if not src.is_file():
        raise FileNotFoundError(f'Generated WAV not found for cue {cue_id}: {src}')
    info = tts_mod.probe_audio_duration(src)
    dur = float(info['duration'])
    frames = math.ceil(dur * fps)
    dest_path.parent.mkdir(parents=True, exist_ok=True)
    tts_mod.write_atomic_bytes(dest_path.parent, dest_path.name, src.read_bytes())
    sha = tts_mod.sha256_file(dest_path)
    within_target = True if max_duration_sec is None else (dur <= max_duration_sec + 1e-6)
    return {
        'cue_id': cue_id,
        'duration_sec': round(dur, 4),
        'duration_frames_24fps': frames,
        'sample_rate': info['sample_rate'],
        'channels': info['channels'],
        'max_duration_sec': max_duration_sec,
        'within_target': within_target,
        'export_path': str(dest_path),
        'sha256': sha,
    }


def main() -> int:
    p = argparse.ArgumentParser(description='EP002 Voice Production Runner (Gemini 3.8 Flash TTS)')
    p.add_argument('--execute', action='store_true', help='Call Gemini 3.8 Flash TTS API (default is offline dry-run)')
    p.add_argument('--dry-run', action='store_true', help='Force offline dry-run without calling API')
    p.add_argument('--measure-only', action='store_true', help='Measure existing WAV durations and write reports only')
    p.add_argument('--zip-only', action='store_true', help='Package existing voice outputs and reports into ZIP only')
    p.add_argument('--check-offline', action='store_true', help='Run full offline verification + mock E2E test')
    p.add_argument('--no-zip', action='store_true', help='Skip creating return ZIP after --execute')
    p.add_argument('--zip-out', type=Path, default=DEFAULT_ZIP_PATH, help='Output path for return ZIP')
    p.add_argument('--cache-dir', type=Path, help='Override external TTS cache directory (default outside repo)')
    p.add_argument('--cue', action='append', dest='cues', help='Only process specific cue ID (repeatable)')
    p.add_argument('--shot', action='append', dest='only_shots', help='Only process specific shot ID (repeatable)')
    p.add_argument('--rpm', type=float, default=15.0, help='Max requests per minute pacer (default: 15)')
    p.add_argument('--concurrency', type=int, default=1, help='Concurrent API requests 1..2 (default: 1)')
    p.add_argument('--max-requests', type=int, default=30, help='Hard cap on API requests per run (default: 30)')
    p.add_argument('--max-cost-usd', type=float, default=0.25, help='Hard cap on estimated USD spend per run (default: 0.25)')
    p.add_argument('--force', action='store_true', help='Bypass cache and regenerate selected cues')
    p.add_argument('--backup-existing', action='store_true', help='Back up existing voice/<cue>.wav & voice/raw/<cue>.wav before overwriting')
    p.add_argument('--max-duration-sec', type=float, help='Target max duration in seconds for single-cue check (e.g. 6.8)')
    p.add_argument('--export-review', type=Path, help='Export generated single-cue 48kHz WAV to this path for owner listening')
    args = p.parse_args()

    if args.check_offline:
        return run_offline_checks()

    ep, series, shots = load_ep002_plan()
    profiles = tts_mod.load_profiles(PROFILES_FILE, series_cfg=series, episode_dir=AUDIO_DIR, ep_cfg=ep)

    if args.measure_only:
        report = measure_durations(AUDIO_DIR, ep, series, shots, profiles, fps=24)
        print(
            f"Measured {report['measured_cues']}/{report['total_cues']} cues | "
            f"voice_sum={report['total_measured_voice_sec']:.2f}s | "
            f"suggested_unlocked={report['total_suggested_unlocked_sec']:.2f}s | "
            f"warnings={report['warning_count']}"
        )
        print(f"Reports: {AUDIO_DIR / 'voice' / 'duration_report.md'}")
        return 0

    if args.zip_only:
        zinfo = build_return_zip(AUDIO_DIR, args.zip_out.resolve())
        print(f"ZIP ready: {zinfo['zip_path']} ({zinfo['zip_bytes']} bytes, {zinfo['file_count']} files, sha256={zinfo['zip_sha256'][:16]}...)")
        return 0

    if args.execute and not args.dry_run and not shutil.which('ffmpeg'):
        print('[ERROR] ffmpeg not found on PATH. Install ffmpeg (sudo apt-get install -y ffmpeg) before --execute.')
        return 1

    # Dry-run or Execute via shared Engine tts.run_tts()
    all_cues = tts_mod.extract_cues(AUDIO_DIR, ep, series, shots, profiles)
    only_cues_set = set(args.cues) if args.cues else None
    only_shots_set = set(args.only_shots) if args.only_shots else None
    selected_cues = [
        c for c in all_cues
        if (not only_cues_set or c['id'] in only_cues_set)
        and (not only_shots_set or c['shot_id'] in only_shots_set)
    ]
    dual_cost = compute_dual_period_cost(selected_cues, profiles)

    if args.execute and not args.dry_run and args.backup_existing:
        backed = backup_existing_cues(AUDIO_DIR, [c['id'] for c in selected_cues])
        if backed:
            print(f"Backup saved ({len(backed)} file(s)): " + ', '.join(backed))
        else:
            print('Backup skipped: no existing WAV found for selected cue(s)')

    try:
        result, rc = tts_mod.run_tts(
            AUDIO_DIR, ep, series, shots, profiles,
            execute=args.execute,
            dry_run=args.dry_run,
            cache_dir=args.cache_dir,
            only_cues=only_cues_set,
            only_shots=only_shots_set,
            rpm=args.rpm,
            concurrency=args.concurrency,
            max_requests=args.max_requests,
            max_cost_usd=args.max_cost_usd,
            force=args.force,
            fps=24,
        )
    except tts_mod.TTSError as exc:
        print(f'[ERROR] {exc}')
        return 1

    tts_mod.print_tts_summary(result)
    print(
        f"Cost estimate ({dual_cost['cue_count']} cues, ~{dual_cost['total_est_audio_sec']:.1f}s audio, "
        f"{dual_cost['total_est_in_tokens']} in / {dual_cost['total_est_out_tokens']} out tok): "
        f"2026=${dual_cost['rate_2026']['est_usd']:.5f} (~{dual_cost['rate_2026']['est_thb_ref_35']:.2f} THB) | "
        f"2027+=${dual_cost['rate_2027_plus']['est_usd']:.5f} (~{dual_cost['rate_2027_plus']['est_thb_ref_35']:.2f} THB)"
    )

    if args.execute and not args.dry_run:
        if args.export_review and len(selected_cues) == 1:
            cid = selected_cues[0]['id']
            rev = export_single_cue_review(
                AUDIO_DIR, cid, args.export_review.resolve(),
                max_duration_sec=args.max_duration_sec, fps=24,
            )
            verdict = 'PASS' if rev['within_target'] else 'OVER_TARGET'
            target_txt = f" (target <= {rev['max_duration_sec']:.2f}s -> {verdict})" if rev['max_duration_sec'] is not None else ''
            print(
                f"Review WAV [{cid}]: {rev['duration_sec']:.3f}s ({rev['duration_frames_24fps']}f @ 24fps, "
                f"{rev['sample_rate']}Hz {rev['channels']}ch){target_txt}"
            )
            print(f"Exported: {rev['export_path']} (sha256={rev['sha256']})")
        report = measure_durations(AUDIO_DIR, ep, series, shots, profiles, fps=24)
        print(
            f"Duration check: {report['measured_cues']}/{report['total_cues']} measured | "
            f"voice_sum={report['total_measured_voice_sec']:.2f}s | "
            f"suggested_unlocked={report['total_suggested_unlocked_sec']:.2f}s | "
            f"warnings={report['warning_count']}"
        )
        if not args.no_zip:
            zinfo = build_return_zip(AUDIO_DIR, args.zip_out.resolve())
            print(
                f"Return ZIP: {zinfo['zip_path']} "
                f"({zinfo['zip_bytes']} bytes, {zinfo['file_count']} files, sha256={zinfo['zip_sha256']})"
            )
    return rc


if __name__ == '__main__':
    raise SystemExit(main())
