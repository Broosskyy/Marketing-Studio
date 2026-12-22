"""Original score. Hero motif (JUNO): 1 - 5 - 7 - 6 5 - 9, rhythm 1, 1.5, 1.5 | .5 .5 3 beats.
Lydian and hopeful in explore and menu, minor in combat, tritone corrupted for Mawgrid."""
import os
from synth import *

CACHE = {}


def seq(s):
    """'D4:1 A4:1.5 -:1' -> [(beat, midi|None, len)]"""
    out, b = [], 0.
    for tok in s.replace('|', ' ').split():
        a, k = tok.split(':')
        k = float(k)
        m = None if a == '-' else 12 * (int(a[-1]) + 1) + pc(a[:-1]) + (12 if a[:-1] == 'B#' else 0)
        out.append((b, m, k))
        b += k
    return out


def bars(s):
    return [chord(c) for c in s.split()]


def lead(S, bus, notes, at, fn, **kw):
    """fn(m, d, prev) -> audio"""
    prev = None
    for b, m, k in notes:
        if m is not None:
            S.put(bus, fn(m, k * S.beat, prev), at + b, **kw)
        prev = m


def pads(S, bus, prog, fn, lo, hi, at=0, step_=4, g=1., legato=1.):
    prev = None
    for i, (p, b, root) in enumerate(prog):
        v = voice(p, prev, lo, hi)
        for m in v:
            S.put(bus, fn(m, step_ * S.beat * legato), at + i * step_, g)
        prev = v


# ------------------------------------------------------------------ explore
EXA = 'Dmaj9 E/D Bm9 F#m7 Gmaj9 D/F# Em9 A7sus4'
EX = f'{EXA} Dmaj9 E/D Bm9 F#m7 Gmaj7 A Bm9 E9  Gmaj9 A/G F#m7 Bm9 Em9 F#m7 Gmaj9 A9sus4  Bbmaj7 Cadd9 Dadd9 D/F# Gmaj9 Gm6 D/A A7sus4'
THEME_A = 'D4:1 A4:1.5 C#5:1.5 | B4:.5 A4:.5 E5:3 | D5:1 C#5:1.5 A4:1.5 | F#4:.5 A4:.5 C#5:3 | G4:1 D5:1.5 F#5:1.5 | E5:.5 D5:.5 A5:3 | G5:1 F#5:1.5 D5:1.5 | E5:3 -:1'
THEME_A2 = 'D4:1 A4:1.5 C#5:1.5 | B4:.5 A4:.5 E5:3 | F#5:1.5 E5:.5 D5:1 C#5:1 | A4:1 C#5:3 | B4:1 D5:1.5 F#5:1.5 | E5:1.5 C#5:.5 A4:2 | D5:1 F#5:1.5 A5:1.5 | B5:.5 A5:.5 G#5:3'
THEME_B = 'B4:3 A4:.5 B4:.5 | C#5:3 E5:1 | C#5:2 A4:2 | D5:2 C#5:1 B4:1 | G4:3 A4:.5 B4:.5 | A4:2 C#5:2 | B4:1 D5:1.5 F#5:1.5 | E5:2 D5:2'
THEME_C = 'D5:1 F5:1.5 A5:1.5 | G5:1 E5:1 D5:2 | D5:1 A5:1.5 C#6:1.5 | B5:.5 A5:.5 E6:3 | D6:1 B5:1.5 A5:1.5 | Bb5:2 G5:1 E5:1 | F#5:2 A5:2 | G5:1 E5:3'


def up(notes, k):
    return [(b, None if m is None else m + k, d) for b, m, d in notes]


