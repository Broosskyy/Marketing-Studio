#!/usr/bin/env python3
"""Original music loops for Destroy Everything, synthesized from code (no samples, no licences).

  python3 tools/music_gen.py            # writes audio/music/{menu,battle,boss}.ogg

Version 2: stereo, arranged sections (build, drop, break, roll back into the loop), a real lead
melody with echo, sidechain pumping on pad and bass, crashes, fills and risers.
Every loop is a whole number of bars and the echo/reverb tails are wrapped around to the start,
so it repeats seamlessly. Needs numpy and ffmpeg (libvorbis).
"""
import subprocess
import tempfile
import wave
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
RATE = 32000
OUT = ROOT / "audio/music"

NOTE = {n: i for i, n in enumerate(["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"])}


def hz(name: str) -> float:
    pitch, octave = name[:-1], int(name[-1])
    return 440.0 * 2 ** ((NOTE[pitch] + 12 * (octave + 1) - 69) / 12)


def shift(name: str, octaves: int) -> str:
    return name[:-1] + str(int(name[-1]) + octaves)


def env(n, attack=0.005, release=0.08):
    t = np.arange(n) / RATE
    a = np.clip(t / max(attack, 1e-4), 0, 1)
    r = np.clip((t[-1] - t) / max(release, 1e-4), 0, 1) if n else t
    return a * r


def osc(kind, f, n, vibrato=0.0):
    t = np.arange(n) / RATE
    if vibrato:
        f = f * (1 + vibrato * np.sin(2 * np.pi * 5.5 * t) * np.clip(t / 0.15, 0, 1))
        ph = np.cumsum(np.broadcast_to(f, t.shape)) / RATE % 1.0
    else:
        ph = (f * t) % 1.0
    if kind == "saw":
        return 2 * ph - 1
    if kind == "square":
        return np.where(ph < 0.5, 1.0, -1.0)
    if kind == "pulse":
        return np.where(ph < 0.25, 1.0, -1.0)
    if kind == "tri":
        return 4 * np.abs(ph - 0.5) - 1
    return np.sin(2 * np.pi * ph)


def fast_lowpass(x, width):
    # Moving-average low-pass (cheap, vectorised) for long signals.
    if width <= 1:
        return x
    kernel = np.ones(width) / width
    return np.convolve(x, kernel, mode="same")


def highpass(x, width=8):
    return x - fast_lowpass(x, width)


def kick(n, punch=1.0):
    t = np.arange(n) / RATE
    f = 42 + 140 * np.exp(-t * 30) * punch
    body = np.sin(2 * np.pi * np.cumsum(f) / RATE) * np.exp(-t * 8)
    click = np.exp(-t * 400) * 0.4
    return np.tanh((body + click) * 1.6) * np.clip(t / 0.0015, 0, 1)


def snare(n, rng, bright=1.0):
    t = np.arange(n) / RATE
    noise = highpass(rng.uniform(-1, 1, n), 3) * 0.8
    tone = np.sin(2 * np.pi * 185 * t) * 0.45 * np.exp(-t * 30)
    return (noise * np.exp(-t * 16) * bright + tone)


def clap(n, rng):
    t = np.arange(n) / RATE
    noise = highpass(rng.uniform(-1, 1, n), 4)
    bursts = sum(np.exp(-np.clip(t - d, 0, None) * 90) * (t >= d) for d in (0.0, 0.011, 0.022))
    return noise * (bursts * 0.5 + np.exp(-t * 14) * 0.6)


def hat(n, rng, open_=False):
    t = np.arange(n) / RATE
    noise = highpass(rng.uniform(-1, 1, n), 2)
    return noise * np.exp(-t * (14 if open_ else 70)) * 0.5


def crash(n, rng):
    t = np.arange(n) / RATE
    noise = highpass(rng.uniform(-1, 1, n), 2)
    return noise * np.exp(-t * 2.2) * 0.5


def tom(n, f):
    t = np.arange(n) / RATE
    fr = f * (1 + 0.6 * np.exp(-t * 20))
    return np.sin(2 * np.pi * np.cumsum(fr) / RATE) * np.exp(-t * 10)


