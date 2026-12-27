"""Gemini 3.8 Flash TTS (v1beta Interactions API) automation for WIT studio.py.

Design goals:
  - Pure Python 3.12 stdlib + existing FFmpeg/ffprobe (zero extra pip dependencies).
  - Portable across Windows 11 and Ubuntu 24.04 (no hardcoded VM paths, Windows-safe atomic rename).
  - Default offline / dry-run: requires explicit execute=True (--execute) to call any API.
  - Strict model guard: gemini-3.8-flash-tts only (Flash-Lite blocked because Thai is unsupported).
  - Secret safety: GEMINI_API_KEY read from env only, never written to repo/logs/manifests/ZIP.
  - Cost & quota safety: SHA256 cache (independent of visuals/camera/captions), concurrency 1..2,
    RPM pacer, max-requests & max-cost-usd caps, immediate stop on HTTP 429 / fatal errors, resume.
  - Audio fidelity: preserves raw API WAV in voice/raw/, converts to 48 kHz stereo PCM s16le in
    voice/, NEVER trims audio and NEVER changes playback speed automatically.
"""
from __future__ import annotations

import base64
import concurrent.futures as cf
import datetime as dt
import hashlib
import io
import json
import math
import os
import re
import shutil
import struct
import subprocess as sp
import sys
import tempfile
import threading
import time
import urllib.error
import urllib.request
import wave
from pathlib import Path
from typing import Any

SKILL_DIR = Path(__file__).resolve().parents[1]
DEFAULT_PROFILES_PATH = SKILL_DIR / 'voice_profiles.json'
DEFAULT_MODEL = 'gemini-3.8-flash-tts'
ALLOWED_MODELS = frozenset({'gemini-3.8-flash-tts'})
DEFAULT_API_VERSION = 'v1beta'
DEFAULT_ENDPOINT = 'https://generativelanguage.googleapis.com/v1beta/interactions'
CACHE_SCHEMA = 'wit-tts-cache/v1'
MANIFEST_SCHEMA = 'wit-tts-manifest/v1'
USAGE_SCHEMA = 'wit-tts-usage/v1'

INLINE_VOCAL_TAGS = frozenset({
    '<short pause>', '<long pause>', '<pause>', '<laugh>', '<chuckle>',
    '<sigh>', '<gasp>', '<breath>', '<cough>', '<clear throat>',
    '<yawn>', '<hum>',
})

_INLINE_TAG_RE = re.compile(
    r'<(?:short pause|long pause|pause|laugh|chuckle|sigh|gasp|breath|cough|clear throat|yawn|hum)>',
    re.IGNORECASE,
)
_CENSOR_RE = re.compile(r'\[(?:ติ๊ด!?|beep|บี๊บ|เซนเซอร์)\]', re.IGNORECASE)
_BRACKET_DIR_RE = re.compile(r'\[[^\]]*\]|\([^)]*\)|（[^）]*）|\{[^}]*\}')
_ANY_ANGLE_RE = re.compile(r'<[^>]*>')
# Match speaker prefix like "ผู้บรรยาย:" or "Charon:" at start of string, but avoid timestamps like "09:30".
_SPEAKER_PREFIX_RE = re.compile(r'^\s*(?!\d{1,2}:\d{2})([A-Za-zก-๙][A-Za-zก-๙0-9_\s.]{0,24}?)\s*[:：]\s*')
_API_KEY_PATTERN = re.compile(r'AIza[A-Za-z0-9_-]{20,}')
_MULTI_SPACE_RE = re.compile(r'\s+')
_PLACEHOLDER_FMT = '\ue000TAG{i}\ue001'


class TTSError(Exception):
    """Base error for TTS automation."""


class ModelError(TTSError):
    """Raised when an unsupported or disallowed model is requested."""


class MissingKeyError(TTSError):
    """Raised when GEMINI_API_KEY is required but absent."""


class QuotaError(TTSError):
    """Raised on HTTP 429 / RESOURCE_EXHAUSTED (must not retry)."""


class FatalAPIError(TTSError):
    """Raised on non-retryable 4xx / API contract errors (must not retry)."""


class TransientAPIError(TTSError):
    """Raised on retryable 5xx / timeout / connection errors."""


class InvalidAudioError(TTSError):
    """Raised when returned audio bytes are corrupt, empty, or silent."""


class BudgetExceededError(TTSError):
    """Raised before launching a call that would exceed max_cost_usd or max_requests."""


def validate_model(model: str) -> str:
    m = (model or '').strip()
    if not m:
        raise ModelError('TTS model name is empty')
    if 'lite' in m.lower():
        raise ModelError(
            f'Model "{m}" is blocked: Gemini Flash-Lite TTS does not support Thai. '
            f'Use "{DEFAULT_MODEL}".'
        )
    if m not in ALLOWED_MODELS:
        raise ModelError(
            f'Model "{m}" is not allowed (allowed: {sorted(ALLOWED_MODELS)}). '
            'Auto-switching to another model is disabled.'
        )
    return m


def redact_secret(text: Any, secret: str = '') -> str:
    s = str(text)
    if secret:
        s = s.replace(secret, '[REDACTED]')
    s = _API_KEY_PATTERN.sub('[REDACTED]', s)
    return s


def default_cache_dir() -> Path:
    env_dir = os.environ.get('WIT_TTS_CACHE_DIR', '').strip()
    if env_dir:
        return Path(env_dir).expanduser().resolve()
    if os.name == 'nt':
        base = os.environ.get('LOCALAPPDATA', '').strip() or str(Path.home() / 'AppData' / 'Local')
        return (Path(base) / 'wit-studio' / 'tts-cache').resolve()
    xdg = os.environ.get('XDG_CACHE_HOME', '').strip()
    base_path = Path(xdg).expanduser() if xdg else (Path.home() / '.cache')
    return (base_path / 'wit-studio' / 'tts-cache').resolve()


def write_atomic_bytes(target_dir: Path, name: str, data: bytes) -> Path:
    target_dir.mkdir(parents=True, exist_ok=True)
    fd, tmp_name = tempfile.mkstemp(dir=target_dir, prefix='.tmp_')
    try:
        with os.fdopen(fd, 'wb') as f:
            f.write(data)
        dest = target_dir / name
        Path(tmp_name).replace(dest)
        return dest
    except Exception:
        Path(tmp_name).unlink(missing_ok=True)
        raise


def write_atomic_text(target_dir: Path, name: str, text: str) -> Path:
    return write_atomic_bytes(target_dir, name, text.encode('utf-8'))


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open('rb') as f:
        for chunk in iter(lambda: f.read(65536), b''):
            h.update(chunk)
    return h.hexdigest()


def _deep_merge(base: dict, override: dict) -> dict:
    out = json.loads(json.dumps(base))
    for k, v in (override or {}).items():
        if isinstance(v, dict) and isinstance(out.get(k), dict):
            out[k] = _deep_merge(out[k], v)
        else:
            out[k] = json.loads(json.dumps(v))
    return out