def explore():
    P = bars(EX)
    S = Song(96, 32, 1)
    r = S.r
    # ---- base
    pads(S, 'pad', P, lambda m, d: pad(m, d, .7, 1.3, 1000), 50, 69)
    pads(S, 'str', P, lambda m, d: section(m, d, .5, .7, .55, 5, swell=.25), 55, 74)
    for i, (p, b, root) in enumerate(P):
        lo = low(b, 33) if low(b, 33) <= 43 else low(b, 28)
        S.put('bass', bass(lo, 2.3 * S.beat, 'round', 8), i * 4)
        S.put('bass', bass(lo + (7 if (root + 7) % 12 in p and b == root else 0), .9 * S.beat, 'round', 6), i * 4 + 2.5)
        if i % 2:
            nb = P[(i + 1) % 32][1]
            S.put('bass', bass(low(nb, 33) - (12 if low(nb, 33) > 43 else 0) + 12, .45 * S.beat, 'round', 5), i * 4 + 3.5)
        # harp ladder, dotted accents
        lad = sorted({m for m in range(50, 87) if m % 12 in p})
        pat = [0, 2, 4, 3, 5, 4, 6, 5, 7, 5, 6, 4, 5, 3, 4, 2] if i % 2 == 0 else [1, 3, 5, 4, 6, 5, 7, 6, 8, 6, 7, 5, 6, 4, 3, 2]
        for s in range(16):
            if 16 <= i < 24 and s % 2:
                continue
            v = [8, 4, 5, 7, 4, 5, 8, 4, 5, 7, 4, 5, 7, 4, 6, 4][s]
            S.put('harp', harp(lad[min(pat[s] + (1 if i >= 24 else 0), len(lad) - 1)], v), i * 4 + s / 4, 1, np.sin(s * .8) * .55)
        # percussion grows by section
        sec = i // 8
        S.pattern('perc', 'shaker', i, '3526352635263527' if sec else '3.2.3.2.3.2.3.25', .6, .35)
        S.pattern('kick', 'kicksoft', i, ['8.........5.....', '8.....5...7.....', '8.........6.....', '8..5..5...8..4..'][sec])
        S.pattern('perc', 'rim', i, ['............4...', '....5.......5..2', '............5...', '....6..2....6...'][sec], .7, -.3)
        if i % 4 == 3:
            S.pattern('perc', 'tom', i, '..........3.4.56', .7, .1)
    for b0, tag in ((16, 'B4:1 D5:1.5 F#5:1.5 | -:4 | C#5:.5 E5:.5 A5:3 | -:4 | G4:1 D5:1.5 F#5:1.5 | -:4 | -:2 F#5:1 E5:1 | D5:4'),):
        lead(S, 'felt', seq(tag), b0 * 4, lambda m, d, p: felt(m, 6), p=-.2)
    for i in list(range(0, 16)) + list(range(24, 32)):
        v = voice(P[i][0], None, 57, 74)
        for m in v[-3:]:
            S.put('felt', felt(m, 4), i * 4 + 1.5, .8, -.15)
            if i % 2 == 0: S.put('felt', felt(m, 3), i * 4 + 3, .7, -.15)
    base = S.mix(dict(pad=dict(l=-25, rev=.25, eq=(('hp', 140, .7, 0),)), str=dict(l=-24, rev=.4, eq=(('hp', 170, .7, 0),)),
                      bass=dict(l=-22, rev=.02, sat=1.4), harp=dict(l=-24, rev=.3, dly=(.75, .3), eq=(('hp', 160, .7, 0),)),
                      felt=dict(l=-26, rev=.35), kick=dict(l=-25, rev=.06), perc=dict(l=-31, rev=.2)))
    # ---- top
    S2 = Song(96, 32, 2)
    fl = lambda m, d, p: flute(m, d * .97, .85, p)
    lead(S2, 'flute', up(seq(THEME_A), 12), 0, fl)
    for b, m, k in seq(THEME_A):
        if m: S2.put('cel', celesta(m + 12, 7), b, 1, .25)
    lead(S2, 'vln', up(seq(THEME_A2), 12), 32, lambda m, d, p: section(m, d * .96, .09, .3, 1.1, 7) + .7 * section(m - 12, d * .96, .09, .3, 1., 5))
    lead(S2, 'horn', seq('F#4:4 | E4:2 G#4:2 | D4:4 | C#4:2 E4:2 | D4:4 | C#4:4 | F#4:4 | E4:2 D4:2'), 32, lambda m, d, p: brass(m, d * .95, .42, .16, .3))
    lead(S2, 'horn', seq(THEME_B), 64, lambda m, d, p: brass(m, d * .97, .6, .09, .25, 4))
    lead(S2, 'vln', up(seq(THEME_C), 0), 96, lambda m, d, p: section(m, d * .97, .08, .3, 1.25, 8) + .8 * section(m - 12, d * .97, .08, .3, 1.1, 6))
    lead(S2, 'horn', up(seq(THEME_C), -12), 96, lambda m, d, p: brass(m, d * .96, .62, .07, .22, 4), g=.8)
    pads(S2, 'choir', P[24:], lambda m, d: choir(m, d, .4, .8, 'a'), 57, 76, 96)
    pads(S2, 'choir', P[16:24], lambda m, d: choir(m, d, .9, .8, 'u'), 55, 72, 64, g=.55)
    for i in range(32):
        p = P[i][0]
        lad = sorted({m for m in range(74, 94) if m % 12 in p})
        if 8 <= i < 16 or i >= 24:
            for s, k in enumerate((0, 2, 4, 2, 3, 1, 4, 3)):
                S2.put('cel', celesta(lad[min(k, len(lad) - 1)], [6, 3, 4, 3, 5, 3, 4, 3][s]), i * 4 + s / 2, .6, .4 * (-1) ** s)
        if 16 <= i:
            v = voice(P[i][0], None, 50, 66)
            for s, a in enumerate('8.5.45.58.5.45.6'[:16]):
                if a != '.':
                    S2.put('spic', spicc(v[(s * 3) % len(v)] + (12 if s % 4 == 2 else 0), int(a)), i * 4 + s / 4)
    for bar in (8, 16, 24, 32):
        S2.put('cym', drum('swell'), bar * 4 - 2.5 / S2.beat, .7, 0, 0)
        S2.put('cym', drum('crash', bar), bar * 4, .6 if bar != 24 else .9, .2)
    for i in range(24, 32):
        S2.pattern('drum', 'taiko', i, '9.....6...7..5..' if i % 4 != 3 else '9..6..7.7.7.8899', 1, 0)
        S2.pattern('drum', 'clap', i, '....5.......6...', .5, .1)
        S2.pattern('drum', 'hat', i, '..4...4...4...4.', .35, -.3)
    for i in range(8, 16):
        S2.pattern('drum', 'taiko', i, '6.........4.....', .7)
    S2.put('drum', drum('boom'), 96, .8, 0)
    top = S2.mix(dict(flute=dict(l=-21, rev=.4, dly=(1.5, .22)), cel=dict(l=-26, rev=.4, dly=(.75, .3)), vln=dict(l=-20, rev=.4, eq=(('hp', 200, .7, 0), ('pk', 3000, 1, -2))),
                      horn=dict(l=-22, rev=.4), choir=dict(l=-25, rev=.5), spic=dict(l=-26, rev=.3), cym=dict(l=-29, rev=.2), drum=dict(l=-24, rev=.25)))
    return dict(explore_base=base, explore_top=top)


# ------------------------------------------------------------------ combat
CB = 'Dm Dm Bb C Dm Dm Gm A  Dm C Bb F/A Gm Dm/F Eb A7  Bb F C Gm Bb F/A Eb A7sus4  Dm Bb F C Gm Dm/F A7sus4 A'
CM_B = 'D4:1 A4:1.5 C5:1.5 | Bb4:.5 A4:.5 E5:3 | D5:1 Bb4:1.5 F5:1.5 | E5:.5 C5:.5 A4:3 | G4:1 D5:1.5 F5:1.5 | E5:.5 D5:.5 A5:3 | G5:1 Bb5:1.5 G5:1.5 | E5:2 C#5:2'
CM_C = 'D5:4 | C5:2 A4:2 | G4:2 C5:2 | D5:3 C5:.5 Bb4:.5 | F5:4 | C5:2 F5:2 | G5:3 F5:1 | E5:2 D5:1 E5:1'
CM_D = 'D5:1 A5:1.5 C6:1.5 | Bb5:.5 A5:.5 D6:3 | C6:1 A5:1.5 F5:1.5 | G5:.5 A5:.5 G5:2 E5:1 | G5:1 Bb5:1.5 D6:1.5 | C6:.5 A5:.5 F5:3 | E5:1 A5:1.5 D6:1.5 | C#6:3 A5:1'


