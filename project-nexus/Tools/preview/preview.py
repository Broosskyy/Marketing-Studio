"""Renders the real Nexus shader passes on a software Vulkan device. See README.md. The pictures are shader previews, not Unity screenshots."""
import json
import math
import os
import re
import struct
import subprocess
import sys
import tempfile
import numpy as np
from PIL import Image, ImageDraw
import vk

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(HERE+'/../..')
RES = ROOT+'/Unity/Assets/Nexus/Resources'
SHADERS = RES+'/Shaders'
UNITY = os.environ.get('UNITY_DATA', '/opt/unity/ed/Editor/Data')
OUT = os.environ.get('PREVIEW_OUT', ROOT+'/Docs/previews')
TMP = tempfile.mkdtemp()
DEFINES = {'UNITY_COMPILER_DXC': 1, 'UNITY_VERSION': 60000331, 'UNITY_ENABLE_REFLECTION_BUFFERS': 1, 'SHADER_API_D3D11': 1, 'SHADER_TARGET': 45, 'SHADER_API_DESKTOP': 1}
dev = vk.Device()
subprocess.check_call(['g++', '-O1', '-w', '-o', TMP+'/dxc', HERE+'/../lint/dxc.cpp', '-ldl'])
os.symlink(UNITY+'/Resources/PackageManager/BuiltInPackages', TMP+'/Packages')


def lin(c):
    c = np.asarray(c, np.float32)
    return np.where(c <= .04045, c/12.92, ((c+.055)/1.055)**2.4)


def hexc(h, k=1):
    return lin([int(h[i:i+2], 16)/255 for i in (1, 3, 5)])*k


# ---------------------------------------------------------------- shaders
class Shader:
    def __init__(self, name, keywords=(), nth=0):
        text = open(f'{SHADERS}/{name}.shader').read()
        self.name, self.values, self.colours = name, {}, set()
        head = text[:text.index('SubShader')]
        for p, kind, v in re.findall(r'(_\w+)\s*\("[^"]*",\s*(\w+)[^)]*\)\s*=\s*(\([^)]*\)|[-\d.]+)', head):
            hdr = re.search(r'\[HDR\]\s*'+p+r'\b', head)
            n = [float(x) for x in v.strip('()').split(',')]
            if kind == 'Color':
                self.colours.add(p)
                n = n if hdr else [*lin(n[:3]), n[3]]
            self.values[p] = np.array(n, np.float32)
        self.black = set(re.findall(r'(_\w+)\s*\("[^"]*",\s*2D\)\s*=\s*"black"', head))
        self.bump = set(re.findall(r'(_\w+)\s*\("[^"]*",\s*2D\)\s*=\s*"bump"', head))
        self.grey = set(re.findall(r'(_\w+)\s*\("[^"]*",\s*2D\)\s*=\s*"linearGrey"', head))
        shared = ''.join(re.findall(r'HLSLINCLUDE(.*?)ENDHLSL', text, re.S))
        block = shared+re.findall(r'HLSLPROGRAM(.*?)ENDHLSL', text, re.S)[nth]
        vs, fs = re.search(r'#pragma vertex (\w+)', block)[1], re.search(r'#pragma fragment (\w+)', block)[1]
        body = re.sub(r'#include_with_pragmas', '#include', re.sub(r'#pragma .*', '', block))
        body = re.sub(r'#include "(\w+\.hlsl)"', lambda m: f'#include "{SHADERS}/{m[1]}"', body)
        src = f'{TMP}/{name}.hlsl'
        open(src, 'w').write(body)
        self.vs = self._stage(src, vs, 'vs_6_0', 'SHADER_STAGE_VERTEX', keywords, 0)
        self.fs = self._stage(src, fs, 'ps_6_0', 'SHADER_STAGE_FRAGMENT', keywords, 1)

    @staticmethod
    def _stage(src, entry, profile, define, keywords, set_index):
        out = src+'.'+entry
        d = {**DEFINES, define: 1, **{k: 1 for k in keywords}}
        r = subprocess.run([TMP+'/dxc', UNITY+'/Tools/libdxcompiler.so', entry, profile, src, TMP, '-spirv', '-fvk-use-dx-layout', '-flegacy-macro-expansion', '-HV', '2018', '-Wno-conversion', '-Wno-ignored-attributes', *sum((['-D', f'{k}={v}'] for k, v in d.items()), [])],
                           capture_output=True, text=True, env={**os.environ, 'DXC_OUT': out})
        if r.returncode:
            sys.exit(f'{src} {entry}\n{r.stdout[:3000]}')
        st = vk.Stage(open(out, 'rb').read(), set_index)
        st.entry = entry
        return st


