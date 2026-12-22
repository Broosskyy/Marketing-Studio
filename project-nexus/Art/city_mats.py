"""Textures and materials added for the V2 districts: cobbles, brick, corrugated sheet, slate and the trim sheet.

The trim sheet packs 21 plain materials into horizontal bands. A building then needs its wall, its windows and one shared
material for everything else, instead of 12 to 31 materials. Run: python city_mats.py [texture ...]
"""
import json
import os
import re
import sys

import numpy as np
from PIL import Image

import textures as T

OUT = T.OUT
MAT = os.path.join(os.path.dirname(OUT), 'Data/materials.json')
BANDS = ['limestone', 'limestone_dark', 'concrete', 'concrete_dark', 'paving', 'paving_dark', 'wood', 'wood_light', 'leather', 'terracotta', 'fabric_awning', 'fabric_cream', 'fabric_teal', 'ceramic_white', 'ceramic_teal', 'patina', 'copper', 'brass', 'steel', 'steel_dark', 'iron_black', 'glass']
TILE = 4.0                      # metres along the sheet
N = 1024
BH = N/len(BANDS)               # pixels per band
BM = TILE/len(BANDS)            # height of a band in metres at natural scale


def mats():
    return {m['name']: m for m in json.load(open(MAT))['materials']}