def combat():
    P = bars(CB)
    S = Song(128, 32, 3)
    ost = [0, 0, 12, 0, 7, 0, 12, 0, 15, 0, 12, 7, 0, 12, 14, 12]
    for i, (p, b, root) in enumerate(P):
        sec = i // 8
        bl = low(b, 26)
        third = 3 if (root + 3) % 12 in p else 4
        o = [third + 12 if x == 15 else x for x in ost]
        r0 = low(root, 50) if low(root, 50) < 58 else low(root, 50) - 12
        half = sec == 2
        for s in range(16):
            if half and s % 2: continue
            v = [9, 5, 7, 5, 8, 5, 6, 8, 9, 5, 8, 5, 7, 8, 6, 7][s]
            S.put('spic', spicc(r0 + o[s], v), i * 4 + s / 4)
            if s % 2 == 0: S.put('spic', spicc(r0 - 12, v), i * 4 + s / 4, .8)
        if half:
            S.put('bass', bass(bl, 3.6 * S.beat, 'reese', 7), i * 4)
        else:
            for s, a in enumerate('9.677.697.697.67' if i % 2 == 0 else '9.677.697.69.988'):
                if a != '.':
                    m = bl + (12 if s in (3, 9, 15) else 0) + (7 if s == 14 and i % 2 else 0)
                    S.put('bass', bass(m, .24 * S.beat, 'reese', int(a)), i * 4 + s / 4, hum=.002)
        if not half:
            S.pattern('kick', 'kick', i, ['9..7..9...8.....', '9..7..9..78..7..', '', '9.7...9.8.9...7.'][sec])
            S.pattern('snare', 'snare', i, '....9.......9..3' if i % 4 != 3 else '....9..4....9.68', 1, 0)
            S.pattern('hat', 'hat', i, '6364536463645365', .8, .3)
            S.pattern('hat', 'ohat', i, '..........5.....' if i % 2 else '..5.......5.....', .6, .3)
        else:
            S.pattern('kick', 'kick', i, '9.........8.....')
            S.pattern('snare', 'snarebig', i, '........9.......' if i % 8 != 7 else '........9.7.8899')
            S.pattern('hat', 'shaker', i, '6.4.6.4.6.4.6.45', .8, .3)
        S.pattern('taiko', 'taiko', i, ['9..6..7.....6...', '9..6..7...6.7.6.', '9.......7..7....', '9..7..8.7.7.8.77'][sec] if i % 8 != 7 else '9.7.7.8.77889999', 1, -.1)
    pads(S, 'pad', P, lambda m, d: pad(m, d, .15, .4, 1300), 50, 68)
    pads(S, 'low', P, lambda m, d: section(m, d, .1, .25, .8, 5), 43, 58)
    base = S.mix(dict(kick=dict(l=-20, rev=.03, sat=1.5), snare=dict(l=-21, rev=.16), hat=dict(l=-32, rev=.06), taiko=dict(l=-23, rev=.22),
                      spic=dict(l=-21, rev=.18, duck=.25, eq=(('hp', 130, .7, 0), ('pk', 2500, .8, 2))), bass=dict(l=-19.5, rev=.02, duck=.55, width=.5),
                      pad=dict(l=-27, rev=.2, duck=.5, eq=(('hp', 200, .7, 0),)), low=dict(l=-26, rev=.2, duck=.3)))
    # ---- top
    S2 = Song(128, 32, 4)
    for i in range(8):          # stabs and rising horns
        p, b, root = P[i]
        v = voice(p, None, 48, 63)
        for s, k in ((0, .7), (1.5, .4), (3, .8)) if i % 2 == 0 else ((0, .4), (.75, .4), (1.5, 2.2)):
            for m in v + [low(b, 36)]:
                S2.put('brass', brass(m, k * S2.beat, .85, .018, .12), i * 4 + s, .7)
    lead(S2, 'vln', seq('A5:3 G5:.5 A5:.5 | F5:2 E5:2 | D5:3 E5:.5 F5:.5 | E5:2 G5:2 | A5:3 G5:.5 A5:.5 | D6:2 C6:2 | Bb5:3 A5:1 | G5:2 E5:2'), 0,
         lambda m, d, p: section(m, d * .97, .06, .25, 1.2, 7), g=.9)
    lead(S2, 'brass', seq(CM_B), 32, lambda m, d, p: brass(m, d * .95, .9, .03, .18, 4) + .7 * brass(m - 12, d * .95, .9, .03, .18, 3))
    pads(S2, 'choir', P[8:16], lambda m, d: choir(m, d * .95, .08, .3, 'a', 4), 57, 72, 32, g=.6)
    lead(S2, 'choir', seq(CM_C), 64, lambda m, d, p: choir(m, d, .2, .5, 'a', 6, 1.4) + .8 * choir(m - 12, d, .2, .5, 'o', 5))
    lead(S2, 'vln', seq(CM_C), 64, lambda m, d, p: section(m, d * .97, .12, .3, 1., 6), g=.8)
    lead(S2, 'vln', seq(CM_D), 96, lambda m, d, p: section(m, d * .97, .05, .25, 1.35, 8) + .9 * section(m - 12, d * .97, .05, .25, 1.2, 6))
    lead(S2, 'brass', up(seq(CM_D), -12), 96, lambda m, d, p: brass(m, d * .95, .95, .03, .18, 4), g=.85)
    pads(S2, 'choir', P[24:], lambda m, d: choir(m, d * .97, .06, .3, 'a', 4), 57, 74, 96, g=.7)
    for i in range(32):
        p = P[i][0]
        lad = sorted({m for m in range(62, 90) if m % 12 in p})
        if i >= 8:
            for s in range(16):
                k = [0, 3, 1, 4, 2, 5, 3, 6, 4, 6, 3, 5, 2, 4, 1, 3][s]
                S2.put('arp', synpluck(lad[min(k, len(lad) - 1)], [9, 5, 6, 8, 5, 6, 8, 5][s % 8], .3, 4200, 2.4, 'saw', .1), i * 4 + s / 4, 1, .5 * np.sin(s), 0)
        if i // 8 in (1, 3):
            S2.pattern('perc', 'clap', i, '....7.......7...', .7, .1)
            S2.pattern('perc', 'metal', i, '..5...4...5....4', .4, .5)
        if i // 8 == 3:
            S2.pattern('perc', 'snare', i, '..2..3.2.23..2.3', .7, -.1)
            S2.pattern('perc', 'ride', i, '7.4.6.4.7.4.6.4.', .5, .35)
    for bar in (0, 8, 16, 24):
        S2.put('cym', drum('crash', bar), bar * 4, .9, -.2)
        S2.put('cym', drum('swell'), bar * 4 - 2.5 / S2.beat, .8, 0, 0)
        S2.put('perc', drum('boom'), bar * 4, 1.6)
    S2.kicks = S.kicks
    top = S2.mix(dict(brass=dict(l=-18.5, rev=.22), vln=dict(l=-20, rev=.3, eq=(('hp', 220, .7, 0),)), choir=dict(l=-22, rev=.35), arp=dict(l=-26, rev=.2, dly=(.75, .3), duck=.35, eq=(('hp', 300, .7, 0),)),
                      perc=dict(l=-25, rev=.12), cym=dict(l=-28, rev=.15)))
    return dict(combat_base=base, combat_top=top)


# ------------------------------------------------------------------ boss
BS = 'Dm Dm Eb/D Dm Dm Dm Ab/D Dm  Dm Dm Fm Fm Abm Abm Bm A  Dm Eb/D Dm C#m Dm Eb F#m A  Dm Dm Bb Eb Gm Dm/F Ab A'