def load_profiles(
    explicit_path: str | Path | None = None,
    series_cfg: dict | None = None,
    episode_dir: Path | None = None,
    ep_cfg: dict | None = None,
) -> dict:
    """Load default voice_profiles.json and merge env/CLI/episode/series overrides."""
    profiles = json.loads(DEFAULT_PROFILES_PATH.read_text(encoding='utf-8-sig'))
    env_path = os.environ.get('WIT_VOICE_PROFILES', '').strip()
    candidates: list[Path] = []
    if env_path:
        candidates.append(Path(env_path).expanduser().resolve())
    if explicit_path:
        candidates.append(Path(explicit_path).expanduser().resolve())
    elif episode_dir and (episode_dir / 'voice_profiles.json').is_file():
        candidates.append((episode_dir / 'voice_profiles.json').resolve())
    for p in candidates:
        if not p.is_file():
            raise TTSError(f'Missing voice profiles file: {p}')
        profiles = _deep_merge(profiles, json.loads(p.read_text(encoding='utf-8-sig')))
    if series_cfg and isinstance(series_cfg.get('voiceProfiles'), dict):
        profiles = _deep_merge(profiles, series_cfg['voiceProfiles'])
    if ep_cfg and isinstance(ep_cfg.get('voice_overrides'), dict):
        profiles = _deep_merge(profiles, ep_cfg['voice_overrides'])
    return profiles


def _find_series_profile(profiles: dict, series_cfg: dict | None) -> tuple[str | None, dict]:
    series_map = profiles.get('series', {}) or {}
    if not series_cfg:
        return None, {}
    for key in ('voiceSeries', 'id', 'seriesId', 'name'):
        val = series_cfg.get(key)
        if not val or not isinstance(val, str):
            continue
        if val in series_map:
            return val, series_map[val]
        low = val.strip().lower()
        for sk, sv in series_map.items():
            if sk.lower() == low:
                return sk, sv
            aliases = [a.strip().lower() for a in sv.get('aliases', [])]
            if low in aliases:
                return sk, sv
    return None, {}


def _resolve_character_profile(
    profiles: dict,
    series_prof: dict,
    char_hint: str | None,
    speaker_hint: str | None,
) -> tuple[str, dict]:
    global_chars = profiles.get('characters', {}) or {}
    series_chars = (series_prof or {}).get('characters', {}) or {}

    def lookup_char(cid: str) -> dict | None:
        raw = None
        if cid in series_chars:
            raw = series_chars[cid]
        elif cid in global_chars:
            raw = global_chars[cid]
        else:
            return None
        base_id = raw.get('inherits')
        merged: dict = {}
        if base_id and base_id in global_chars:
            merged = json.loads(json.dumps(global_chars[base_id]))
        elif cid in global_chars and raw is not global_chars[cid]:
            merged = json.loads(json.dumps(global_chars[cid]))
        for k, v in raw.items():
            if k == 'inherits':
                continue
            if isinstance(v, dict) and isinstance(merged.get(k), dict):
                merged[k] = _deep_merge(merged[k], v)
            else:
                merged[k] = v
        return merged

    if char_hint:
        found = lookup_char(char_hint)
        if found is not None:
            return char_hint, found
        # Allow unknown character ID only if caller gave explicit voice separately; return empty dict.
        return char_hint, {}

    if speaker_hint:
        found = lookup_char(speaker_hint)
        if found is not None:
            return speaker_hint, found
        # Match prebuilt voice name (e.g., "Charon" -> NARRATOR, "Puck" -> SECONDARY_MALE)
        low = speaker_hint.strip().lower()
        for cid, cprof in global_chars.items():
            if str(cprof.get('voice', '')).strip().lower() == low:
                return cid, lookup_char(cid) or dict(cprof)

    def_cid = (series_prof or {}).get('default_character') or profiles.get('defaults', {}).get('character', 'NARRATOR')
    return def_cid, lookup_char(def_cid) or {}


def _apply_pronunciation(text: str, pron_map: dict[str, str]) -> tuple[str, list[str]]:
    applied: list[str] = []
    if not pron_map:
        return text, applied
    # Longest key first to avoid partial shadowing (e.g., "พ.ศ." before shorter tokens).
    for src in sorted(pron_map.keys(), key=len, reverse=True):
        dst = pron_map[src]
        if not src or src not in text:
            continue
        if re.fullmatch(r'[A-Za-z0-9._+-]+', src) and re.search(r'[A-Za-z0-9]', src):
            pattern = re.compile(r'(?<![A-Za-z0-9])' + re.escape(src) + r'(?![A-Za-z0-9])')
            new_text, count = pattern.subn(lambda _m, d=dst: d, text)
            if count:
                text = new_text
                applied.append(f'{src}->{dst}')
        elif re.fullmatch(r'[ก-ฮ]\.', src):
            # Guard single Thai consonant abbreviations (e.g., "น.", "ซ.", "ถ.", "จ.") against ending real words.
            pattern = re.compile(r'(?<![ก-ฮ])' + re.escape(src))
            new_text, count = pattern.subn(lambda _m, d=dst: d, text)
            if count:
                text = new_text
                applied.append(f'{src}->{dst}')
        else:
            text = text.replace(src, dst)
            applied.append(f'{src}->{dst}')
    return text, applied


def prepare_speech_text(raw_text: str, pron_map: dict[str, str] | None = None) -> tuple[str, dict]:
    """Sanitize Thai narration/dialogue for Gemini 3.8 TTS verbatim transcript."""
    original = str(raw_text or '')
    meta: dict[str, Any] = {
        'had_censor_marker': False,
        'split_censor_warning': False,
        'stripped_directions': False,
        'stripped_speaker_prefix': False,
        'preserved_tags': [],
        'stripped_unknown_tags': False,
        'pronunciation_applied': [],
    }
    if not original.strip():
        return '', meta

    # 1. Detect and strip censor markers ([ติ๊ด!], [beep], ...).
    censor_parts = _CENSOR_RE.split(original)
    if len(censor_parts) > 1:
        meta['had_censor_marker'] = True
        non_empty_sides = [p.strip() for p in censor_parts if _BRACKET_DIR_RE.sub('', p).strip()]
        if len(non_empty_sides) >= 2:
            meta['split_censor_warning'] = True
        text = ' '.join(p for p in censor_parts if p)
    else:
        text = original

    # 2. Protect whitelisted inline vocal tags (<short pause>, <sigh>, etc.).
    saved_tags: list[str] = []

    def _stash_tag(m: re.Match) -> str:
        canonical = '<' + ' '.join(m.group(0)[1:-1].lower().split()) + '>'
        if canonical in INLINE_VOCAL_TAGS:
            idx = len(saved_tags)
            saved_tags.append(canonical)
            return _PLACEHOLDER_FMT.format(i=idx)
        return ''

    text = _INLINE_TAG_RE.sub(_stash_tag, text)

    # 3. Strip any remaining unknown <...> tags.
    cleaned_angle = _ANY_ANGLE_RE.sub(' ', text)
    if cleaned_angle != text:
        meta['stripped_unknown_tags'] = True
        text = cleaned_angle

    # 4. Strip bracketed stage directions [...], (...), （...）, {...}.
    cleaned_dir = _BRACKET_DIR_RE.sub(' ', text)
    if cleaned_dir != text:
        meta['stripped_directions'] = True
        text = cleaned_dir

    # 5. Strip leading speaker prefix (avoid stripping timestamps like 09:30).
    cleaned_prefix = _SPEAKER_PREFIX_RE.sub('', text)
    if cleaned_prefix != text:
        meta['stripped_speaker_prefix'] = True
        text = cleaned_prefix

    # 6. Apply Thai pronunciation dictionary (acronyms, proper nouns).
    text, applied = _apply_pronunciation(text, pron_map or {})
    meta['pronunciation_applied'] = applied

    # 7. Restore whitelisted vocal tags and normalize whitespace.
    for idx, tag in enumerate(saved_tags):
        text = text.replace(_PLACEHOLDER_FMT.format(i=idx), f' {tag} ')
    meta['preserved_tags'] = saved_tags
    text = _MULTI_SPACE_RE.sub(' ', text).strip()
    return text, meta