def trim():
    lib = mats()
    A, Nn, M = np.zeros((N, N, 3)), np.zeros((N, N, 3)), np.zeros((N, N, 4))
    for i, name in enumerate(BANDS):
        d = lib[name]
        y0, y1 = round(i*BH), round((i+1)*BH)
        h = y1-y0
        col = np.array(d['color'])
        tile = d.get('tile', 1)
        if d.get('tex'):
            a, n, m = (np.asarray(Image.open(f"{OUT}/{d['tex']}_{k}.png")).astype(float)/255 for k in 'ANM')
            s = a.shape[0]
            u = (np.arange(N)*TILE/N/tile*s).astype(int) % s
            v = ((np.arange(h)*TILE/N/tile*s)+s*.31).astype(int) % s
            a, n, m = (q[np.ix_(v, u)] for q in (a, n, m))
            A[y0:y1] = a[..., :3]*col
            Nn[y0:y1] = n[..., :3]
            M[y0:y1, :, 0] = d['metallic']*m[..., 0]
            M[y0:y1, :, 1] = m[..., 1]
            M[y0:y1, :, 2] = m[..., 2]
            M[y0:y1, :, 3] = np.clip(d['smoothness']*m[..., 3]*2, 0, 1)
        else:
            A[y0:y1] = col
            Nn[y0:y1] = (.5, .5, 1)
            M[y0:y1] = (d['metallic'], 1, .5, d['smoothness'])
    for k, q in (('A', A), ('N', Nn), ('M', M)):
        Image.fromarray(T.to8(q)).save(f'{OUT}/trim_{k}.png', optimize=True)
    print('trim', [os.path.getsize(f'{OUT}/trim_{k}.png')//1024 for k in 'ANM'])


def cobble(n=1024, t=2.4):
    """Worn setts of river stone, irregular courses."""
    w = np.stack([T.noise(n, 2, 8, 21), T.noise(n, 2, 8, 22)], -1)*.006
    d, i, m = T.cells(n, 26*26, 3, jitter=.72, k=2, warp=w)
    r = np.random.default_rng(5)
    e = (d[..., 1]-d[..., 0])*t
    face = T.sst(.004, .034, e)
    k = r.normal(0, 1, m)[i[..., 0]]
    c = r.normal(0, 1, m)[i[..., 0]]
    f = T.noise(n, 30, 260, 6, .8)
    b = T.noise(n, 1, 7, 7)
    h = .016*face**.7+.002*k*face+.0006*f
    A = (.95+.085*k+.04*b+.025*f)*(.55+.45*face)
    moss = T.sst(.6, 1.6, T.noise(n, 3, 24, 9))*(1-face)
    C = T.tint(A, .8*c)*(1-moss[..., None]*.3)+moss[..., None]*.3*np.array([.55, .66, .38])
    T.save('cobble', C, h, t, .9, .4+.6*face, .14*(face-.6)+.02*f)


def brick(n=1024, t=2.0):
    d, i, m, lu, lv = T.bricks(n, t, 24, .25, .011, 5, offset=lambda k: .125*(k % 2))
    r = np.random.default_rng(3)
    k, c = r.normal(0, 1, m)[i], r.normal(0, 1, m)[i]
    dark = (r.random(m) < .09)[i]
    face = T.sst(-.002, .005, d+.0008*T.noise(n, 20, 200, 2))
    f, b = T.noise(n, 40, 300, 6, .7), T.noise(n, 1, 9, 8)
    h = .007*face+.0007*f+.0010*k*face
    A = (.95+.07*k+.04*b+.03*f)*np.where(dark, .74, 1)
    C = T.tint(A, 1.4*c)
    C = C*face[..., None]+(1-face[..., None])*np.array([1.05, 1.12, 1.18])*(.86+.03*f[..., None])
    T.save('brick', C, h, t, 1., .5+.5*face, .03*f-.05*(1-face))


def corrugated(n=512, t=2.0):
    u, v = T.grid(n)
    p = np.sin(u*2*np.pi*26)
    seam = 1-T.sst(.004, .012, np.minimum(v*t % 1, 1-v*t % 1))
    b, f, st = T.noise(n, 1, 8, 2), T.noise(n, 30, 200, 3, .7), T.noise(n, 2, 40, 4, 1, 1.3, .1)
    h = .012*p+.004*seam
    A = (.98+.05*b+.02*f+.06*st)*(.86+.14*p)*(1-.25*seam)
    T.save('corrugated', T.tint(A, .5*st), h, t, 1., .78+.22*p, .05*b-.06*np.clip(st, 0, 2))


def slate(n=512, t=2.0):
    d, i, m, lu, lv = T.bricks(n, t, 14, .25, .006, 8, offset=lambda k: .125*(k % 2))
    r = np.random.default_rng(6)
    k = r.normal(0, 1, m)[i]
    up = lv/(t/14)
    face = T.sst(-.001, .004, d)
    f = T.noise(n, 20, 200, 4, .8)
    h = .010*(1-up)+.0015*k+.0006*f
    A = (.95+.09*k+.03*f+.05*T.noise(n, 1, 8, 5))*(.62+.38*face)*(.82+.18*T.sst(0, .2, up))
    T.save('slate', T.tint(A, -.6*k), h, t, 1., .45+.55*face, .03*f)


# name -> (colour, texture, tile, smoothness, metallic)
NEW = dict(
    trim=((1, 1, 1), 'trim', 4, .5, 1),
    cobble=((.66, .61, .55), 'cobble', 2.4, .34, 0),
    brick=((.66, .36, .27), 'brick', 2, .22, 0),
    brick_pale=((.80, .68, .54), 'brick', 2, .22, 0),
    brick_soot=((.36, .29, .27), 'brick', 2, .24, 0),
    plaster_sand=((.88, .77, .58), 'plaster', 3, .2, 0),
    plaster_sage=((.60, .67, .54), 'plaster', 3, .2, 0),
    plaster_sky=((.52, .64, .68), 'plaster', 3, .2, 0),
    plaster_plum=((.52, .34, .36), 'plaster', 3, .2, 0),
    plaster_coral=((.86, .50, .36), 'plaster', 3, .2, 0),
    slate=((.36, .40, .44), 'slate', 2, .42, 0),
    corrugated=((.62, .64, .63), 'corrugated', 2, .5, .7),
    corrugated_red=((.62, .27, .19), 'corrugated', 2, .36, .15),
    corrugated_teal=((.20, .42, .42), 'corrugated', 2, .36, .15),
    corrugated_ochre=((.80, .58, .24), 'corrugated', 2, .36, .15),
    rust=((.52, .30, .19), 'corrugated', 2, .2, .2),
    seabed=((.24, .33, .31), 'dirt', 5, .1, 0),
    moss_wet=((.24, .32, .22), 'rock', 6, .5, 0),
    stone_wet=((.42, .44, .42), 'limestone', 4, .66, 0),
    foldstone=((.30, .26, .40), 'rock', 5, .4, 0),
)


# clothes and hair of the people in the streets
NEW.update({n: (c, 'fabric', .35, .2, 0) for n, c in dict(cloth_sky=(.36, .50, .66), cloth_plum=(.40, .22, .36), cloth_moss=(.32, .38, .22), cloth_rust=(.60, .28, .17), cloth_sand=(.70, .60, .44), cloth_rose=(.68, .42, .42)).items()})
NEW.update({n: (c, 'hair', .2, .55, 0) for n, c in dict(hair_grey=(.52, .50, .48), hair_black=(.05, .045, .05), hair_sand=(.50, .36, .20)).items()})


# materials that shine by themselves: name -> (colour, emission)
GLOW = dict(screen=((.05, .16, .17), (.16, .62, .58)), fold_energy=((.42, .30, .78), (.55, .42, 1.0)), molten=((1, .42, .10), (1.0, .38, .08)))


def register():
    """Append missing materials to materials.json without touching the others."""
    s = open(MAT).read()
    have = set(re.findall(r'"name": "([^"]+)"', s))
    add = []
    for n, (c, tex, tile, sm, me) in NEW.items():
        if n in have:
            continue
        add.append(dict(name=n, color=list(c), tex=tex, tile=tile, metallic=me, smoothness=sm, bump=1, coat=0, glow=0, emission=[0.0, 0.0, 0.0], wearColor=list(c), wear=0, shader='surface', alpha=1, cutout=False, wind=0))
    like = mats()['sign_teal']
    for n, (c, e) in GLOW.items():
        if n not in have:
            add.append({**like, 'name': n, 'color': list(c), 'emission': list(e), 'wearColor': list(c)})
    if add:
        i = s.rindex(']')
        s = s[:i].rstrip()+',\n'+',\n'.join(json.dumps(a, indent=0) for a in add)+'\n'+s[i:]
        json.loads(s)
        open(MAT, 'w').write(s)
    print('materials added:', [a['name'] for a in add])


if __name__ == '__main__':
    a = [f for f in sys.argv[1:] if f != 'register'] if len(sys.argv) > 1 else ['cobble', 'brick', 'corrugated', 'slate', 'trim']
    for f in a:
        globals()[f]()
    register()