def boss():
    P = bars(BS)
    S = Song(140, 32, 5)
    r = S.r
    riffA = [(0, 0, .5), (.75, 0, .25), (1, 0, .25), (1.5, 1, .5), (2.25, 0, .25), (2.5, 6, .5), (3.25, 5, .25), (3.5, 1, .5)]
    riffB = [(0, 0, .75), (.75, 0, .25), (1.25, 0, .25), (1.5, 0, .25), (2, -1, .5), (2.5, 0, .25), (2.75, 0, .25), (3, 3, .5), (3.5, 1, .5)]
    for i, (p, b, root) in enumerate(P):
        sec = i // 8
        bl = low(b, 26)
        if bl > 34: bl -= 12
        if sec != 2:
            for t, k, d in (riffA if i % 2 == 0 else riffB):
                S.put('bass', bass(bl + k, d * S.beat * .92, 'grind', 9), i * 4 + t, hum=.002)
            S.pattern('kick', 'kick', i, '9..8..7....8.7..' if i % 2 == 0 else '9..8....9.8..7.8')
            S.pattern('snare', 'snarebig', i, '........9.......' if i % 4 != 3 else '........9..6.789')
            S.pattern('metal', 'metal', i, '....5..3....6..4', .7, .4)
            S.pattern('metal', 'glitch', i, ['3.2.4.23.2.4.3.2', '3..24..3.22.4.33'][i % 2], .6, -.4)
        else:
            S.put('bass', bass(bl, 3.8 * S.beat, 'grind', 5), i * 4, .7)
            S.pattern('kick', 'kick', i, '9.......7.......')
            S.pattern('metal', 'glitch', i, '3...2..4..2.3...', .7, -.4)
            if i % 8 >= 6: S.pattern('snare', 'snare', i, '6.4.6.4.66667788' if i % 8 == 7 else '6...6...6...6...', .8)
        S.pattern('taiko', 'taiko', i, ['9.44.7.44.8.4.66', '9.66.7.66.8.7.77', '7.....5.6.....5.', '9.77.8.77.9.8.99'][sec], 1, -.1)
    pads(S, 'drone', P, lambda m, d: section(m, d, .1, .3, .7, 6, det=14), 38, 52)
    pads(S, 'pad', P, lambda m, d: pad(m, d, .2, .5, 800, .8, 5, 24), 50, 66)
    base = S.mix(dict(kick=dict(l=-19.5, rev=.03, sat=1.6), snare=dict(l=-20.5, rev=.2), taiko=dict(l=-22.5, rev=.25), metal=dict(l=-29, rev=.2),
                      bass=dict(l=-18.5, rev=.03, duck=.4, eq=(('pk', 300, 1, -2),)), drone=dict(l=-24, rev=.25, duck=.3), pad=dict(l=-28, rev=.25, duck=.4)))
    S2 = Song(140, 32, 6)
    r = S2.r
    # broken cabinet: arpeggio that drops notes, slips clocks and gets stuck
    for i, (p, b, root) in enumerate(P):
        lad = sorted({m for m in range(57, 93) if m % 12 in p or m % 12 == (root + 1) % 12})
        stuck = None
        for s in range(16):
            if r.random() < (.12 if i // 8 != 2 else .28): continue
            if stuck is None and r.random() < .06: stuck = (s, int(r.integers(2, 5)))
            k = [0, 2, 4, 6, 5, 3, 7, 4, 1, 3, 5, 7, 6, 4, 2, 5][stuck[0] if stuck and s < stuck[0] + stuck[1] else s]
            d = S2.beat / 4 * (.9 if r.random() > .1 else 2.2)
            n = N(d)
            m = lad[k % len(lad)] + (12 if r.random() < .08 else 0)
            f = mtof(m) * (1 if r.random() > .1 else 2 ** np.linspace(0, r.choice([-1, 1, -.5]), n))
            y = pulse(f, n, r.choice([.125, .25, .5])) * np.ceil(15 * np.exp(-2.5 * np.arange(n) / n)) / 15
            y = crush(y, r.choice([22050, 11025, 7000, 4500]), int(r.integers(3, 6)))
            S2.put('chip', y, i * 4 + s / 4, .9, r.uniform(-.7, .7), 0)
    cor = [(0, 0, 1), (1, 6, 1.5), (2.5, 11, 1.5), (4, 10, .5), (4.5, 9, .5), (5, 13, 3)]            # the motif, eaten
    for bar, m0, g in ((0, 38, .8), (4, 38, .8), (8, 38, 1), (10, 41, 1), (12, 44, 1), (24, 50, 1), (28, 43, 1)):
        for t, k, d in cor:
            if bar == 28 and k == 11: k = 10
            for o in (0, 12):
                S2.put('brass', brass(m0 + k + o, d * S2.beat * .94, .95, .025, .2, 3, .25), bar * 4 + t, g)
    for bar in (0, 4, 8, 12, 16, 20, 24, 28):       # braams
        for m in (26, 33, 38, 39 if bar % 8 else 45):
            S2.put('braam', brass(m, 3.2 * S2.beat, 1., .04, 1.2, 4, .3), bar * 4, 1.)
        S2.put('cym', drum('crash', bar), bar * 4, .9, .15)
        S2.put('perc', drum('boom'), bar * 4, 1.)
    chant = [(0, .4), (.5, .4), (1.5, .9), (3, .8)]
    for i in list(range(8, 16)) + list(range(24, 32)):
        v = voice(P[i][0], None, 50, 65)
        for t, d in chant:
            for m in v + [v[0] + 12]:
                S2.put('choir', choir(m, d * S2.beat, .03, .15, 'a' if t != 1.5 else 'o', 4, 1.3), i * 4 + t, 1.)
    pads(S2, 'choir', P[16:24], lambda m, d: choir(m, d, .5, .6, 'u', 5), 50, 69, 64, g=.9)
    lead(S2, 'vln', seq('A5:2 Bb5:2 | G5:2 Eb5:2 | A5:1.5 Ab5:.5 F5:2 | E5:2 G#5:2 | D6:2 A5:2 | Bb5:2 G5:2 | C#6:2 A5:2 | C#6:1 E6:1 G6:1 A6:1'), 64, lambda m, d, p: section(m, d * .98, .12, .3, 1.2, 7, 16, .005))
    for i in list(range(24, 32)):
        lad = sorted({m for m in range(69, 88) if m % 12 in P[i][0]})
        for s in range(16):
            S2.put('vln', spicc(lad[s % 2 * 2 % len(lad)] + (1 if s % 8 == 7 else 0), 8 if s % 4 == 0 else 5), i * 4 + s / 4, .9)
    S2.kicks = S.kicks
    top = S2.mix(dict(chip=dict(l=-23, rev=.15, dly=(.75, .35, .4, 5000, 400), duck=.3, eq=(('hp', 300, .7, 0), ('hs', 7000, .7, -4))), brass=dict(l=-19.5, rev=.25), braam=dict(l=-22, rev=.3, sat=2.2),
                      choir=dict(l=-20.5, rev=.35), vln=dict(l=-23, rev=.3), cym=dict(l=-28, rev=.15), perc=dict(l=-25, rev=.2)))
    return dict(boss_base=base, boss_top=top)


# ------------------------------------------------------------------ race
def race():
    P = bars('Em9 Em9 Cmaj7 D Em9 Em9 Cmaj7 D  Em9 Em9 Cmaj7 D Em9 G Cmaj7 D  Am7 Bm7 Cmaj7 D Am7 Bm7 Cmaj7 D  Em7 Em7 Am7 Am7 Cmaj7 Cmaj7 Bm7 B7  Cmaj7 D Em9 G Cmaj7 D Em9 D')
    S = Song(150, 40, 7)
    H1 = 'B4:.75 D5:.75 E5:1 D5:.5 B4:.5 A4:.5 | G4:.75 A4:.75 B4:2.5 | E5:.75 G5:.75 A5:1 G5:.5 E5:.5 D5:.5 | F#5:.75 E5:.75 D5:2.5'
    H2 = 'B4:.75 D5:.75 E5:1 D5:.5 B4:.5 A4:.5 | G4:.75 B4:.75 D5:2.5 | E5:.75 G5:.75 B5:1 A5:.5 G5:.5 E5:.5 | F#5:.75 G5:.75 A5:2.5'
    BB = 'C5:1.5 E5:1.5 G5:1 | F#5:1.5 D5:1.5 B4:1 | E5:1.5 G5:1.5 B5:1 | A5:2 F#5:2 | C6:1.5 B5:1.5 G5:1 | A5:1.5 F#5:1.5 D5:1 | E5:1 G5:1 B5:1 D6:1 | D6:1 C6:1 A5:1 F#5:1'
    JU = 'E5:1 B5:1.5 D6:1.5 | C6:.5 B5:.5 A5:3 | G5:1 B5:1.5 E6:1.5 | D6:.5 B5:.5 G5:3 | E5:1 B5:1.5 D6:1.5 | C6:.5 B5:.5 F#6:3 | G6:1.5 F#6:.5 E6:1 B5:1 | A5:2 F#5:2'
    ld = lambda m, d, p: _racelead(m, d * .96, p)
    for a, s in ((32, H1), (48, H2), (64, BB), (128, JU)):
        lead(S, 'lead', seq(s), a, ld)
    for i, (p, b, root) in enumerate(P):
        sec = i // 8
        bl = low(b, 28)
        if bl > 38: bl -= 12
        third = low(P[(i + 1) % 40][1], 28)
        brk = sec == 3
        for s, a in enumerate('9..96.8.9.7.8.67' if i % 2 == 0 else '9..96.8.96.78.88'):
            if a == '.' or (brk and s % 4): continue
            m = bl + (12 if s in (3, 6, 10, 15) else 0) + (7 if s == 12 else 0) + (10 if s == 14 and (root + 10) % 12 in p else 0)
            S.put('bass', bass(m, .22 * S.beat * (1 if not brk else 3), 'slap', int(a)), i * 4 + s / 4, hum=.001)
        if not brk:
            S.pattern('kick', 'kick', i, '9...8...9...8.6.' if sec else '9.....8.9.6.....')
            S.pattern('snare', 'snare', i, '....9..3.2..9..4' if i % 8 != 7 else '....9..5.7..9789')
            S.pattern('snare', 'clap', i, '....8.......8...', .8)
            S.pattern('hat', 'hat', i, '7364736473647365', .8, .3, swing=.06)
            S.pattern('hat', 'ohat', i, '..6...6...6...6.', .7, .3)
        else:
            S.pattern('kick', 'kick', i, '9.......8.......' if i % 8 < 6 else '9...9...9.9.9999')
            S.pattern('snare', 'clap', i, '........7.......' if i % 8 < 6 else '....7...7.7.7777')
            S.pattern('hat', 'shaker', i, '6343634363436343', .8, .3)
        S.pattern('perc', 'tom', i, '...4..5....4..6.' if i % 2 else '......4...5.....', .7, -.4)
        v = voice(p, None, 57, 73)
        for t in (.5, 1.25, 2.5, 3.25) if i % 2 == 0 else (.5, 1.75, 2.5, 3.5):
            for m in v:
                S.put('stab', synpluck(m, 8 if t != 1.25 else 6, .35, 3800, 1.6, 'pulse', .11), i * 4 + t, .6, .25)
        lad = sorted({m for m in range(64, 92) if m % 12 in p})
        if sec in (1, 3, 4):
            for s in range(16):
                S.put('arp', synpluck(lad[[0, 2, 4, 1, 3, 5, 2, 4, 6, 3, 5, 7, 4, 2, 3, 1][s] % len(lad)], [8, 4, 5, 7][s % 4], .28, 1500 + (5200 * ((i % 8) / 8 + s / 128) if brk else 3500), 3., 'saw', .08), i * 4 + s / 4, 1, -.5 * np.cos(s), 0)
    pads(S, 'pad', P, lambda m, d: pad(m, d, .08, .3, 1900), 55, 72)
    for bar in (0, 8, 16, 24, 32):
        S.put('cym', drum('crash', bar), bar * 4, .9, .2)
        S.put('cym', drum('swell'), bar * 4 - 2.5 / S.beat, .8, 0, 0)
    return dict(race_loop=S.mix(dict(kick=dict(l=-18, rev=.02, sat=1.5), snare=dict(l=-19.5, rev=.1), hat=dict(l=-29, rev=.04), perc=dict(l=-28, rev=.15), bass=dict(l=-18, rev=.01, duck=.45),
                                     stab=dict(l=-24, rev=.15, duck=.3, dly=(.75, .2)), arp=dict(l=-27, rev=.2, duck=.4, dly=(.75, .3)), pad=dict(l=-26, rev=.2, duck=.6, eq=(('hp', 220, .7, 0),)),
                                     lead=dict(l=-19.5, rev=.18, dly=(.75, .22), duck=.12), cym=dict(l=-29, rev=.1))))


def _racelead(m, d, prev):
    r = _r()
    rel = .12
    n = N(d + rel)
    t = T(d + rel)
    gl = 0 if prev is None else (prev - m) * np.exp(-t / .014)
    f = mtof(m + gl) * (1 + .005 * np.clip((t - .18) / .2, 0, 1) * np.sin(2 * np.pi * 5.8 * t))
    y = np.stack([saw(f * (1 + s * .004), n, r.random()) + .8 * saw(f, n, .2) + .6 * pulse(f * (1 - s * .003), n, .3, r.random()) for s in (-1, 1)], 1)
    y = tvf(y, 1500 + 5200 * np.exp(-t / .16), 1.5)
    return np.tanh(y * .9) * ar(d, .006, rel)[:, None]


from synth import _r


# ------------------------------------------------------------------ arcade
def arcade():
    S = Song(160, 32, 8)
    put = S.put

    def soft(bus, x, *a):                 # one millisecond ramps keep the loop point clean
        k = 44
        x = np.array(x, float)
        x[:k] *= np.arange(k) / k
        x[-k:] *= np.arange(k)[::-1] / k
        put(bus, x, *a)
    S.put = soft
    A1 = 'G4:.5 C5:.5 E5:.5 G5:1 E5:.5 G5:1 | A5:1 G5:.5 E5:.5 C5:1 E5:1 | F5:1 E5:.5 F5:.5 A5:1 F5:.5 C5:.5 | D5:1 E5:.5 D5:.5 B4:1 G4:1 '
    A2 = '| G4:.5 C5:.5 E5:.5 G5:1 E5:.5 C6:1 | B5:1 A5:.5 E5:.5 C5:1 E5:1 | F5:1 A5:.5 G5:.5 F5:1 E5:.5 D5:.5 | G5:1 F5:.5 D5:.5 B4:1 G4:1 '
    A3 = '| G4:.5 C5:.5 E5:.5 G5:1 E5:.5 C6:1 | D6:1 C6:.5 A5:.5 E5:1 A5:1 | F5:.5 A5:.5 C6:.5 F6:1 C6:.5 A5:1 | B5:.5 D6:.5 B5:.5 G5:.5 D6:1 B5:1 '
    B = 'A5:1.5 E5:1.5 C5:1 | B4:1.5 E5:1.5 G5:1 | A5:.5 A5:.5 C6:1 A5:1 F5:1 | E5:1 G5:1 C6:2 | D6:1.5 A5:1.5 F5:1 | E5:1.5 A5:1.5 C6:1 | A5:.5 G5:.5 F5:.5 E5:.5 D5:.5 E5:.5 F5:.5 A5:.5 | G5:.5 B5:.5 D6:.5 B5:.5 G5:.5 F5:.5 D5:.5 B4:.5'
    mel = seq(A1 + A2) + [(b + 32, m, k) for b, m, k in seq(A1 + A3)] + [(b + 64, m, k) for b, m, k in seq(B)] + [(b + 96, m, k) for b, m, k in seq(A1 + A3)]
    P = bars('C Am F G C Am F G  C Am F G C Am F G  Am Em F C Dm Am F G  C Am F G C Am F G')
    for b, m, k in mel:
        if m is None: continue
        d = k * S.beat
        n = N(d * .94)
        t = np.arange(n) / SR
        vb = 1 + .006 * np.clip((t - .12) * 8, 0, 1) * np.sign(np.sin(2 * np.pi * 7 * t))
        env = np.ceil(15 * (.45 + .55 * np.exp(-t / .12))) / 15
        S.put('p1', pulse(mtof(m) * vb, n, .25 if b < 64 or b >= 96 else .5) * env, b, 1, -.18, 0)
        S.put('echo', pulse(mtof(m) * vb, n, .125) * env, b + .75, .33, .5, 0)
        if b >= 96 or 32 <= b < 64:
            p = P[int(b // 4)][0]
            h = max(q for q in range(m - 9, m - 2) if q % 12 in p) if any(q % 12 in p for q in range(m - 9, m - 2)) else m - 12
            S.put('p2', pulse(mtof(h) * vb, n, .5) * env, b, .7, .2, 0)
    for i, (p, b, root) in enumerate(P):
        tr = [low(root, 60) + q for q in ((0, 4, 7) if (root + 4) % 12 in p else (0, 3, 7))]
        n = N(S.beat)
        for q in range(4):               # frame rate chord arpeggio
            idx = (np.arange(n) * 50 // SR) % 3
            S.put('arp', pulse(mtof(np.array(tr))[idx], n, .125) * np.ceil(15 * np.exp(-np.arange(n) / n * 3)) / 15, i * 4 + q, .6, .35, 0)
        bl = low(root, 36)
        for s, o in enumerate([0, None, 12, 0, 0, 12, 7, 12]):
            if o is None: continue
            n = N(S.beat * .45)
            y = np.round(tri(mtof(bl + o), n) * 7.5) / 7.5
            S.put('tri', y * np.minimum(1, (n - np.arange(n)) / 200), i * 4 + s / 2, 1, 0, 0)
        for s, c in enumerate('K.h.S.hhK.K.S.h.' if i % 4 != 3 else 'K.h.S.hhK.SSS.SS'):
            if c == '.': continue
            d = dict(K=.09, S=.13, h=.03)[c]
            n = N(d)
            z = np.repeat(S.r.choice([-1., 1.], n), 1 if c == 'h' else 5)[:n] * np.ceil(15 * np.exp(-np.arange(n) / n * 4)) / 15
            if c == 'K': z = .25 * z + np.sign(np.sin(2 * np.pi * phase(sweep(d, 300, 45, .07), n))) * np.exp(-np.arange(n) / n * 2)
            S.put('noise', z * dict(K=1, S=.6, h=.25)[c], i * 4 + s / 4, 1, 0, 0)
    return dict(arcade_loop=S.mix(dict(p1=dict(l=-19, rev=.03), p2=dict(l=-24, rev=.03), echo=dict(l=-29, rev=.05), arp=dict(l=-26, rev=.05), tri=dict(l=-20, rev=0), noise=dict(l=-23, rev=.02))))


# ------------------------------------------------------------------ voxel world
def voxel():
    P = bars('Fmaj9 G/F Em7 Am9 Dm9 Am7/C Bbmaj7 C9sus4  Fmaj9 G/F Em7 Am9 Dm9 G7sus4 Cadd9 C  Abmaj7 Bb Gm7 Cm7 Fm9 Ebmaj9 Bbmaj7 C9sus4')
    S = Song(72, 24, 9)
    M = 'C5:1.5 E5:.5 G5:2 | D5:3 B4:1 | G4:1 B4:1 E5:2 | C5:4 | -:1 A4:1 C5:1 F5:1 | E5:2 G5:2 | D5:1.5 F5:.5 A5:2 | G5:4 '
    M2 = '| C5:1.5 E5:.5 G5:2 | B5:3 A5:1 | G5:1 E5:1 B4:2 | C5:3 E5:1 | F5:1 A5:1 C6:2 | D6:1.5 C6:.5 G5:2 | E5:4 | -:4 '
    M3 = '| Eb5:2 G5:2 | F5:3 D5:1 | Bb4:2 D5:2 | Eb5:4 | Ab5:2 G5:2 | F5:1 D5:1 G4:2 | D5:2 F5:2 | G5:2 -:2'
    for b, m, k in seq(M + M2 + M3):
        if m:
            S.put('felt', felt(m, 7, 4.), b, 1, -.12, .02)
            if b >= 32: S.put('cel', celesta(m + 12, 4, 2.6, .5), b + .02, .6, .3, .02)
    prev = None
    for i, (p, b, root) in enumerate(P):
        v = voice(p, prev, 53, 69)
        prev = v
        S.put('felt', felt(low(b, 36), 5, 4.5), i * 4, .8, -.25, .02)
        for j, m in enumerate(v):
            S.put('felt', felt(m, 3, 4.), i * 4 + .5 + .5 * j, .75, -.2 + .1 * j, .03)
        if i >= 8:
            for s in (0, 1.5, 2.5):
                S.put('chip', lp(pulse(mtof(v[int(s) % len(v)] + 12), N(.5), .5) * dec(.5, .6, .02), 1800), i * 4 + s, .5, .6 * (-1) ** int(s), .01)
        S.put('sub', bass(low(b, 29), 3.6 * S.beat, 'round', 4), i * 4)
        if i % 4 == 3:
            for j, m in enumerate(sorted({q for q in range(76, 98) if q % 12 in p})[:5]):
                S.put('cel', celesta(m, 3, 2.6, .5), i * 4 + 2 + j * .25, .6, .5 - .2 * j, .02)
    pads(S, 'pad', P, lambda m, d: pad(m, d, 1.4, 2.2, 620, .3), 48, 67)
    pads(S, 'str', P[8:], lambda m, d: section(m, d, 1.2, 1.8, .3, 5, swell=.4), 60, 77, 32)
    return dict(voxel_music=S.mix(dict(felt=dict(l=-19, rev=.35, eq=(('hs', 5000, .7, -3),)), cel=dict(l=-28, rev=.6, dly=(1.5, .4)), chip=dict(l=-32, rev=.6, dly=(.75, .4)),
                                       pad=dict(l=-25, rev=.4), str=dict(l=-28, rev=.5), sub=dict(l=-26, rev=0))))


# ------------------------------------------------------------------ menu
def menu():
    P = bars(f'{EXA}  Bbmaj7 Cadd9 Dadd9 D/F# Gmaj9 Gm6 D/A A7sus4  Dmaj9 E/D Bm9 F#m7 Gmaj7 A Bm9 A9sus4')
    S = Song(84, 24, 10)
    for b, m, k in seq(THEME_A):
        if m:
            S.put('felt', felt(m + 12, 8, 4.), b, 1, 0, .015)
            S.put('felt', felt(m, 5, 4.), b, .7, 0, .015)
    prev = None
    for i, (p, b, root) in enumerate(P):
        v = voice(p, prev, 50, 66)
        prev = v
        pat = [low(b, 33), low(b, 33) + 12] + v + v[::-1]
        for s in range(8):
            S.put('felt', felt(pat[s % len(pat)], [6, 3, 4, 3, 5, 3, 4, 3][s], 3.6), i * 4 + s / 2, .7, -.2 + .05 * s, .012)
        S.put('bass', bass(low(b, 33) - (12 if low(b, 33) > 42 else 0), 3.7 * S.beat, 'round', 6), i * 4)
        lad = sorted({m for m in range(62, 90) if m % 12 in p})
        if i >= 8:
            for s in range(16):
                k = [0, 1, 2, 3, 4, 5, 6, 7, 8, 7, 6, 5, 4, 3, 2, 1][s]
                S.put('harp', harp(lad[min(k, len(lad) - 1)], [7, 4, 5, 4][s % 4], 1.6), i * 4 + s / 4, 1, -.6 + s * .08)
        if i >= 16:
            S.pattern('drum', 'taiko', i, '8.....5...6.....' if i % 4 != 3 else '8..5..6.5.6.7788')
    lead(S, 'horn', up(seq(THEME_C), -12), 32, lambda m, d, p: brass(m, d * .97, .5, .1, .3, 4))
    lead(S, 'vln', seq(THEME_C), 32, lambda m, d, p: section(m, d * .97, .14, .4, .8, 7, swell=.15), g=.7)
    lead(S, 'vln', up(seq(THEME_A2.replace('B5:.5 A5:.5 G#5:3', 'G5:.5 F#5:.5 E5:3')), 12), 64, lambda m, d, p: section(m, d * .97, .09, .35, 1.2, 8) + .9 * section(m - 12, d * .97, .09, .35, 1.1, 6))
    lead(S, 'horn', seq(THEME_A2.replace('B5:.5 A5:.5 G#5:3', 'G5:.5 F#5:.5 E5:3')), 64, lambda m, d, p: brass(m, d * .97, .65, .07, .3, 4))
    pads(S, 'choir', P[8:16], lambda m, d: choir(m, d, .7, .9, 'u'), 55, 72, 32, g=.6)
    pads(S, 'choir', P[16:], lambda m, d: choir(m, d, .4, .9, 'a'), 57, 76, 64)
    pads(S, 'pad', P, lambda m, d: pad(m, d, .9, 1.6, 900), 50, 69)
    pads(S, 'str', P, lambda m, d: section(m, d, .7, 1., .55, 5, swell=.3), 50, 70)
    for bar in (8, 16):
        S.put('cym', drum('swell'), bar * 4 - 2.5 / S.beat, .8, 0, 0)
        S.put('cym', drum('crash', bar), bar * 4, [.5, .9][bar == 16], .2)
        S.put('drum', drum('boom'), bar * 4, .9, 0)
    return dict(menu_loop=S.mix(dict(felt=dict(l=-20, rev=.35), bass=dict(l=-23, rev=.02), harp=dict(l=-26, rev=.35, dly=(.75, .25)), horn=dict(l=-20.5, rev=.4), vln=dict(l=-20, rev=.4, eq=(('pk', 3000, 1, -2),)),
                                     choir=dict(l=-23, rev=.5), pad=dict(l=-26, rev=.3, eq=(('hp', 150, .7, 0),)), str=dict(l=-24, rev=.4), drum=dict(l=-24, rev=.3), cym=dict(l=-29, rev=.2))))


# ------------------------------------------------------------------ stingers
def fade(x, d, f):
    n = N(d)
    x = x[:n].copy()
    x[-N(f):] *= (.5 + .5 * np.cos(np.pi * np.arange(N(f)) / N(f)))[:, None]
    return x


def st_victory():
    S = Song(112, 3, 11, extra=5)
    mot = 'D4:.5 A4:.75 C#5:.75 B4:.25 A4:.25 E5:1.5 F#5:4'
    lead(S, 'br', seq(mot), 0, lambda m, d, p: brass(m, d * .95, .9, .02, .3, 4) + .8 * brass(m - 12, d * .95, .9, .02, .3, 4))
    lead(S, 'vln', up(seq(mot), 12), 0, lambda m, d, p: section(m, d * .97, .03, .4, 1.3, 8))
    for m in (38, 45, 50, 54, 57): S.put('str', section(m, 2. * S.beat, .05, .2, 1., 6), 0)
    for m in (43, 50, 55, 59): S.put('str', section(m, 2. * S.beat, .1, .2, 1.1, 6), 2)
    for m in (38, 45, 50, 57, 62, 66): S.put('str', section(m, 4 * S.beat, .04, 1.2, 1.2, 6), 4)
    for m in (62, 66, 69, 74): S.put('ch', choir(m, 4 * S.beat, .08, 1.2, 'a'), 4)
    for b, k, g in ((0, 'taiko', .9), (2, 'taiko', .7), (3, 'taiko', .5), (3.25, 'taiko', .6), (3.5, 'taiko', .7), (3.75, 'taiko', .9), (4, 'boom', 1), (4, 'taiko', 1)):
        S.put('dr', drum(k, 1), b, g, 0, 0)
    S.put('cy', drum('crash', 2), 4, 1, 0, 0)
    for i, m in enumerate((74, 78, 81, 86, 90, 93)): S.put('ce', celesta(m, 7), 4 + i * .125, 1, .5 - i * .2)
    x = S.mix(dict(br=dict(l=-17, rev=.3), vln=dict(l=-21, rev=.35), str=dict(l=-21, rev=.35), ch=dict(l=-22, rev=.4), dr=dict(l=-19, rev=.3), cy=dict(l=-25, rev=.2), ce=dict(l=-26, rev=.4)))
    return fade(master([x], -13)[0], 6., 1.6)


def st_anomaly():
    S = Song(60, 2, 12, extra=3)
    r = np.random.default_rng(5)
    n = N(1.6)
    sw = tvf(np.stack([white(n, r), white(n, r)], 1), 200 * 2 ** (5 * (T(1.6) / 1.6) ** 2), 2.5, 'bp') * ((T(1.6) / 1.6) ** 2)[:, None] * 4
    S.put('sw', sw, 0, 1, None, 0)
    for m in (38, 44, 50, 51, 56, 62, 63): S.put('st', section(m, 1.45, 1.4, .1, 1.3, 6, 25, .006), .1, 1, None, 0)
    for m in (26, 32, 38, 39): S.put('br', brass(m, 1.8, 1., .02, 1.4, 4, .35), 1.6, 1, None, 0)
    for m in (62, 68, 73, 74): S.put('ch', choir(m, 1.6, .04, 1.4, 'a', 5) * (2 ** 0), 1.6, 1, None, 0)
    S.put('dr', drum('boom'), 1.6, 1, 0, 0)
    S.put('dr', drum('snarebig'), 1.6, .5, 0, 0)
    for i, k in enumerate((0, 6, 11, 10, 9, 13, 6, 1, 0)):      # corrupted motif, clock failing
        f = mtof(74 + k) * (1 - .04 * i * T(.2) / .2)
        S.put('chip', crush(pulse(f, N(.2), .25) * dec(.2, .3), 16000 * .78 ** i, 4), 1.9 + .13 * i * (1 + .05 * i), .9, .6 * (-1) ** i, 0)
    x = S.mix(dict(sw=dict(l=-22, rev=.2), st=dict(l=-20, rev=.3), br=dict(l=-16, rev=.35, sat=2), ch=dict(l=-21, rev=.5), dr=dict(l=-18, rev=.3), chip=dict(l=-22, rev=.35, dly=(.25, .3))))
    return fade(master([x], -13)[0], 5.4, 1.6)


def st_suit():
    S = Song(128, 2, 13, extra=4)
    for i, (b, m) in enumerate(((0, 38), (.75, 38), (1.5, 38), (2, 41), (2.5, 43), (3, 45), (3.5, 48))):
        S.put('ba', bass(m - 12, .4 * S.beat, 'reese', 9), b, 1, 0, 0)
        for q in (12, 19): S.put('br', brass(m + q, .35 * S.beat, .85, .015, .1), b, 1, None, 0)
        S.put('dr', drum('taiko', i), b, .8, 0, 0)
    for s in range(16): S.put('sp', spicc(62 + [0, 7, 12, 7][s % 4] + s // 4 * 2, 5 + s // 4), s / 4, 1, None, 0)
    S.put('cy', drum('swell'), 4 - 2.5 / S.beat, 1, 0, 0)
    mot = 'D5:.5 A5:.75 C#6:.75 B5:.25 A5:.25 E6:4'
    lead(S, 'le', seq(mot), 4, lambda m, d, p: section(m, d * .97, .02, .7, 1.3, 8) + brass(m - 12, d * .97, .9, .02, .7, 4))
    for m in (26, 38, 45, 50, 54, 57, 62): S.put('st', section(m, 2.5 * S.beat, .02, .2, 1.2, 6), 4)
    for m in (28, 40, 47, 52, 56, 59, 64): S.put('st', section(m, 4 * S.beat, .05, 1.2, 1.2, 6), 6.5)
    for k, g in (('boom', 1), ('taiko', 1), ('snarebig', .7)): S.put('dr', drum(k), 4, g, 0, 0)
    S.put('dr', drum('boom'), 6.5, .8, 0, 0)
    S.put('cy', drum('crash'), 4, 1, 0, 0)
    x = S.mix(dict(ba=dict(l=-19, rev=.03), br=dict(l=-19, rev=.2), sp=dict(l=-24, rev=.2), dr=dict(l=-18, rev=.25), cy=dict(l=-25, rev=.2), le=dict(l=-17, rev=.35), st=dict(l=-21, rev=.3)))
    return fade(master([x], -13)[0], 5.6, 1.7)


# ------------------------------------------------------------------ registry. pairs are rendered once and cached on disk
def pair(fn, target, dark=0.):
    def gen(r, v, _fn=fn, _t=target):
        d = _fn()
        k = list(d)
        out = master([d[q] for q in k], _t, dark=dark)
        return dict(zip(k, out))
    return gen


SONGS = dict(explore=(explore, -15, ('explore_base', 'explore_top')), combat=(combat, -13, ('combat_base', 'combat_top')), boss=(boss, -12.5, ('boss_base', 'boss_top')),
             race=(race, -13, ('race_loop',)), arcade=(arcade, -15, ('arcade_loop',)), voxel=(voxel, -18, ('voxel_music',)), menu=(menu, -15.5, ('menu_loop',)))
for nm, (fn, tg, names) in SONGS.items():
    for q in names:
        CLIPS[q] = dict(fn=pair(fn, tg, -1.5 if nm == 'voxel' else 0.), v=0, peak=0, gain=.7, kind='music', loop=True, group=nm)
for nm, fn in (('stinger_victory', st_victory), ('stinger_anomaly', st_anomaly), ('stinger_suit', st_suit)):
    CLIPS[nm] = dict(fn=lambda r, v, f=fn: {None: f()}, v=0, peak=0, gain=.8, kind='music', loop=False, group=nm)
