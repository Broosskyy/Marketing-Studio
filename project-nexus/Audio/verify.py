"""Measure the shipped OGG files: verify.py [prefix ...]"""
import sys, os, signal
if hasattr(signal, "SIGPIPE"): signal.signal(signal.SIGPIPE, signal.SIG_DFL)      # Windows has no such signal
import numpy as np
import dsp
SR = dsp.SR


def channels(p):
    d = open(p, 'rb').read(80)
    return d[d.index(b'\x01vorbis') + 11]


def measure(nm, c):
    p = f'{dsp.OUT}/{nm}.ogg'
    if not os.path.exists(p):
        return nm, None
    b = dsp.decode(p, 2 if channels(p) == 2 else 1)
    b = b if b.ndim == 2 else b[:, None]
    m = b.mean(1)
    pk = np.abs(b).max()
    fr = m[:len(m) // 1024 * 1024].reshape(-1, 1024) if len(m) >= 1024 else m[None]
    e = np.sqrt((fr ** 2).mean(1))
    act = e > e.max() * .03
    rms = np.sqrt((fr[act] ** 2).mean())
    X = np.abs(np.fft.rfft(m)) ** 2
    f = np.fft.rfftfreq(len(m), 1 / SR)
    cen = (X * f).sum() / X.sum()
    bands = [X[(f >= a) & (f < z)].sum() / X.sum() * 100 for a, z in ((0, 120), (120, 500), (500, 2000), (2000, 6000), (6000, 22050))]
    dc = abs(b.mean(0)).max()
    att = np.argmax(np.abs(m)) / SR
    flags = []
    if pk >= .995: flags.append('CLIP')
    if dc > .003: flags.append('DC')
    if rms < .01: flags.append('QUIET')
    seam = ''
    if c['loop']:
        d = np.abs(np.diff(b, axis=0)).max(1)
        j = np.abs(b[0] - b[-1]).max()
        loc = np.concatenate([d[-2000:], d[:2000]])
        # second difference across the wrap compared with its neighbourhood
        w = np.concatenate([b[-3000:], b[:3000]])
        dd = np.abs(np.diff(w, 2, axis=0)).max(1)
        z = dd[2997:3001].max() / (np.percentile(dd, 99.5) + 1e-9)
        lv = [np.sqrt((s ** 2).mean()) for s in (b[-2205:], b[:2205])]
        seam = f'seam {j:.4f} vs p99 {np.percentile(loc, 99):.4f} d2x{z:.2f} lvl {20*np.log10((lv[1]+1e-6)/(lv[0]+1e-6)):+.1f}dB'
        if j > 1.5 * loc.max() or z > 1.6: flags.append('SEAM')
    if b.shape[1] == 2 and c['kind'] != 'ui':
        flags.append(f'corr{np.corrcoef(b.T)[0, 1]:.2f}')
    lead = np.argmax(np.abs(m) > .02 * pk) / SR
    if not c['loop'] and lead > .05: flags.append(f'LEAD{lead:.2f}')
    return nm, f'{len(b)/SR:6.2f}s pk{20*np.log10(pk):6.1f} rms{20*np.log10(rms):6.1f} K{dsp.loud(m):6.1f} cen{cen:6.0f} att{att:5.2f} [' + ' '.join(f'{q:3.0f}' for q in bands) + f'] {seam} {" ".join(flags)}'


if __name__ == '__main__':
    import build
    pre = sys.argv[1:]
    tot = 0
    for n, c in dsp.CLIPS.items():
        if pre and not any(n.startswith(p) for p in pre): continue
        _, s = measure(n, c)
        print(f'{n:18s}', s or 'MISSING')
    tot = sum(os.path.getsize(f'{dsp.OUT}/{f}') for f in os.listdir(dsp.OUT))
    print(f'{len(dsp.CLIPS)} clips, {tot/2**20:.1f} MiB')
