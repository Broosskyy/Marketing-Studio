#!/usr/bin/env python3
"""Bahngleise aus einem Overpass-Abzug (JSON mit nodes/geometry) nach godot/data/gleise.json: pack-gleise.py <osm.json>"""
import json, math, os, sys
LA, LO = 50.3632, 7.3110
f = lambda a, b: ((b - LO) * 111320 * math.cos(math.radians(LA)), -(a - LA) * 111260)
E = json.load(open(sys.argv[1]))['elements']; N = {e['id']: (e['lat'], e['lon']) for e in E if e['type'] == 'node' and 'lat' in e}
W = []
for e in E:
    if e['type'] != 'way' or e.get('tags', {}).get('railway') != 'rail': continue
    p = [f(q['lat'], q['lon']) for q in e.get('geometry', []) if q] or [f(*N[i]) for i in e.get('nodes', []) if i in N]
    if len(p) > 1: W.append((e['tags'].get('name', ''), p))
# Hauptstrecke aus den benannten Stuecken zusammenhaengen
T = [p for n, p in W if n]; k = max(T, key=len); T.remove(k); k = list(k)
while True:
    for q in T:
        d = lambda a, b: math.dist(a, b) < 1
        if d(q[0], k[-1]): k += q[1:]
        elif d(q[-1], k[-1]): k += q[::-1][1:]
        elif d(q[-1], k[0]): k = q[:-1] + k
        elif d(q[0], k[0]): k = q[::-1][:-1] + k
        else: continue
        T.remove(q); break
    else: break
innen = lambda p: -5300 < p[0] < 2000 and -6800 < p[1] < 1250
r = lambda P: [round(v, 1) for p in P for v in p]
k = [p for p in k if innen(p)]
neben = [[p for p in q if innen(p)] for n, q in W if not n]
json.dump({'strecke': r(k), 'neben': [r(q) for q in neben if len(q) > 1]}, open(os.path.join(os.path.dirname(__file__), '../godot/data/gleise.json'), 'w'), separators=(',', ':'))
print(len(k), 'Punkte', k[0], k[-1], sum(math.dist(a, b) for a, b in zip(k, k[1:])) // 1, 'm', len(neben))
