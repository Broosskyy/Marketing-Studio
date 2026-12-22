"""Pack the parts of MakeHuman we use (all CC0) into one file. Usage: human_pack.py <folder with mpfb2 and faceunits01>"""
import glob
import gzip
import json
import os
import sys
import numpy as np

SRC = sys.argv[1]
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'human_data', 'makehuman_cc0.npz')
FOLDERS = ('head', 'eyes', 'nose', 'mouth', 'cheek', 'chin', 'ears', 'forehead', 'eyebrows', 'neck', 'torso', 'hands', 'feet', 'arms', 'legs', 'hip', 'stomach', 'buttocks')


def target(path):
    opener = gzip.open if path.endswith('.gz') else open
    rows = [line.split() for line in opener(path, 'rt') if line.strip() and not line.startswith('#')]
    if not rows:
        return None
    return np.array([int(r[0]) for r in rows], np.uint16), np.array([[float(v) for v in r[1:4]] for r in rows], np.float32)


def obj(path):
    v, vt, faces, groups, group = [], [], [], [], ''
    for line in open(path):
        p = line.split()
        if not p:
            continue
        if p[0] == 'v':
            v.append([float(x) for x in p[1:4]])
        elif p[0] == 'vt':
            vt.append([float(x) for x in p[1:3]])
        elif p[0] == 'g':
            group = p[1]
        elif p[0] == 'f':
            c = [[int(x or 0)-1 for x in q.split('/')[:2]] for q in p[1:]]
            c = c+[c[-1]]*(4-len(c))
            faces.append(c)
            groups.append(group)
    return np.array(v, np.float32), np.array(vt, np.float32), np.array(faces, np.int32), np.array(groups)


def main():
    data = {}
    v, vt, f, g = obj(SRC+'/mpfb2/3dobjs/base.obj')
    names = sorted(set(g))
    data.update(v=v, vt=vt, f=f[..., 0], ft=f[..., 1], g=np.array([names.index(x) for x in g], np.uint8), gnames=np.array(names))
    index, count = [], 0
    ids, off = [], []

    def add(name, path):
        nonlocal count
        t = target(path)
        if t is None:
            return
        index.append((name, count, len(t[0])))
        ids.append(t[0])
        off.append(np.round(t[1]*10000).astype(np.int16))
        assert abs(t[1]).max() < 3.2, name
        count += len(t[0])

    base = SRC+'/mpfb2/targets/'
    for p in sorted(glob.glob(base+'macrodetails/*.gz')):
        n = os.path.basename(p)[:-10]
        if ('young' in n or 'old' in n) and 'cup' not in n:
            add('macro/'+n, p)
    for p in sorted(glob.glob(base+'macrodetails/proportions/*.gz')):
        n = os.path.basename(p)[:-10]
        if 'young' in n and 'averageweight' in n:
            add('prop/'+n, p)
    for p in sorted(glob.glob(base+'breast/*.gz')):
        n = os.path.basename(p)[:-10]
        if n.startswith('female-young') and 'averagemuscle-averageweight' in n:
            add('breast/'+n, p)
    for d in FOLDERS:
        for p in sorted(glob.glob(base+d+'/*.gz')):
            add(d+'/'+os.path.basename(p)[:-10], p)
    for p in sorted(glob.glob(SRC+'/faceunits01/targets/faceunits/*.target')):
        add('face/'+os.path.basename(p)[:-7], p)
    data['t_index'] = np.array([f'{n}|{a}|{c}' for n, a, c in index])
    data['t_ids'] = np.concatenate(ids)
    data['t_off'] = np.concatenate(off)
    rig = json.load(open(SRC+'/mpfb2/rigs/standard/rig.game_engine.json'))
    rig = rig.get('bones', rig)
    groups = json.load(open(SRC+'/mpfb2/mesh_metadata/basemesh_vertex_groups.json'))
    joints = {}
    for bone, d in rig.items():
        h = d['head']
        if h.get('cube_name'):
            joints[bone] = [i for a, b in groups[h['cube_name']] for i in range(a, b+1)]
        for key in ('tail',):
            t = d.get(key) or {}
            if t.get('cube_name'):
                joints[bone+'.tail'] = [i for a, b in groups[t['cube_name']] for i in range(a, b+1)]
    data['joints'] = np.array(json.dumps(joints))
    w = json.load(open(SRC+'/mpfb2/rigs/standard/weights.game_engine.json'))['weights']
    bones = sorted(w)
    m = np.zeros((len(v), len(bones)), np.float32)
    for j, b in enumerate(bones):
        for i, x in w[b]:
            m[int(i), j] = x
    k = np.argsort(-m, 1)[:, :6]
    data.update(w_bones=np.array(bones), w_ids=k.astype(np.uint8), w_val=np.round(np.take_along_axis(m, k, 1)*65535).astype(np.uint16))
    from PIL import Image
    for n in ('lips', 'eyelids', 'ears', 'fingernails', 'inside-mouth'):
        im = Image.open(f'{SRC}/mpfb2/textures/mpfb_{n}.jpg').convert('L').resize((1024, 1024), Image.LANCZOS)
        a = np.array(im)
        a[a < 24] = 0
        data['mask_'+n.replace('-', '_')] = a
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    np.savez_compressed(OUT, **data)
    print(len(index), 'targets', os.path.getsize(OUT)//1024, 'KB', len(v), 'vertices')


main()
