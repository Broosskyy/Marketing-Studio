#!/usr/bin/env python3
"""Wandelt eine Overpass-Antwort (OpenStreetMap, ODbL) in src/mapdata.js um: python3 tools/bake-map.py osm.json
Abfrage siehe README. Nullpunkt ist das Festivalgelaende auf dem Flugplatz, x = Osten, z = Sueden, Einheit 0,25 m."""
import base64, json, math, re, struct, sys
LAT0, LON0 = 50.3632, 7.3110
KX, KZ = 111320 * math.cos(math.radians(LAT0)), 111230
X0, X1, Z0, Z1 = -5200, 1900, -6700, 1250
els = json.load(open(sys.argv[1]))['elements']
P = lambda g: ((g['lon'] - LON0) * KX, -(g['lat'] - LAT0) * KZ)
inside = lambda p, m=0: X0 - m < p[0] < X1 + m and Z0 - m < p[1] < Z1 + m

def simplify(pts, tol):
    if len(pts) < 3: return pts
    (ax, ay), (bx, by) = pts[0], pts[-1]; l = math.hypot(bx - ax, by - ay); best, bi = 0, 0
    for i in range(1, len(pts) - 1):
        x, y = pts[i]; d = abs((bx - ax) * (ay - y) - (ax - x) * (by - ay)) / l if l > 1e-6 else math.hypot(x - ax, y - ay)
        if d > best: best, bi = d, i
    return simplify(pts[:bi + 1], tol)[:-1] + simplify(pts[bi:], tol) if best > tol else [pts[0], pts[-1]]
area = lambda p: sum(p[i - 1][0] * p[i][1] - p[i][0] * p[i - 1][1] for i in range(len(p))) / 2
def ring(g, tol):
    p = [P(x) for x in g if x]; 
    if len(p) > 2 and p[0] == p[-1]: p = p[:-1]
    if len(p) < 3: return None
    h = max(range(len(p)), key=lambda i: math.hypot(p[i][0] - p[0][0], p[i][1] - p[0][1])); p = simplify(p[:h + 1], tol)[:-1] + simplify(p[h:] + [p[0]], tol)[:-1]
    if len(p) < 3: return None
    return p if area(p) > 0 else p[::-1]
def stitch(ways):
    segs, out = [[P(x) for x in w if x] for w in ways if w], []
    while segs:
        cur = segs.pop()
        while math.dist(cur[0], cur[-1]) > 0.1:
            for i, s in enumerate(segs):
                if math.dist(s[0], cur[-1]) < 0.1: cur += segs.pop(i)[1:]; break
                if math.dist(s[-1], cur[-1]) < 0.1: cur += segs.pop(i)[::-1][1:]; break
            else: break
        out.append(cur)
    return out

names, ni = [], {}
def nid(n):
    if not n: return -1
    if n not in ni: ni[n] = len(names); names.append(n)
    return ni[n]
