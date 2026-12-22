"""Build, preview and export the V2 characters. Usage: people.py <name> [-p yaw,yaw] [-x] [-q0]"""
import json
import os
import sys
import numpy as np
import bpy
import nx
import human as H
import body as B
import skin as S
import figure as Fg
import cloth as C
import wardrobe as W
from cast import CAST

RES = nx.RES
LIBRARY = {m['name'] for m in json.load(open(nx.MATFILE))['materials']}
TEX = os.path.join(RES, 'Textures', 'people', '')
OUT = os.environ.get('SHOTS', '/tmp/claude-0/s/301003052704/scratchpad/sh/')


def top4(w):
    i = np.argsort(-w, 1)[:, :4]
    v = np.take_along_axis(w, i, 1)
    v[v < .004] = 0
    return i.astype(np.int32), (v/np.maximum(v.sum(1, keepdims=True), 1e-9)).astype(np.float32)


def near_bones(fit, v, bones):
    """Weights towards a few named bones by distance to their segments."""
    d = []
    for b in bones:
        a = fit.head[b]
        kids = [x[2] for x in fit.bones if x[1] == b and x[0] in bones]
        e = np.array(kids[0]) if kids else a+(np.array([0, 0, -.17]) if b.startswith('scarf') else np.array([0, 0, .08]))
        t = np.clip(((v-a)@(e-a))/((e-a)@(e-a)), 0, 1)
        d.append(np.linalg.norm(v-a-t[:, None]*(e-a), axis=1))
    k = 1/np.maximum(np.array(d).T, 1e-3)**4
    k /= k.sum(1, keepdims=True)
    w = np.zeros((len(v), len(fit.names)))
    for j, b in enumerate(bones):
        w[:, fit.names.index(b)] = k[:, j]
    return w


class Build:
    """One dressed person. detail 1: close up, 0: far version with the same textures."""

    def __init__(self, name, detail=1, size=2048, paint=True, fresh=True):
        self.name, self.detail = name, detail
        c = CAST[name]
        if fresh:
            nx.reset()
        os.makedirs(TEX, exist_ok=True)
        S.QUIET = not paint
        look = dict(c['look'], hair_density=c['look'].get('hair_density', 1.)*(1 if detail else .30))
        self.person = p = Fg.Person(c['traits'], look, TEX+name, detail, size if paint else 64)
        self.o = o = W.Outfit(p.fit, TEX, name, detail)
        getattr(W, c.get('wear', 'courier'))(o, **c.get('wear_args', {}))
        o.done()
        self.parts = p.parts+o.parts
        self.look = c['look']
        self.materials = self.mats()+o.materials
        self.objects()

    def mats(self):
        n, k = self.name, self.look
        hair = np.array(k['hair'])
        return [
            dict(name=n+'_head', shader='skin', tex=f'people/{n}_head', smoothness=1, bump=1),
            dict(name=n+'_body', shader='skin', tex=f'people/{n}_body', smoothness=1, bump=1),
            dict(name=n+'_eye', shader='eye', tex=f'people/{n}_eye', smoothness=.95, param=[.18, .25, .34, .16], extra=[.5, .5, 0, 1]),
            dict(name=n+'_hair', shader='hair', tex='people/hair_strands', smoothness=.62, cutoff=.38, twoSided=True, colorA=[float(x) for x in hair*.72], colorB=[float(x) for x in np.clip(hair*1.25, 0, 1)], colorC=[float(x) for x in np.clip(hair*1.6+.08, 0, 1)], param=[.08, .8, .6, 1]),
        ]

    def objects(self):
        shared = dict(lash='lashes', teeth='teeth', tongue='tongue')
        pm = self.person.preview_materials()
        for p in self.parts:
            if 'ob' in p:
                ob = p['ob']
                v = np.array([q.co[:] for q in ob.data.vertices])
                if p['bone'] is None:
                    w = p['surface'].weights(v)
                elif isinstance(p['bone'], str):
                    w = np.zeros((len(v), len(self.person.fit.names)))
                    w[:, self.person.fit.names.index(p['bone'])] = 1
                else:
                    w = near_bones(self.person.fit, v, p['bone'])
                p.update(v=v, w=w, morphs={})
                ob.name = p['name']
                continue
            key = p['mat']
            if key in pm:
                nm = shared.get(key, f'{self.name}_{key}')
                m = bpy.data.materials.get(nm) or pm[key]
                m.name = nm
            else:
                m = bpy.data.materials.get(key) or Fg.material(key, os.path.join(C.PREVIEW, key+'_C.jpg'), normal=TEX+key+'_N.jpg', rough=.78 if 'boot' not in key and 'glove' not in key else .5, sheen=.25)
            p['ob'] = Fg.mesh(p['name'], p['v'], p['f'], p['uv'], m)
            if p['uv'] is not None:
                p['ob']['uv'] = 'keep'

    def prepare_view(self):
        for m in bpy.data.materials:
            if not m.use_nodes or not any(n.type == 'TEX_IMAGE' for n in m.node_tree.nodes) and m.name.split('.')[0] in LIBRARY:
                nx._nodes(m)
        for p in self.parts:
            if p['ob'].get('uv') != 'keep':
                nx._preview_uv(p['ob'])

    def show(self, tag, target, dist, yaw, **k):
        os.makedirs(OUT, exist_ok=True)
        f = f'{OUT}{self.name}_{tag}.png'
        Fg.studio(f, target, dist, yaw=yaw, **k)
        return f


