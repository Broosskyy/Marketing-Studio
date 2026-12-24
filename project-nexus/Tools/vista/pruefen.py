"""Checks before handing over: every picture and every link in the two documents and on the page exists, sizes, no private paths. Usage: py -3.14 pruefen.py"""
import os, re, glob, sys
DOCS = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))).replace('\\', '/')+'/Docs/OverhaulV2/'; bad = 0
def say(*a): global bad; bad += 1; print('  !', *a)
used = set()
for f in ('NEW_PLAYER_EXPERIENCE.md', 'WORLD_AND_REGION_CONCEPTS.md', 'welten/uebersicht.html'):
    t = open(DOCS+f, encoding='utf8').read(); base = os.path.dirname(DOCS+f)
    L = re.findall(r'\]\(([^)\s]+)\)', t) if f.endswith('.md') else re.findall(r'(?:src|href)="([^"]+)"', t)
    for l in sorted(set(L)):
        if re.match(r'https?:|#|mailto:', l):
            if l.startswith('#') and f.endswith('html') and f'id="{l[1:]}"' not in t: say(f, 'anchor missing', l)
            elif l.startswith('http'): say(f, 'outside link', l)
            continue
        p = os.path.normpath(os.path.join(base, l.split('#')[0])).replace('\\', '/')
        if not os.path.exists(p): say(f, 'missing', l)
        elif p.endswith('.jpg'): used.add(p)
    for w in re.findall(r'(?i)[a-z]:[\\/](?:users|nexus)[^\s"<)]*|\\\\users\\\\|URTEIL_[A-Z]+|TODO', t): say(f, 'private path or open place', w)
    print(f, len(L), 'links,', len(re.findall(r'\r\n', open(DOCS+f, encoding='utf8', newline='').read())), 'CRLF')
have = {p.replace('\\', '/') for d in ('welten', 'einstiege') for p in glob.glob(DOCS+d+'/*')}; pics = {p for p in have if p.endswith('.jpg')}
import marke; [say('mark Entwurf missing', os.path.basename(p)) for p in marke.concepts() if not marke.marked(p)]; [say(os.path.basename(p), 'over 800 KB') for p in pics if os.path.basename(p).startswith('bogen_') and os.path.getsize(p) > 800*1024]
print(len(pics), 'pictures,', round(sum(map(os.path.getsize, pics))/1e6, 1), 'MB, not linked:', sorted(os.path.basename(p) for p in pics-used)); print('all good' if not bad else f'{bad} findings'); sys.exit(bad > 0)