# ---------------------------------------------------------------- textures
textures = {}


def mips(a):
    out = [a]
    while min(a.shape[:2]) > 1:
        a = (a[::2, ::2]+a[1::2, ::2]+a[::2, 1::2]+a[1::2, 1::2])/4
        out.append(a)
    return out


def texture(name):
    if name not in textures:
        path = f'{RES}/Textures/{name}.png'
        if not os.path.exists(path):
            return None
        im = Image.open(path).convert('RGBA')
        n = 2**int(math.log2(min(max(im.size), 1024)))
        a = np.asarray(im.resize((n, n), Image.LANCZOS), np.float32)/255
        if name.endswith('_A'):
            a = np.concatenate([lin(a[..., :3]), a[..., 3:]], -1)
        if name.endswith('_N'):
            a = np.concatenate([a[..., :3], np.ones_like(a[..., 3:])], -1)
        textures[name] = dev.texture(mips(a[::-1].copy()))
    return textures[name]


def flat(*c):
    if c not in textures:
        textures[c] = dev.texture([np.ones((4, 4, 4), np.float32)*np.array(c, np.float32)])
    return textures[c]


def noise_texture():
    """Same recipe as Look.NoiseTexture."""
    if 'noise' in textures:
        return textures['noise']
    n = 256
    rng = np.random.default_rng(7)

    def value(cells):
        g = rng.random((cells, cells))
        x = np.arange(n)*cells/n
        i, f = x.astype(int), x-x.astype(int)
        f = f*f*(3-2*f)
        r = lambda yy, xx: g[np.ix_(yy % cells, xx % cells)]
        top = r(i, i)*(1-f)+r(i, i+1)*f
        low = r(i+1, i)*(1-f)+r(i+1, i+1)*f
        return top*(1-f[:, None])+low*f[:, None]

    def fbm(c):
        s = sum(value(c*2**k)*.5**k for k in range(4))
        return (s-s.min())/(s.max()-s.min())
    streak = np.roll(fbm(4), 0)
    a = np.stack([fbm(4), 1-abs(fbm(8)*2-1), streak, rng.random((n, n))], -1)
    textures['noise'] = dev.texture(mips(a.astype(np.float32)))
    return textures['noise']


# ---------------------------------------------------------------- meshes, Unity space
def tangents(p, n, uv, idx):
    t = idx.reshape(-1, 3)
    e1, e2 = p[t[:, 1]]-p[t[:, 0]], p[t[:, 2]]-p[t[:, 0]]
    d1, d2 = uv[t[:, 1]]-uv[t[:, 0]], uv[t[:, 2]]-uv[t[:, 0]]
    r = d1[:, 0]*d2[:, 1]-d2[:, 0]*d1[:, 1]
    r = np.where(abs(r) < 1e-12, 1e-12, r)[:, None]
    tv, bv = (e1*d2[:, 1:]-e2*d1[:, 1:])/r, (e2*d1[:, :1]-e1*d2[:, :1])/r
    tan, bit = np.zeros_like(p), np.zeros_like(p)
    for k in range(3):
        np.add.at(tan, t[:, k], tv)
        np.add.at(bit, t[:, k], bv)
    tan -= n*(tan*n).sum(1, keepdims=True)
    tan /= np.maximum(np.linalg.norm(tan, axis=1, keepdims=True), 1e-9)
    w = np.where((np.cross(n, tan)*bit).sum(1, keepdims=True) < 0, -1, 1)
    return np.concatenate([tan, w], 1).astype(np.float32)


def mesh(p, n, uv, idx, col=None):
    p, n, uv, idx = np.asarray(p, np.float32), np.asarray(n, np.float32), np.asarray(uv, np.float32), np.asarray(idx, np.uint32)
    return {'attributes': {'POSITION': p, 'NORMAL': n, 'TANGENT': tangents(p, n, uv, idx), 'TEXCOORD0': uv, 'COLOR': np.ones((len(p), 4), np.float32) if col is None else col}, 'index': idx}


