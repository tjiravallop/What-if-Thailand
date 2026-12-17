import json
import math
import pathlib
import subprocess
import sys
import wave
import numpy as np

FPS = 30
SR = 24000


def get_duration(wav_path: pathlib.Path) -> float:
    return float(
        subprocess.check_output(
            ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(wav_path)]
        )
    )


def get_cuts(d: pathlib.Path, dur: float, acts: list[str]) -> list[float]:
    n = len(acts)
    proof_path = d / "proof.json"
    if proof_path.exists():
        proof = json.loads(proof_path.read_text(encoding="utf-8"))
        starts = proof.get("starts")
        if isinstance(starts, list) and len(starts) == n:
            ts = [float(x) for x in starts]
            ts[0] = 0.0
            if all(ts[k] < ts[k + 1] - 1.2 for k in range(n - 1)) and ts[-1] < dur - 1.5:
                return ts + [round(dur, 3)]
    lens = [len(a) for a in acts]
    tot = sum(lens)
    acc = 0
    ts = [0.0]
    for L in lens[:-1]:
        acc += L
        ts.append(round(dur * acc / tot, 2))
    return ts + [round(dur, 3)]


def extract_smooth_envelope(wav_path: pathlib.Path, dur: float) -> list[float]:
    with wave.open(str(wav_path), "rb") as w:
        sr = w.getframerate()
        nch = w.getnchannels()
        raw = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32)
        if nch > 1:
            raw = raw.reshape(-1, nch).mean(axis=1)
    raw /= 32768.0
    total_frames = math.ceil(dur * FPS)
    spf = max(1, int(sr / FPS))
    vals = np.zeros(total_frames, dtype=np.float32)
    for k in range(total_frames):
        seg = raw[k * spf : (k + 1) * spf]
        rms = float(np.sqrt(np.mean(seg * seg))) if len(seg) else 0.0
        vals[k] = min(1.0, max(0.0, (rms - 0.012) / 0.105))
    kernel = np.array([0.1, 0.2, 0.4, 0.2, 0.1], dtype=np.float32)
    smooth = np.convolve(vals, kernel, mode="same")
    return [round(float(x), 3) for x in smooth]


