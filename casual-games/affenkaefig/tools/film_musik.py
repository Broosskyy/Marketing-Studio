# Musik und Geraeusche fuer Teaser und Trailer, komplett berechnet: python3 tools/film_musik.py trailer|teaser|hangar <ziel.wav>; hangar ist die Schleife fuer die Halle im Spiel (64 Schlaege)
import sys, wave, numpy as np
from pathlib import Path
from scipy.signal import butter, sosfilt, fftconvolve
R = 44100; BPM = 132; B = 60 / BPM; rng = np.random.default_rng(5); T = Path(__file__).resolve().parent.parent / 'godot/ton'
art, ziel = sys.argv[1:3]; ENDE = {'trailer': 152, 'teaser': 48, 'hangar': 72}[art]; N = int((ENDE * B + .6) * R)
spur = {k: np.zeros((N, 2)) for k in ('kick', 'bass', 'synth', 'drum', 'fx')}
def an(k, s, beat, g=1.0, pan=0.0):
    a = int(beat * B * R)
    if a >= N: return
    if a < 0: s = s[-a:]; a = 0
    s = s[:N - a]; s = s[:, None] * [np.sqrt((1 - pan) / 2) * 1.414, np.sqrt((1 + pan) / 2) * 1.414] if s.ndim == 1 else s
    spur[k][a:a + len(s)] += s * g
z = lambda beats: np.arange(int(beats * B * R)) / R
f = lambda n: 43.6535 * 2 ** (n / 12)  # Halbtoene ueber F1
def filt(s, fr, art='low', o=2): return sosfilt(butter(o, np.clip(np.array(fr) / (R / 2), 1e-4, .98), art, output='sos'), s, axis=0)
def saw(fr, t, n=7, breit=.012): return sum(((t * fr * (1 + breit * (i / (n - 1) - .5) * 2) + rng.random()) % 1) * 2 - 1 for i in range(n)) / n ** .6
def lauf(s, f0, f1, res=.0):  # Filterfahrt in kurzen Stuecken mit Ueberblendung
    H = 1024; o = np.zeros(len(s) + H * 2); w = np.hanning(H * 2)
    for i in range(0, len(s), H):
        u = i / len(s); fr = f0 * (f1 / f0) ** u; p = s[max(0, i - 512):i + 2 * H]; q = filt(p, fr) + (res * filt(p, [fr * .85, min(20000, fr * 1.15)], 'band') if res else 0); q = q[min(i, 512):][:2 * H]; o[i:i + len(q)] += q * w[:len(q)]
    return o[:len(s)]
def kick(g=1.0): t = z(.95); p = 2 * np.pi * (47 * t + 170 / 34 * (1 - np.exp(-34 * t))); return np.tanh(np.sin(p) * np.exp(-t * 7.5) * 2.4 * g) + rng.standard_normal(len(t)) * np.exp(-t * 480) * .35
K = kick(); t = z(.9); klapp = filt(rng.standard_normal(len(t)), [900, 7000], 'band') * (np.exp(-t * 19) + .7 * np.exp(-((t - .012) * 300) ** 2) + .7 * np.exp(-((t - .024) * 300) ** 2)); t = z(.25); hut = filt(rng.standard_normal(len(t)), 8000, 'high') * np.exp(-t * 60); t = z(.5); offen = filt(rng.standard_normal(len(t)), 7000, 'high') * np.exp(-t * 14)
def stoss(l=6): t = z(l); p = 2 * np.pi * (30 * t + 55 / 5 * (1 - np.exp(-5 * t))); return np.tanh(np.sin(p) * np.exp(-t * 1.5) * 2) + filt(rng.standard_normal(len(t)), 1400) * np.exp(-t * 3.2) * 1.1
def anstieg(l): t = z(l); u = t / t[-1]; r = lauf(rng.standard_normal(len(t)), 300, 11000) * u ** 1.8; return r * .5 + saw(1, np.cumsum(f(12) * 4 ** u) / R, 5) * u ** 2 * .22
def rueck(l): t = z(l); return (filt(rng.standard_normal(len(t)), 5000) * np.exp(-t * 4.5))[::-1] * .8
def flaeche(b, l, toene, f0, f1, g):
    t = z(l); h = np.minimum(1, np.minimum(t / .5, (t[-1] - t) / .25))
    for p in (-.6, .6): an('synth', lauf(sum(saw(f(n) * 2, t, 7, .009) for n in toene), f0, f1) * h, b, g, p)
