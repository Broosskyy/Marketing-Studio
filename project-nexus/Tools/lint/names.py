"""Checks names used in C# against the real files: sounds, models, materials, clips, anchors, items, icons, input actions, resources and model nodes. Run: python3 names.py"""
import glob, json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, '..')); import nxm
A = os.path.join(H, '../../Unity/Assets/Nexus'); R = A+'/Resources'; src = {os.path.relpath(f, A): open(f).read() for f in glob.glob(A+'/Runtime/**/*.cs', recursive=True)+glob.glob(A+'/Core/*.cs')}; bad = 0
def report(kind, name, f): global bad; bad += 1; print(f'{kind:9} {name:28} {f}')
def uses(rx): return sorted({(m.group(1), f) for f, t in src.items() for m in re.finditer(rx, t)})
snd = {c['name'] for c in json.load(open(R+'/Audio/audio.json'))['clips']}; grp = snd | {re.sub(r'_\d+$', '', n) for n in snd}
for n, f in uses(r'Sfx\.(?:Play|Ui|Loop|Song|Audition)\("([a-z0-9_]+)"')+uses(r'Sfx\.Song\("[a-z0-9_]+", "([a-z0-9_]+)"')+uses(r'[Ss]ound\w* = "([a-z0-9_]+)"'):
    if n not in grp: report('sound', n, f)
for n, f in uses(r'Sfx\.Play\([^;"]*\? "[a-z0-9_]+" : "([a-z0-9_]+)"'):
    if n not in grp: report('sound?', n, f)
mod = {os.path.relpath(p, R+'/Models')[:-4] for p in glob.glob(R+'/Models/*/*.nxm')}; allm = '|'.join({m.split('/')[0] for m in mod})
for n, f in uses(r'"((?:%s)/[a-z0-9_]+)"' % allm):
    if n not in mod and not n.endswith('_'): report('model', n, f)
nodes = set(); mats = set(json.load(open(R+'/Data/materials.json')).keys()); mj = json.load(open(R+'/Data/materials.json'));
if isinstance(mj, dict) and len(mj) < 4: mats = {m['name'] for m in next(v for v in mj.values() if isinstance(v, list))}
for q in glob.glob(R+'/Data/people/*.json'): mats |= {m['name'] for m in json.load(open(q))['materials']}
used = set()
for m in mod:
    h, _, _ = nxm.load(f'{R}/Models/{m}.nxm'); nodes |= {n['name'] for n in h['nodes']}; used |= {(s['mat'], m) for k in h['meshes'] for s in k['subs'] if not k['name'].startswith('col_')}
for n, m in sorted(used):
    if n not in mats: report('material', n, m)
for n, f in uses(r'Kit\.Mat\("([a-z0-9_]+)"\)'):
    if n not in mats: report('material', n, f)
an = {a['name'] for a in json.load(open(R+'/Data/layout.json'))['anchors']}
for n, f in uses(r'\.(?:Node|At)\("([a-z0-9_]+)"[,)]'):
    if n not in nodes and n not in an and not f.endswith('World.cs') and not n.endswith('_'): report('node', n, f)
b = open(R+'/Anims/heroes.bytes', 'rb').read(); import struct; k, = struct.unpack('<i', b[4:8]); clips = {c['name'] for c in json.loads(b[8:8+k])['clips']}
for n, f in uses(r'(?:Rig|rig|r|giver)\.(?:Play|Do|Hold)\("([a-z0-9_]+)"'):
    if n not in clips and not n.endswith('_') and not re.fullmatch(r'ch\d?', n): report('clip', n, f)
for n, f in uses(r'World\.(?:On|At|Yaw|Has)\("([a-z0-9_]+)"\)')+uses(r'Anchor = "([a-z0-9_]+)"'):
    if n not in an: report('anchor', n, f)
items = set(re.findall(r'(?:Id = |I\()"([a-z0-9_]+)"', src['Core/Items.cs'])) | {'credits', 'heart'}
for n, f in uses(r'(?:Profile\.(?:Add|Owns|Count|Remove|Equip)|Pickup\.Drop|Catalog\.Get)\("([a-z0-9_]+)"'):
    if n not in items: report('item', n, f)
ic = set(open(R+'/UI/icons.txt').read().split())
for n, f in uses(r'(?:Glyph\([^,"]+(?:\([^)]*\))?, |Icon\()"([a-z]+)"')+uses(r'Mark\.Add\([^,]+, "[^"]+", "([a-z]+)"')+uses(r'o\.K\("[a-z0-9]+", "([a-z]+)"'):
    if n not in ic: report('icon', n, f)
act = set(re.findall(r'\bB\("([a-z0-9_]+)"', src['Runtime/Game/Controls.cs']))
for n, f in uses(r'Controls\.(?:Down|Held|Up|Raw|Key|Press|Keep)\("([a-z0-9_]+)"')+uses(r'o\.K\("([a-z0-9]+)"'):
    if n not in act and n not in ('skill', 'weapon1'): report('input', n, f)     # the number is added later
sh = {re.search(r'Shader "Nexus/(\w+)"', open(p).read()).group(1) for p in glob.glob(R+'/Shaders/*.shader')}
for n, f in uses(r'Kit\.Sh\("(\w+)"\)'):
    if n not in sh: report('shader', n, f)
ev = {n for call in re.findall(r'Report\(([^;]*?)\);', ' '.join(src.values())) for n in re.findall(r'"([a-z]+)"', call)}
for n, f in uses(r'Event = "([a-z]+)"')+uses(r'\("[^"]+", "([a-z]+)", \d+, \d+\)'):
    if n not in ev and n != 'kill': report('event', n, f)
print('problems:', bad); sys.exit(bool(bad))
