"""Check before handing over: python pruefe.py   Every link of the catalogue, the table and the page leads to a file, the pictures stay small enough, nothing private is in the texts."""
import glob, os, re, sys, urllib.parse
from PIL import Image
D = os.path.abspath(os.path.dirname(os.path.abspath(__file__))+'/../../Docs/OverhaulV2'); F = D+'/figuren'; bad = []; n = 0; used = set()
for p in (D+'/CHARACTER_DIVERSITY_CATALOG.md', F+'/PRUEFTABELLE.md', F+'/uebersicht.html'):
    t = open(p, encoding='utf8').read(); L = re.findall(r'\]\(([^)\s]+)\)', t) if p.endswith('md') else re.findall(r'(?:src|href)="([^"]+)"', t); k = 0
    for l in L:
        if re.match(r'https?:|mailto:|#', l): continue
        q = os.path.normpath(os.path.join(os.path.dirname(p), urllib.parse.unquote(l.split('#')[0]))); k += 1; used.add(q)
        if not os.path.isfile(q): bad.append((os.path.basename(p), l))
    n += k; print(os.path.basename(p), k, 'links')
P = sorted(glob.glob(F+'/*.jpg')+glob.glob(F+'/*.png')); size = sum(map(os.path.getsize, P)); small = [os.path.basename(p) for p in P if re.match(r'[A-Z]\d+_', os.path.basename(p)) and Image.open(p).height < 1200]; one = [p for p in P if re.match(r'[A-Z]\d+_', os.path.basename(p))]
priv = [(os.path.basename(p), m) for p in glob.glob(F+'/*.md')+glob.glob(F+'/*.html')+[D+'/CHARACTER_DIVERSITY_CATALOG.md'] for m in re.findall(r'[A-Za-z]:[\\/][^\s"<)]*|file:/+', open(p, encoding='utf8').read())]; meta = [os.path.basename(p) for p in P if Image.open(p).getexif()]
print(n, 'links, broken:', bad or 'none'); print(len(P), 'pictures', round(size/1e6, 1), 'MB;', len(one), 'single beings, lower than 1200 px:', small or 'none'); print('private paths:', priv or 'none', '; pictures with camera data:', meta or 'none'); print('not linked anywhere:', [os.path.basename(p) for p in P if os.path.normpath(p) not in used] or 'none')
sys.exit(bool(bad or priv or meta or small or size > 45e6 or len(one) != 88))
