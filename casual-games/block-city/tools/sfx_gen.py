#!/usr/bin/env python3
"""Original sound effects for Destroy Everything, synthesized from code (no samples, no licences).

  python3 tools/sfx_gen.py            # writes audio/sfx/*.wav
  python3 tools/sfx_gen.py --check    # measures the written files against the levels below

Every effect is built from layers a phone speaker can play (attack, body, tail), sits in a small shared
room so all of them sound like one place, and is set to a level measured the way a phone plays it
(EAR: loudest 60 ms between 250 Hz and 9 kHz). Frequent sounds have several takes, so nothing ticks like a
machine. Notes follow the music: A minor / C major in menus and fights, D minor for the bosses.
core/arcade_audio.gd plays the files. Needs numpy only.
"""
import sys
import wave
from pathlib import Path

import numpy as np

OUT = Path(__file__).resolve().parent.parent / "audio/sfx"
RATE = 32000
NOTE = {n: i for i, n in enumerate(["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"])}


def hz(name):
    return 440.0 * 2 ** ((NOTE[name[:-1]] + 12 * (int(name[-1]) + 1) - 69) / 12)


def time(seconds):
    return np.arange(int(seconds * RATE)) / RATE


def fall(t, speed, start=0.0):
    return np.where(t >= start, np.exp(-np.clip(t - start, 0, None) * speed), 0.0)


def phase(f, t):
    return np.cumsum(np.broadcast_to(f, t.shape)) / RATE


def sine(f, t):
    return np.sin(2 * np.pi * phase(f, t))


def saw(f, t, top=7000.0):
    # Band-limited: harmonics are added one by one and stop before they would alias.
    f = np.broadcast_to(f, t.shape)
    p = phase(f, t)
    out = np.zeros(len(t))
    for h in range(1, int(top / f.min()) + 1):
        out += np.sin(2 * np.pi * h * p) / h * np.clip((top - h * f) / 800.0, 0, 1)
    return out * 0.6


