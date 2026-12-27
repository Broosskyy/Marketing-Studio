#!/usr/bin/env python3
"""Foto-Materialien (Poly Haven, CC0) holen und als Kachelstreifen fuer Godot packen: pack-stoffe.py <Zwischenordner>"""
import io, json, os, subprocess, sys
import numpy as np
from PIL import Image
Z = sys.argv[1]; ZIEL = os.path.join(os.path.dirname(__file__), '../godot/data/')
# Reihenfolge = Ebene im Shader (common.gdshaderinc)
S = ['asphalt_04', 'concrete_pavers_02', 'painted_plaster_wall', 'red_brick_03', 'rustic_stone_wall', 'leafy_grass', 'gravel_ground_01', 'forest_leaves_03', 'grey_roof_tiles_02', 'clay_roof_tiles_02']
def hol(n, a):
    p = f'{Z}/{n}_{a}.jpg'
    if not os.path.exists(p): subprocess.run(['curl', '-sf', '-m', '60', '-A', 'Mozilla/5.0', '-o', p, f'https://dl.polyhaven.org/file/ph-assets/Textures/jpg/1k/{n}/{n}_{a}_1k.jpg'], check=True)
    return Image.open(p).convert('RGB')
lin = lambda a: np.where(a <= .04045, a / 12.92, ((a + .055) / 1.055) ** 2.4)
mittel = []; os.makedirs(ZIEL + 'g', exist_ok=True)
gross = {512: ZIEL, 1024: ZIEL + 'g/'}; farbe = []; relief = []
for n in S:
    d, nr, r = hol(n, 'diff'), hol(n, 'nor_gl'), hol(n, 'rough'); a = np.asarray(d, float) / 255; mittel.append(lin(a).mean((0, 1)))
    farbe.append(d); relief.append(Image.merge('RGB', (nr.getchannel(0), nr.getchannel(1), r.getchannel(0))))
for g, ziel in gross.items():
    for name, L, q in (('farbe', farbe, 88), ('relief', relief, 90)):
        teile = []
        for b in L: f = io.BytesIO(); b.resize((g, g), Image.LANCZOS).save(f, 'WEBP', quality=q, method=6); teile.append(f.getvalue())
        with open(f'{ziel}stoff_{name}.bin', 'wb') as o:
            for t in teile: o.write(len(t).to_bytes(4, 'little') + t)
        print(g, name, sum(map(len, teile)) // 1024, 'KB')
print('const vec3 SM[%d] = vec3[%d](%s);' % (len(S), len(S), ', '.join('vec3(%.4f, %.4f, %.4f)' % tuple(m) for m in mittel)))