RT = dict(motorway=0, trunk=0, primary=1, secondary=1, tertiary=2, unclassified=2, motorway_link=2, trunk_link=2, primary_link=2, secondary_link=2, tertiary_link=2, residential=3, living_street=3, pedestrian=3, service=4, track=5, path=6, footway=6)
AT = dict(water=1, wood=2, forest=2, scrub=3, residential=4, farmland=5, meadow=6, grass=6, orchard=6, industrial=7, commercial=7, retail=7, quarry=8, cemetery=6, farmyard=4)
roads, builds, areas = [], [], []
ref = lambda s: int(re.match(r'\d+', s).group()) if s and re.match(r'\d+', s) else 0
for e in els:
    t = e.get('tags', {})
    if e['type'] == 'way' and 'geometry' in e:
        g = e['geometry']
        if t.get('building') or t.get('aeroway') == 'hangar':
            p = ring(g, 0.6)
            if not p or not inside(p[0]) or abs(area(p)) < 18: continue
            cx, cz = P(dict(lat=sum(x['lat'] for x in g) / len(g), lon=sum(x['lon'] for x in g) / len(g)))
            if cz < -3600 and cx > -3600: continue            # Nickenich
            if cx > 1250 and cz < -1700: continue             # Kruft
            k = t.get('building'); lv = ref(t.get('building:levels', ''))
            kind = 2 if k in ('church', 'chapel', 'cathedral', 'monastery') or t.get('amenity') == 'place_of_worship' else 1 if k in ('industrial', 'warehouse', 'commercial', 'retail', 'hangar', 'barn', 'farm_auxiliary', 'supermarket') or t.get('aeroway') == 'hangar' or area(p) > 700 else 3 if k in ('garage', 'garages', 'shed', 'roof', 'carport') or area(p) < 45 else 0
            if kind == 3 and area(p) < 26: continue
            builds.append((kind, min(lv, 9), p)); continue
        if t.get('highway') in RT or t.get('aeroway') in ('runway', 'taxiway'):
            ty = 7 if t.get('aeroway') == 'runway' else 8 if t.get('aeroway') == 'taxiway' else RT[t['highway']]
            if t.get('area') == 'yes': continue
            p = [P(x) for x in g]; run = []
            keep = {0, len(p) - 1}
            for q in p + [None]:
                if q and inside(q, 60): run.append(q)
                else:
                    if len(run) > 1: roads.append((ty, nid(t.get('name') or t.get('ref')), run))
                    run = []
            continue
        a = 9 if t.get('aeroway') == 'apron' else AT.get(t.get('natural')) or AT.get(t.get('landuse'))
        if t.get('aeroway') == 'aerodrome': a = 6
        if a:
            p = ring(g, 2.5)
            if p and any(inside(q, 200) for q in p) and abs(area(p)) > 150: areas.append((a, p))
    elif e['type'] == 'relation':
        a = AT.get(t.get('natural')) or AT.get(t.get('landuse'))
        if a:
            for r in stitch([m['geometry'] for m in e.get('members', []) if m.get('role') != 'inner' and 'geometry' in m]):
                r = simplify(r, 2.5)
                if len(r) > 2 and any(inside(q, 200) for q in r) and abs(area(r)) > 150: areas.append((a, r))
# Kreuzungspunkte behalten, sonst zerfaellt das Strassennetz
use = {}
q4 = lambda p: (round(p[0] * 4), round(p[1] * 4))
for _, _, p in roads:
    for x in p: use[q4(x)] = use.get(q4(x), 0) + 1
def keepnodes(p):
    out, last = [], 0
    for i in range(1, len(p)):
        if i == len(p) - 1 or use[q4(p[i])] > 1: out += simplify(p[last:i + 1], 0.5)[:-1]; last = i
    return out + [p[-1]]
clamp = lambda v: max(-32768, min(32767, v))
def pack(items, head):
    o = []
    for it in items:
        p = [q4(x) for x in it[-1]]; o += list(head(it)) + [len(p)] + [clamp(v) for x in p for v in x]
    return base64.b64encode(struct.pack('<%dh' % len(o), *o)).decode()
roads = [(a, b, keepnodes(p)) for a, b, p in roads]
areas.sort(key=lambda a: ({4: 0, 5: 1, 6: 2, 7: 3, 3: 4, 2: 5, 8: 6, 1: 8, 9: 7}[a[0]], -abs(area(a[1]))))
out = dict(box=[X0, X1, Z0, Z1], names=names, roads=pack(roads, lambda r: r[:2]), builds=pack(builds, lambda b: b[:2]), areas=pack(areas, lambda a: a[:1]))
open('src/mapdata.js', 'w').write('// Kartendaten (c) OpenStreetMap-Mitwirkende, ODbL 1.0. Erzeugt von tools/bake-map.py\nexport default ' + json.dumps(out, ensure_ascii=False, separators=(',', ':')) + ';\n')
print(len(roads), 'Strassen', len(builds), 'Gebaeude', len(areas), 'Flaechen', {k: len(v) // 1024 for k, v in out.items() if isinstance(v, str)})
for n, la, lo in (('Rathaus', 50.3723, 7.2802), ('Cyriakus', 50.3716, 7.2758), ('Lava-Dome', 50.3757, 7.2827), ('Brauerei', 50.3774, 7.2821), ('Lavakeller', 50.3781, 7.2847), ('Abtei', 50.4024, 7.2524), ('SeeMitte', 50.4125, 7.2700), ('Wingertsbergwand', 50.3914, 7.2752), ('Runway W', 50.3641, 7.3044), ('Runway O', 50.3679, 7.3264), ('EvKirche', 50.3752, 7.282)): print(n, [round(v) for v in P(dict(lat=la, lon=lo))])
