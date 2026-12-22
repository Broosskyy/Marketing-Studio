"""Static harmony check: bar lengths, and long melody notes that rub a semitone against the chord."""
import re, music
from music import *
NN = 'C C# D Eb E F F# G Ab A Bb B'.split()
src = open(music.__file__).read()
def test(name, mel, prog):
    P = bars(prog)
    names = prog.split()
    for i, part in enumerate([q for q in mel.split('|') if q.strip()]):
        L = sum(float(t.split(':')[1]) for t in part.split())
        if abs(L - 4) > 1e-6: print(name, 'bar', i, 'length', L)
    for b, m, k in seq(mel):
        if m is None or k < 1: continue
        for bar in range(int(b // 4), int((b + k - .01) // 4) + 1):
            p = P[bar][0]
            if m % 12 in p: continue
            rub = [NN[q] for q in p if (m - q) % 12 == 1]
            print(f'{name:9s} bar {bar+1} {names[bar]:9s} {NN[m%12]:2s} x{k}', 'non chord', 'SEMITONE over ' + rub[0] if rub else '')
g = lambda s: ' '.join(s.split())
ex = EX.split(); cb = CB.split()
test('exA', THEME_A, ' '.join(ex[:8])); test('exA2', THEME_A2, ' '.join(ex[8:16])); test('exB', THEME_B, ' '.join(ex[16:24])); test('exC', THEME_C, ' '.join(ex[24:]))
test('exhorn', 'F#4:4 | E4:2 G#4:2 | D4:4 | C#4:2 E4:2 | D4:4 | C#4:4 | F#4:4 | E4:2 D4:2', ' '.join(ex[8:16]))
test('exfelt', 'B4:1 D5:1.5 F#5:1.5 | -:4 | C#5:.5 E5:.5 A5:3 | -:4 | G4:1 D5:1.5 F#5:1.5 | -:4 | -:2 F#5:1 E5:1 | D5:4', ' '.join(ex[16:24]))
test('cbA', 'A5:3 G5:.5 A5:.5 | F5:2 E5:2 | D5:3 E5:.5 F5:.5 | E5:2 G5:2 | A5:3 G5:.5 A5:.5 | D6:2 C6:2 | Bb5:3 A5:1 | G5:2 E5:2', ' '.join(cb[:8]))
test('cbB', CM_B, ' '.join(cb[8:16])); test('cbC', CM_C, ' '.join(cb[16:24])); test('cbD', CM_D, ' '.join(cb[24:]))
body = src[src.index('def race'):]
S = {k: re.search(rf"    {k} = '([^']+)'", body).group(1) for k in ('H1', 'H2', 'BB', 'JU')}
rp = re.search(r"P = bars\('([^']+)'\)", body).group(1).split()
test('race H1', S['H1'], ' '.join(rp[8:12])); test('race H2', S['H2'], ' '.join(rp[12:16])); test('race BB', S['BB'], ' '.join(rp[16:24])); test('race JU', S['JU'], ' '.join(rp[32:]))
body = src[src.index('def arcade'):]
S = {k: re.search(rf"    {k} = '([^']+)'", body).group(1) for k in ('A1', 'A2', 'A3', 'B')}
ap = re.search(r"P = bars\('([^']+)'\)", body).group(1).split()
test('arc A', S['A1'] + S['A2'], ' '.join(ap[:8])); test('arc A3', S['A1'] + S['A3'], ' '.join(ap[24:])); test('arc B', S['B'], ' '.join(ap[16:24]))
body = src[src.index('def voxel'):]
S = {k: re.search(rf"    {k} = '([^']+)'", body).group(1) for k in ('M', 'M2', 'M3')}
vp = re.search(r"P = bars\('([^']+)'\)", body).group(1).split()
test('voxel', S['M'] + S['M2'] + S['M3'], ' '.join(vp))
