"""Sample-exact 48 kHz stereo audio mixer for P8 (2000 samples/frame at 24 fps, NEVER uses -shortest)."""
from __future__ import annotations

import math
import subprocess
import tempfile
import wave
from pathlib import Path
from typing import Any

import numpy as np

from .utils import resolve_path

SAMPLE_RATE = 48000


def _decode_to_f32_stereo(path: Path, sample_rate: int = SAMPLE_RATE) -> np.ndarray:
    """Decode any WAV/MP3/OGG/M4A file to float32 stereo [N, 2] at 48 kHz using FFmpeg."""
    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tf:
        tmp_wav = Path(tf.name)
    try:
        subprocess.run(
            [
                "ffmpeg",
                "-y",
                "-v",
                "error",
                "-i",
                str(path),
                "-ac",
                "2",
                "-ar",
                str(sample_rate),
                "-c:a",
                "pcm_s16le",
                str(tmp_wav),
            ],
            check=True,
        )
        with wave.open(str(tmp_wav), "rb") as wf:
            nframes = wf.getnframes()
            raw = wf.readframes(nframes)
        data = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
        return data.reshape(-1, 2)
    finally:
        if tmp_wav.exists():
            tmp_wav.unlink()


def _synth_cue(kind: str, duration_samples: int, params: dict[str, Any], sample_rate: int = SAMPLE_RATE) -> np.ndarray:
    """Deterministic procedural SFX / ambience / tone synth for offline testing & draft animatics."""
    t = np.arange(duration_samples, dtype=np.float32) / float(sample_rate)
    rng = np.random.default_rng(int(params.get("seed", 42)))

    if kind == "sine":
        freq = float(params.get("freq_hz", 440.0))
        sig = np.sin(2.0 * np.pi * freq * t)
    elif kind == "bts_chime":
        # Two-tone transit chime (soft, recognizable)
        f1 = float(params.get("freq1_hz", 660.0))
        f2 = float(params.get("freq2_hz", 880.0))
        half = duration_samples // 2
        sig = np.zeros(duration_samples, dtype=np.float32)
        t1 = t[:half]
        t2 = t[half:] - t[half] if half < duration_samples else np.array([], dtype=np.float32)
        sig[:half] = np.sin(2.0 * np.pi * f1 * t1) * np.exp(-3.5 * t1)
        if len(t2):
            sig[half:] = np.sin(2.0 * np.pi * f2 * t2) * np.exp(-2.8 * t2)
    elif kind == "alarm_beep":
        sig = np.sin(2.0 * np.pi * 1046.5 * t) * ((np.sin(2.0 * np.pi * 4.0 * t) > 0).astype(np.float32))
    elif kind == "impact":
        noise = rng.standard_normal(duration_samples).astype(np.float32)
        thump = np.sin(2.0 * np.pi * (95.0 * np.exp(-7.0 * t)) * t)
        sig = (0.65 * thump + 0.35 * noise) * np.exp(-8.5 * t)
    elif kind == "crowd_rumble":
        # Filtered low-mid transit/crowd bed
        noise = rng.standard_normal(duration_samples).astype(np.float32)
        kernel = np.ones(48, dtype=np.float32) / 48.0
        lp = np.convolve(noise, kernel, mode="same")
        hum = 0.25 * np.sin(2.0 * np.pi * 62.0 * t) + 0.15 * np.sin(2.0 * np.pi * 124.0 * t)
        sig = 0.6 * lp + hum
    elif kind == "tense_drone":
        sig = (
            0.45 * np.sin(2.0 * np.pi * 55.0 * t)
            + 0.30 * np.sin(2.0 * np.pi * 82.4 * t)
            + 0.15 * np.sin(2.0 * np.pi * 110.5 * t)
        ) * (0.7 + 0.3 * np.sin(2.0 * np.pi * 0.25 * t))
    elif kind == "phone_buzz":
        sig = np.sin(2.0 * np.pi * 185.0 * t) * ((np.sin(2.0 * np.pi * 3.0 * t) > 0.2).astype(np.float32))
    elif kind == "end_stinger":
        sig = (
            0.5 * np.sin(2.0 * np.pi * 65.4 * t)
            + 0.35 * np.sin(2.0 * np.pi * 98.0 * t)
            + 0.25 * np.sin(2.0 * np.pi * 130.8 * t)
        ) * np.exp(-1.4 * t)
    else:
        sig = np.zeros(duration_samples, dtype=np.float32)

    # Smooth 10ms fade in/out to avoid clicks
    fade = min(int(0.01 * sample_rate), duration_samples // 4)
    if fade > 0:
        ramp = np.linspace(0.0, 1.0, fade, dtype=np.float32)
        sig[:fade] *= ramp
        sig[-fade:] *= ramp[::-1]

    stereo = np.stack([sig, sig], axis=1)
    return stereo


def mix_master_audio(
    manifest: dict[str, Any],
    out_wav: Path,
    sample_rate: int = SAMPLE_RATE,
) -> dict[str, Any]:
    """Mix all stems sample-accurately to exact total_frames * (sample_rate / fps) samples/channel."""
    fps = int(manifest["fps"])
    total_frames = int(manifest["total_frames"])
    if sample_rate % fps != 0:
        raise ValueError(f"sample_rate {sample_rate} is not an exact multiple of fps {fps}")
    samples_per_frame = sample_rate // fps
    total_samples = total_frames * samples_per_frame
    base_dir = Path(manifest["_base_dir"])

    voice_bus = np.zeros((total_samples, 2), dtype=np.float32)
    bed_bus = np.zeros((total_samples, 2), dtype=np.float32)
    sfx_bus = np.zeros((total_samples, 2), dtype=np.float32)

    audio_cfg = manifest.get("audio", {})
    cues_report: list[dict[str, Any]] = []
    overruns: list[str] = []

    for idx, cue in enumerate(audio_cfg.get("cues", [])):
        cid = cue.get("id", f"cue_{idx:03d}")
        stem = cue.get("stem", "narration")
        gain_db = float(cue.get("gain_db", 0.0))
        gain = 10.0 ** (gain_db / 20.0)
        start_frame = int(cue.get("resolved_start_frame", cue.get("start_frame", 0)))
        start_sample = start_frame * samples_per_frame

        if cue.get("path"):
            ap = resolve_path(cue["path"], base_dir)
            if not ap.exists():
                raise FileNotFoundError(f"Audio cue {cid} file not found: {ap}")
            pcm = _decode_to_f32_stereo(ap, sample_rate)
        elif cue.get("synth"):
            dur_frames = int(cue.get("duration_frames", 24))
            pcm = _synth_cue(cue["synth"], dur_frames * samples_per_frame, cue.get("synth_params", {}), sample_rate)
        else:
            continue

        # Optional explicit max_frames trim ONLY if declared in cue
        if cue.get("max_frames") is not None:
            max_s = int(cue["max_frames"]) * samples_per_frame
            pcm = pcm[:max_s]

        cue_samples = len(pcm)
        end_sample = start_sample + cue_samples
        clipped = False
        if end_sample > total_samples:
            clipped = True
            overrun_ms = ((end_sample - total_samples) / sample_rate) * 1000.0
            overruns.append(
                f"{cid}: overruns episode end by {end_sample - total_samples} samples ({overrun_ms:.1f} ms)"
            )
            pcm = pcm[: max(0, total_samples - start_sample)]
            end_sample = start_sample + len(pcm)

        if len(pcm) > 0:
            scaled = pcm * gain
            if stem in {"narration", "dialogue"}:
                voice_bus[start_sample:end_sample] += scaled
            elif stem in {"ambience", "bgm"}:
                bed_bus[start_sample:end_sample] += scaled
            else:
                sfx_bus[start_sample:end_sample] += scaled

        cues_report.append(
            {
                "id": cid,
                "stem": stem,
                "start_frame": start_frame,
                "start_sample": start_sample,
                "samples": cue_samples,
                "duration_ms": round((cue_samples / sample_rate) * 1000.0, 2),
                "end_frame_exact": round(end_sample / samples_per_frame, 3),
                "overran_episode_end": clipped,
            }
        )

    # Voice-activity ducking on BGM/ambience bed (smooth envelope)
    duck_db = float(audio_cfg.get("bed_duck_db", -9.0))
    duck_gain = 10.0 ** (duck_db / 20.0)
    voice_env = np.max(np.abs(voice_bus), axis=1)
    # 100ms smoothing window
    win = max(1, int(0.10 * sample_rate))
    kernel = np.ones(win, dtype=np.float32) / float(win)
    smooth_env = np.convolve((voice_env > 0.012).astype(np.float32), kernel, mode="same")
    duck_curve = 1.0 - (1.0 - duck_gain) * np.clip(smooth_env * 2.0, 0.0, 1.0)
    bed_ducked = bed_bus * duck_curve[:, None]

    mix = voice_bus + sfx_bus + bed_ducked

    # Intentional fade-out audio tail matching fade ranges if requested
    if audio_cfg.get("fade_out_frames"):
        fo = min(total_samples, int(audio_cfg["fade_out_frames"]) * samples_per_frame)
        if fo > 0:
            mix[-fo:] *= np.linspace(1.0, 0.0, fo, dtype=np.float32)[:, None]

    # Soft limiter to avoid harsh digital clipping
    peak = float(np.max(np.abs(mix))) if len(mix) else 0.0
    if peak > 0.95:
        mix = np.tanh(mix / max(peak, 1e-6) * 1.15) * 0.95
        peak = float(np.max(np.abs(mix)))

    out_wav.parent.mkdir(parents=True, exist_ok=True)
    pcm_i16 = np.clip(mix * 32767.0, -32768.0, 32767.0).astype(np.int16)
    with wave.open(str(out_wav), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        wf.writeframes(pcm_i16.tobytes())

    rms = float(np.sqrt(np.mean(mix ** 2))) if len(mix) else 0.0
    return {
        "wav_path": str(out_wav),
        "sample_rate": sample_rate,
        "samples_per_frame": samples_per_frame,
        "total_frames": total_frames,
        "total_samples_per_channel": total_samples,
        "duration_seconds": total_samples / float(sample_rate),
        "peak_linear": round(peak, 5),
        "rms_dbfs": round(20.0 * math.log10(max(rms, 1e-9)), 2),
        "cue_count": len(cues_report),
        "overruns": overruns,
        "cues": cues_report,
    }