def export(name, folder='heroes', size=2048):
    """Writes heroes/<name>.nxm with two levels of detail and Data/people/<name>.json with its materials."""
    fine = Build(name, 1, size)
    m = nx.Model(name)
    weights, shapes = {}, {}
    bones = [tuple(b) for b in fine.person.fit.bones]
    for s in 'rl':
        e = next(p for p in fine.person.parts if p['name'] == 'eye_'+s)
        bones.append(('eye_'+s, 'head', tuple(e['pivot'])))
    names = [b[0] for b in bones]
    m.bones = bones

    def put(b, lod):
        groups = {}
        for p in b.parts:
            soft = p['name'] in ('head', 'lashes', 'teeth', 'tongue', 'hair', 'body') or p['name'].startswith('eye')
            groups.setdefault(p['name'] if soft or not p.get('ob') else 'gear' if p['ob'].get('uv') != 'keep' else p['name'], []).append(p)
        for g, ps in groups.items():
            if lod and g in ('teeth', 'tongue', 'lashes'):
                continue
            w = np.concatenate([p['w'] for p in ps])
            w = np.pad(w, ((0, 0), (0, len(names)-w.shape[1])))
            if g.startswith('eye_'):
                w[:] = 0
                w[:, names.index(g)] = 1
            f = [p['ob'] for p in ps]
            mo = {}
            if len(ps) == 1 and ps[0]['morphs'] and not lod:
                p = ps[0]
                quad = np.array([q.vertices[:] for q in f[0].data.polygons]) if len({len(q.vertices) for q in f[0].data.polygons}) == 1 else None
                n0 = H.normals(p['v'], quad)
                for key, d in p['morphs'].items():
                    mo[key] = (d.astype(np.float32), (H.normals(p['v']+d, quad)-n0).astype(np.float32))
            keep = f[0].get('uv')
            ob = f[0] if len(f) == 1 else nx.join(f, g)
            if keep == 'keep':
                ob['uv'] = 'keep'
            node = g+('' if not lod else f'_lod{lod}')
            ob.name = node
            m.add(ob, node, lod=lod)
            weights[node] = top4(w)
            shapes[node] = mo
        return m
    put(fine, 0)
    put(Build(name, 0, paint=False, fresh=False), 1)
    S.QUIET = False
    path = m.export(folder, ao_rays=0 if '-noao' in sys.argv else 24, ao_dist=.30, weights=weights, morphs=shapes, packed=True)
    d = os.path.join(RES, 'Data', 'people')
    os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, name+'.json'), 'w') as f:
        json.dump(dict(materials=fine.materials), f, indent=1)
    return path


if __name__ == '__main__':
    name = sys.argv[1]
    if '-x' in sys.argv:
        export(name)
        sys.exit()
    b = Build(name, 0 if '-q0' in sys.argv else 1, 1024 if '-q0' in sys.argv or '-d' in sys.argv else 2048)
    print({p['name']: len(p['ob'].data.polygons) for p in b.parts})
    b.prepare_view()
    if '-p' in sys.argv:
        for y in sys.argv[sys.argv.index('-p')+1].split(','):
            b.show('full'+y, (0, 0, .90), 3.6, float(y), pitch=3, lens=70, size=(600, 900), samples=14)
    if '-f' in sys.argv:
        e = b.person.fit.v[H.JOINTS_ALL['joint-r-eye']].mean(0)
        for y in sys.argv[sys.argv.index('-f')+1].split(','):
            b.show('face'+y, (0, .03, e[2]-.06), 1.25, float(y), size=(600, 720), samples=16)
