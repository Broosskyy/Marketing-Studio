"""Halbe Luftbilder fuers Handy: data/a (1024) -> data/b (512). Spart dort Rechenzeit beim Nachladen und Datenmenge."""
import os, glob
from multiprocessing import Pool
from PIL import Image
W = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'godot', 'data')
def tu(f):
    im = Image.open(f).convert('RGB'); g = im.size[0]
    if g > 512: im = im.resize((512, 512), Image.LANCZOS)
    im.save(f.replace('/a/', '/b/'), 'WEBP', quality=80, method=6); return g
if __name__ == '__main__':
    os.makedirs(W + '/b', exist_ok=True); L = sorted(glob.glob(W + '/a/*.bin'))
    with Pool(3) as p: g = p.map(tu, L, 8)
    print(len(L), 'Kacheln', {x: g.count(x) for x in set(g)}, sum(os.path.getsize(f) for f in glob.glob(W + '/b/*.bin')) // 1000, 'kB')
