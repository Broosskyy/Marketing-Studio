#!/usr/bin/env python3
"""Original music loops for Destroy Everything, synthesized from code (no samples, no licences).

  python3 tools/music_gen.py            # writes audio/music/{menu,battle,boss}.ogg

Every loop is a whole number of bars, so it repeats seamlessly. Needs numpy and ffmpeg (libvorbis).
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


def env(n, attack=0.005, release=0.08):
    t = np.arange(n) / RATE
    a = np.clip(t / attack, 0, 1)
    r = np.clip((t[-1] - t) / release, 0, 1) if n else t
    return a * r


def osc(kind, f, n, phase_noise=0.0):
    t = np.arange(n) / RATE
    ph = (f * t) % 1.0
    if kind == "saw":
        return 2 * ph - 1
    if kind == "square":
        return np.where(ph < 0.5, 1.0, -1.0)
    if kind == "tri":
        return 4 * np.abs(ph - 0.5) - 1
    return np.sin(2 * np.pi * f * t)


def lowpass(x, cutoff):
    # one-pole low-pass, vectorised over chunks is fine for our short notes
    a = np.exp(-2 * np.pi * cutoff / RATE)
    y = np.empty_like(x)
    acc = 0.0
    for i, v in enumerate(x):
        acc = (1 - a) * v + a * acc
        y[i] = acc
    return y


def kick(n):
    t = np.arange(n) / RATE
    f = 45 + 110 * np.exp(-t * 28)
    return np.sin(2 * np.pi * np.cumsum(f) / RATE) * np.exp(-t * 9)


def snare(n, rng):
    t = np.arange(n) / RATE
    return (rng.uniform(-1, 1, n) * 0.7 + np.sin(2 * np.pi * 190 * t) * 0.3) * np.exp(-t * 18)


def hat(n, rng):
    t = np.arange(n) / RATE
    noise = rng.uniform(-1, 1, n)
    noise = noise - np.concatenate([[0], noise[:-1]])  # crude high-pass
    return noise * np.exp(-t * 60) * 0.5


def render(bpm, bars, chords, style, seed):
    rng = np.random.default_rng(seed)
    beat = int(RATE * 60 / bpm)
    step = beat // 2  # eighth notes
    total = beat * 4 * bars
    mix = np.zeros(total)
    drums = np.zeros(total)
    for bar in range(bars):
        root, third, fifth = chords[bar % len(chords)]
        start = bar * beat * 4
        # pad: soft triad for the whole bar
        n = beat * 4
        pad = sum(osc("saw", hz(x) * d, n) for x in (root, third, fifth) for d in (0.997, 1.003))
        mix[start:start + n] += lowpass(pad, 900 if style != "menu" else 650) * env(n, 0.25, 0.3) * 0.045
        # bass on eighths (menu: quarters)
        bass_note = hz(root[:-1] + "2")
        for k in range(8 if style != "menu" else 4):
            s = start + k * (step if style != "menu" else beat)
            ln = step - 200 if style != "menu" else beat - 400
            octave = 2.0 if (style == "boss" and k % 4 == 3) else 1.0
            note = osc("saw", bass_note * octave, ln)
            mix[s:s + ln] += lowpass(note, 420) * env(ln, 0.003, 0.03) * 0.30
        # arpeggio lead
        arp = [root, third, fifth, third] if style != "boss" else [root, fifth, third, fifth]
        pattern = range(8) if style != "menu" else range(0, 8, 2)
        for k in pattern:
            name = arp[k % 4]
            f = hz(name[:-1] + str(int(name[-1]) + 1))
            ln = int(step * 0.8)
            s = start + k * step
            wavek = "square" if style == "battle" else "tri" if style == "menu" else "saw"
            note = osc(wavek, f, ln) * 0.6 + osc("sine", f * 2, ln) * 0.2
            mix[s:s + ln] += lowpass(note, 2600) * env(ln, 0.004, 0.06) * (0.07 if style != "menu" else 0.09)
        # drums
        if style != "menu":
            for b in range(4):
                s = start + b * beat
                drums[s:s + 6000] += kick(6000) * 0.9
                if style == "boss" and b % 2 == 1:
                    drums[s + step:s + step + 6000] += kick(6000) * 0.6
                if b in (1, 3):
                    drums[s:s + 5000] += snare(5000, rng) * 0.35
                for h in range(2):
                    hs = s + h * step
                    drums[hs:hs + 1500] += hat(1500, rng) * (0.22 if h else 0.12)
        else:
            for b in (0, 2):
                s = start + b * beat
                drums[s:s + 6000] += kick(6000) * 0.35
    out = mix + drums
    # gentle bus compression + normalise
    out = np.tanh(out * 1.4)
    out /= np.max(np.abs(out)) + 1e-9
    edge = int(RATE * 0.005)  # 5 ms ramps at the loop seam: no click when it wraps
    ramp = np.linspace(0, 1, edge)
    out[:edge] *= ramp
    out[-edge:] *= ramp[::-1]
    return out * 0.85


TRACKS = {
    # name: (bpm, bars, chord progression, style, seed)
    "menu": (96, 8, [("A3", "C4", "E4"), ("F3", "A3", "C4"), ("C4", "E4", "G4"), ("G3", "B3", "D4")], "menu", 11),
    "battle": (128, 16, [("A3", "C4", "E4"), ("A3", "C4", "E4"), ("F3", "A3", "C4"), ("G3", "B3", "D4"),
                         ("D3", "F3", "A3"), ("F3", "A3", "C4"), ("E3", "G#3", "B3"), ("E3", "G#3", "B3")], "battle", 23),
    "boss": (144, 16, [("D3", "F3", "A3"), ("D3", "F3", "A3"), ("A#3", "D4", "F4"), ("A3", "C#4", "E4")], "boss", 37),
}


def write_ogg(name, samples):
    OUT.mkdir(parents=True, exist_ok=True)
    pcm = (samples * 32767).astype("<i2")
    with tempfile.TemporaryDirectory() as tmp:
        wav = Path(tmp) / "t.wav"
        with wave.open(str(wav), "wb") as w:
            w.setnchannels(1)
            w.setsampwidth(2)
            w.setframerate(RATE)
            w.writeframes(pcm.tobytes())
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(wav), "-c:a", "libvorbis", "-q:a", "3",
                        str(OUT / f"{name}.ogg")], check=True)


def main():
    for name, (bpm, bars, chords, style, seed) in TRACKS.items():
        samples = render(bpm, bars, chords, style, seed)
        write_ogg(name, samples)
        print(f"{name}: {len(samples) / RATE:.1f}s, {bars} bars @ {bpm} bpm")


if __name__ == "__main__":
    main()