def _compose_style(base_style: str, emotion_prompt: str, override_style: str | None = None) -> str:
    if override_style is not None:
        base = override_style.strip()
        if emotion_prompt and emotion_prompt.lower() not in base.lower():
            return f'{base}\n\nDelivery note: {emotion_prompt}'.strip() if base else emotion_prompt
        return base
    parts = [p.strip() for p in (base_style, emotion_prompt) if p and p.strip()]
    return '\n\n'.join(parts)


def compute_cache_key(cue: dict) -> str:
    """Deterministic SHA256 over audio-affecting TTS parameters ONLY."""
    payload = {
        'schema': CACHE_SCHEMA,
        'api_version': cue.get('api_version', DEFAULT_API_VERSION),
        'model': cue['model'],
        'voice': cue['voice'],
        'style': cue.get('style', ''),
        'emotion': cue.get('emotion', 'normal'),
        'emotion_prompt': cue.get('emotion_prompt', ''),
        'text': cue['speech_text'],
        'language': cue.get('language'),
        'seed': cue.get('seed'),
        'text_normalization': cue.get('text_normalization'),
    }
    raw = json.dumps(payload, sort_keys=True, ensure_ascii=False, separators=(',', ':')).encode('utf-8')
    return hashlib.sha256(raw).hexdigest()


def current_pricing(profiles: dict, when: dt.date | None = None) -> dict[str, float]:
    p = (profiles.get('defaults') or {}).get('pricing_usd_per_1m') or {}
    today = when or dt.datetime.now(dt.timezone.utc).date()
    is_2027_plus = today >= dt.date(2027, 1, 1)
    return {
        'input_per_1m': float(p.get('input_text_2027' if is_2027_plus else 'input_text_2026', 1.0 if is_2027_plus else 0.5)),
        'output_per_1m': float(p.get('output_audio_2027' if is_2027_plus else 'output_audio_2026', 18.0 if is_2027_plus else 9.0)),
        'audio_tokens_per_sec': float(p.get('audio_tokens_per_sec', 25.0)),
        'tier_period': '2027+' if is_2027_plus else '2026',
    }


def estimate_tokens(text: str, style: str = '') -> tuple[int, int]:
    """Conservative input text & output audio token estimate for preflight dry-run/budget checks."""
    combined_len = len(text) + len(style)
    # Thai UTF-8 chars often tokenize slightly denser than ASCII; ~1 token per 2 chars is conservative.
    in_tokens = max(8, math.ceil(combined_len / 2.0))
    spoken_only = _INLINE_TAG_RE.sub('', text).strip()
    est_sec = max(1.0, len(spoken_only) / 11.0)
    out_tokens = math.ceil(est_sec * 25.0)
    return in_tokens, out_tokens


def estimate_cost_usd(in_tokens: int, out_tokens: int, pricing: dict[str, float]) -> float:
    return (in_tokens / 1_000_000.0) * pricing['input_per_1m'] + (out_tokens / 1_000_000.0) * pricing['output_per_1m']


def _load_json_if_exists(path: Path, default: Any) -> Any:
    if not path.is_file():
        return default
    try:
        return json.loads(path.read_text(encoding='utf-8-sig'))
    except (OSError, json.JSONDecodeError):
        return default


def _cue_manual_source(D: Path, cue_id: str, cfg: dict, out_rel: str, manifest: dict) -> tuple[Path | None, str | None]:
    explicit_manual = cfg.get('manual_audio')
    if explicit_manual:
        p = (D / explicit_manual).resolve()
        if not p.is_relative_to(D.resolve()) or not p.is_file():
            raise TTSError(f'Missing manual_audio file for cue {cue_id}: {explicit_manual}')
        return p, 'manual_audio_field'
    convention = D / 'voice' / 'manual' / f'{cue_id}.wav'
    if convention.is_file():
        return convention, 'voice/manual'
    out_path = D / out_rel
    if out_path.is_file():
        rec = (manifest.get('cues') or {}).get(cue_id)
        if not rec or not rec.get('out_sha256'):
            return out_path, 'existing_untracked_wav'
        if sha256_file(out_path) != rec['out_sha256']:
            return out_path, 'existing_modified_wav'
    return None, None


def extract_cues(
    D: Path,
    ep: dict,
    series: dict,
    shots: list[dict],
    profiles: dict,
    model_override: str | None = None,
    overwrite_manual: bool = False,
) -> list[dict]:
    """Resolve all speakable cues from single-cue shots and multi-cue shot.lines."""
    defaults = profiles.get('defaults') or {}
    model = validate_model(model_override or ep.get('tts_model') or series.get('ttsModel') or defaults.get('model', DEFAULT_MODEL))
    api_version = defaults.get('api_version', DEFAULT_API_VERSION)
    global_pron = profiles.get('pronunciation') or {}
    emotions_map = profiles.get('emotions') or {}
    series_key, series_prof = _find_series_profile(profiles, series)
    series_pron = (series_prof.get('pronunciation') or {}) if series_prof else {}
    ep_pron = ep.get('pronunciation') or {}
    manifest = _load_json_if_exists(D / 'voice' / 'tts_manifest.json', {'schema': MANIFEST_SCHEMA, 'cues': {}})

    cues: list[dict] = []
    seen_ids: set[str] = set()
    shot_start = 0

    for q in shots:
        sid = q['id']
        n = int(q['frames'])
        raw_lines = q.get('lines')
        if isinstance(raw_lines, list) and len(raw_lines) > 0:
            entries = []
            for idx, ln in enumerate(raw_lines, 1):
                cid = ln.get('id') or f'{sid}_L{idx:02d}'
                entries.append((cid, ln, True, idx - 1))
        else:
            has_speech = any(q.get(k) for k in ('speech', 'tts_text', 'text', 'manual_audio'))
            entries = [(sid, q, False, 0)] if has_speech else []

        prev_delay_hint = int(q.get('delay', 0) or 0)
        for cid, cfg, is_multi, line_idx in entries:
            if not re.fullmatch(r'[A-Za-z0-9_-]+', cid) or cid in seen_ids:
                raise TTSError(f'Invalid or duplicate cue id: {cid}')
            seen_ids.add(cid)

            raw_source = cfg.get('speech') if cfg.get('speech') is not None else (
                cfg.get('tts_text') if cfg.get('tts_text') is not None else cfg.get('text', '')
            )
            display_text = cfg.get('text', raw_source)
            char_hint = cfg.get('character') or (q.get('character') if is_multi else None)
            speaker_hint = cfg.get('speaker') or (q.get('speaker') if is_multi else None)
            char_id, char_prof = _resolve_character_profile(profiles, series_prof, char_hint, speaker_hint)

            # A named character must never silently inherit the default narrator.
            explicit_voice = cfg.get('voice') or (q.get('voice') if is_multi else None)
            if char_hint and not (char_prof.get('voice') or explicit_voice):
                raise TTSError(f'{cid}: missing voice for character {char_hint}. Check the episode voice_profiles.json and --profiles.')
            voice = (
                explicit_voice
                or char_prof.get('voice')
                or (speaker_hint if speaker_hint and speaker_hint not in ('', char_id) else None)
                or defaults.get('voice', 'Charon')
            )
            emotion = str(cfg.get('emotion') or (q.get('emotion') if is_multi else None) or defaults.get('emotion', 'normal')).strip().lower()
            emotion_prompt = emotions_map.get(emotion, '' if emotion == 'normal' else emotion)

            base_style = char_prof.get('style', '')
            override_style = cfg.get('style') if 'style' in cfg else (q.get('style') if is_multi and 'style' in q else None)
            # If caller explicitly provided a style string on the shot/line, honor it directly
            # (unless they also asked for a non-normal emotion not already included).
            style = _compose_style(base_style, emotion_prompt, override_style=override_style)

            pron_map = {
                **global_pron,
                **series_pron,
                **(char_prof.get('pronunciation') or {}),
                **ep_pron,
                **((q.get('pronunciation') or {}) if is_multi else {}),
                **(cfg.get('pronunciation') or {}),
            }
            speech_text, text_meta = prepare_speech_text(raw_source, pron_map)

            out_rel = cfg.get('audio') or f'voice/{cid}.wav'
            raw_rel = f'voice/raw/{cid}.wav'
            manual_src, manual_reason = _cue_manual_source(D, cid, cfg, out_rel, manifest)
            if overwrite_manual and manual_reason in ('existing_untracked_wav', 'existing_modified_wav'):
                manual_src, manual_reason = None, None

            delay_val = cfg.get('delay')
            if delay_val is None and not is_multi:
                delay_val = int(q.get('delay', 0) or 0)
            gap_val = int(cfg.get('gap', 4) or 0) if is_multi and line_idx > 0 else 0
            if delay_val is not None:
                prev_delay_hint = int(delay_val)

            cue = {
                'id': cid,
                'shot_id': sid,
                'shot_start': shot_start,
                'shot_frames': n,
                'is_multi_line': is_multi,
                'line_index': line_idx,
                'series_key': series_key or series.get('name', 'default'),
                'character': char_id,
                'voice': voice,
                'experimental_voice': bool(char_prof.get('experimental', False)),
                'model': model,
                'api_version': api_version,
                'emotion': emotion,
                'emotion_prompt': emotion_prompt,
                'style': style,
                'display_text': display_text,
                'raw_text': raw_source,
                'speech_text': speech_text,
                'text_meta': text_meta,
                'language': cfg.get('language') or char_prof.get('language') or None,
                'seed': cfg.get('seed') if 'seed' in cfg else None,
                'text_normalization': cfg.get('text_normalization') or None,
                'delay': int(delay_val) if delay_val is not None else None,
                'gap': gap_val,
                'gain': float(cfg.get('gain', q.get('gain', 1.0))),
                'out_rel': out_rel,
                'raw_rel': raw_rel,
                'manual_src': str(manual_src) if manual_src else None,
                'manual_reason': manual_reason,
                'skipped_empty': not bool(speech_text),
            }
            cue['cache_key'] = compute_cache_key(cue)
            cues.append(cue)
        shot_start += n
    if 'tts_lock' in ep:
        check_cast_lock(ep['tts_lock'], cues)
    return cues