def make_investigative_bgm_and_sfx(ep_id: int, dur: float, cuts: list[float], scenes: list[dict], out_wav: pathlib.Path) -> None:
    """Subtle investigative documentary underscore (muted marimba pulse + warm bass pad) + crisp paper-turn SFX."""
    rng = np.random.default_rng(2026 + ep_id * 37)
    n_tot = int(math.ceil(dur * SR)) + SR // 4
    v = np.zeros(n_tot, dtype=np.float64)

    # Minor / Dorian documentary progressions (curious, analytical, modern journalism mood)
    progs = [
        [(146.83, 220.00, 261.63, 329.63), (116.54, 174.61, 220.00, 293.66), (130.81, 196.00, 246.94, 329.63), (110.00, 164.81, 220.00, 261.63)],  # Dm9 - Bbmaj7 - Cmaj7 - Am7
        [(130.81, 196.00, 233.08, 293.66), (103.83, 155.56, 196.00, 261.63), (116.54, 174.61, 220.00, 293.66), (98.00, 146.83, 196.00, 233.08)],    # Cm9 - Abmaj7 - Bbmaj7 - Gm7
    ]
    prog = progs[(ep_id - 1) % len(progs)]

    def muted_pluck(t: float, freq: float, length: float, amp: float):
        k = int(t * SR)
        n = int(length * SR)
        if k >= len(v) or n <= 0:
            return
        n = min(n, len(v) - k)
        x = np.arange(n, dtype=np.float64) / SR
        att = 1.0 - np.exp(-x / 0.012)
        dec = np.exp(-5.2 * x / max(0.18, length))
        sig = np.sin(2.0 * math.pi * freq * x) + 0.14 * np.sin(4.0 * math.pi * freq * x) * np.exp(-12.0 * x)
        v[k : k + n] += amp * att * dec * sig

    def warm_bass_pad(t: float, root_f: float, chord_fs: tuple, length: float, amp: float):
        k = int(t * SR)
        n = int(length * SR)
        if k >= len(v) or n <= 0:
            return
        n = min(n, len(v) - k)
        x = np.arange(n, dtype=np.float64) / SR
        env = np.sin(math.pi * x / max(0.3, length)) ** 1.2
        s = 0.55 * np.sin(2.0 * math.pi * (root_f * 0.5) * x)
        for f in chord_fs[1:]:
            s += 0.15 * np.sin(2.0 * math.pi * f * x)
        v[k : k + n] += amp * env * s

    def paper_swish(t: float, amp: float = 0.085, duration: float = 0.22):
        k = int(t * SR)
        n = int(duration * SR)
        if k < 0 or k >= len(v) or n <= 0:
            return
        n = min(n, len(v) - k)
        noise = rng.standard_normal(n)
        # Band-limit noise with a quick moving average difference for realistic crisp paper rustle
        ma1 = np.convolve(noise, np.ones(6) / 6.0, mode="same")
        ma2 = np.convolve(noise, np.ones(28) / 28.0, mode="same")
        band = ma1 - ma2
        x = np.linspace(0.0, 1.0, n)
        env = (x ** 0.7) * ((1.0 - x) ** 2.2) * 5.0
        v[k : k + n] += amp * env * band

    def soft_pop(t: float, freq: float = 520.0, amp: float = 0.055):
        k = int(t * SR)
        n = int(0.09 * SR)
        if k < 0 or k >= len(v) or n <= 0:
            return
        n = min(n, len(v) - k)
        x = np.arange(n, dtype=np.float64) / SR
        f_sweep = freq * np.exp(-8.0 * x)
        phase = 2.0 * math.pi * np.cumsum(f_sweep) / SR
        env = np.exp(-32.0 * x)
        v[k : k + n] += amp * env * np.sin(phase)

    # 92 BPM investigative pulse (1 beat = 0.652s, 1 bar = 2.608s)
    beat = 60.0 / 92.0
    bar = beat * 4.0
    idx = 0
    t = 0.0
    while t < dur - 0.3:
        ch = prog[idx % 4]
        warm_bass_pad(t, ch[0], ch, min(bar + 0.5, dur - t), 0.072)
        # Subtle syncopated marimba / Rhodes documentary pattern
        pattern = [
            (0.0, ch[1], 0.036),
            (0.5, ch[2], 0.024),
            (1.0, ch[3], 0.030),
            (1.5, ch[2], 0.022),
            (2.0, ch[1], 0.032),
            (2.5, ch[3], 0.025),
            (3.0, ch[2], 0.028),
            (3.5, ch[0] * 2.0, 0.022),
        ]
        for b_off, freq, amp in pattern:
            nt = t + b_off * beat
            if nt < dur - 0.25:
                muted_pluck(nt, freq, 0.55, amp)
        t += bar
        idx += 1

    # Sync tactile paper-swish SFX to scene cuts and sticky-note chapter reveals
    for i, ct in enumerate(cuts[:-1]):
        if i > 0:
            sc_type = scenes[i].get("type", "")
            paper_swish(max(0.0, ct - 0.04), amp=0.10 if sc_type == "chapter_sticky" else 0.075)
            if sc_type in ("big_number", "chapter_sticky", "bar_compare"):
                soft_pop(ct + 0.12, freq=480.0 if sc_type == "chapter_sticky" else 620.0, amp=0.05)

    fi = min(len(v), int(0.4 * SR))
    fo = min(len(v), int(1.0 * SR))
    v[:fi] *= np.linspace(0.0, 1.0, fi)
    v[-fo:] *= np.linspace(1.0, 0.0, fo)
    v = np.clip(v, -0.9, 0.9)
    with wave.open(str(out_wav), "wb") as w:
        w.setparams((1, 2, SR, 0, "NONE", ""))
        w.writeframes((v * 32767.0).astype("<i2").tobytes())


def main(ep_id: int) -> None:
    eps = {e["id"]: e for e in json.loads(pathlib.Path("episodes.json").read_text(encoding="utf-8"))}
    ep = eps[ep_id]
    d = pathlib.Path(f"{ep_id:02d}")
    voice = d / "voice.wav"
    dur = get_duration(voice)
    acts = [s["spoken"] for s in ep["scenes"]]
    cuts = get_cuts(d, dur, acts)
    env = extract_smooth_envelope(voice, dur)
    make_investigative_bgm_and_sfx(ep_id, dur, cuts, ep["scenes"], d / "bg.wav")

    plan = {
        **ep,
        "duration": round(dur, 3),
        "fps": FPS,
        "cuts": cuts,
        "env": env,
    }
    (d / "plan.json").write_text(json.dumps(plan, ensure_ascii=False), encoding="utf-8")
    print(f"PLAN {ep_id:02d} ({ep['slug']}) dur={dur:.2f}s cuts={[round(x, 1) for x in cuts[:-1]]}", flush=True)


if __name__ == "__main__":
    targets = [int(x) for x in sys.argv[1:]] if len(sys.argv) > 1 else [1]
    for idx in targets:
        main(idx)