def sphere(r=1.0, at=(0, 0, 0), nu=96, nv=64, planar=False):
    v, u = np.meshgrid(np.linspace(0, 1, nv+1), np.linspace(0, 1, nu+1), indexing='ij')
    a, b = u*2*np.pi, (v-.5)*np.pi
    n = np.stack([np.cos(b)*np.sin(a), np.sin(b), -np.cos(b)*np.cos(a)], -1).reshape(-1, 3)
    q = np.arange(nv)[:, None]*(nu+1)+np.arange(nu)
    q = q.reshape(-1)
    idx = np.stack([q, q+nu+1, q+1, q+1, q+nu+1, q+nu+2], 1).reshape(-1)
    uv = n[:, :2]*np.array([1, 1])*.5+.5 if planar else np.stack([-u*4, v*2], -1).reshape(-1, 2)
    m = mesh(n*r+np.array(at), n, uv, idx)
    return m


def quad(w=1.0, h=1.0, at=(0, 0, 0), flat_=False):
    x = np.array([[-.5, -.5], [-.5, .5], [.5, .5], [.5, -.5]])*[w, h]
    p = np.stack([x[:, 0], x[:, 1]*0, x[:, 1]], 1) if flat_ else np.stack([x[:, 0], x[:, 1], x[:, 0]*0], 1)
    n = np.tile([0, 1, 0] if flat_ else [0, 0, -1], (4, 1))
    return mesh(p+np.array(at), n, [[0, 0], [0, 1], [1, 1], [1, 0]], [0, 1, 2, 0, 2, 3])


def nxm(path):
    """Parts of a model: (slot name, mesh). Node transforms are applied, LOD 0 only."""
    f = open(f'{RES}/Models/{path}.nxm', 'rb').read()
    hl = struct.unpack('<I', f[4:8])[0]
    head = json.loads(f[8:8+hl])
    start, world, parts = 8+hl, [], []
    for nd in head['nodes']:
        x, y, z, w = nd['r']
        m = np.eye(4)
        m[:3, :3] = [[1-2*(y*y+z*z), 2*(x*y-z*w), 2*(x*z+y*w)], [2*(x*y+z*w), 1-2*(x*x+z*z), 2*(y*z-x*w)], [2*(x*z-y*w), 2*(y*z+x*w), 1-2*(x*x+y*y)]]
        m[:3, 3] = nd['p']
        world.append(m if nd['parent'] < 0 else world[nd['parent']]@m)
        if nd.get('mesh', -1) < 0 or nd['name'].startswith('col_') or nd.get('lod', -1) > 0:
            continue
        info = head['meshes'][nd['mesh']]
        n, at = info['verts'], start+info['offset']
        a = np.frombuffer(f, np.float32, n*8, at)
        p, nr, uv = a[:n*3].reshape(-1, 3), a[n*3:n*6].reshape(-1, 3), a[n*6:].reshape(-1, 2)
        at += n*32
        col = np.frombuffer(f, np.uint8, n*4, at).reshape(-1, 4)/255
        at += n*4+(n*20 if info['skinned'] else 0)
        idx = np.frombuffer(f, np.int32, info['indices'], at)
        W = world[-1]
        p, nr = p@W[:3, :3].T+W[:3, 3], nr@W[:3, :3].T
        for s in info['subs']:
            if s['count']:
                parts.append((s['mat'], mesh(p, nr, uv, idx[s['first']:s['first']+s['count']], col.astype(np.float32))))
    return parts