def riser(n, rng):
    t = np.arange(n) / RATE
    k = t / t[-1]
    noise = highpass(rng.uniform(-1, 1, n), 3)
    f = 200 + 1800 * k ** 2
    tone = np.sin(2 * np.pi * np.cumsum(f) / RATE)
    return (noise * 0.35 + tone * 0.25) * k ** 2


def echo(x, delay_s, feedback, mix):
    # Feedback delay computed block by block (vectorised); tails wrap around later.
    d = int(delay_s * RATE)
    y = np.zeros(len(x) + d * 8)
    y[:len(x)] = x
    for start in range(d, len(y), d):
        end = min(start + d, len(y))
        y[start:end] += y[start - d:end - d] * feedback
    return (y - np.pad(x, (0, len(y) - len(x)))) * mix


def wrap(sig, total):
    # Fold everything past the loop end back to the start: seamless tails.
    out = sig[:total].copy()
    rest = sig[total:]
    while len(rest):
        m = min(len(rest), total)
        out[:m] += rest[:m]
        rest = rest[m:]
    return out


class Mix:
    def __init__(self, total):
        self.total = total
        self.l = np.zeros(total + RATE * 4)
        self.r = np.zeros(total + RATE * 4)

    def add(self, start, sig, gain=1.0, pan=0.0):
        start = int(start)
        end = min(start + len(sig), len(self.l))
        sig = sig[:end - start]
        left = gain * np.sqrt(0.5 * (1 - pan))
        right = gain * np.sqrt(0.5 * (1 + pan))
        self.l[start:end] += sig * left
        self.r[start:end] += sig * right


def pump_curve(total, beat, depth):
    # Sidechain: duck on every beat, recover quickly.
    t = (np.arange(total) % beat) / RATE
    return 1 - depth * np.exp(-t * 9)