def check_cast_lock(lock: dict, cues: list[dict]) -> None:
    """Validate the complete plan before filtering --only-cue or accessing TTS."""
    if not isinstance(lock, dict) or not isinstance(lock.get('cues'), dict):
        raise TTSError('Invalid tts_lock.cues')
    expected = lock['cues']
    allowed = lock.get('allow_generate')
    if not isinstance(allowed, list) or not all(isinstance(i, str) and i in expected for i in allowed):
        raise TTSError('Invalid tts_lock.allow_generate')
    diff = set(expected).symmetric_difference(c['id'] for c in cues)
    if diff:
        raise TTSError(f'TTS lock ID mismatch: {sorted(diff)}')
    for cue in cues:
        cid = cue['id']
        row = expected[cid]
        for key in ('character', 'voice', 'cache_key'):
            if not isinstance(row, dict) or row.get(key) != cue[key]:
                raise TTSError(f'{cid}: locked {key} changed. Review the episode profile and casting before generation.')


def build_interactions_payload(cue: dict) -> dict:
    """Build official Gemini 3.8 Flash TTS v1beta POST /interactions payload."""
    annotation: dict[str, Any] = {'type': 'speech_metadata'}
    if cue.get('style'):
        annotation['style'] = cue['style']
    content_block: dict[str, Any] = {'type': 'text', 'text': cue['speech_text']}
    if len(annotation) > 1:
        content_block['annotations'] = [annotation]

    voice_entry: dict[str, Any] = {'voice': cue['voice']}
    if cue.get('language'):
        voice_entry['language'] = cue['language']
    if cue.get('text_normalization'):
        voice_entry['text_normalization'] = cue['text_normalization']

    gen_cfg: dict[str, Any] = {'speech_config': [voice_entry]}
    if cue.get('seed') is not None:
        gen_cfg['seed'] = int(cue['seed'])

    return {
        'model': validate_model(cue['model']),
        'store': False,
        'input': [{'type': 'user_input', 'content': [content_block]}],
        'response_format': {'type': 'audio'},
        'generation_config': gen_cfg,
    }


def _wrap_pcm_l16_to_wav(pcm_bytes: bytes, mime_type: str) -> bytes:
    rate = 24000
    m = re.search(r'rate=(\d+)', mime_type or '', re.IGNORECASE)
    if m:
        rate = int(m.group(1))
    buf = io.BytesIO()
    with wave.open(buf, 'wb') as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(rate)
        wf.writeframes(pcm_bytes)
    return buf.getvalue()


def extract_audio_and_usage(resp_json: dict) -> tuple[bytes, str, dict]:
    """Parse base64 audio bytes, mime_type, and usage stats from v1beta Interactions response."""
    audio_b64 = None
    mime_type = 'audio/wav'

    # Primary: v1beta/interactions steps schema
    steps = resp_json.get('steps')
    if isinstance(steps, list):
        for step in reversed(steps):
            if step.get('type') not in ('model_output', None):
                continue
            for item in reversed(step.get('content') or []):
                if item.get('type') == 'audio' and item.get('data'):
                    audio_b64 = item['data']
                    mime_type = item.get('mime_type') or mime_type
                    break
            if audio_b64:
                break

    # Fallback: generateContent candidates[].content.parts[].inlineData
    if not audio_b64 and isinstance(resp_json.get('candidates'), list):
        for cand in resp_json['candidates']:
            parts = ((cand.get('content') or {}).get('parts')) or []
            for part in parts:
                inline = part.get('inlineData') or part.get('inline_data') or {}
                if inline.get('data'):
                    audio_b64 = inline['data']
                    mime_type = inline.get('mimeType') or inline.get('mime_type') or mime_type
                    break
            if audio_b64:
                break

    if not audio_b64:
        raise InvalidAudioError('API response contained no audio data')

    try:
        raw_bytes = base64.b64decode(audio_b64, validate=True)
    except Exception as exc:
        raise InvalidAudioError(f'Invalid base64 audio payload: {exc}') from exc

    low_mime = mime_type.lower()
    if low_mime.startswith('audio/l16') or low_mime.startswith('audio/pcm'):
        raw_bytes = _wrap_pcm_l16_to_wav(raw_bytes, mime_type)
        mime_type = 'audio/wav'

    usage = resp_json.get('usage') or {}
    return raw_bytes, mime_type, usage