# ---------------------------------------------------------------- scene
class View:
    def __init__(self, eye, to, fov, w, h, sun=(-.45, .55, -.7), sun_colour=(2.1, 1.9, 1.6), sky=((.20, .30, .46), (.42, .40, .38), (.16, .14, .12)), near=.02, far=500):
        eye, to = np.array(eye, float), np.array(to, float)
        f = (to-eye)/np.linalg.norm(to-eye)
        r = np.cross([0, 1, 0] if abs(f[1]) < .99 else [0, 0, 1], f)
        r /= np.linalg.norm(r)
        u = np.cross(f, r)
        V = np.eye(4)
        V[:3, :3] = [r, u, -f]
        V[:3, 3] = -V[:3, :3]@eye
        k = 1/math.tan(math.radians(fov)/2)
        P = np.array([[k*h/w, 0, 0, 0], [0, k, 0, 0], [0, 0, near/(far-near), far*near/(far-near)], [0, 0, -1, 0]])
        self.w, self.h, self.eye, self.VP = w, h, eye, P@V
        sun = np.array(sun, float)/np.linalg.norm(sun)
        top, mid, low = (np.array(c, float) for c in sky)
        self.env(top, mid, low, sun)
        q = [np.array([(top[c]-low[c])*0, (top[c]-low[c])*.5, 0, mid[c]*.5+(top[c]+low[c])*.25]) for c in range(3)]
        I = np.eye(4)
        self.u = {'unity_ObjectToWorld': I, 'unity_WorldToObject': I, 'unity_MatrixPreviousM': I, 'unity_MatrixVP': self.VP.T, 'unity_MatrixV': V.T, 'glstate_matrix_projection': P.T, 'unity_MatrixInvVP': np.linalg.inv(self.VP).T, 'unity_MatrixInvV': np.linalg.inv(V).T,
                  '_WorldSpaceCameraPos': eye, '_MainLightPosition': [*sun, 0], '_MainLightColor': [*sun_colour, 1], 'unity_LightData': [0, 0, 1, 0], 'unity_WorldTransformParams': [0, 0, 0, 1],
                  'unity_SHAr': q[0], 'unity_SHAg': q[1], 'unity_SHAb': q[2], '_ScreenParams': [w, h, 1+1/w, 1+1/h], '_ScaledScreenParams': [w, h, 1+1/w, 1+1/h], '_ProjectionParams': [1, near, far, 1/far],
                  '_ZBufferParams': [far/near-1, 1, (far/near-1)/far, 1/far], '_Time': [.1, 2, 4, 6], 'unity_SpecCube0_HDR': [1, 1, 0, 0], '_GlossyEnvironmentCubeMap_HDR': [1, 1, 0, 0], '_CameraDepthTexture_TexelSize': [1/w, 1/h, w, h],
                  '_NxSunDir': [*sun, 0], '_NxFogColor': [.5, .5, .5, 0], '_NxFogSun': [0, 0, 0, 0], '_NxFogParams': [0, .0045, 0, 8], '_NxWeather': [0, 0, 0, 0], '_NxCloudShadow': [0, 0, 1/2200, 0]}
        self.t = {'unity_SpecCube0': self.cube, '_GlossyEnvironmentCubeMap': self.cube, '_NxNoiseTex': noise_texture()}

    def env(self, top, mid, low, sun):
        """Sky gradient with a soft sun and two studio panels, blurred per mip."""
        levels = []
        for k in range(7):
            n = 64 >> k
            c = (np.arange(n)+.5)/n*2-1
            v, u = np.meshgrid(c, c, indexing='ij')
            o = np.ones_like(u)
            d = np.stack([np.stack(x, -1) for x in ((o, -v, -u), (-o, -v, u), (u, o, v), (u, -o, -v), (u, -v, o), (-u, -v, -o))])
            d /= np.linalg.norm(d, axis=-1, keepdims=True)
            soft = .06+k*.17
            y = d[..., 1:2]
            up = np.clip(y/(soft+.35), 0, 1)
            a = mid+(top-mid)*up*up*(3-2*up)
            g = np.clip(.5-y/soft*.5, 0, 1)
            a = a+(low-a)*g
            for at, size, power in ((sun, .10, 5.0), (np.array([.8, .35, -.5]), .28, 1.2), (np.array([-.3, .2, .95]), .22, 1.6)):
                x = 1-(d@(at/np.linalg.norm(at)))[..., None]
                s = size*size/2+soft*soft*.35
                a = a+power*np.exp(-x/s)*(size*size/2/s)
            levels.append(np.concatenate([a, np.ones_like(a[..., :1])], -1))
        self.cube = dev.texture(levels, True)


def material(name):
    """The material as Kit.Make and CharacterMats.Make build it: (shader name, uniforms, textures)."""
    d = next((m for m in json.load(open(RES+'/Data/materials.json'))['materials'] if m['name'] == name), None)
    return build(d or {'name': name, 'shader': 'surface', 'color': [1, 0, 1]})


