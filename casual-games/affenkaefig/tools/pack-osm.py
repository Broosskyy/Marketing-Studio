#!/usr/bin/env python3
"""Echte Einzelheiten aus OpenStreetMap (ODbL): Lage der Geschaefte, Bushalte, Baenke, Hydranten, Denkmaeler, Museumslay.
Aufruf: python3 tools/pack-osm.py <Ordner mit *.osm von https://api.openstreetmap.org/api/0.6/map?bbox=...>  -> godot/data/echt.json
Namen von Geschaeften werden bewusst nicht uebernommen, nur Ort und Art; im Spiel heissen sie anders."""
import glob, json, math, os, sys, xml.etree.ElementTree as ET
KX = 111320 * math.cos(math.radians(50.3632)); N, W = {}, {}
for f in sorted(glob.glob(sys.argv[1] + '/*.osm')):
    for e in ET.parse(f).getroot():
        T = {t.get('k'): t.get('v') for t in e.findall('tag')}
        if e.tag == 'node': N[e.get('id')] = ((float(e.get('lon')) - 7.3110) * KX, -(float(e.get('lat')) - 50.3632) * 111230, T)
        elif e.tag == 'way': W[e.get('id')] = ([r.get('ref') for r in e.findall('nd')], T)
ART = {('shop', 'hairdresser'): 'friseur', ('shop', 'beauty'): 'friseur', ('shop', 'clothes'): 'mode', ('shop', 'shoes'): 'mode', ('shop', 'florist'): 'blumen', ('shop', 'tattoo'): 'tattoo', ('shop', 'optician'): 'optik', ('shop', 'jewelry'): 'optik',
       ('shop', 'stationery'): 'buch', ('shop', 'toys'): 'spiel', ('shop', 'kiosk'): 'kiosk', ('shop', 'sports'): 'mode', ('shop', 'electronics'): 'musik', ('shop', 'bakery'): 'cafe', ('shop', 'interior_decoration'): 'mode', ('shop', 'flooring'): 'rad', ('shop', 'vacant'): 'platten',
       ('shop', 'massage'): 'friseur', ('shop', 'gift'): 'buch', ('shop', 'hearing_aids'): 'musik', ('shop', 'medical_supply'): 'apo', ('amenity', 'pharmacy'): 'apo', ('amenity', 'bank'): 'bank', ('amenity', 'cafe'): 'cafe', ('amenity', 'fast_food'): 'imbiss', ('amenity', 'restaurant'): 'kneipe',
       ('amenity', 'pub'): 'kneipe', ('amenity', 'driving_school'): 'reise', ('amenity', 'post_office'): 'reise', ('amenity', 'library'): 'buch', ('office', 'insurance'): 'reise', ('office', 'estate_agent'): 'reise', ('craft', 'tailor'): 'mode', ('amenity', 'arts_centre'): 'platten'}
DING = {('amenity', 'bench'): 'bank', ('amenity', 'waste_basket'): 'eimer', ('emergency', 'fire_hydrant'): 'hydrant', ('amenity', 'post_box'): 'post', ('man_made', 'street_cabinet'): 'strom', ('amenity', 'recycling'): 'glas', ('amenity', 'fountain'): 'brunnen',
        ('historic', 'memorial'): 'denkmal', ('historic', 'monument'): 'denkmal', ('tourism', 'artwork'): 'kunst', ('man_made', 'cross'): 'kreuz', ('tourism', 'information'): 'info', ('man_made', 'flagpole'): 'fahne', ('amenity', 'bicycle_parking'): 'raeder', ('leisure', 'picnic_table'): 'picknick',
        ('man_made', 'mineshaft'): 'schacht', ('historic', 'locomotive'): 'lok', ('historic', 'mine_shaft'): 'goepel', ('historic', 'excavator'): 'bagger', ('man_made', 'crane'): 'kran', ('man_made', 'water_tap'): 'hahn', ('amenity', 'charging_station'): 'lader', ('amenity', 'vending_machine'): 'automat',
        ('barrier', 'bollard'): 'poller', ('barrier', 'block'): 'block', ('natural', 'stone'): 'stein', ('man_made', 'mast'): 'mast', ('man_made', 'chimney'): 'schlot', ('man_made', 'silo'): 'silo', ('leisure', 'playground'): 'spielplatz', ('barrier', 'lift_gate'): 'schranke'}
L, D, H, Z, seen = [], [], [], [], set()
def orte():
    for i, (x, z, t) in N.items(): yield x, z, t
    for i, (r, t) in W.items():
        p = [N[k] for k in r if k in N]
        if t and p: yield (min(q[0] for q in p) + max(q[0] for q in p)) / 2, (min(q[1] for q in p) + max(q[1] for q in p)) / 2, t
for x, z, t in orte():
    a = next((v for k, v in ART.items() if t.get(k[0]) == k[1]), None)
    if a and x < -1500: L.append([round(x, 1), round(z, 1), a])
    a = next((v for k, v in DING.items() if t.get(k[0]) == k[1]), None)
    if a:
        try: w = math.radians(float(t.get('direction', 'x')))
        except ValueError: w = None
        D.append([round(x, 1), round(z, 1), a, None if w is None else round(math.pi - w, 2)])
    if t.get('highway') == 'bus_stop' and t.get('name'): H.append([round(x, 1), round(z, 1), t['name'].split(' - ')[-1].split(', ')[-1].removesuffix(' A').removesuffix(' B')])
for r, t in W.values(): # gezeichnete Zaeune, Mauern und Hecken
    b = t.get('barrier'); p = [N[k][:2] for k in r if k in N]
    if b in ('fence', 'wall', 'hedge', 'retaining_wall') and len(p) > 1: Z.append([{'fence': 2, 'hedge': 0}.get(b, 1)] + [round(v, 1) for q in p for v in q])
o = dict(laeden=L, dinge=D, halte=H, zaeune=Z); p = os.path.join(os.path.dirname(__file__), '../godot/data/echt.json'); json.dump(o, open(p, 'w'), separators=(',', ':'), ensure_ascii=False)
print({k: len(v) for k, v in o.items()}, os.path.getsize(p), 'Byte')