def _peak_pcm(frames: bytes, sampwidth: int) -> float:
    if sampwidth == 2:
        count = len(frames) // 2
        if not count:
            return 0.0
        samples = struct.unpack(f'<{count}h', frames[:count * 2])
        return max(abs(x) for x in samples) / 32768.0
    if sampwidth == 4:
        count = len(frames) // 4
        if not count:
            return 0.0
        samples = struct.unpack(f'<{count}i', frames[:count * 4])
        return max(abs(x) for x in samples) / 2147483648.0
    if sampwidth == 3:
        peak = 0
        for i in range(0, len(frames) - 2, 3):
            b = frames[i:i + 3]
            val = int.from_bytes(b, 'little', signed=True)
            if abs(val) > peak:
                peak = abs(val)
        return peak / 8388608.0
    return 0.0


def validate_wav_bytes(wav_bytes: bytes, check_ffmpeg: bool = True) -> dict:
    """Strictly verify RIFF WAV integrity, duration, non-silence, and FFmpeg decodability."""
    if not wav_bytes or len(wav_bytes) < 44 or wav_bytes[:4] != b'RIFF' or wav_bytes[8:12] != b'WAVE':
        raise InvalidAudioError('Audio payload is not a valid RIFF/WAVE file')
    try:
        with wave.open(io.BytesIO(wav_bytes), 'rb') as wf:
            nch = wf.getnchannels()
            sw = wf.getsampwidth()
            sr = wf.getframerate()
            nf = wf.getnframes()
            frames = wf.readframes(nf)
    except Exception as exc:
        raise InvalidAudioError(f'Corrupt WAV header/stream: {exc}') from exc

    if nch not in (1, 2) or sw not in (2, 3, 4) or sr < 8000 or nf <= 0:
        raise InvalidAudioError(f'Unsupported WAV format: ch={nch} width={sw} sr={sr} frames={nf}')
    dur = nf / float(sr)
    if dur <= 0.05:
        raise InvalidAudioError(f'Generated audio too short ({dur:.3f}s)')
    peak = _peak_pcm(frames, sw)
    if peak <= 1e-4:
        raise InvalidAudioError(f'Generated audio is silent (peak={peak:.6f})')

    if check_ffmpeg and shutil.which('ffmpeg'):
        proc = sp.run(
            ['ffmpeg', '-nostdin', '-v', 'error', '-xerror', '-i', 'pipe:0', '-f', 'null', '-'],
            input=wav_bytes,
            capture_output=True,
            check=False,
        )
        if proc.returncode != 0:
            raise InvalidAudioError('FFmpeg failed to decode generated WAV')

    return {'channels': nch, 'sampwidth': sw, 'sample_rate': sr, 'frames': nf, 'duration': round(dur, 4), 'peak': round(peak, 4)}


def export_wav_for_sound_py(raw_wav_path: Path, dest_wav_path: Path) -> dict:
    """Convert raw WAV to 48 kHz stereo PCM s16le without trimming or changing speed."""
    dest_wav_path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp_name = tempfile.mkstemp(dir=dest_wav_path.parent, prefix='.tmp_', suffix='.wav')
    os.close(fd)
    tmp_path = Path(tmp_name)
    try:
        sp.run(
            [
                'ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', str(raw_wav_path),
                '-vn', '-ar', '48000', '-ac', '2', '-c:a', 'pcm_s16le', str(tmp_path),
            ],
            check=True,
            capture_output=True,
        )
        info = probe_audio_duration(tmp_path)
        tmp_path.replace(dest_wav_path)
        return info
    except Exception:
        tmp_path.unlink(missing_ok=True)
        raise


def probe_audio_duration(path: Path) -> dict:
    """Measure real audio duration using ffprobe (fallback to Python wave)."""
    if shutil.which('ffprobe'):
        out = sp.check_output(
            [
                'ffprobe', '-v', 'error', '-select_streams', 'a:0',
                '-show_entries', 'stream=sample_rate,channels,duration',
                '-show_entries', 'format=duration',
                '-of', 'json', str(path),
            ],
            text=True,
            encoding='utf-8',
        )
        data = json.loads(out)
        streams = data.get('streams') or [{}]
        st = streams[0]
        dur = float(st.get('duration') or (data.get('format') or {}).get('duration') or 0.0)
        return {
            'duration': round(dur, 4),
            'sample_rate': int(st.get('sample_rate') or 0),
            'channels': int(st.get('channels') or 0),
        }
    with wave.open(str(path), 'rb') as wf:
        return {
            'duration': round(wf.getnframes() / float(wf.getframerate()), 4),
            'sample_rate': wf.getframerate(),
            'channels': wf.getnchannels(),
        }


def _classify_http_error(code: int, body: str, secret: str) -> TTSError:
    safe_body = redact_secret(body, secret)[:500]
    low = safe_body.lower()
    if code == 429 or 'resource_exhausted' in low or 'quota' in low or 'rate limit' in low:
        return QuotaError(f'HTTP {code} quota/rate-limit hit: {safe_body}')
    if code in (500, 502, 503, 504):
        return TransientAPIError(f'HTTP {code} transient server error: {safe_body}')
    return FatalAPIError(f'HTTP {code} API error: {safe_body}')


def validate_endpoint(endpoint: str | None) -> str:
    """Enforce the official Google v1beta Interactions endpoint for real API keys."""
    ep = (endpoint or DEFAULT_ENDPOINT).strip()
    if ep != DEFAULT_ENDPOINT:
        raise FatalAPIError(
            f'Custom TTS endpoint is forbidden when using a real GEMINI_API_KEY '
            f'(got "{ep}"; allowed: "{DEFAULT_ENDPOINT}").'
        )
    return ep


class _NoRedirectHandler(urllib.request.HTTPRedirectHandler):
    """Refuse all HTTP redirects so x-goog-api-key can never be forwarded to another host."""

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        raise FatalAPIError(
            f'Blocked HTTP {code} redirect from official TTS endpoint to prevent API key leakage.'
        )


def _build_no_redirect_opener() -> urllib.request.OpenerDirector:
    return urllib.request.build_opener(_NoRedirectHandler())


def synthesize_cue(
    cue: dict,
    api_key: str,
    endpoint: str = DEFAULT_ENDPOINT,
    timeout: float = 45.0,
    max_retries: int = 2,
    retry_delay: float = 1.0,
    transport=None,
) -> tuple[bytes, dict, dict, int]:
    """Call Gemini v1beta Interactions TTS API with bounded retries (0 retries on 429/4xx/redirects).

    When ``transport`` is None (production path), ``endpoint`` is strictly locked to
    ``DEFAULT_ENDPOINT`` and all HTTP redirects are blocked so ``x-goog-api-key`` can never
    be sent to any other host. Offline tests pass a mock ``transport(url, data, headers, timeout)``
    returning ``(status_code, raw_text)``.
    """
    validate_model(cue['model'])
    locked_endpoint = validate_endpoint(endpoint) if transport is None else (endpoint or DEFAULT_ENDPOINT)
    payload = build_interactions_payload(cue)
    data = json.dumps(payload, ensure_ascii=False).encode('utf-8')
    headers = {
        'Content-Type': 'application/json',
        'x-goog-api-key': api_key,
    }
    opener = _build_no_redirect_opener() if transport is None else None
    retries_cap = max(0, min(int(max_retries), 2))
    attempts = 0
    while True:
        attempts += 1
        try:
            if transport is not None:
                status, raw_text = transport(locked_endpoint, data, headers, timeout)
                if 300 <= int(status) < 400:
                    raise FatalAPIError(
                        f'Blocked HTTP {status} redirect from official TTS endpoint to prevent API key leakage.'
                    )
                if int(status) >= 400:
                    err = _classify_http_error(int(status), raw_text, api_key)
                    if isinstance(err, TransientAPIError) and attempts <= retries_cap:
                        time.sleep(retry_delay * (2 ** (attempts - 1)))
                        continue
                    raise err
            else:
                req = urllib.request.Request(locked_endpoint, data=data, headers=headers, method='POST')
                with opener.open(req, timeout=timeout) as resp:
                    raw_text = resp.read().decode('utf-8')
            resp_json = json.loads(raw_text)
            wav_bytes, _mime, usage = extract_audio_and_usage(resp_json)
            wav_info = validate_wav_bytes(wav_bytes, check_ffmpeg=True)
            return wav_bytes, wav_info, usage, attempts
        except FatalAPIError:
            raise
        except QuotaError:
            raise
        except InvalidAudioError:
            raise
        except urllib.error.HTTPError as exc:
            body = exc.read().decode('utf-8', errors='replace') if exc.fp else ''
            err = _classify_http_error(exc.code, body, api_key)
            if isinstance(err, TransientAPIError) and attempts <= retries_cap:
                time.sleep(retry_delay * (2 ** (attempts - 1)))
                continue
            raise err from None
        except (urllib.error.URLError, TimeoutError, OSError) as exc:
            msg = redact_secret(exc, api_key)
            if attempts <= retries_cap:
                time.sleep(retry_delay * (2 ** (attempts - 1)))
                continue
            raise TransientAPIError(f'Network/timeout error after {attempts} attempt(s): {msg}') from None
        except (json.JSONDecodeError, ValueError) as exc:
            if isinstance(exc, InvalidAudioError):
                raise
            raise FatalAPIError(f'Invalid API JSON response: {redact_secret(exc, api_key)}') from None