def build(d):
    g = lambda k, v: d[k] if d.get(k) not in (None, '', []) else v
    fam, tile = g('tex', None), g('tile', 1)
    glow = g('glow', 0) or 1
    u = {'_Color': [*lin(g('color', [1, 1, 1])), 1], '_State': [1, 0, 0, 0]}
    t = {}
    if d['shader'] in ('skin', 'hair', 'eye', 'cloth'):
        sh = d['shader'].capitalize()
        painted = bool(g('texMask', None))
        t['_BaseMap'] = texture(fam+'_A') if fam else None
        t['_BumpMap'] = texture(g('texNormal', (fam or '')+'_N'))
        t['_MaskMap'] = texture(g('texMask', (fam or '')+'_M'))
        tiled = t['_MaskMap'] is not None and not painted
        u['_Surface'] = [g('metallic', 0), g('smoothness', .4)*(2 if tiled else 1), g('bump', 1) if t['_BumpMap'] else 0, 1/tile]
        per = 1/tile if tile < .99 else 0
        A, B, C = (lin(g(k, [1, 1, 1])) if g(k, None) else None for k in ('colorA', 'colorB', 'colorC'))
        put = lambda k, c: u.__setitem__(k, [*c, 1]) if c is not None else None
        P = lambda *v: [*g('param', []), *v[len(g('param', [])):]]
        E = lambda *v: [*g('extra', []), *v[len(g('extra', [])):]]
        if sh == 'Skin':
            put('_ScatterColor', A), put('_BlushColor', B), put('_DirtColor', C)
            t['_DetailMap'] = texture(g('texDetail', 'skin_N'))
            t['_RegionMap'] = texture(g('texRegion', ''))
            u['_Params'], u['_Region'] = P(1, 0 if tiled else 1, .45, per*3 if per else 4), E(0, 0, 0, .18)
        elif sh == 'Hair':
            one = np.ones(3)
            put('_RootColor', A if A is not None else one), put('_TipColor', B if B is not None else A if A is not None else one), put('_GlintColor', C)
            u['_Params'], u['_Strand'] = P(.08, 1, .6, 0 if painted else 2), E(0, 1, .6, .25)
        elif sh == 'Eye':
            put('_IrisColor', A), put('_IrisEdgeColor', B), put('_ScleraColor', C)
            u['_Params'], u['_Center'] = P(.16, .35, .34, .16), E(.5, .5, .35, 0)
        else:
            put('_ColorA', A), put('_ColorB', B), put('_ColorC', C)
            t['_DetailMap'] = texture(g('texDetail', 'weave_N'))
            t['_TintMap'] = texture(g('texRegion', '')) or (flat(1, 0, 0, 1) if A is not None else None)
            u['_Params'] = P(.35, .45, .6, 8 if per else 12)
        return sh, u, t
    sh = 'Armor' if d['shader'] == 'armor' or d['shader'] == 'surface' and g('coat', 0) >= .5 else {'foliage': 'Foliage', 'window': 'Window', 'pixel': 'Pixel', 'water': 'Water'}.get(d['shader'], 'Surface')
    if fam:
        t = {'_MainTex': texture(fam+'_A'), '_BumpMap': texture(fam+'_N'), '_MaskMap': texture(fam+'_M')}
    u.update({'_Emission': [*(lin(g('emission', [0, 0, 0]))*glow), 1], '_WearColor': [*lin(g('wearColor', [1, 1, 1])), 1], '_Surface': [g('metallic', 0), g('smoothness', .4), g('bump', 1) if fam else 0, 1/tile],
              '_Detail': [g('wear', 0), g('coat', 0), g('wind', 0), .4], '_Scroll': [0, 0, g('alpha', 1), 0]})
    return sh, u, t


compiled = {}


def shader(name, keywords=()):
    if (name, keywords) not in compiled:
        compiled[name, keywords] = Shader(name, keywords)
    return compiled[name, keywords]


def item(view, m, mat, uniforms=None, tex=None, keywords=(), **state):
    """One draw call. mat is a material name, a material definition or (shader, uniforms, textures)."""
    name, u, t = mat if isinstance(mat, tuple) else build(mat) if isinstance(mat, dict) else material(mat)
    s = shader(name, keywords)
    t = {**view.t, **{k: v for k, v in t.items() if v}, **(tex or {})}
    for group, c in ((s.black, (0, 0, 0, 1)), (s.bump, (.5, .5, 1, 1)), (s.grey, (.5, .5, .5, .5))):
        for k in group:
            t.setdefault(k, flat(*c))
    cull = 0 if name in ('Hair', 'Foliage', 'Fx', 'Sky') else 2
    return {'vs': s.vs, 'fs': s.fs, **m, 'uniforms': {**view.u, **s.values, **u, **(uniforms or {})}, 'textures': t, 'cull': cull, **state}


