"""Karten und Rinde fuer Godot packen: python3 pack_natur.py <karten> <zwischenordner> <godot/data/natur>"""
import sys, io, os, subprocess, numpy as np
from PIL import Image
from scipy import ndimage
K, Z, O = sys.argv[1:4]
def rand(a):  # Farbe unter durchsichtigen Stellen von den Nachbarn holen, sonst gibt es dunkle Saeume
    m = a[..., 3] > 140; i = ndimage.distance_transform_edt(~m, return_distances=False, return_indices=True); b = a.copy(); b[..., :3] = a[..., :3][tuple(i)]; return b
def hol(n, art):
    p = f'{Z}/{n}_{art}.jpg'
    if not os.path.exists(p): subprocess.run(['curl', '-sf', '-m', '60', '-A', 'Mozilla/5.0', '-o', p, f'https://dl.polyhaven.org/file/ph-assets/Textures/jpg/1k/{n}/{n}_{art}_1k.jpg'], check=True)
    return Image.open(p).convert('RGB')
def pack(name, L, g, q):
    with open(f'{O}/{name}.bin', 'wb') as o:
        for b in L: f = io.BytesIO(); b.resize((g, g), Image.LANCZOS).save(f, 'WEBP', quality=q, method=6); o.write(len(f.getvalue()).to_bytes(4, 'little') + f.getvalue())
        print(name, o.tell() // 1024, 'KB')
fa, re = [], []
for i in range(8): a = rand(np.asarray(Image.open(f'{K}/karte{i}_farbe.png').convert('RGBA'))); fa.append(Image.fromarray(a)); r = np.asarray(Image.open(f'{K}/karte{i}_relief.png').convert('RGBA')); re.append(Image.fromarray(rand(r)[..., :3])); m = a[..., 3] > 140; print(i, 'Mittel', a[m][:, :3].mean(0).round())
pack('karten', fa, 1024, 86); pack('karten_n', re, 512, 84); pack('karten_k', fa, 512, 84); n = 'bark_brown_02'; pack('rinde', [hol(n, 'diff'), hol(n, 'nor_gl')], 1024, 86)
