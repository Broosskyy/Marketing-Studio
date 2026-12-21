"""Static project integrity tests. No Unity runtime or renderer is involved."""
from pathlib import Path
import math, re, struct, json, os

root=Path(__file__).resolve().parents[2]
os.chdir(root)
assets=Path('Assets')
guids={}
for path in assets.rglob('*'):
    if path.suffix=='.meta': continue
    metadata=Path(str(path)+'.meta').read_text()
    guid=re.search(r'^guid: ([0-9a-f]{32})$',metadata,re.M)[1]
    assert guid not in guids, (guids[guid],path)
    guids[guid]=path
def target(path):
    guid=re.search(r'guid: ([0-9a-f]{32})',path.read_text())[1]
    return guids[guid]
scene=target(Path('ProjectSettings/EditorBuildSettings.asset'))
assert target(scene)==assets/'Code/Harbour.cs'
source=(assets/'Code/Harbour.cs').read_text()
names=re.findall(r'"(\w+)"',source.split('string[] names=')[1].split(';')[0])
art=list((assets/'Resources/Art').glob('*.bytes'))
assert sorted(names)==sorted(p.stem for p in art)
count=0
for path in art:
    data=path.read_bytes()
    n,index=struct.unpack_from('<ii',data)
    assert 0<n<65536 and index>0 and index%3==0 and len(data)==8+n*16+index*2
    count+=index//3
    vertices=list(struct.iter_unpack('<3f4B',data[8:8+n*16]))
    for x,y,z,r,g,b,a in vertices:
        assert all(math.isfinite(s) for s in (x,y,z)) and a==255
    for face in struct.iter_unpack('<3H',data[8+n*16:]):
        assert len(set(face))==3 and max(face)<n
        a,b,c=(vertices[i] for i in face)
        u=[b[i]-a[i] for i in range(3)]
        v=[c[i]-a[i] for i in range(3)]
        assert any(abs(u[i]*v[i-1]-v[i]*u[i-1])>1.e-11 for i in range(3))
print(f'Scene and {len(guids)} GUIDs checked. {len(art)} assets / {count} triangles')
godot=root.parent/'godot/world/salvage.tres'
if godot.exists():
    code=(assets/'Code/Expedition.cs').read_text()
    for src,key in [('PackedStringArray','Names'),('PackedInt32Array','Prices')]:
        reference=json.loads('['+godot.read_text().split(src+'(')[1].split(')')[0]+']')
        values=json.loads('['+code.split(key+' = {')[1].split('}')[0]+']')
        assert values==reference
    print('All eleven names and prices match Godot')
else:
    print('No sibling Godot project, catalogue comparison skipped')
