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
import hair as HR
from cast import BASES, CAST

RES = nx.RES
LIBRARY = {m['name'] for m in json.load(open(nx.MATFILE))['materials']}
TEX = os.path.join(RES, 'Textures', 'people', '')
OUT = os.environ.get('SHOTS', nx.DRAFTS)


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
        eye = dict(name=n+'_eye', shader='eye', tex=f'people/{n}_eye', smoothness=.95, param=[.18, .25, .34, .16], extra=[.5, .5, 0, 1])
        if n in BASES:                                        # the editor picks the colour, so the shader draws the iris
            eye = dict(name=n+'_eye', shader='eye', smoothness=.95, param=[.18, .25, .34, .16], extra=[.5, .5, .35, 0], colorA=[.5, .4, .25], colorB=[.15, .12, .08], colorC=[.88, .86, .83])
        return [
            eye,
            dict(name=n+'_head', shader='skin', tex=f'people/{n}_head', smoothness=1, bump=1),
            dict(name=n+'_body', shader='skin', tex=f'people/{n}_body', smoothness=1, bump=1),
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


class Out:
    """Collects parts of one or more figures on the same body into one model file."""

    def __init__(self, name, person):
        self.name, self.m = name, nx.Model(name)
        self.weights, self.shapes, self.materials = {}, {}, {}
        bones = [tuple(b) for b in person.fit.bones]
        for s in 'rl':
            e = next(p for p in person.parts if p['name'] == 'eye_'+s)
            bones.append(('eye_'+s, 'head', tuple(e['pivot'])))
        self.names = [b[0] for b in bones]
        self.m.bones = bones

    def put(self, parts, lod, prefix='', gear='gear'):
        groups = {}
        for p in parts:
            own = p['ob'].get('uv') == 'keep' or p['name'] in ('lashes', 'teeth', 'tongue')
            groups.setdefault(p['name'] if own else gear, []).append(p)
        for g, ps in groups.items():
            if lod and g in ('teeth', 'tongue', 'lashes'):
                continue
            w = np.concatenate([p['w'] for p in ps])
            w = np.pad(w, ((0, 0), (0, len(self.names)-w.shape[1])))
            if g.startswith('eye_'):
                w[:] = 0
                w[:, self.names.index(g)] = 1
            f = [p['ob'] for p in ps]
            mo = {}
            if len(ps) == 1 and ps[0]['morphs'] and not lod:
                p = ps[0]
                quad = np.array([q.vertices[:] for q in f[0].data.polygons])
                n0 = H.normals(p['v'], quad)
                for key, d in p['morphs'].items():
                    mo[key] = (d.astype(np.float32), (H.normals(p['v']+d, quad)-n0).astype(np.float32))
            keep = f[0].get('uv')
            ob = f[0] if len(f) == 1 else nx.join(f, g)
            if keep == 'keep':
                ob['uv'] = 'keep'
            node = prefix+g+('' if not lod else f'_lod{lod}')
            ob.name = node
            self.m.add(ob, node, lod=lod)
            self.weights[node] = top4(w)
            self.shapes[node] = mo

    def write(self, folder, materials):
        path = self.m.export(folder, ao_rays=0 if '-noao' in sys.argv else 24, ao_dist=.30, weights=self.weights, morphs=self.shapes, packed=True)
        d = os.path.join(RES, 'Data', 'people')
        os.makedirs(d, exist_ok=True)
        with open(os.path.join(d, self.name+'.json'), 'w') as f:
            json.dump(dict(materials=materials), f, indent=1)
        return path


def export(name, folder='heroes', size=2048):
    """Writes heroes/<name>.nxm with two levels of detail and Data/people/<name>.json with its materials."""
    fine = Build(name, 1, 1024 if name.startswith(('citizen', 'trooper', 'cinder')) else size)
    if '-p' in sys.argv and not hasattr(os, 'fork'):
        print('Windows: make the pictures in their own run, people.py', name, '-p')
    elif '-p' in sys.argv and os.fork() == 0:                    # pictures in a copy of the process, the model is only built once
        try:
            views(fine)
        finally:
            os._exit(0)
    out = Out(name, fine.person)
    hide = CAST[name].get('masked') and ('hair', 'lashes', 'teeth', 'tongue', 'eye_r', 'eye_l')
    pick = lambda b: [p for p in b.parts if not (hide and p['name'] in hide)]
    out.put(pick(fine), 0)
    far = Build(name, 0, paint=False, fresh=False)
    S.QUIET = False
    out.put(pick(far), 1)
    return out.write(folder, fine.materials)


# ---------------------------------------------------------------- character editor
SLIDERS = dict(jaw=[('chin/chin-width', 1.)], chin_length=[('chin/chin-height', 1.)], chin_out=[('chin/chin-prominent', 1.)], cheekbones=[('cheek/cheek-bones', 1.)], cheeks=[('cheek/cheek-volume', 1.), ('head/head-fat', .4)], nose_width=[('nose/nose-scale-horiz', 1.)],
               nose_length=[('nose/nose-scale-vert', .8)], nose_bridge=[('nose/nose-hump', 1.)], nose_tip=[('nose/nose-point', 1., 'up', 'down')], mouth_width=[('mouth/mouth-scale-horiz', .8)], lips=[('mouth/mouth-upperlip-volume', .8), ('mouth/mouth-lowerlip-volume', .8)],
               ears=[('ears/ear-scale', 1.)], brows=[('eyebrows/eyebrows-trans', .8, 'up', 'down')])


def slider_shapes(person):
    """Blend shapes s_<slider>_up / _down for the character editor."""
    fit = person.fit
    head = person.parts[0]
    for key, targets in SLIDERS.items():
        for tag in ('up', 'down'):
            d = 0
            for t in targets:
                n = t[0]+'-'+((t[2] if tag == 'up' else t[3]) if len(t) > 2 else ('incr' if tag == 'up' else 'decr'))
                g, r = n.split('/')
                for q in ((n,) if n in H.TARGETS else (f'{g}/r-{r}', f'{g}/l-{r}')):
                    d = d+H.conv(H.delta(q))*t[1]
            head['morphs'][f's_{key}_{tag}'] = person.M@fit.carry(d)
    for p in person.parts:
        if p['name'] == 'lashes':
            person._follow(p)


def export_base(name, folder='heroes'):
    """heroes/<name>.nxm for the character editor: one body with every hairstyle and outfit it can wear as its own nodes."""
    spec = BASES[name]
    out, mats = None, {}
    for detail in (1, 0):
        if detail:
            nx.reset()
        S.QUIET = not detail
        look = dict(spec['look'], hair_density=.62 if detail else .22, neckline=.10)
        p = Fg.Person(spec['traits'], dict(look, style='buzz'), TEX+name, detail, 2048 if detail else 64)
        if detail:
            slider_shapes(p)
        b = Build.__new__(Build)
        b.name, b.person, b.look, b.o = name, p, look, None
        b.parts = p.parts
        b.objects()
        if detail:
            out = Out(name, p)
            mats.update({m['name']: m for m in b.mats()})
        out.put(b.parts, 1-detail)
        for st in spec['hair']:
            r = HR.build(p.fit, st, look.get('seed', 1), look['hair_density'])
            if r is None:
                continue
            v, f, uv = r
            q = Fg.Person.__new__(Fg.Person)
            q.fit, q.parts, q.tex, q.look = p.fit, [], p.tex, dict(look, style=st)
            q.hair_part()
            b.parts = q.parts
            b.objects()
            q.parts[0]['name'] = st
            out.put(q.parts, 1-detail, 'hair_')
        for wear in spec['wear']:
            o = W.Outfit(p.fit, TEX, f'{name}_{wear}', detail)
            getattr(W, wear)(o)
            o.done()
            b.parts = o.parts
            b.objects()
            out.put(o.parts, 1-detail, f'wear_{wear}_')
            if detail:
                mats.update({m['name']: m for m in o.materials})
    S.QUIET = False
    return out.write(folder, list(mats.values()))


def views(b):
    b.prepare_view()
    if '-p' in sys.argv:
        for y in sys.argv[sys.argv.index('-p')+1].split(','):
            b.show('full'+y, (0, 0, .90), 3.6, float(y), pitch=3, lens=70, size=(600, 900), samples=14)
    if '-f' in sys.argv:
        e = b.person.fit.v[H.JOINTS_ALL['joint-r-eye']].mean(0)
        for y in sys.argv[sys.argv.index('-f')+1].split(','):
            b.show('face'+y, (0, .03, e[2]-.06), 1.25, float(y), size=(600, 720), samples=16)


if __name__ == '__main__':
    name = sys.argv[1]
    if '-x' in sys.argv:
        export_base(name) if name in BASES else export(name)
        sys.exit()
    b = Build(name, 0 if '-q0' in sys.argv else 1, 1024 if '-q0' in sys.argv or '-d' in sys.argv else 2048)
    print({p['name']: len(p['ob'].data.polygons) for p in b.parts})
    views(b)
