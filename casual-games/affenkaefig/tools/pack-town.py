#!/usr/bin/env python3
"""Fasst gleiche Ecken zusammen: python3 tools/pack-town.py <Ordner von dump-town.cjs>. Danach macht godot/tools/bake.gd Netze daraus."""
import glob, json, os, sys
import numpy as np
D = sys.argv[1]; tot = [0, 0, 0]
def out(f, n, cols, idx): open(f, 'wb').write(np.array([n, len(idx)], '<u4').tobytes() + b''.join(c.astype('<f4').tobytes() for c in cols) + idx.astype('<u4').tobytes())
def uniq(a): _, i, inv = np.unique(np.round(a, 4), axis=0, return_index=True, return_inverse=True); return i, inv.reshape(-1)
for f in glob.glob(D + '/*.h'):
    a = np.fromfile(f, '<f4'); n = len(a) // 16; i, j = map(int, os.path.basename(f)[:-2].split('_')); p, nn, c, w, e = np.split(a, [n * 3, n * 6, n * 9, n * 13]); p = p.reshape(-1, 3) - np.array([i * 256, 0, j * 256], np.float32); m = np.concatenate([p, nn.reshape(-1, 3), np.clip(c, 0, 1).reshape(-1, 3) ** (1 / 2.2), w.reshape(-1, 4), e.reshape(-1, 3)], 1)
    k, inv = uniq(m); m = m[k]; inv = inv.reshape(-1, 3)[:, [0, 2, 1]].reshape(-1); out(f + 'p', len(m), [m[:, :3], m[:, 3:6], m[:, 6:9], m[:, 9:13], m[:, 13:16]], inv); tot[0] += len(m); tot[1] += len(inv)
for f in glob.glob(D + '/*.r'):
    a = np.fromfile(f, '<f4'); n = len(a) // 6; i, j = map(int, os.path.basename(f)[:-2].split('_')); p = a[:n * 3].reshape(-1, 3) - np.array([i * 256, 0, j * 256], np.float32); p[:, 1] = 0; r = a[n * 3:].reshape(-1, 6, 3).copy(); r[:, :, 1] -= np.floor(r[:, :, 1].min(1, keepdims=True) / 63) * 63; m = np.concatenate([p, r.reshape(-1, 3)], 1)
    k, inv = uniq(m)
    # Reihenfolge erhalten: Gehweg zuerst, dann nach Wichtigkeit
    o = np.argsort(k); rank = np.empty_like(o); rank[o] = np.arange(len(o)); m = m[k[o]]; inv = rank[inv].reshape(-1, 3)[:, [0, 2, 1]].reshape(-1); out(f + 'p', len(m), [m[:, :3], m[:, 3:6]], inv); tot[2] += len(m)
print('Ecken Haeuser', tot[0], 'Dreiecke', tot[1] // 3, 'Ecken Strassen', tot[2])
