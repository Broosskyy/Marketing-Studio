"""Inspect .nxm files: node tree, triangle counts and bounds. Usage: nxm.py file.nxm [...]"""
import json, struct, sys, zlib
import array
def load(f):
    b = open(f, 'rb').read()
    if b[:4] == b'NXM2':                                    # byte planes, deflated: see Art/nx.py _pack
        n, size, _ = struct.unpack('<III', b[4:16]); a = zlib.decompress(b[16+n:], -15); r = bytearray(size); q = size//4
        for k in range(4): r[k::4] = a[k*q:k*q+q]
        b = b'NXM1'+struct.pack('<I', n)+b[16:16+n]+bytes(r)
    n, = struct.unpack('<I', b[4:8]); return json.loads(b[8:8+n]), b, 8+n
def bounds(f):
    h, b, s = load(f); out = []
    for nd in h['nodes']:
        if nd['mesh'] < 0: out.append((nd, None)); continue
        m = h['meshes'][nd['mesh']]; a = array.array('f'); a.frombytes(b[s+m['offset']:s+m['offset']+m['verts']*12])
        out.append((nd, [[round(fn(a[k::3]), 2) for k in range(3)] for fn in (min, max)]))
    return h, out
if __name__ == '__main__':
    for f in sys.argv[1:]:
        h, o = bounds(f); print(h['name'], sum(m['indices'] for m in h['meshes'])//3, 'tris')
        for n, b in o: print('  ', n['name'], 'parent', h['nodes'][n['parent']]['name'] if n['parent'] >= 0 else '-', [round(v, 2) for v in n['p']], b)