def acid(b, l, g, f0, f1):
    M = [0, 0, 12, 0, 3, 0, 15, 12, 0, 0, 10, 0, 7, 12, 3, 1]
    for i in range(int(l * 4)):
        n = M[i % 16]; t = z(.24); u = i / (l * 4); an('synth', np.tanh(lauf(((t * f(n) * 4) % 1) * 2 - 1, f0 * (f1 / f0) ** u * (1.9 if i % 4 == 2 else 1), 260, 2.6) * 1.8) * np.minimum(1, (t[-1] - t) / .02), b + i / 4, g * (1.2 if i % 4 == 2 else .9), .25 * np.sin(i))
MEL = [(0, 12), (.75, 12), (1.5, 15), (2.25, 12), (3, 10), (3.5, 8), (4, 7), (4.75, 7), (5.5, 10), (6.25, 7), (7, 5), (7.5, 3)]
def melodie(b, l, g):
    for r in range(int(l // 8) + 1):
        for o, n in MEL:
            if r * 8 + o < l: t = z(.62); s = filt(saw(f(n) * 8, t, 7, .011) + .5 * saw(f(n) * 4, t, 5, .008), 5200) * np.exp(-t * 4.2) * np.minimum(1, t / .004); an('synth', s, b + r * 8 + o, g, -.2); an('synth', s, b + r * 8 + o + .75, g * .3, .7)
def treib(b, l, hoch=1.0, ohne=()):
    for i in range(int(l)):
        c = b + i
        if i not in ohne: an('kick', K, c, .95)
        for j, g in ((.25, .55), (.5, .95), (.75, .7)): t = z(.24); n = 0 if (i // 4) % 4 < 3 else (3 if i % 4 < 2 else -2); s = np.sin(2 * np.pi * f(n) * t) + .5 * filt(((t * f(n)) % 1) * 2 - 1, 420); an('bass', np.tanh(s * 1.5) * np.minimum(1, np.minimum(t / .005, (t[-1] - t) / .03)), c + j, g * .5)
        an('drum', offen, c + .5, .3 * hoch, .15)
        if i % 2: an('drum', klapp, c, .5 * hoch, -.05)
        for j in range(4): an('drum', hut, c + j / 4, (.12 if j else .05) * hoch, (-1) ** j * .35)
def wirbel(b, l):
    n = int(l * 4)
    for i in range(n): an('drum', klapp, b + i / 4, .12 + .4 * (i / n) ** 1.5)
def g(n, b, v=.5, tempo=1.0, pan=0.0):  # Geraeusch aus dem Spiel
    with wave.open(str(T / (n + '.wav'))) as w: d = np.frombuffer(w.readframes(w.getnframes()), {1: np.uint8, 2: np.int16}[w.getsampwidth()]).astype(float); d = (d - 128) / 128 if w.getsampwidth() == 1 else d / 32768; d = d.reshape(-1, w.getnchannels()).mean(1); r = w.getframerate()
    x = np.arange(0, len(d) - 1, r / R * tempo); d = np.interp(x, np.arange(len(d)), d); an('fx', d / max(.05, np.abs(d).max()), b, v, pan)
def schnitt(b, v=.35): an('fx', rueck(1), b - 1, v * .6); t = z(1.5); an('fx', filt(rng.standard_normal(len(t)), 3000, 'high') * np.exp(-t * 7), b, v * .5)
if art == 'trailer':
    flaeche(0, 16, (0, 7, 15), 160, 900, .11); flaeche(16, 15, (-4, 3, 12), 300, 2600, .13)
    for b in (0, 8, 12, 16): an('kick', stoss(6), b, .5)
    for b in range(16, 24, 2): an('kick', K, b, .5)
    for b in range(24, 30): an('kick', K, b, .62)
    acid(16, 14, .1, 260, 1800); an('synth', anstieg(8), 23, .6); wirbel(27, 3.5); an('fx', rueck(1.5), 30.5, .9)
    an('kick', stoss(8), 32, .95); treib(32, 32); acid(40, 24, .13, 700, 3200); wirbel(62, 2)
    an('kick', stoss(4), 64, .7); treib(64, 40, 1.1, (39,)); melodie(64, 32, .15); acid(72, 32, .1, 900, 4200); wirbel(100, 3.5); an('fx', rueck(1.5), 102.5, .9)
    an('kick', stoss(9), 104, 1.1); an('kick', stoss(9), 112, .9); flaeche(104, 16, (0, 1, 7), 120, 1500, .17); flaeche(120, 7, (0, 3, 10), 500, 5200, .15)
    for b in (112, 114, 116, 117, 118, 119): an('kick', K, b, .7)
    for b in np.arange(120, 127, 1): an('kick', K, b, .8); an('drum', klapp, b + .5, .35)
    an('synth', anstieg(8), 119, .8); wirbel(123, 4); an('fx', rueck(1.5), 126.5, 1)
    an('kick', stoss(8), 128, 1.1); treib(128, 12, 1.2); melodie(128, 12, .19); flaeche(128, 12, (0, 7, 15), 1500, 5500, .1); acid(128, 12, .1, 1500, 4500)
    an('kick', stoss(12), 140, 1.2); flaeche(140, 11, (0, 7, 12), 2400, 140, .14)
    for b in (36, 40, 44, 48, 52, 56, 60, 68, 72, 78, 84, 88, 92, 96, 100): schnitt(b)
    for a in [('jubel', 32, .3), ('jubel', 40, .3), ('konfetti', 32, .4), ('motor', 48, .3, 1.6), ('horn', 47.5, .2), ('smash', 53.6, .7), ('smash', 55, .7), ('motor', 56, .35, 2.2), ('kart', 60, .3, 1.5), ('regen', 48, .25), ('rakete', 64, .3, .7), ('jump', 68, .4), *[('shot', 72 + i * .25, .3, 1, .2 * (-1) ** i) for i in range(14)], *[('smash', 78.4 + i * .8, .55) for i in range(4)], ('strahl', 82, .6), ('laden', 84, .7), ('super', 87, .7), ('donner', 87, .7), ('strahl', 90, .7), ('smash', 95, .8), ('drop', 98, .5), ('donner', 104, .9, .5), ('donner', 109, .6, .7), ('donner', 113, .9, .45), ('smash', 116, .7, .5), *[('rakete', 121 + i * .5, .3, 1.3) for i in range(6)], ('smash', 126.5, 1, .45), ('jubel', 128, .45), ('jubel', 134, .4), *[('boeller', 128.5 + i * 1.6, .35, 1 + .1 * (i % 3), .5 * (-1) ** i) for i in range(8)], ('donner', 140, .6, .6), ('boeller', 142, .3), ('jubel', 141, .25)]: g(*a)
elif art == 'hangar':
    N64 = int(64 * B * R); STICH = [(0, 0), (.75, 0), (1.5, 3), (2.5, 0), (3.25, -2)]
    for b in range(0, 64, 16): an('kick', stoss(5), b, .45); schnitt(b, .3)
    treib(0, 46, 1.1); treib(48, 14, 1.25); wirbel(60, 3.8); an('synth', anstieg(8), 40, .5); an('fx', rueck(2), 46, .8)
    for b in range(0, 60, 4):
        for o, n in STICH: # stumpfer Akkordstich
            t = z(.5); u = (b % 32) / 32; c = sum(saw(f(k + n) * 4, t, 5, .008) for k in (0, 3, 7)); an('synth', filt(c, 900 + 2600 * u) * np.exp(-t * 9) * np.minimum(1, t / .003), b + o, .13, .35); an('synth', filt(c, 700 + 1500 * u) * np.exp(-t * 11), b + o + .75, .045, -.6)
    acid(16, 30, .12, 500, 3600); acid(48, 14, .13, 2600, 4600)
    for b in range(8, 64, 16): g('jubel', b, .1)
else:
    # affe 4 | vulkan 4 | magmor 6 | Sprung bei 14: buehne 4, strasse 2, monster 2, kampf 3, gold 3, jet 2, koloss 2, mech 4 | augen 4 | Schluss 8
    flaeche(0, 13, (0, 1, 7), 180, 3200, .15); an('kick', stoss(4), 0, .9); an('kick', stoss(4), 4, 1.1); an('kick', stoss(5), 8, 1)
    for b in (1, 2, 3, 5, 6, 7): an('kick', K, b, .45)
    for b in np.arange(8, 13, .5): an('kick', K, b, .4 + .07 * (b - 8))
    an('synth', anstieg(6), 7.2, .8); wirbel(10, 3); an('fx', rueck(1.2), 12.8, 1)
    an('kick', stoss(6), 14, 1.1); treib(14, 22, 1.15, (21,)); acid(14, 22, .13, 900, 4400); melodie(22, 14, .16); an('fx', rueck(1), 35, .8)
    an('kick', stoss(4), 36, 1); treib(36, 4, 1.2); melodie(36, 4, .18); an('kick', stoss(8), 40, 1.2); flaeche(40, 7.5, (0, 7, 12), 2600, 140, .15)
    for b in (18, 20, 22, 25, 28, 30, 32): schnitt(b)
    for a in [('donner', 4, .9, .5), ('donner', 8, .8, .45), ('smash', 11, .6, .5), ('jubel', 14, .45), ('konfetti', 14, .4), ('motor', 18, .35, 1.7), ('smash', 20.4, .7), ('smash', 21.4, .7), ('smash', 22.5, .5), ('smash', 23.3, .5), ('strahl', 23.7, .6), ('laden', 25, .5), ('super', 26, .7), ('donner', 26, .6), ('rakete', 28, .4, .7), ('shot', 30.5, .4), ('shot', 31, .4), ('shot', 31.5, .4), ('rakete', 32.5, .4, 1.3), ('rakete', 33, .4, 1.4), ('smash', 35.5, 1, .45), ('drop', 36, .5), ('donner', 40, .7, .6), ('jubel', 41, .25)]: g(*a)
# Mischung: alles ausser der Bassdrum weicht im Takt zurueck
hk = np.abs(spur['kick']).max(1); H = 441; e = np.repeat([hk[i:i + H].max() for i in range(0, N, H)], H)[:N]; duck = np.zeros(N); v = 0.0; d = np.exp(-1 / (.09 * R / H)); q = []
for x in e[::H]: v = max(x, v * d); q.append(v)
duck = 1 - .72 * np.clip(np.interp(np.arange(N), np.arange(len(q)) * H, q), 0, 1); spur['bass'] = filt(spur['bass'], 32, 'high')
t = np.arange(int(2.2 * R)) / R; hall = np.stack([rng.standard_normal(len(t)), rng.standard_normal(len(t))], 1) * np.exp(-t * 3.2)[:, None]; hall = filt(filt(hall, 320, 'high'), 6500); hall /= np.sqrt((hall ** 2).sum(0))
nass = spur['synth'] * .5 + spur['drum'] * .16 + spur['fx'] * .22; nass = np.stack([fftconvolve(nass[:, c], hall[:, c])[:N] for c in (0, 1)], 1)
m = spur['kick'] * .85 + duck[:, None] * (spur['bass'] * .8 + spur['synth'] + nass * .55) + spur['drum'] * .7 * (.5 + .5 * duck[:, None]) + spur['fx'] * .55; m = filt(m, 28, 'high'); m = np.tanh(m / np.percentile(np.abs(m), 99.5) * 1.05); u = np.minimum(1, (N - np.arange(N)) / (1.6 * R)); m *= u[:, None] * .93 if art != 'hangar' else .93
if art == 'hangar': m[:N - N64] += m[N64:]; m = np.tanh(m[:N64]); N = N64  # Ausklang vorn wieder einblenden, damit die Schleife nahtlos ist
with wave.open(ziel, 'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(R); w.writeframes((m * 32767).astype('<i2').tobytes())
print(ziel, round(N / R, 2), 's', {k: round(float(np.sqrt((v ** 2).mean())), 3) for k, v in spur.items()})