def _cache_paths(cache_dir: Path, cache_key: str) -> tuple[Path, Path]:
    sub = cache_dir / cache_key[:2]
    return sub / f'{cache_key}.wav', sub / f'{cache_key}.json'


def _extract_token_counts(usage: dict, wav_dur: float, est_in: int) -> tuple[int, int]:
    in_tok = int(usage.get('total_input_tokens') or usage.get('promptTokenCount') or est_in)
    out_tok = int(usage.get('total_output_tokens') or usage.get('candidatesTokenCount') or 0)
    if out_tok <= 0:
        by_mod = usage.get('output_tokens_by_modality')
        if isinstance(by_mod, dict):
            out_tok = int(by_mod.get('audio') or by_mod.get('AUDIO') or 0)
    if out_tok <= 0:
        out_tok = math.ceil(wav_dur * 25.0)
    return in_tok, out_tok


def check_timeline(
    D: Path,
    ep: dict,
    series: dict,
    shots: list[dict],
    profiles: dict,
    fps: int = 24,
    model_override: str | None = None,
) -> dict:
    """Measure real WAV durations against shot timeline without trimming or speeding up."""
    cues = extract_cues(D, ep, series, shots, profiles, model_override=model_override)
    by_shot: dict[str, list[dict]] = {}
    for c in cues:
        by_shot.setdefault(c['shot_id'], []).append(c)

    items: list[dict] = []
    warnings: list[dict] = []

    for q in shots:
        sid = q['id']
        shot_frames = int(q['frames'])
        shot_sec = shot_frames / float(fps)
        cursor_frame = int(q.get('delay', 0) or 0)
        shot_cues = by_shot.get(sid, [])
        single_cue = len(shot_cues) == 1 and not shot_cues[0]['is_multi_line']

        for idx, c in enumerate(shot_cues):
            if c['skipped_empty'] and not c['manual_src']:
                items.append({'id': c['id'], 'shot': sid, 'status': 'SKIPPED_EMPTY'})
                continue
            wav_path = Path(c['manual_src']) if c['manual_src'] else (D / c['out_rel'])
            if not wav_path.is_file():
                rec = {'id': c['id'], 'shot': sid, 'status': 'TTS_MISSING', 'shot_sec': round(shot_sec, 3)}
                items.append(rec)
                warnings.append({
                    'code': 'TTS_MISSING', 'cue': c['id'], 'shot': sid,
                    'message': f'{c["id"]} ({sid}): audio file missing ({c["out_rel"]})',
                })
                continue
            info = probe_audio_duration(wav_path)
            dur = info['duration']
            dur_frames = math.ceil(dur * fps)
            start_frame = c['delay'] if c['delay'] is not None else (cursor_frame + (c['gap'] if idx > 0 else 0))
            end_frame = start_frame + dur_frames
            start_sec = start_frame / float(fps)
            end_sec = start_sec + dur
            margin = shot_sec - end_sec

            status = 'OK'
            if start_frame < cursor_frame and c['delay'] is not None and idx > 0:
                status = 'TTS_OVERLAP'
                ov_sec = (cursor_frame - start_frame) / float(fps)
                warnings.append({
                    'code': 'TTS_OVERLAP', 'cue': c['id'], 'shot': sid,
                    'message': f'{c["id"]} ({sid}): starts at f{start_frame} overlapping previous cue ending f{cursor_frame} (~{ov_sec:.2f}s)',
                })
            elif end_sec > shot_sec + 1e-3:
                status = 'TTS_TOO_LONG'
                excess_sec = end_sec - shot_sec
                excess_frames = math.ceil(excess_sec * fps)
                warnings.append({
                    'code': 'TTS_TOO_LONG', 'cue': c['id'], 'shot': sid,
                    'message': (
                        f'{c["id"]} ({sid}): audio {dur:.2f}s (start {start_sec:.2f}s) exceeds shot '
                        f'{shot_sec:.2f}s by +{excess_sec:.2f}s (+{excess_frames}f). Shorten script or extend shot frames.'
                    ),
                })
            elif margin < 0.15:
                status = 'TTS_TIGHT'
                warnings.append({
                    'code': 'TTS_TIGHT', 'cue': c['id'], 'shot': sid,
                    'message': f'{c["id"]} ({sid}): only {margin:.2f}s margin left in {shot_sec:.2f}s shot',
                })
            elif dur < 0.35 or (single_cue and shot_sec >= 2.0 and dur < shot_sec * 0.35):
                status = 'TTS_TOO_SHORT'
                warnings.append({
                    'code': 'TTS_TOO_SHORT', 'cue': c['id'], 'shot': sid,
                    'message': f'{c["id"]} ({sid}): audio {dur:.2f}s is unusually short for {shot_sec:.2f}s shot',
                })

            items.append({
                'id': c['id'], 'shot': sid, 'status': status,
                'voice': c['voice'], 'character': c['character'],
                'start_frame': start_frame, 'end_frame': end_frame,
                'duration_sec': round(dur, 3), 'shot_sec': round(shot_sec, 3),
                'margin_sec': round(margin, 3),
                'manual': bool(c['manual_src']),
            })
            cursor_frame = max(cursor_frame, end_frame)

    return {
        'schema': 'wit-tts-timing/v1',
        'fps': fps,
        'warningCount': len(warnings),
        'items': items,
        'warnings': warnings,
    }


def _default_usage(model: str, pricing: dict[str, float]) -> dict:
    return {
        'schema': USAGE_SCHEMA,
        'model': model,
        'pricing': pricing,
        'totals': {
            'requests': 0,
            'retries': 0,
            'cache_hits': 0,
            'manual_kept': 0,
            'skipped_empty': 0,
            'input_tokens': 0,
            'output_tokens': 0,
            'estimated_cost_usd': 0.0,
        },
        'last_run': None,
        'history': [],
    }


