#!/usr/bin/env python3
"""
Procedural nostalgic lo-fi / music-box BGM + ambient bed synthesizer.
Uses Python standard library only (zero external dependencies, 100% free & offline).
"""

import argparse
import math
import random
import struct
import wave

SAMPLE_RATE = 44100

# Chord progressions in MIDI note numbers (warm 7th / 9th voicings)
MOOD_CHORDS = {
    "nostalgic": [
        [53, 57, 60, 64, 67],  # Fmaj9
        [52, 55, 59, 62, 67],  # Em7
        [50, 53, 57, 60, 64],  # Dm9
        [48, 52, 55, 59, 64],  # Cmaj7
    ],
    "cozy": [
        [55, 59, 62, 66, 69],  # Gmaj9
        [52, 55, 59, 62, 66],  # Em9
        [48, 52, 55, 59, 62],  # Cmaj9
        [50, 54, 57, 60, 64],  # D9
    ],
    "dreamy": [
        [57, 60, 64, 67, 71],  # Am9
        [53, 57, 60, 64, 69],  # Fmaj7
        [48, 52, 55, 59, 62],  # Cmaj9
        [55, 59, 62, 64, 67],  # G6
    ],
    "thai_pentatonic": [
        [50, 57, 62, 64, 69],  # D5 / pentatonic warm
        [55, 59, 62, 67, 71],  # G pentatonic
        [57, 62, 64, 69, 74],  # Asus4 pentatonic
        [50, 54, 57, 62, 66],  # Dmaj warm
    ],
}

MOOD_MELODY_SCALE = {
    "nostalgic": [72, 74, 76, 79, 81, 84, 86],
    "cozy": [71, 74, 76, 78, 79, 83, 86],
    "dreamy": [72, 76, 79, 81, 83, 84, 88],
    "thai_pentatonic": [69, 71, 74, 76, 78, 81, 83, 86],
}


def midi_to_hz(note: float) -> float:
    return 440.0 * (2.0 ** ((note - 69.0) / 12.0))


def synth_epiano_note(t_local: float, freq: float, dur: float) -> float:
    """Warm Rhodes-like electric piano / music-box hybrid tone."""
    if t_local < 0.0 or t_local > dur:
        return 0.0
    attack = min(1.0, t_local / 0.025)
    decay = math.exp(-t_local * 1.45)
    release = min(1.0, max(0.0, (dur - t_local) / 0.35))
    env = attack * decay * release
    # Fundamental + soft 2nd & bell-like 3rd harmonic
    w = 2.0 * math.pi * freq * t_local
    bell = math.exp(-t_local * 5.5) * 0.22 * math.sin(3.0 * w)
    return env * (0.72 * math.sin(w) + 0.20 * math.sin(2.0 * w) + bell)


def synth_pad_chord(t_local: float, freqs: list[float], dur: float) -> float:
    """Soft warm analog pad underneath chords."""
    if t_local < 0.0 or t_local > dur:
        return 0.0
    fade_in = min(1.0, t_local / 0.6)
    fade_out = min(1.0, max(0.0, (dur - t_local) / 0.7))
    env = fade_in * fade_out
    val = 0.0
    for idx, f in enumerate(freqs):
        detune = 1.0 + (0.0025 if idx % 2 == 0 else -0.0025)
        val += math.sin(2.0 * math.pi * f * detune * t_local)
    return env * (val / max(1, len(freqs)))


