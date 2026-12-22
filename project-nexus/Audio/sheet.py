"""Contact sheet of log frequency spectrograms with waveform. sheet.py out.png cols clip [clip ...]"""
import sys, subprocess
import numpy as np
import dsp
SR = dsp.SR


def panel(nm, W=300, H=170, WH=34):
    b = dsp.decode(f'{dsp.OUT}/{nm}.ogg', 2).mean(1)
    n = len(b)
    nf = 2048
    c = np.linspace(0, n, W).astype(int)
    pad = np.pad(b, nf)
    fr = np.stack([pad[i + nf // 2:i + nf // 2 + nf] for i in c]) * np.hanning(nf)
    S = 20 * np.log10(np.abs(np.fft.rfft(fr)) / nf * 4 + 1e-7)
    f = np.geomspace(35, 18000, H)
    ix = f / SR * nf
    lo = np.floor(ix).astype(int)
    img = S[:, lo] * (1 - ix + lo) + S[:, lo + 1] * (ix - lo) + 4 * np.log2(f / 200).clip(0)
    v = np.clip((img.T[::-1] + 85) / 75, 0, 1)
    pal = np.array([[0, 0, 0], [40, 10, 90], [170, 30, 110], [250, 130, 40], [255, 255, 190]], float)
    rgb = np.stack([np.interp(v, np.linspace(0, 1, 5), pal[:, k]) for k in range(3)], -1)
    for g in (100, 1000, 10000):
        rgb[H - 1 - np.argmin(abs(f - g)), ::6] = 120
    wv = np.zeros((WH, W, 3)) + 20
    for x in range(W):
        s = b[c[x]:c[min(x + 1, W - 1)] + 1]
        if len(s):
            a, z = (WH / 2 - s.max() * WH / 2), (WH / 2 - s.min() * WH / 2)
            wv[int(max(a, 0)):int(min(z, WH - 1)) + 1, x] = (120, 220, 200)
    p = np.concatenate([rgb, wv], 0)
    p[:, -2:] = 255
    p[-2:] = 255
    return p


if __name__ == '__main__':
    out, cols, names = sys.argv[1], int(sys.argv[2]), sys.argv[3:]
    ps = [panel(n) for n in names]
    while len(ps) % cols: ps.append(ps[0] * 0)
    im = np.concatenate([np.concatenate(ps[i:i + cols], 1) for i in range(0, len(ps), cols)], 0).astype(np.uint8)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{im.shape[1]}x{im.shape[0]}',
                    '-i', 'pipe:0', '-frames:v', '1', out], input=im.tobytes(), check=True)