def render(spec):
    bpm, bars, chords, style, seed, melody = (spec[k] for k in ("bpm", "bars", "chords", "style", "seed", "melody"))
    rng = np.random.default_rng(seed)
    beat = int(RATE * 60 / bpm)
    step = beat // 2
    six = beat // 4
    bar_len = beat * 4
    total = bar_len * bars
    music = Mix(total)   # pumped by sidechain
    drums = Mix(total)
    lead = Mix(total)
    sections = spec["sections"]  # per bar: "intro", "build", "drop", "break", "fill"

    for bar in range(bars):
        root, third, fifth = chords[bar % len(chords)]
        start = bar * bar_len
        section = sections[bar % len(sections)]
        full = section in ("drop", "fill")
        # Pad: detuned saws, left and right slightly different.
        pad_l = sum(osc("saw", hz(x) * 0.996, bar_len) for x in (root, third, fifth))
        pad_r = sum(osc("saw", hz(x) * 1.004, bar_len) for x in (root, third, fifth))
        cutoff = 14 if style == "menu" else (9 if full else 18)
        e = env(bar_len, 0.08, 0.12)
        pad_gain = 0.040 if style != "menu" else 0.050
        music.add(start, fast_lowpass(pad_l, cutoff) * e, pad_gain, -0.7)
        music.add(start, fast_lowpass(pad_r, cutoff) * e, pad_gain, 0.7)

        # Bass.
        bass = hz(shift(root, -1)) if int(root[-1]) >= 3 else hz(root)
        if style == "menu":
            hits = [(0, beat * 2), (2 * beat, beat), (3 * beat + step, step)]
        elif section == "break":
            hits = [(0, bar_len - 400)]
        else:
            hits = [(k * step, step - 300) for k in range(8)]
        for k, (off, ln) in enumerate(hits):
            octave = 2.0 if (style == "boss" and k % 4 == 3) else 1.0
            note = osc("saw", bass * octave, ln) + osc("square", bass * octave * 0.5, ln) * 0.5
            if style == "boss":
                note = np.tanh(note * 2.2)
            music.add(start + off, fast_lowpass(note, 10) * env(ln, 0.003, 0.03), 0.30 if style != "menu" else 0.26)

        # Arpeggio (quiet, wide), skipped in the break of battle/boss.
        if section != "break" or style == "menu":
            arp = [root, third, fifth, shift(root, 1)]
            pattern = range(16) if style != "menu" else range(0, 16, 2)
            for k in pattern:
                name = arp[(k * (3 if style == "boss" else 1)) % 4]
                f = hz(shift(name, 1))
                ln = int(six * 0.85) if style != "menu" else int(step * 0.9)
                kind = "pulse" if style == "battle" else "tri" if style == "menu" else "saw"
                note = osc(kind, f, ln) * env(ln, 0.002, 0.05)
                music.add(start + k * six, fast_lowpass(note, 3), 0.045 if style != "menu" else 0.06, 0.45 if k % 2 else -0.45)

        # Lead melody: one entry per bar in the melody list (note names or None per 8th).
        if section in melody.get("sections", ("drop",)):
            line = melody["bars"][bar % len(melody["bars"])]
            k = 0
            while k < len(line):
                name = line[k]
                if name is None:
                    k += 1
                    continue
                length = 1
                while k + length < len(line) and line[k + length] == "-":
                    length += 1
                ln = step * length - 200
                f = hz(name)
                kind = melody.get("wave", "square")
                note = osc(kind, f, ln, vibrato=0.006) * 0.7 + osc("saw", f * 1.005, ln) * 0.3
                note = fast_lowpass(note, 2) * env(ln, 0.01, 0.09)
                lead.add(start + k * step, note, melody.get("gain", 0.11))
                k += length

        # Drums.
        if style == "menu":
            for b in range(4):
                s = start + b * beat
                if b in (0, 2):
                    drums.add(s, kick(7000, 0.6), 0.45)
                if b in (1, 3):
                    drums.add(s, clap(6000, rng), 0.10, 0.1)
                drums.add(s + step, hat(1800, rng), 0.10, 0.4)
        elif section == "break":
            drums.add(start, kick(8000), 0.7)
            for b in range(4):
                drums.add(start + b * beat + step, hat(1800, rng), 0.12, 0.35)
        else:
            for b in range(4):
                s = start + b * beat
                drums.add(s, kick(7000), 0.95)
                if style == "boss" and b % 2 == 1:
                    drums.add(s + step + six, kick(6000, 0.8), 0.55)
                if section != "intro" and b in (1, 3):
                    drums.add(s, snare(6000, rng), 0.34, 0.05)
                    drums.add(s, clap(6000, rng), 0.18, -0.05)
                for h in range(4 if full else 2):
                    hs = s + h * (six if full else step)
                    open_ = full and h == 2
                    drums.add(hs, hat(4000 if open_ else 1500, rng, open_), (0.16 if h % 2 else 0.10) * (1.3 if open_ else 1), 0.35)
        if section == "fill" and style != "menu":
            # Snare roll + toms into the next bar, riser underneath.
            for k in range(8):
                drums.add(start + 2 * beat + k * six, snare(3000, rng, 0.8), 0.14 + 0.03 * k, -0.2 + 0.05 * k)
            for k, f in enumerate((180, 140, 110, 85)):
                drums.add(start + 3 * beat + k * six, tom(5000, f), 0.30, 0.5 - 0.33 * k)
            music.add(start, riser(bar_len, rng), 0.18)
        prev = sections[(bar - 1) % len(sections)]
        if style != "menu" and section == "drop" and prev != "drop":
            drums.add(start, crash(RATE * 2, rng), 0.22, 0.3)

    depth = 0.0 if style == "menu" else 0.55
    pump = pump_curve(total + RATE * 4, beat, depth)
    music.l *= pump
    music.r *= pump

    # Echo on the lead (dotted eighth, ping-pong) and a little room on everything.
    lead_l = lead.l + 0
    lead_r = lead.r + 0
    dl = echo(lead.l, (step * 1.5) / RATE, 0.38, 0.45)
    dr = echo(lead.r, (step * 3) / RATE, 0.30, 0.35)
    left = np.zeros(total + RATE * 12)
    right = np.zeros(total + RATE * 12)
    for arr, sig in ((left, music.l), (right, music.r), (left, drums.l), (right, drums.r), (left, lead_l), (right, lead_r)):
        arr[:len(sig)] += sig
    left[:len(dl)] += dl
    right[:len(dr)] += dr
    room_l = echo(fast_lowpass(left, 6), 0.031, 0.45, 0.10)
    room_r = echo(fast_lowpass(right, 6), 0.037, 0.45, 0.10)
    left[:len(room_l)] += room_l[:len(left)]
    right[:len(room_r)] += room_r[:len(right)]
    left = wrap(left, total)
    right = wrap(right, total)
    out = np.stack([left, right], axis=1)
    out = np.tanh(out * 1.3)
    out /= np.max(np.abs(out)) + 1e-9
    return out * 0.88