def generate_audio(duration: float, mood: str, ambience: str, seed: int) -> tuple[list[float], list[float]]:
    rng = random.Random(seed)
    total_samples = int(duration * SAMPLE_RATE)
    left = [0.0] * total_samples
    right = [0.0] * total_samples

    chords = MOOD_CHORDS[mood]
    scale = MOOD_MELODY_SCALE[mood]
    bar_dur = 4.0  # 60 BPM, 4 beats per bar

    # Pre-plan sparse nostalgic music-box melody events
    melody_events = []
    t_cur = 0.5
    while t_cur < duration - 1.0:
        note = rng.choice(scale)
        step = rng.choice([0.5, 0.75, 1.0, 1.25, 1.5])
        pan = rng.uniform(-0.35, 0.35)
        vel = rng.uniform(0.14, 0.24)
        melody_events.append((t_cur, midi_to_hz(note), 2.2, pan, vel))
        t_cur += step

    # Pre-plan chord arpeggio plucks + warm pad
    num_bars = int(math.ceil(duration / bar_dur))
    chord_notes = []
    for b in range(num_bars):
        bar_start = b * bar_dur
        chord = chords[b % len(chords)]
        for i, midi_n in enumerate(chord):
            onset = bar_start + i * 0.09
            pan = -0.25 + 0.12 * i
            chord_notes.append((onset, midi_to_hz(midi_n), bar_dur * 0.98, pan, 0.13))

    # Render chord plucks
    for onset, freq, dur, pan, vel in chord_notes:
        s0 = max(0, int(onset * SAMPLE_RATE))
        s1 = min(total_samples, int((onset + dur) * SAMPLE_RATE))
        gl = vel * (0.5 - 0.5 * pan)
        gr = vel * (0.5 + 0.5 * pan)
        for s in range(s0, s1):
            t_local = (s / SAMPLE_RATE) - onset
            v = synth_epiano_note(t_local, freq, dur)
            left[s] += v * gl
            right[s] += v * gr

    # Render melody notes
    for onset, freq, dur, pan, vel in melody_events:
        s0 = max(0, int(onset * SAMPLE_RATE))
        s1 = min(total_samples, int((onset + dur) * SAMPLE_RATE))
        gl = vel * (0.5 - 0.5 * pan)
        gr = vel * (0.5 + 0.5 * pan)
        for s in range(s0, s1):
            t_local = (s / SAMPLE_RATE) - onset
            v = synth_epiano_note(t_local, freq, dur)
            left[s] += v * gl
            right[s] += v * gr

    # Render warm low pad + optional ambient bed
    lp_l = 0.0
    lp_r = 0.0
    for s in range(total_samples):
        t = s / SAMPLE_RATE
        bar_idx = int(t // bar_dur) % len(chords)
        t_bar = t % bar_dur
        pad_freqs = [midi_to_hz(n) for n in chords[bar_idx][:3]]
        pad = 0.12 * synth_pad_chord(t_bar, pad_freqs, bar_dur)

        # Gentle stereo chorus breath
        wobble = 0.06 * math.sin(2.0 * math.pi * 0.18 * t)
        left[s] += pad * (1.0 + wobble)
        right[s] += pad * (1.0 - wobble)

        # Ambient texture
        if ambience != "none":
            n_l = rng.uniform(-1.0, 1.0)
            n_r = rng.uniform(-1.0, 1.0)
            if ambience == "rain":
                lp_l = 0.86 * lp_l + 0.14 * n_l
                lp_r = 0.86 * lp_r + 0.14 * n_r
                left[s] += 0.055 * lp_l
                right[s] += 0.055 * lp_r
            elif ambience == "water":
                lp_l = 0.94 * lp_l + 0.06 * n_l
                lp_r = 0.94 * lp_r + 0.06 * n_r
                swell = 0.65 + 0.35 * math.sin(2.0 * math.pi * 0.22 * t)
                left[s] += 0.075 * swell * lp_l
                right[s] += 0.075 * swell * lp_r
            elif ambience == "fire":
                lp_l = 0.96 * lp_l + 0.04 * n_l
                lp_r = 0.96 * lp_r + 0.04 * n_r
                crackle = (0.14 * n_l) if rng.random() < 0.0018 else 0.0
                left[s] += 0.065 * lp_l + crackle
                right[s] += 0.065 * lp_r + crackle * 0.8
            elif ambience == "night":
                lp_l = 0.97 * lp_l + 0.03 * n_l
                lp_r = 0.97 * lp_r + 0.03 * n_r
                wind = 0.5 + 0.5 * math.sin(2.0 * math.pi * 0.11 * t)
                left[s] += 0.06 * wind * lp_l
                right[s] += 0.06 * wind * lp_r

    # Soft master limiter + gentle fade-in/out
    peak = max(max(abs(x) for x in left), max(abs(x) for x in right), 1e-6)
    norm = 0.78 / peak
    fade_in_n = int(0.8 * SAMPLE_RATE)
    fade_out_n = int(1.4 * SAMPLE_RATE)
    for s in range(total_samples):
        env = 1.0
        if s < fade_in_n:
            env *= s / max(1, fade_in_n)
        if s > total_samples - fade_out_n:
            env *= max(0.0, (total_samples - s) / max(1, fade_out_n))
        left[s] = math.tanh(left[s] * norm * 1.15) * env
        right[s] = math.tanh(right[s] * norm * 1.15) * env

    return left, right


def write_wav(path: str, left: list[float], right: list[float]) -> None:
    with wave.open(path, "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SAMPLE_RATE)
        frames = bytearray()
        for l_val, r_val in zip(left, right):
            li = max(-32767, min(32767, int(l_val * 32767.0)))
            ri = max(-32767, min(32767, int(r_val * 32767.0)))
            frames += struct.pack("<hh", li, ri)
        wf.writeframes(frames)


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate cozy nostalgic lo-fi BGM WAV.")
    parser.add_argument("--output", required=True, help="Output WAV file path")
    parser.add_argument("--duration", type=float, default=20.0, help="Duration in seconds")
    parser.add_argument("--mood", choices=list(MOOD_CHORDS.keys()), default="nostalgic")
    parser.add_argument("--ambience", choices=["water", "fire", "rain", "night", "none"], default="none")
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()

    left, right = generate_audio(args.duration, args.mood, args.ambience, args.seed)
    write_wav(args.output, left, right)
    print(f"Generated {args.output} ({args.duration:.1f}s, mood={args.mood}, ambience={args.ambience})")


if __name__ == "__main__":
    main()