def noise(t, rng, centre, octaves):
    # Noise in a band around a centre that may move over time (short-time spectrum, overlap-add).
    size, hop = 512, 128
    total = len(t) + size * 2
    raw = rng.standard_normal(total)
    centre = np.broadcast_to(centre, t.shape)
    window = np.hanning(size)
    freqs = np.maximum(np.fft.rfftfreq(size, 1 / RATE), 20.0)
    out = np.zeros(total)
    for start in range(0, total - size, hop):
        c = centre[min(max(start - size // 2, 0), len(t) - 1)]
        out[start:start + size] += np.fft.irfft(np.fft.rfft(raw[start:start + size] * window) * np.exp(-0.5 * (np.log2(freqs / c) / (octaves / 2)) ** 2)) * window
    out = out[size:size + len(t)]
    return out / max(np.sqrt((out * out).mean()), 1e-9) * 0.35


def ring(t, partials, start=0.0):
    # Struck object: (frequency, strength, decay) per partial.
    s = np.clip(t - start, 0, None)
    return sum(a * np.sin(2 * np.pi * f * s) * np.exp(-s * d) for f, a, d in partials) * (t >= start)


def thump(t, high, low, bend, speed, start=0.0, hard=2.5):
    # Low hit; the drive adds overtones, so small speakers show it too.
    s = np.clip(t - start, 0, None)
    f = low + (high - low) * np.exp(-s * bend)
    return np.tanh(hard * np.sin(2 * np.pi * np.cumsum(np.where(t >= start, f, 0)) / RATE) * np.exp(-s * speed)) * (t >= start)


def grit(t, rng, ms, dense=1.0):
    # Random steps: turns smooth noise into crunch and crackle.
    step = max(1, int(ms * RATE / 1000))
    values = rng.random(len(t) // step + 2) * (rng.random(len(t) // step + 2) < dense)
    return np.repeat(values, step)[:len(t)]


def pluck(t, f, start, speed=9.0, bright=1.0):
    s = np.clip(t - start, 0, None)
    tone = sum(np.sin(2 * np.pi * f * h * s) * a * np.exp(-s * speed * (0.7 + 0.5 * h)) for h, a in ((1, 1.0), (2, 0.45 * bright), (3, 0.22 * bright), (5, 0.10 * bright)) if f * h < 12000)
    return tone * (t >= start) * np.clip(s / 0.002, 0, 1)


def brass(t, f, start, length, bright=1.0):
    s = np.clip(t - start, 0, None)
    env = np.clip(s / 0.03, 0, 1) * np.clip((length - s) / 0.09, 0, 1) * (t >= start)
    out = np.zeros(len(t))
    for detune in (0.997, 1.0, 1.004):
        for h in range(1, 12):
            if f * h < 9000:
                out += np.sin(2 * np.pi * f * detune * h * s + h) / h ** (1.5 - 0.35 * bright) * np.clip(s * 30 / h, 0, 1)
    return out * env * 0.25


def coin(t, f, start, speed=16.0):
    return ring(t, [(f, 0.8, speed), (f * 2.76, 0.4, speed * 1.5), (f * 5.4, 0.12, speed * 2.5)], start)


def sparkle(t, rng, first, last, count, low=2200.0, high=6000.0):
    return sum(ring(t, [(rng.uniform(low, high), 0.25, rng.uniform(16, 34))], rng.uniform(first, last)) for _ in range(count))


def room(x, seconds, mix, wide, rng):
    n = int(seconds * RATE)
    t = np.arange(n) / RATE
    sides = []
    for _ in range(2 if wide else 1):
        tail = np.convolve(rng.standard_normal(n), np.ones(4) / 4, "same") * np.exp(-t * 6.9 / seconds) * np.clip(t / 0.004, 0, 1)
        tail /= np.sqrt((tail * tail).sum())
        size = len(x) + n
        wet = np.fft.irfft(np.fft.rfft(x, size) * np.fft.rfft(tail, size), size)
        sides.append(np.pad(x, (0, n)) + wet * mix)
    return np.stack(sides, 1)


# ---- the effects: function(take, rng) -> signal -------------------------------------------------

def shot(t, rng, v, high, low, speed, crack):
    """A gun: hard crack, body, then the echo between the houses."""
    s = noise(t, rng, 3800 * v * np.exp(-t * 30) + 700, 2.6) * fall(t, speed) * 3.2
    s += noise(t, rng, 6200, 1.4) * fall(t, 260) * crack
    s += thump(t, high * v, low, 48, speed * 0.8, hard=4.5) * 0.9
    for at, a in ((0.085, 0.16), (0.17, 0.09)):
        s += noise(t, rng, 1100 * v, 1.8) * fall(t, 16, at) * a
    return np.tanh(s * 1.5)

def pistol(k, rng):
    return shot(time(0.42), rng, [1.0, 1.07][k], 360, 110, 30, 2.2)

def rifle(k, rng):
    return shot(time(0.36), rng, [1.0, 1.06, 0.95][k], 300, 85, 36, 2.8)

def shotgun(k, rng):
    t = time(0.75); v = [1.0, 0.93][k]
    pump = lambda at: noise(t, rng, 2400, 1.0) * fall(t, 60, at) * 0.5 + ring(t, [(1320, 0.12, 50), (2150, 0.08, 60)], at)
    return shot(t, rng, 0.8 * v, 230, 52, 14, 2.6) + pump(0.42) + pump(0.53)

def launcher(k, rng):
    t = time(0.9)
    return thump(t, 210, 48, 22, 12, hard=4) * 0.9 + noise(t, rng, 700 + 2400 * np.exp(-t * 5), 2.0) * np.clip(t / 0.03, 0, 1) * fall(t, 4.5) * 1.6

def step(k, rng):
    t = time(0.13); v = [1.0, 1.12, 0.9, 1.05][k]
    return noise(t, rng, 900 * v, 1.8) * fall(t, 60) * 1.2 + thump(t, 150 * v, 70, 40, 50) * 0.6 + noise(t, rng, 3400, 1.2) * fall(t, 90, 0.018) * 0.5

def magazine(k, rng):
    t = time(0.62)
    click = lambda at, a, f: a * (ring(t, [(f, 0.5, 55), (f * 1.62, 0.35, 65), (f * 2.4, 0.2, 80)], at) + noise(t, rng, f * 2, 1.4) * fall(t, 130, at) * 1.4)
    return click(0.0, 0.6, 900) + click(0.30, 1.0, 700) + click(0.46, 0.8, 1150)

def motor(k, rng):
    # Repeats every half second exactly: the scene loops the middle of it.
    t = time(1.6); n = int(0.5 * RATE)
    p = np.arange(n) / RATE
    beat = 0.55 + 0.45 * np.abs(np.sin(2 * np.pi * 28 * p))
    s = sum(np.sin(2 * np.pi * 56 * h * p + h * h) / h ** 0.8 for h in range(1, 16)) * 0.3 * beat
    hiss = np.fft.irfft(np.fft.rfft(rng.standard_normal(n)) * np.exp(-0.5 * (np.log2(np.maximum(np.fft.rfftfreq(n, 1 / RATE), 1) / 700) / 1.1) ** 2), n)
    s = np.tanh(s * 1.8 + hiss / np.abs(hiss).max() * 0.5 * beat)
    return np.tile(s, 4)[:len(t)]

def horn(k, rng):
    t = time(0.55)
    return (saw(349.2, t, 5000) + saw(440.0, t, 5000)) * np.clip(t / 0.012, 0, 1) * np.clip((0.5 - t) / 0.04, 0, 1)

def laser(k, rng):
    t = time(0.17); v = [1.0, 1.07, 0.94, 1.03][k]
    p = phase((2500 * np.exp(-t * 40) + 520) * v, t)
    pew = np.sin(2 * np.pi * p + 2.2 * np.exp(-t * 26) * np.sin(4.02 * np.pi * p)) * fall(t, 25)
    return pew * 0.8 + thump(t, 420 * v, 130, 30, 34) * 0.45 + noise(t, rng, 5200, 1.2) * fall(t, 190) * 0.8

def zap(k, rng):
    t = time(0.24); hum = saw(115 * (1 + 0.1 * k), t)
    arc = noise(t, rng, 3600 - 400 * k, 1.8) * grit(t, rng, 3.5, 0.6) * 2.2
    return (arc + hum * grit(t, rng, 6, 0.8) * 0.8 + sine(1500 + 900 * grit(t, rng, 7), t) * 0.25) * fall(t, 13)

def hit(k, rng):
    t = time(0.17); v = [1.0, 1.1, 0.92, 1.05][k]
    return (thump(t, 260 * v, 95, 45, 34) * 0.9 + noise(t, rng, 1900 * v, 1.6) * fall(t, 52) * 1.5
        + ring(t, [(880 * v, 0.3, 45), (1430 * v, 0.22, 55), (2210 * v, 0.14, 70)]) + noise(t, rng, 5000, 1) * fall(t, 230) * 0.9)

def crit(k, rng):
    t = time(0.42)
    return np.pad(hit(k, rng), (0, len(t) - len(time(0.17)))) + ring(t, [(1318.5, 0.5, 13), (1975.5, 0.4, 15), (2637, 0.3, 18), (3951, 0.18, 24)]) + noise(t, rng, 6500 * np.exp(-t * 6) + 900, 0.9) * fall(t, 15) * 0.6

def kill(k, rng):
    t = time(0.46); v = [1.0, 1.12, 0.9, 1.05][k]
    crunch = noise(t, rng, 3200 * v * np.exp(-t * 9) + 420, 1.9) * (0.35 + grit(t, rng, 5)) * fall(t, 13) * 1.9
    bits = sum(ring(t, [(rng.uniform(900, 3200), 0.16, rng.uniform(40, 70))], rng.uniform(0.05, 0.3)) for _ in range(9))
    return crunch + thump(t, 190 * v, 52, 20, 13, hard=3.5) * 0.8 + bits * fall(t, 3)

def turret(k, rng):
    t = time(0.26); v = [1.0, 1.08, 0.93][k]
    return thump(t, 330 * v, 74, 34, 21, hard=3.5) + noise(t, rng, 1100 * v, 2.2) * fall(t, 34) * 1.5 + ring(t, [(1240 * v, 0.18, 40), (1870 * v, 0.12, 50)], 0.045)

def metal(k, rng):
    t = time(0.42); v = [1.0, 1.13, 0.9][k]
    return ring(t, [(f * v, a, d) for f, a, d in ((412, 0.5, 11), (667, 0.42, 13), (1013, 0.36, 15), (1547, 0.28, 19), (2236, 0.2, 24), (3170, 0.13, 30))]) + noise(t, rng, 3000, 1.4) * fall(t, 110) * 1.2 + thump(t, 200, 100, 30, 30) * 0.4

def wood(k, rng):
    t = time(0.26); v = [1.0, 1.12, 0.9][k]
    knock = lambda at, a: a * (ring(t, [(196 * v, 0.7, 28), (318 * v, 0.6, 34), (505 * v, 0.45, 42), (830 * v, 0.3, 55)], at) + noise(t, rng, 1500 * v, 1.6) * fall(t, 75, at) * 1.3)
    return knock(0, 1.0) + knock(0.028 + 0.01 * k, 0.55) + knock(0.075, 0.25)

def crystal(k, rng):
    t = time(0.55)
    shards = sum(ring(t, [(rng.uniform(1700, 6200), rng.uniform(0.15, 0.4), rng.uniform(14, 36))], abs(rng.normal(0, 0.05))) for _ in range(16))
    return shards + noise(t, rng, 5600, 1.2) * fall(t, 32) * 1.3 + thump(t, 240, 120, 40, 45) * 0.35

def explosive(k, rng):
    t = time(0.95); v = [1.0, 1.1, 0.9][k]
    body = np.tanh(noise(t, rng, 1500 * v * np.exp(-t * 7) + 190, 2.4) * fall(t, 6.0) * 4.5)
    return (thump(t, 170 * v, 38, 11, 4.6, hard=4.0) * 0.8 + body * 0.95 + noise(t, rng, 4200, 1.6) * fall(t, 45) * 1.1
        + noise(t, rng, 2400, 1.8) * grit(t, rng, 4, 0.12) * fall(t, 3.5, 0.08) * 1.6)

def impact_big(k, rng):
    t = time(1.5)
    boom = np.pad(explosive(k, rng), (0, len(t) - len(time(0.95))))
    return boom * 1.1 + thump(t, 90, 30, 5, 2.8, 0.02, 5.0) * 0.8 + noise(t, rng, 700 * np.exp(-t * 2) + 140, 2) * fall(t, 3) * 1.2 + sum(ring(t, [(rng.uniform(500, 2200), 0.13, 30)], rng.uniform(0.2, 0.9)) for _ in range(14))

def thunder(k, rng):
    t = time(0.85)
    crack = sum(noise(t, rng, f, 1.9) * fall(t, s, at) * a for f, s, at, a in ((4200, 60, 0, 1.6), (2900, 40, 0.035, 1.2), (3600, 30, 0.08, 0.9)))
    return np.tanh(crack * 1.6) + np.tanh(noise(t, rng, 420, 2) * grit(t, rng, 18) * fall(t, 4.5) * 4) * 0.7 + thump(t, 120, 45, 12, 7) * 0.5

def blade(k, rng):
    t = time(0.22); x = t / t[-1]
    return noise(t, rng, (1100 + 4300 * x) * [1.0, 1.12, 0.9][k], 0.8) * np.sin(np.pi * x) ** 1.4 * 1.3 + ring(t, [(3520, 0.1, 18), (5274, 0.06, 22)], 0.07)

def pulse(k, rng):
    t = time(0.62); f = np.where(t < 0.1, 70 + 1700 * t, 40 + 200 * np.exp(-(t - 0.1) * 9))
    return np.tanh(2.6 * sine(f, t) * np.clip(t / 0.05, 0, 1) * fall(np.clip(t - 0.1, 0, None), 6)) * 0.8 + noise(t, rng, 320 + 2600 * np.clip(t / 0.3, 0, 1), 1.1) * np.clip(t / 0.09, 0, 1) * fall(np.clip(t - 0.09, 0, None), 8) * 1.4 + ring(t, [(880, 0.15, 7), (1318.5, 0.1, 9)], 0.08)

def dash(k, rng):
    t = time(0.32); x = t / t[-1]; v = [1.0, 1.1][k]
    return noise(t, rng, (700 + 3400 * np.sin(np.pi * x ** 0.6)) * v, 1.1) * np.clip(t / 0.02, 0, 1) * (1 - x) ** 1.3 * 1.6 + saw((190 - 100 * x) * v, t, 3000) * fall(t, 9) * 0.5

def frost(k, rng):
    t = time(0.6)
    return sparkle(t, rng, 0, 0.3, 16, 2400, 6800) * 1.5 + noise(t, rng, 7200 * np.exp(-t * 3) + 1400, 1.1) * fall(t, 7) * 1.1 + thump(t, 210, 85, 18, 14) * 0.4

def repair(k, rng):
    t = time(0.55)
    return pluck(t, hz("E5"), 0, 7, 0.6) * 0.7 + pluck(t, hz("A5"), 0.1, 6, 0.6) * 0.8 + sine(620 + 260 * t / 0.55 + 14 * np.sin(2 * np.pi * 28 * t), t) * 0.16 * np.sin(np.pi * t / t[-1])

def shield(k, rng):
    t = time(0.6); f = 220 * 2 ** (t / t[-1])
    p = phase(f, t)
    return np.sin(2 * np.pi * p + 2.5 * np.sin(2 * np.pi * 1.5 * p)) * np.clip(t / 0.04, 0, 1) * (1 - t / t[-1]) ** 0.8 * 0.6 + ring(t, [(hz("E6"), 0.25, 7), (hz("B6"), 0.15, 9)], 0.12) + noise(t, rng, 2400, 1) * fall(t, 10) * 0.5

def hurt(k, rng):
    t = time(0.34); v = [1.0, 1.1, 0.92][k]
    buzz = np.tanh(3 * (saw(147 * v, t, 4000) + saw(156 * v, t, 4000))) * fall(t, 13)
    return buzz * 0.6 + thump(t, 210 * v, 60, 24, 16, hard=4) + noise(t, rng, 2300, 1.6) * grit(t, rng, 6) * fall(t, 18) * 1.6 + ring(t, [(523, 0.2, 18), (740, 0.18, 20)])

def heartbeat(k, rng):
    t = time(0.55)
    return thump(t, 150, 72, 26, 17, 0, 4.5) + thump(t, 130, 62, 24, 15, 0.17, 4.5) * 0.75

def grid(k, rng):
    t = time(0.65); x = t / t[-1]; f = 110 + 165 * x
    return np.tanh(2 * (saw(f, t, 5000) + saw(f * 1.507, t, 5000) * 0.6)) * np.clip(t / 0.1, 0, 1) * np.clip((1 - x) * 4, 0, 1) * 0.5 + noise(t, rng, 4200, 1.4) * grit(t, rng, 5, 0.25) * 0.9 * (1 - x)

def steam(k, rng):
    t = time(0.75); x = t / t[-1]
    return noise(t, rng, 5200 - 2300 * x, 1.7) * np.sin(np.pi * x ** 0.6) * 1.3 + noise(t, rng, 700, 1.5) * fall(t, 9) * 0.6

def whistle(k, rng):
    t = time(0.3); x = t / t[-1]
    return sine(2300 - 1500 * x ** 1.3, t) * (0.25 + 0.75 * x) * 0.6 + noise(t, rng, 2600 - 1500 * x, 0.8) * x * 0.6

def eruption(k, rng):
    # Fire out of a vent: a low push, then a rushing column that falls back.
    t = time(0.95); x = t / t[-1]
    return thump(t, 170, 46, 14, 7, hard=4) * 0.9 + noise(t, rng, 700 + 1900 * np.exp(-x * 4), 1.9) * np.clip(t / 0.03, 0, 1) * (1 - x) ** 1.6 * 1.7 + noise(t, rng, 3300, 1.6) * grit(t, rng, 7, 0.3) * fall(t, 5) * 1.1

def signal(k, rng):
    # A short sign over the radio: click, two notes upwards.
    t = time(0.42)
    return noise(t, rng, 3000, 1.2) * fall(t, 90) * 0.5 + pluck(t, hz("E5"), 0.015, 13, 1.2) * 0.8 + pluck(t, hz("A5"), 0.105, 10, 1.2) * 0.9 + saw(hz("A5"), t, 3600) * np.clip((t - 0.105) / 0.01, 0, 1) * fall(t, 16, 0.105) * 0.14

# Fight moments
def combo(k, rng):
    t = time(0.75); roots = [("A3", "E4", "A4", "C5"), ("C4", "G4", "C5", "E5"), ("E4", "B4", "E5", "G5"), ("A4", "E5", "A5", "C6")][k]
    out = thump(t, 220, 60, 22, 13, hard=4) * 0.7 + noise(t, rng, 3800, 1.6) * fall(t, 22) * 0.7
    for i, name in enumerate(roots):
        out = out + brass(t, hz(name), 0.012 * i, 0.32 + 0.06 * k, 1.3) * 0.7 + pluck(t, hz(name) * 2, 0.012 * i, 6) * 0.22
    return out

def evolve(k, rng):
    t = time(1.5); rise = np.clip(t / 0.62, 0, 1); on = (t < 0.64) * np.clip((0.64 - t) / 0.02, 0, 1)
    out = (saw(110 * 2 ** (rise * 2), t, 5000) * 0.5 + noise(t, rng, 500 * 2 ** (rise * 3.4), 1) * 0.9) * rise ** 1.4 * on
    out = out + thump(t, 230, 48, 14, 6, 0.64, 4) * 0.8 + noise(t, rng, 4500, 2) * fall(t, 12, 0.64) * 0.9
    for name in ("A3", "E4", "A4", "C#5", "E5"):
        out = out + brass(t, hz(name), 0.64, 0.62, 1.2) * 0.62
    return out + sparkle(t, rng, 0.66, 1.1, 10) * 0.7

def wave_horn(k, rng):
    t = time(1.15); breath = noise(t, rng, 900, 1.6) * 0.12
    return sum(brass(t, hz(a), 0, 0.34, 0.9) + brass(t, hz(b), 0.32, 0.62, 1.2) * 1.15 for a, b in (("A2", "E3"), ("A3", "E4"))) + breath * np.sin(np.pi * t / t[-1]) + thump(t, 130, 55, 16, 9, 0, 3) * 0.6 + thump(t, 130, 55, 16, 8, 0.32, 3) * 0.7

def wave_clear(k, rng):
    t = time(0.95)
    return sum(pluck(t, hz(n), 0.075 * i, 6) * 0.7 + brass(t, hz(n), 0.075 * i, 0.5, 0.8) * 0.35 for i, n in enumerate(("G4", "C5", "E5", "G5"))) + sparkle(t, rng, 0.25, 0.5, 6) * 0.5

def boss_alarm(k, rng):
    t = time(1.6); out = np.zeros(len(t))
    for i in range(3):
        at = 0.46 * i
        horn = np.tanh(2.5 * (brass(t, hz("D4"), at, 0.21, 1.4) + brass(t, hz("D3"), at, 0.21, 1.4))) + np.tanh(2.5 * (brass(t, hz("A#3"), at + 0.22, 0.21, 1.4) + brass(t, hz("A#2"), at + 0.22, 0.21, 1.4)))
        out = out + horn * 0.7 + thump(t, 140, 42, 12, 6, at, 4) * 0.75
    return out + noise(t, rng, 260, 1.6) * np.sin(np.pi * t / t[-1]) * 0.35

def elite_alarm(k, rng):
    t = time(0.75)
    growl = np.tanh(3 * saw(82 + 34 * np.sin(np.pi * t / t[-1]), t, 3500) * (0.6 + 0.4 * np.sin(2 * np.pi * 27 * t))) * np.clip(t / 0.05, 0, 1) * np.clip((t[-1] - t) / 0.3, 0, 1)
    return growl * 0.6 + brass(t, hz("D4"), 0, 0.16, 1.4) + brass(t, hz("G#4"), 0.17, 0.3, 1.4) + thump(t, 160, 55, 18, 10) * 0.6

def elite_down(k, rng):
    t = time(1.05)
    return np.pad(explosive(0, rng), (0, len(t) - len(time(0.95)))) * 0.75 + sum(pluck(t, hz(n), 0.14 + 0.06 * i, 6) * 0.6 for i, n in enumerate(("A4", "E5", "A5", "C6"))) + sum(coin(t, f, 0.32 + 0.05 * i) * 0.3 for i, f in enumerate((1975, 2349, 2637)))

def boss_down(k, rng):
    t = time(2.7); out = np.zeros(len(t))
    for i, (at, gain) in enumerate(((0, 0.8), (0.17, 0.75), (0.36, 0.8), (0.62, 1.25))):
        part = explosive(i % 3, rng) * gain; start = int(at * RATE); out[start:start + len(part)] += part
    out += thump(t, 110, 27, 3.2, 1.9, 0.62, 5) * 0.8 + noise(t, rng, 900 * np.exp(-t) + 130, 2.2) * fall(t, 1.9, 0.62) * 1.3
    out += sum(ring(t, [(rng.uniform(420, 2600), 0.16, rng.uniform(14, 30))], rng.uniform(0.5, 1.7)) for _ in range(26))
    for name in ("D3", "A3", "D4", "F#4", "A4"):
        out += brass(t, hz(name), 1.02, 1.2, 1.1) * 0.6
    return out + sparkle(t, rng, 1.1, 2.0, 14) * 0.6

def victory(k, rng):
    t = time(2.7); out = np.zeros(len(t))
    for at, length, names in ((0, 0.15, ("G3", "C4", "E4", "G4")), (0.17, 0.15, ("G3", "C4", "E4", "G4")), (0.34, 0.3, ("A3", "C4", "F4", "A4")), (0.68, 0.28, ("B3", "D4", "G4", "B4")), (1.0, 1.35, ("C3", "G3", "C4", "E4", "G4", "C5", "E5"))):
        for name in names:
            out += brass(t, hz(name), at, length, 1.15) * 0.62 + pluck(t, hz(name) * 2, at, 5) * 0.16
        out += thump(t, 170, 58, 18, 9, at, 3) * 0.45
    return out + noise(t, rng, 6000, 1.3) * fall(t, 2.6, 1.0) * 0.5 + sparkle(t, rng, 1.05, 2.0, 18) * 0.7

def defeat(k, rng):
    t = time(2.1); out = np.zeros(len(t))
    for at, length, names in ((0, 0.34, ("A3", "C4", "E4")), (0.38, 0.34, ("F3", "A3", "C4")), (0.76, 1.0, ("D3", "F3", "A3"))):
        for name in names:
            out += brass(t, hz(name), at, length, 0.7) * 0.8
    x = np.clip((t - 0.7) / 1.3, 0, 1)
    return out + saw(170 * (1 - x) ** 1.5 + 38, t, 2500) * (t > 0.7) * (1 - x) * 0.35 + thump(t, 120, 40, 8, 4, 0.76, 4) * 0.6

def fight(k, rng):
    t = time(1.0)
    return sum(thump(t, 190, 62, 18, 11, at, 4) * a + noise(t, rng, 1300, 2) * fall(t, 40, at) * a for at, a in ((0, 0.7), (0.14, 0.7), (0.28, 1.0))) + sum(brass(t, hz(n), 0.28, 0.5, 1.4) * 0.7 for n in ("A2", "A3", "E4", "A4"))

# Tower defense
def build(k, rng):
    t = time(0.48); out = thump(t, 210, 62, 24, 16, hard=3.5) * 0.8 + noise(t, rng, 1000, 1.8) * fall(t, 40) * 1.2
    for at in (0.12, 0.19, 0.26):
        out = out + ring(t, [(1180, 0.3, 60), (2140, 0.24, 70), (3300, 0.14, 90)], at) + noise(t, rng, 4200, 1) * fall(t, 160, at) * 0.5
    return out + pluck(t, hz("E5"), 0.27, 10) * 0.3

def sell(k, rng):
    t = time(0.6)
    return sum(coin(t, f, 0.075 * i) * 0.6 for i, f in enumerate((2349, 1975, 1760, 1480))) + noise(t, rng, 900, 1.4) * fall(t, 26) * 0.6

def upgrade(k, rng):
    t = time(0.8); x = np.clip(t / 0.26, 0, 1); on = np.clip((0.28 - t) / 0.02, 0, 1)
    return (saw(165 * 2 ** (x * 1.6), t, 6000) * 0.6 + noise(t, rng, 700 * 2 ** (x * 2.4), 0.9) * 0.6) * on * (0.3 + 0.7 * x) + ring(t, [(980, 0.3, 40), (1660, 0.25, 50)], 0.27) + thump(t, 200, 70, 24, 16, 0.27, 3) * 0.6 + sum(pluck(t, hz(n), 0.28 + 0.03 * i, 7) * 0.55 for i, n in enumerate(("A4", "E5", "A5")))

def levelup(k, rng):
    t = time(1.15)
    return sum(pluck(t, hz(n), 0.055 * i, 5.5) * 0.6 for i, n in enumerate(("A4", "C5", "E5", "A5", "C6", "E6"))) + sum(brass(t, hz(n), 0.3, 0.6, 1.0) * 0.4 for n in ("A3", "E4", "A4", "C5")) + sparkle(t, rng, 0.3, 0.8, 12) * 0.7

# Menus
def click(k, rng):
    t = time(0.07)
    return ring(t, [(1180, 0.6, 85), (1990, 0.35, 120), (3100, 0.15, 170)]) + noise(t, rng, 3500, 1.5) * fall(t, 420) * 0.6

def tab(k, rng):
    t = time(0.12)
    return ring(t, [(980, 0.45, 80), (1650, 0.25, 110)]) + ring(t, [(1470, 0.55, 70), (2470, 0.28, 95)], 0.035)

def page_open(k, rng):
    t = time(0.26); x = t / t[-1]
    return noise(t, rng, 600 + 2600 * x, 1.1) * np.sin(np.pi * x) ** 1.3 * 0.9 + ring(t, [(1318, 0.3, 40), (1975, 0.2, 50)], 0.15)

def page_close(k, rng):
    t = time(0.22); x = t / t[-1]
    return noise(t, rng, 2600 - 1900 * x, 1.1) * np.sin(np.pi * x) ** 1.3 * 0.8 + ring(t, [(780, 0.35, 55), (1180, 0.2, 70)], 0.1)

def denied(k, rng):
    t = time(0.28)
    return sum(np.tanh(2 * saw(f, t, 2200)) * np.clip((t - at) / 0.004, 0, 1) * fall(t, 20, at) * 0.7 for f, at in ((196, 0), (147, 0.1)))

def pickup(k, rng):
    t = time(0.3); f = [hz("E5"), hz("G5"), hz("A5")][k]
    return pluck(t, f, 0, 14) * 0.7 + pluck(t, f * 1.4983, 0.055, 11) * 0.8

def reward(k, rng):
    t = time(0.7)
    return sum(pluck(t, hz(n), 0.06 * i, 7) * 0.7 for i, n in enumerate(("A4", "C5", "E5", "A5"))) + coin(t, 2637, 0.2, 12) * 0.35

def claim(k, rng):
    t = time(0.75)
    return sum(coin(t, f, at) * a for f, at, a in ((1568, 0, 0.6), (2093, 0.05, 0.65), (1760, 0.105, 0.45), (2349, 0.15, 0.5), (2637, 0.21, 0.7))) + pluck(t, hz("C6"), 0.21, 7) * 0.35 + thump(t, 240, 110, 30, 30) * 0.25

def chest(k, rng):
    t = time(1.45); out = ring(t, [(900, 0.4, 60), (1500, 0.3, 80)]) + saw(120 + 60 * np.sin(2 * np.pi * 9 * t), t, 1800) * grit(t, rng, 9) * (t > 0.06) * (t < 0.3) * 0.45
    out = out + thump(t, 230, 60, 20, 11, 0.32, 3.5) * 0.8 + noise(t, rng, 2200, 2) * fall(t, 16, 0.32) * 0.9
    out = out + sum(pluck(t, hz(n), 0.36 + 0.06 * i, 5) * 0.55 for i, n in enumerate(("C5", "E5", "G5", "C6", "E6", "G6")))
    return out + sparkle(t, rng, 0.4, 1.1, 18) * 0.9

def unlock(k, rng):
    t = time(1.35)
    return sum(brass(t, hz(n), at, d, 1.1) * 0.65 for n, at, d in (("G4", 0, 0.13), ("C5", 0.14, 0.13), ("E5", 0.28, 0.75), ("C5", 0.28, 0.75), ("G5", 0.28, 0.75), ("C4", 0.28, 0.75))) + sum(pluck(t, hz(n), 0.28 + 0.03 * i, 4) * 0.35 for i, n in enumerate(("G5", "C6", "E6"))) + sparkle(t, rng, 0.35, 0.9, 12) * 0.7

def purchase(k, rng):
    t = time(1.0); out = ring(t, [(740, 0.45, 55), (1310, 0.3, 65)]) + noise(t, rng, 2600, 1.4) * fall(t, 70) * 0.9 + thump(t, 220, 90, 26, 24) * 0.5
    return out + ring(t, [(2093, 0.6, 7), (2637, 0.5, 8), (4186, 0.3, 11), (5274, 0.15, 14)], 0.11) + sum(coin(t, rng.uniform(1700, 2900), 0.2 + 0.055 * i) * 0.28 for i in range(6))

def gift(k, rng):
    t = time(1.25); x = np.clip(t / 0.22, 0, 1)
    return noise(t, rng, 1500 + 3500 * x, 0.9) * np.sin(np.pi * x) * 0.7 + sum(pluck(t, hz(n), 0.17 + 0.085 * i, 4.5, 0.5) * 0.7 + ring(t, [(hz(n) * 4, 0.1, 12)], 0.17 + 0.085 * i) for i, n in enumerate(("C5", "E5", "G5", "C6", "E6")))

def voucher(k, rng):
    t = time(0.95); out = sum(ring(t, [(1300 + 130 * i, 0.3, 130), (2500 + 200 * i, 0.2, 160)], 0.022 * i) for i in range(9))
    return out + thump(t, 230, 90, 28, 26, 0.23, 3) * 0.7 + sum(pluck(t, hz(n), 0.24 + 0.05 * i, 6) * 0.6 for i, n in enumerate(("G5", "C6")))

def tier(k, rng):
    t = time(1.05)
    return sum(brass(t, hz(n), 0.1 * i, 0.16 if i < 3 else 0.5, 1.2) * 0.8 for i, n in enumerate(("C4", "G4", "C5", "E5"))) + sum(brass(t, hz(n), 0.3, 0.5, 1.0) * 0.45 for n in ("C4", "G4")) + thump(t, 180, 60, 20, 12, 0.3, 3) * 0.5 + sparkle(t, rng, 0.35, 0.7, 8) * 0.6

def equip(k, rng):
    t = time(0.6); x = np.clip(t / 0.17, 0, 1)
    return saw(300 + 260 * x, t, 4500) * np.sin(np.pi * x) * 0.35 + ring(t, [(620, 0.45, 32), (1040, 0.35, 38), (1730, 0.22, 48)], 0.17) + thump(t, 210, 80, 26, 20, 0.17, 3) * 0.6 + ring(t, [(hz("E6"), 0.2, 9), (hz("A6"), 0.14, 10)], 0.21)

def stage_clear(k, rng):
    t = time(1.2)
    return thump(t, 200, 60, 18, 10, hard=3) * 0.5 + sum(pluck(t, hz(n), 0.08 * i, 5) * 0.65 + brass(t, hz(n), 0.08 * i, 0.55, 0.9) * 0.3 for i, n in enumerate(("C5", "E5", "G5", "C6"))) + sparkle(t, rng, 0.3, 0.8, 10) * 0.6


# name: (function, takes, level EAR in dB, room seconds, room mix, stereo)
SOUNDS = {
    "pistol": (pistol, 2, -18, 0.6, 0.22, False), "rifle": (rifle, 3, -18.5, 0.6, 0.2, False), "shotgun": (shotgun, 2, -15.5, 0.8, 0.25, False),
    "launcher": (launcher, 1, -16, 0.7, 0.25, False), "step": (step, 4, -29, 0.1, 0.1, False), "magazine": (magazine, 1, -22, 0.2, 0.15, False),
    "motor": (motor, 1, -24, 0.1, 0.05, False), "horn": (horn, 1, -20, 0.7, 0.2, False),
    "laser": (laser, 4, -25, 0.10, 0.10, False), "zap": (zap, 3, -23, 0.12, 0.12, False), "hit": (hit, 4, -20, 0.10, 0.12, False),
    "crit": (crit, 2, -16.5, 0.20, 0.15, False), "kill": (kill, 4, -17, 0.20, 0.18, False), "turret": (turret, 3, -20, 0.18, 0.2, False),
    "metal": (metal, 3, -18, 0.20, 0.15, False), "wood": (wood, 3, -17, 0.12, 0.12, False), "crystal": (crystal, 3, -18, 0.25, 0.18, False),
    "explosive": (explosive, 3, -13.5, 0.45, 0.22, False), "impact_big": (impact_big, 2, -11, 0.7, 0.3, True), "thunder": (thunder, 2, -16, 0.6, 0.25, False),
    "blade": (blade, 3, -23, 0.12, 0.1, False), "pulse": (pulse, 1, -15, 0.35, 0.2, False), "dash": (dash, 2, -19, 0.15, 0.12, False),
    "frost": (frost, 2, -18, 0.5, 0.25, False), "repair": (repair, 1, -19, 0.3, 0.2, False), "shield": (shield, 1, -18, 0.4, 0.22, False),
    "hurt": (hurt, 3, -14.5, 0.12, 0.12, False), "heartbeat": (heartbeat, 1, -19, 0.12, 0.1, False), "grid": (grid, 1, -20, 0.2, 0.12, False),
    "steam": (steam, 1, -21, 0.3, 0.2, False), "whistle": (whistle, 1, -19, 0.2, 0.12, False), "eruption": (eruption, 1, -17.5, 0.5, 0.2, False), "signal": (signal, 1, -19, 0.25, 0.15, False),
    "combo": (combo, 4, -14.5, 0.45, 0.22, True), "evolve": (evolve, 1, -13, 0.7, 0.28, True), "wave": (wave_horn, 1, -14, 0.8, 0.3, True),
    "wave_clear": (wave_clear, 1, -16, 0.6, 0.25, True), "boss_alarm": (boss_alarm, 1, -12.5, 0.7, 0.25, True), "elite_alarm": (elite_alarm, 1, -15, 0.5, 0.25, True),
    "elite_down": (elite_down, 1, -12.5, 0.6, 0.25, True), "boss_down": (boss_down, 1, -10, 1.0, 0.3, True), "victory": (victory, 1, -12.5, 0.9, 0.28, True),
    "defeat": (defeat, 1, -15, 0.9, 0.3, True), "fight": (fight, 1, -13, 0.6, 0.28, True),
    "build": (build, 1, -17, 0.2, 0.15, False), "sell": (sell, 1, -18, 0.25, 0.15, False), "upgrade": (upgrade, 1, -16, 0.4, 0.22, True), "levelup": (levelup, 1, -15, 0.6, 0.25, True),
    "click": (click, 1, -23, 0.06, 0.05, False), "tab": (tab, 1, -23, 0.08, 0.06, False), "open": (page_open, 1, -24, 0.12, 0.1, False), "close": (page_close, 1, -25, 0.1, 0.08, False),
    "denied": (denied, 1, -20, 0.1, 0.08, False), "pickup": (pickup, 3, -19, 0.25, 0.18, False), "reward": (reward, 1, -16.5, 0.45, 0.22, True),
    "claim": (claim, 1, -16, 0.45, 0.2, True), "chest": (chest, 1, -14, 0.7, 0.25, True), "unlock": (unlock, 1, -14.5, 0.7, 0.25, True),
    "purchase": (purchase, 1, -15, 0.5, 0.2, True), "gift": (gift, 1, -16, 0.7, 0.25, True), "voucher": (voucher, 1, -16.5, 0.4, 0.2, True),
    "tier": (tier, 1, -15, 0.6, 0.25, True), "equip": (equip, 1, -17, 0.35, 0.2, True), "stage_clear": (stage_clear, 1, -15, 0.6, 0.25, True)}
TOP = 0.92  # highest sample; louder parts are rounded off, not cut


def ear(x):
    if x.ndim == 2:
        x = x.mean(1)
    size = len(x) + RATE // 4
    freqs = np.maximum(np.fft.rfftfreq(size, 1 / RATE), 1.0)
    y = np.fft.irfft(np.fft.rfft(x, size) / np.sqrt(1 + (250 / freqs) ** 4) / np.sqrt(1 + (freqs / 9000) ** 4), size)
    n = int(0.06 * RATE)
    total = np.cumsum(np.r_[0, y * y])
    return 10 * np.log10(max((total[n:] - total[:-n]).max() / n, 1e-12))


def files(name):
    takes = SOUNDS[name][1]
    return [f"{name}_{i + 1}" if takes > 1 else name for i in range(takes)]


def render(name, take):
    make, _, level, seconds, mix, wide = SOUNDS[name]
    rng = np.random.default_rng([sum(map(ord, name)), len(name), take])
    x = room(np.asarray(make(take, rng), float), seconds, mix, wide, rng)
    # Below 45 Hz nothing can be heard on a phone, it only eats headroom.
    size = len(x)
    freqs = np.maximum(np.fft.rfftfreq(size, 1 / RATE), 1.0)
    x = np.fft.irfft(np.fft.rfft(x, axis=0) / np.sqrt(1 + (45 / freqs) ** 4)[:, None], size, axis=0)
    for _ in range(6):
        x = x * 10 ** ((level - ear(x)) / 20)
        over = np.abs(x) > 0.6
        x = np.where(over, np.sign(x) * (0.6 + (TOP - 0.6) * np.tanh((np.abs(x) - 0.6) / (TOP - 0.6))), x)
    loud = np.nonzero(np.abs(x).max(1) > np.abs(x).max() * 0.006)[0][-1] + 1
    x = x[:loud]
    edge = min(len(x) // 4, int(0.02 * RATE))
    x[:32] *= np.linspace(0, 1, 32)[:, None]
    x[-edge:] *= np.linspace(1, 0, edge)[:, None]
    return x


def write(path, x):
    with wave.open(str(path), "wb") as out:
        out.setnchannels(x.shape[1])
        out.setsampwidth(2)
        out.setframerate(RATE)
        out.writeframes((np.clip(x, -1, 1) * 32767).astype("<i2").tobytes())


def read(path):
    with wave.open(str(path), "rb") as source:
        return np.frombuffer(source.readframes(source.getnframes()), "<i2").reshape(-1, source.getnchannels()) / 32767


def check():
    bad = 0
    expected = {f"{file}.wav" for name in SOUNDS for file in files(name)}
    found = {path.name for path in OUT.glob("*.wav")}
    if expected != found:
        bad += 1
        print("FAIL files differ:", sorted(expected ^ found))
    for name in SOUNDS:
        for file in files(name):
            if f"{file}.wav" not in found:
                continue
            x = read(OUT / f"{file}.wav")
            off = ear(x) - SOUNDS[name][2]
            peak = np.abs(x).max()
            first = np.nonzero(np.abs(x).max(1) > peak * 0.02)[0][0] / RATE
            ok = abs(off) < 1.0 and peak <= TOP + 0.01 and np.abs(x[0]).max() < 0.02 and np.abs(x[-1]).max() < 0.02 and first < 0.09 and abs(x.mean()) < 0.01
            bad += not ok
            print("%s %-14s %.2f s  EAR %6.1f dB (%+.1f)  peak %.2f  starts after %2.0f ms" % ("ok  " if ok else "FAIL", file, len(x) / RATE, ear(x), off, peak, first * 1000))
    print("Sound check: %d problems" % bad)
    return bad


if __name__ == "__main__":
    if "--check" in sys.argv:
        sys.exit(1 if check() else 0)
    OUT.mkdir(parents=True, exist_ok=True)
    for name in SOUNDS:
        for take, file in enumerate(files(name)):
            write(OUT / f"{file}.wav", render(name, take))
    sys.exit(1 if check() else 0)