def aces(x):
    """ACES fit after Narkowicz, close to the curve URP uses."""
    x = np.maximum(x, 0)*.8
    return np.clip(x*(2.51*x+.03)/(x*(2.43*x+.59)+.14), 0, 1)


def picture(view, items, name=None, scale=2, note='', clear=(.17, .18, .20, 1)):
    col, depth = dev.draw(view.w, view.h, items, clear)
    bad = int((~np.isfinite(col)).sum())
    if bad:
        print(f'WARNING {name}: {bad} values are not finite')
    a = aces(np.nan_to_num(col[..., :3], posinf=50))
    a = np.where(a <= .0031308, a*12.92, 1.055*np.power(np.maximum(a, 1e-8), 1/2.4)-.055)
    im = Image.fromarray((np.clip(a, 0, 1)*255+.5).astype(np.uint8)).resize((view.w//scale, view.h//scale), Image.LANCZOS)
    label = 'Shader preview (real HLSL, software Vulkan), not Unity'+(': '+note if note else '')
    ImageDraw.Draw(im).text((8, im.size[1]-16), label, fill=(235, 235, 235))
    if name:
        os.makedirs(OUT, exist_ok=True)
        im.save(f'{OUT}/shader_{name}.png')
        print(f'{OUT}/shader_{name}.png', im.size, 'mean', np.round(col[..., :3].mean((0, 1)), 3), 'max', np.round(col[..., :3].max(), 2))
    return col, depth


# ---------------------------------------------------------------- scenes
def characters():
    v = View((0, 0, -7.2), (0, 0, 0), 30, 1800, 960)
    skin = {'name': 's', 'shader': 'skin', 'color': [.82, .60, .48], 'tex': 'skin', 'smoothness': .42, 'tile': .8, 'param': [1, 0, .45, 3]}
    hair = {'name': 'h', 'shader': 'hair', 'color': [1, 1, 1], 'tex': 'hair', 'smoothness': .55, 'tile': .8, 'colorA': [.30, .16, .10], 'colorB': [.62, .34, .18]}
    cloth = {'name': 'c', 'shader': 'cloth', 'color': [1, 1, 1], 'tex': 'fabric', 'smoothness': .25, 'tile': .8, 'colorA': [.15, .30, .42]}
    X = (-2.35, -.78, .78, 2.35)
    items = [item(v, sphere(.68, (X[0], .85, 0)), skin),
             item(v, sphere(.68, (X[1], .85, 0)), {**skin, 'extra': [.8, 0, 0, .18]}),
             item(v, sphere(.68, (X[2], .85, 0)), {**skin, 'color': [.42, .25, .17], 'colorA': [.75, .30, .16], 'extra': [0, .9, 0, .3]}),
             item(v, sphere(.68, (X[3], .85, 0)), {**skin, 'extra': [0, 0, .9, .18]}),
             item(v, sphere(.68, (X[0], -.75, 0)), hair),
             item(v, sphere(.68, (X[1], -.75, 0), planar=True), {'name': 'e', 'shader': 'eye', 'color': [1, 1, 1], 'smoothness': .97}),
             item(v, sphere(.68, (X[2], -.75, 0)), cloth),
             item(v, sphere(.68, (X[3], -.75, 0)), {**cloth, 'colorA': [.55, .10, .08], 'param': [1.6, .35, 1, 12], 'smoothness': .1})]
    picture(v, items, 'characters', note='skin, blush, dark wet, dirt / hair, eye, cloth, velvet')


def model():
    path = sys.argv[2]
    zoom = [float(x) for x in sys.argv[3].split(',')] if len(sys.argv) > 3 else None
    parts = nxm(path)
    p = np.concatenate([m['attributes']['POSITION'] for _, m in parts])
    lo, hi = p.min(0), p.max(0)
    c, r = (lo+hi)/2, np.linalg.norm(hi-lo)/2
    if zoom:
        c, r = np.array(zoom[:3]), zoom[3]
    v = View(c+np.array([.55, .12, 1])*r*3.1, c, 34, 1400, 1400, sun=(.6, .6, .6))
    picture(v, [item(v, m, slot) for slot, m in parts], 'model_'+path.replace('/', '_')+('_near' if zoom else ''), note=path)


if __name__ == '__main__':
    globals()[sys.argv[1] if len(sys.argv) > 1 else 'characters']()
