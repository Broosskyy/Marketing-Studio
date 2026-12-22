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
    def __init__(self, name, refine=1, size=2048):
        self.name = name
        c = CAST[name]
        nx.reset()
        os.makedirs(TEX, exist_ok=True)
        self.person = p = Fg.Person(c['traits'], c['look'], TEX+name, refine, size)
        self.o = o = W.Outfit(p.fit, TEX, name, refine)
        c['wear'](o) if callable(c.get('wear')) else getattr(W, c.get('wear', 'courier'))(o, **c.get('wear_args', {}))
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
                m = pm[key]
                m.name = shared.get(key, f'{self.name}_{key}')
            else:
                m = bpy.data.materials.get(key) or Fg.material(key, TEX+key+'_C.jpg', normal=TEX+key+'_N.jpg', rough=.78 if 'boot' not in key and 'glove' not in key else .5, sheen=.25)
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


if __name__ == '__main__':
    name = sys.argv[1]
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