def _copy_manual_or_export(D: Path, cue: dict, raw_wav: Path, cache_key: str, manifest: dict, source_kind: str) -> dict:
    out_path = D / cue['out_rel']
    raw_dest = D / cue['raw_rel']
    write_atomic_bytes(raw_dest.parent, raw_dest.name, raw_wav.read_bytes())
    info = export_wav_for_sound_py(raw_dest, out_path)
    out_sha = sha256_file(out_path)
    manifest.setdefault('cues', {})[cue['id']] = {
        'shot_id': cue['shot_id'],
        'model': cue['model'],
        'voice': cue['voice'],
        'character': cue['character'],
        'emotion': cue['emotion'],
        'cache_key': cache_key,
        'source': source_kind,
        'raw_rel': cue['raw_rel'],
        'out_rel': cue['out_rel'],
        'out_sha256': out_sha,
        'duration_sec': info['duration'],
        'updated_at': dt.datetime.now(dt.timezone.utc).isoformat(),
    }
    return info


def run_tts(
    D: Path,
    ep: dict,
    series: dict,
    shots: list[dict],
    profiles: dict,
    *,
    execute: bool = False,
    dry_run: bool = False,
    cache_dir: Path | None = None,
    only_cues: set[str] | None = None,
    only_shots: set[str] | None = None,
    model_override: str | None = None,
    rpm: float = 20.0,
    concurrency: int = 1,
    max_requests: int | None = None,
    max_cost_usd: float | None = None,
    max_retries: int = 2,
    timeout: float = 45.0,
    retry_delay: float = 1.0,
    force: bool = False,
    overwrite_manual: bool = False,
    endpoint: str | None = None,
    api_key: str | None = None,
    transport=None,
    fps: int = 24,
) -> tuple[dict, int]:
    """Plan or execute Gemini 3.8 Flash TTS generation with caching, cost caps, and resume.

    Returns (summary_dict, exit_code). Never logs or writes GEMINI_API_KEY anywhere.
    """
    effective_execute = bool(execute and not dry_run)
    eff_cache = (cache_dir or default_cache_dir()).resolve()
    cfg_endpoint = endpoint or (profiles.get('defaults') or {}).get('endpoint', DEFAULT_ENDPOINT)
    eff_endpoint = validate_endpoint(cfg_endpoint) if transport is None else cfg_endpoint
    eff_conc = max(1, min(int(concurrency), 2))
    pricing = current_pricing(profiles)

    cues = extract_cues(
        D, ep, series, shots, profiles,
        model_override=model_override, overwrite_manual=overwrite_manual,
    )
    selected = [
        c for c in cues
        if (not only_cues or c['id'] in only_cues)
        and (not only_shots or c['shot_id'] in only_shots)
    ]

    voice_dir = D / 'voice'
    voice_dir.mkdir(parents=True, exist_ok=True)
    manifest_path = voice_dir / 'tts_manifest.json'
    usage_path = voice_dir / 'usage.json'
    manifest = _load_json_if_exists(manifest_path, {'schema': MANIFEST_SCHEMA, 'cues': {}})
    usage = _load_json_if_exists(usage_path, _default_usage(selected[0]['model'] if selected else DEFAULT_MODEL, pricing))
    usage.setdefault('totals', _default_usage(DEFAULT_MODEL, pricing)['totals'])
    usage['pricing'] = pricing

    plan_rows: list[dict] = []
    pending_api: list[dict] = []
    cache_to_apply: list[tuple[dict, Path]] = []
    manual_kept = 0
    skipped_empty = 0

    allowed = set(ep['tts_lock']['allow_generate']) if 'tts_lock' in ep else None
    blocked = []
    for c in selected:
        if c['text_meta'].get('split_censor_warning'):
            print(f"[WARN] CENSOR_SPLIT: {c['id']} has [ติ๊ด!] between words; split into separate cues before/after beep.")
        if c['manual_src']:
            manual_kept += 1
            plan_rows.append({'id': c['id'], 'action': 'manual', 'voice': c['voice'], 'reason': c['manual_reason']})
            continue
        if c['skipped_empty']:
            skipped_empty += 1
            plan_rows.append({'id': c['id'], 'action': 'skip_empty', 'voice': c['voice']})
            continue
        wav_cache, _meta_cache = _cache_paths(eff_cache, c['cache_key'])
        if not force and wav_cache.is_file():
            cache_to_apply.append((c, wav_cache))
            est_in, est_out = estimate_tokens(c['speech_text'], c['style'])
            plan_rows.append({'id': c['id'], 'action': 'cache_hit', 'voice': c['voice'], 'cache_key': c['cache_key'][:12], 'est_usd': 0.0, 'est_in': est_in, 'est_out': est_out})
        elif allowed is not None and c['id'] not in allowed:
            blocked.append(c['id'])
            plan_rows.append({'id': c['id'], 'action': 'restore_locked_take', 'voice': c['voice']})
        else:
            est_in, est_out = estimate_tokens(c['speech_text'], c['style'])
            est_usd = estimate_cost_usd(est_in, est_out, pricing)
            pending_api.append({**c, '_est_in': est_in, '_est_out': est_out, '_est_usd': est_usd})
            plan_rows.append({
                'id': c['id'], 'action': 'generate', 'voice': c['voice'],
                'emotion': c['emotion'], 'cache_key': c['cache_key'][:12],
                'est_in': est_in, 'est_out': est_out, 'est_usd': round(est_usd, 6),
                'speech_text': c['speech_text'],
            })

    total_est_usd = round(sum(c['_est_usd'] for c in pending_api), 6)
    run_stats: dict[str, Any] = {
        'mode': 'execute' if effective_execute else 'dry_run',
        'timestamp': dt.datetime.now(dt.timezone.utc).isoformat(),
        'model': selected[0]['model'] if selected else (model_override or DEFAULT_MODEL),
        'selected_cues': len(selected),
        'manual_kept': manual_kept,
        'skipped_empty': skipped_empty,
        'cache_hits': len(cache_to_apply),
        'pending_api_calls': len(pending_api),
        'generated': 0,
        'requests_made': 0,
        'retries': 0,
        'input_tokens': 0,
        'output_tokens': 0,
        'cost_usd': 0.0,
        'estimated_cost_usd': total_est_usd,
        'stopped_reason': None,
        'error': None,
        'concurrency': eff_conc,
        'cache_dir': str(eff_cache),
    }

    if allowed is not None:
        run_stats['blocked_api_cues'] = blocked
        if effective_execute and blocked:
            raise TTSError(f'Locked takes missing from cache or forced: {blocked}. Restore approved takes or select only allowed cues.')
        if effective_execute:
            for c in selected:
                if c['id'] in allowed and c['manual_reason'] in ('existing_untracked_wav', 'existing_modified_wav'):
                    raise TTSError(f"{c['id']}: unverified WAV in revised slot. Use a clean folder or an explicit manual take.")
    if not effective_execute:
        timing = check_timeline(D, ep, series, shots, profiles, fps=fps, model_override=model_override)
        write_atomic_text(voice_dir, 'tts_timing_report.json', json.dumps(timing, ensure_ascii=False, indent=2))
        return {'run': run_stats, 'plan': plan_rows, 'timing': timing}, 0

    # Check API key upfront only if we actually have uncached non-manual cues to call.
    secret = api_key if api_key is not None else os.environ.get('GEMINI_API_KEY', '')
    secret = secret.strip()
    if pending_api and not secret:
        run_stats['stopped_reason'] = 'missing_api_key'
        run_stats['error'] = 'GEMINI_API_KEY environment variable is not set'
        usage['last_run'] = run_stats
        usage['history'].append(run_stats)
        write_atomic_text(voice_dir, 'usage.json', json.dumps(usage, ensure_ascii=False, indent=2))
        raise MissingKeyError(
            'GEMINI_API_KEY is not set. Set it in your environment before running with --execute '
            '(no API requests were sent).'
        )

    # Apply cache hits (repair missing/outdated voice/*.wav without calling API).
    for c, wav_cache in cache_to_apply:
        out_path = D / c['out_rel']
        rec = (manifest.get('cues') or {}).get(c['id'])
        needs_export = (
            not out_path.is_file()
            or not rec
            or rec.get('cache_key') != c['cache_key']
            or not (D / c['raw_rel']).is_file()
        )
        if needs_export:
            _copy_manual_or_export(D, c, wav_cache, c['cache_key'], manifest, 'cache_hit')
            write_atomic_text(voice_dir, 'tts_manifest.json', json.dumps(manifest, ensure_ascii=False, indent=2))
    usage['totals']['cache_hits'] += len(cache_to_apply)
    usage['totals']['manual_kept'] += manual_kept
    usage['totals']['skipped_empty'] += skipped_empty

    lock = threading.Lock()
    stop_event = threading.Event()
    min_interval = (60.0 / rpm) if rpm and rpm > 0 else 0.0
    next_slot = [time.monotonic()]
    exit_code = 0

    def _pace() -> None:
        if min_interval <= 0:
            return
        with lock:
            now = time.monotonic()
            wait = max(0.0, next_slot[0] - now)
            next_slot[0] = max(now, next_slot[0]) + min_interval
        if wait > 0:
            time.sleep(wait)

    def _process_one(c: dict) -> None:
        nonlocal exit_code
        if stop_event.is_set():
            return
        with lock:
            if max_requests is not None and run_stats['requests_made'] >= max_requests:
                run_stats['stopped_reason'] = run_stats['stopped_reason'] or 'max_requests_reached'
                stop_event.set()
                return
            if max_cost_usd is not None and (run_stats['cost_usd'] + c['_est_usd']) > max_cost_usd + 1e-12:
                run_stats['stopped_reason'] = run_stats['stopped_reason'] or 'budget_exceeded'
                stop_event.set()
                return
            run_stats['requests_made'] += 1
            usage['totals']['requests'] += 1

        _pace()
        if stop_event.is_set():
            return
        try:
            wav_bytes, wav_info, api_usage, attempts = synthesize_cue(
                c, secret,
                endpoint=eff_endpoint,
                timeout=timeout,
                max_retries=max_retries,
                retry_delay=retry_delay,
                transport=transport,
            )
            retries_used = max(0, attempts - 1)
            in_tok, out_tok = _extract_token_counts(api_usage, wav_info['duration'], c['_est_in'])
            cue_cost = estimate_cost_usd(in_tok, out_tok, pricing)

            wav_cache, meta_cache = _cache_paths(eff_cache, c['cache_key'])
            write_atomic_bytes(wav_cache.parent, wav_cache.name, wav_bytes)
            write_atomic_text(meta_cache.parent, meta_cache.name, json.dumps({
                'schema': CACHE_SCHEMA,
                'cache_key': c['cache_key'],
                'model': c['model'],
                'voice': c['voice'],
                'wav_info': wav_info,
                'input_tokens': in_tok,
                'output_tokens': out_tok,
                'cost_usd': round(cue_cost, 6),
                'created_at': dt.datetime.now(dt.timezone.utc).isoformat(),
            }, ensure_ascii=False, indent=2))

            with lock:
                _copy_manual_or_export(D, c, wav_cache, c['cache_key'], manifest, 'api')
                run_stats['generated'] += 1
                run_stats['retries'] += retries_used
                run_stats['input_tokens'] += in_tok
                run_stats['output_tokens'] += out_tok
                run_stats['cost_usd'] = round(run_stats['cost_usd'] + cue_cost, 6)
                usage['totals']['retries'] += retries_used
                usage['totals']['input_tokens'] += in_tok
                usage['totals']['output_tokens'] += out_tok
                usage['totals']['estimated_cost_usd'] = round(usage['totals']['estimated_cost_usd'] + cue_cost, 6)
                write_atomic_text(voice_dir, 'tts_manifest.json', json.dumps(manifest, ensure_ascii=False, indent=2))
                write_atomic_text(voice_dir, 'usage.json', json.dumps({**usage, 'last_run': run_stats}, ensure_ascii=False, indent=2))
        except QuotaError as exc:
            with lock:
                run_stats['stopped_reason'] = 'quota_exceeded'
                run_stats['error'] = redact_secret(exc, secret)
                exit_code = 2
                stop_event.set()
        except (FatalAPIError, InvalidAudioError, ModelError) as exc:
            with lock:
                run_stats['stopped_reason'] = type(exc).__name__
                run_stats['error'] = redact_secret(exc, secret)
                exit_code = 1
                stop_event.set()
        except TransientAPIError as exc:
            with lock:
                run_stats['stopped_reason'] = 'transient_api_error'
                run_stats['error'] = redact_secret(exc, secret)
                exit_code = 1
                stop_event.set()

    if eff_conc == 1:
        for c in pending_api:
            _process_one(c)
            if stop_event.is_set():
                break
    else:
        with cf.ThreadPoolExecutor(max_workers=eff_conc) as pool:
            futs = [pool.submit(_process_one, c) for c in pending_api]
            for fut in cf.as_completed(futs):
                fut.result()

    if run_stats['stopped_reason'] in ('max_requests_reached', 'budget_exceeded'):
        exit_code = 3

    usage['last_run'] = run_stats
    usage['history'].append(run_stats)
    write_atomic_text(voice_dir, 'tts_manifest.json', json.dumps(manifest, ensure_ascii=False, indent=2))
    write_atomic_text(voice_dir, 'usage.json', json.dumps(usage, ensure_ascii=False, indent=2))

    timing = check_timeline(D, ep, series, shots, profiles, fps=fps, model_override=model_override)
    write_atomic_text(voice_dir, 'tts_timing_report.json', json.dumps(timing, ensure_ascii=False, indent=2))
    return {'run': run_stats, 'plan': plan_rows, 'timing': timing}, exit_code


