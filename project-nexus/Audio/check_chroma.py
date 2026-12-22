"""Do the rendered files contain the written harmony? Per bar chroma against the chord list."""
import numpy as np, dsp, music
from music import bars, EX, CB, BS
NN = 'C C# D Eb E F F# G Ab A Bb B'.split()
for f, prog, bpm in (('explore_base', EX, 96), ('explore_top', EX, 96), ('combat_base', CB, 128), ('combat_top', CB, 128), ('boss_base', BS, 140), ('boss_top', BS, 140)):
    x = dsp.decode(f'{dsp.OUT}/{f}.ogg', 2).mean(1)
    L = int(round(240 / bpm * dsp.SR)); ok = []; bad = []
    for i, (p, b, r) in enumerate(bars(prog)):
        s = x[i * L + L // 6:(i + 1) * L] ; X = np.abs(np.fft.rfft(s * np.hanning(len(s)), 2 ** 18)) ** 2
        fr = np.fft.rfftfreq(2 ** 18, 1 / dsp.SR); k = (fr > 90) & (fr < 1500)
        m = 69 + 12 * np.log2(fr[k] / 440); near = np.abs(m - np.round(m)) < .3
        c = np.bincount((np.round(m).astype(int) % 12)[near], X[k][near] / fr[k][near], 12)
        inn = sum(c[q] for q in set(p) | {b}) / c.sum(); ok.append(inn)
        if inn < .6: bad.append(f'{i+1}:{prog.split()[i]} ' + '/'.join(NN[q] for q in np.argsort(-c)[:4]))
    print(f, f'chord tone energy mean {np.mean(ok):.2f} min {min(ok):.2f}', bad)