def bars_of(pattern, n):
    return [pattern[i % len(pattern)] for i in range(n)]


TRACKS = {
    "menu": {
        "bpm": 96, "bars": 16, "style": "menu", "seed": 11,
        "chords": [("A3", "C4", "E4"), ("F3", "A3", "C4"), ("C4", "E4", "G4"), ("G3", "B3", "D4")],
        "sections": ["intro"] * 4 + ["drop"] * 12,
        "melody": {"wave": "tri", "gain": 0.12, "sections": ("drop",), "bars": [
            ["E5", "-", None, "C5", "D5", "-", "E5", None],
            ["F5", "-", "E5", "-", "C5", "-", None, None],
            ["G5", "-", None, "E5", "D5", "-", "C5", None],
            ["D5", "-", "-", "-", "B4", "-", None, None],
        ]},
    },
    "battle": {
        "bpm": 128, "bars": 24, "style": "battle", "seed": 23,
        "chords": [("A3", "C4", "E4"), ("A3", "C4", "E4"), ("F3", "A3", "C4"), ("G3", "B3", "D4"),
                   ("D3", "F3", "A3"), ("F3", "A3", "C4"), ("E3", "G#3", "B3"), ("E3", "G#3", "B3")],
        "sections": ["build"] * 3 + ["fill"] + ["drop"] * 8 + ["break"] * 3 + ["fill"] + ["drop"] * 7 + ["fill"],
        "melody": {"wave": "square", "gain": 0.10, "sections": ("drop",), "bars": [
            ["A5", None, "A5", "C6", "-", "B5", "A5", "E5"],
            ["G5", "-", "A5", "-", None, "E5", "G5", "A5"],
            ["F5", None, "F5", "A5", "-", "G5", "F5", "C5"],
            ["D5", "-", "G5", "-", "B5", "-", "D6", None],
            ["D5", None, "F5", "A5", "-", "F5", "D5", None],
            ["C5", "-", "F5", "-", "A5", "-", "C6", None],
            ["B5", "-", "G#5", "-", "E5", "-", "B4", None],
            ["E5", "-", "-", "-", "G#5", "-", "B5", None],
        ]},
    },
    "boss": {
        "bpm": 144, "bars": 24, "style": "boss", "seed": 37,
        "chords": [("D3", "F3", "A3"), ("D3", "F3", "A3"), ("A#3", "D4", "F4"), ("A3", "C#4", "E4")],
        "sections": ["build"] * 3 + ["fill"] + ["drop"] * 8 + ["break"] * 2 + ["build", "fill"] + ["drop"] * 7 + ["fill"],
        "melody": {"wave": "saw", "gain": 0.10, "sections": ("drop",), "bars": [
            ["D5", "-", "F5", "-", "A5", "-", "G#5", "A5"],
            ["D6", "-", "C6", "-", "A5", "-", "F5", None],
            ["A#5", "-", "A5", "-", "F5", "-", "D5", "F5"],
            ["E5", "-", "-", "-", "C#5", "-", "E5", "A5"],
        ]},
    },
}


def write_ogg(name, samples):
    OUT.mkdir(parents=True, exist_ok=True)
    pcm = (samples * 32767).astype("<i2")
    with tempfile.TemporaryDirectory() as tmp:
        wav = Path(tmp) / "t.wav"
        with wave.open(str(wav), "wb") as w:
            w.setnchannels(2)
            w.setsampwidth(2)
            w.setframerate(RATE)
            w.writeframes(pcm.tobytes())
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(wav), "-c:a", "libvorbis", "-q:a", "2",
                        str(OUT / f"{name}.ogg")], check=True)


def main():
    for name, spec in TRACKS.items():
        samples = render(spec)
        write_ogg(name, samples)
        print(f"{name}: {len(samples) / RATE:.1f}s, {spec['bars']} bars @ {spec['bpm']} bpm, stereo")


if __name__ == "__main__":
    main()