def print_tts_summary(result: dict) -> None:
    run = result['run']
    print(
        f"TTS [{run['mode']}] model={run['model']} selected={run['selected_cues']} "
        f"cache={run['cache_hits']} manual={run['manual_kept']} pending={run['pending_api_calls']} "
        f"generated={run['generated']} est=${run['estimated_cost_usd']:.6f} actual=${run['cost_usd']:.6f}"
    )
    if run.get('blocked_api_cues'):
        print(f"[LOCK] {len(run['blocked_api_cues'])} cache misses cannot be sent for synthesis: {run['blocked_api_cues']}")
    if run.get('mode') == 'dry_run':
        for row in result.get('plan', []):
            extra = f" est=${row.get('est_usd', 0):.6f}" if row['action'] == 'generate' else ''
            print(f"  - {row['id']}: {row['action']} ({row.get('voice', '-')}{extra})")
    if run.get('stopped_reason'):
        print(f"[WARN] TTS_STOPPED ({run['stopped_reason']}): {run.get('error') or 'limit reached'}")
    timing = result.get('timing') or {}
    for w in timing.get('warnings', []):
        print(f"[WARN] {w['code']}: {w['message']}")
    if timing.get('warningCount', 0) == 0 and run.get('mode') == 'execute':
        print('TTS timing QC: clean (0 warnings)')
