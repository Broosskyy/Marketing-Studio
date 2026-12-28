"""Eigene Geraeusche als WAV, rein gerechnet: python3 tools/geraeusche.py godot/ton"""
import numpy as np, sys, wave
R = 22050; Z = np.random.default_rng(5); O = sys.argv[1] + '/'
def t(s): return np.arange(int(s * R)) / R
def band(x, lo, hi):  # Bandpass im Spektrum
    F = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / R); return np.fft.irfft(F * (f > lo) * (f < hi) , len(x))
def rausch(s, lo, hi): return band(Z.standard_normal(int(s * R)), lo, hi) / 0.35
def aus(n, x, g=.85): x = np.asarray(x); x = x / np.abs(x).max() * g; w = wave.open(O + n + '.wav', 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(R); w.writeframes((x * 32767).astype('<i2').tobytes()); w.close(); print(n, len(x) / R)
def ton(f, s): p = np.cumsum(np.broadcast_to(f, len(t(s)))) / R; return np.sin(2 * np.pi * p)
def schleife(x, k=.08):  # nahtlos
    n = int(k * R); b = np.linspace(0, 1, n); y = x[:-n].copy(); y[:n] = y[:n] * b + x[-n:] * (1 - b); return y
q = t(1.2); aus('rakete', rausch(1.2, 700, 5200) * np.exp(-q * 1.2) * np.minimum(1, q * 12) * .5 + ton(700 + 1500 * q, 1.2) * np.exp(-q * 2.5) * .22)
q = t(2.4); kn = rausch(2.4, 30, 900) * np.exp(-q * 3.6) + ton(62 * np.exp(-q * 1.6) + 28, 2.4) * np.exp(-q * 3) * 1.6; fun = np.zeros(len(q))
for _ in range(150): i = int((.25 + Z.random() ** .7 * 1.7) * R); n = 260; fun[i:i + n] += Z.standard_normal(n) * np.exp(-np.arange(n) / 46) * .30 * Z.random()
aus('boeller', kn + fun)
q = t(2.6); h = 0
for f in (420, 560, 700, 910): h = h + rausch(2.6, f * .8, f * 1.25) * (.6 + .4 * np.sin(2 * np.pi * (3 + f / 300) * q + f))
aus('jubel', (h + rausch(2.6, 1200, 3600) * .35) * np.minimum(1, q * 5) * np.exp(-np.maximum(0, q - 1.1) * 2.2), .7)
q = t(1.08); x = 0
for f, a in ((1180, 1), (1420, .7), (2360, .4), (2790, .25)): x = x + a * ton(f + 26 * np.sin(2 * np.pi * 27 * q) + 14 * band(Z.standard_normal(len(q)), 1, 30) * 3, 1.08)
aus('quietsch', schleife(x + rausch(1.08, 900, 4200) * .6), .6)
q = t(1.0); aus('kart', sum(a * np.sin(2 * np.pi * f * q) for f, a in ((120, .5), (240, .8), (480, .5), (960, .35), (1440, .22), (1920, .16))) * (1 + .12 * np.sin(2 * np.pi * 30 * q)) + schleife(rausch(1.08, 1500, 4000))[:len(q)] * .05, .6)
q = t(.16); aus('piep', np.sign(ton(1860, .16)) * .4 * np.minimum(1, (.16 - q) * 60) + ton(1860, .16) * np.minimum(1, (.16 - q) * 60), .5)
q = t(1.3); aus('glocke', sum(a * np.sin(2 * np.pi * f * q) * np.exp(-q * d) for f, a, d in ((1046, 1, 3), (2093 * 1.004, .5, 5), (3140, .3, 8))) + np.roll(sum(a * np.sin(2 * np.pi * f * q) * np.exp(-q * d) for f, a, d in ((784, 1, 3), (1568 * 1.004, .5, 5))), int(.22 * R)) * (q > .22), .6)
q = t(.5); aus('ampel', ton(520, .5) * np.minimum(1, (.5 - q) * 12), .5); q = t(1.0); aus('gruen', (ton(1040, 1.) + .4 * ton(2080, 1.)) * np.minimum(1, (1 - q) * 4), .55)
q = t(.7); aus('konfetti', rausch(.7, 300, 7000) * np.exp(-q * 16) + rausch(.7, 2500, 9000) * np.exp(-q * 4) * .16 + ton(90, .7) * np.exp(-q * 14), .75)
q = t(.5); aus('dose', rausch(.5, 3000, 9000) * np.exp(-q * 9) * .6 + rausch(.5, 800, 3000) * np.exp(-q * 70) * 2 + ton(2300, .5) * np.exp(-q * 60), .6)
q = t(.9); aus('reifen', rausch(.9, 60, 420) * np.exp(-q * 14) * 1.4 + ton(74, .9) * np.exp(-q * 12), .8)
q = t(2.0); aus('drohnen', schleife(sum(np.sin(2 * np.pi * f * t(2.08) + k) for k, f in enumerate((171, 183, 196, 342, 377, 401))) * .2 + rausch(2.08, 1200, 3500) * .12), .4)
# Wetter, Kraft und Entdeckungen
q = t(2.6); tr = np.zeros(len(q))
for _ in range(900): i = int(Z.random() * (len(q) - 400)); n = 130; tr[i:i + n] += Z.standard_normal(n) * np.exp(-np.arange(n) / 22) * Z.random() ** 3
aus('regen', schleife(rausch(2.6, 900, 8000) * .35 + tr * .5, .3), .5)
q = t(3.4); aus('donner', band(Z.standard_normal(len(q)), 24, 260) * np.exp(-q * 1.1) * (.55 + .45 * np.abs(ton(1.7 + .6 * q, 3.4))) + rausch(3.4, 300, 2400) * np.exp(-q * 7) * .35, .85)
q = t(1.3); aus('laden', (ton(90 + 520 * (q / 1.3) ** 2, 1.3) + .5 * ton(182 + 1060 * (q / 1.3) ** 2, 1.3) + rausch(1.3, 400, 5000) * .4) * (.25 + q / 1.3) * np.minimum(1, (1.3 - q) * 12), .75)
q = t(1.1); aus('strahl', (np.tanh(3 * ton(74 + 9 * np.sin(2 * np.pi * 19 * q), 1.1)) + .4 * ton(1180 + 260 * np.sin(2 * np.pi * 31 * q), 1.1) + rausch(1.1, 200, 3800) * .5) * np.minimum(1, q * 30) * np.minimum(1, (1.1 - q) * 5), .8)
q = t(1.6); aus('note', sum(a * np.sin(2 * np.pi * 440 * f * q) * np.exp(-q * d) for f, a, d in ((1, 1, 2.6), (2.76, .35, 5), (5.4, .16, 9), (.5, .3, 2))), .8)
x = np.zeros(int(1.7 * R))
for k, f in enumerate((523, 659, 784, 1047, 1319)): i = int(k * .13 * R); s = t(1.7 - k * .13)[:len(x) - i]; x[i:i + len(s)] += (np.sin(2 * np.pi * f * s) + .3 * np.sin(4 * np.pi * f * s)) * np.exp(-s * 3.4)
aus('fund', x, .75)
q = t(.55); aus('hack', np.sign(np.sin(2 * np.pi * np.cumsum(np.repeat(Z.integers(300, 2600, 22), 552)[:len(q)]) / R)) * np.minimum(1, (.55 - q) * 14) * .5, .45)
q = t(.6); aus('feder', ton(150 + 330 * q + 60 * np.sin(2 * np.pi * 17 * q) * np.exp(-q * 5), .6) * np.exp(-q * 4) * np.minimum(1, q * 90), .8)
