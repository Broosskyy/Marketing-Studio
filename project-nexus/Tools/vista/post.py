"""Things of the post that every world has: letter, parcel, letterbox, sorting rack, station, seam gate. They tie the regions and the openings together."""
from nature import *
def post_mats():
    mat('paper', 'flat', 'f0e4c8', 'dfcfa8', k=(1,), scale=14, rough=.9, spec=.15, trans=.15); mat('kraft', 'flat', 'c09560', 'a87e4c', k=(1,), scale=9, rough=.95, spec=.1); mat('wax', 'flat', 'b01c14', '8a140e', k=(1,), scale=20, rough=.25, spec=1.2); mat('waxglow', 'flat', 'd84820', e='ff6426', power=3, light=True, bump=0); mat('postgold', 'metal', 'eab038', '9a6e26', k=(.12, 0), rough=.34, scale=3); mat('postlamp', 'flat', 'ffffff', e='ffb050', power=16, light=True, bump=0); mat('seam', 'flat', 'ffffff', e='ffd9a0', power=7, light=True, bump=0); mat('ink', 'flat', '2a2420', rough=.8); mat('postblue', 'wood', '2f5f86', '24486a', '1c3448', k=(.16, .01, .1), rough=.55, spec=.6)
def letter(glow=False, w=.23, h=.155, seal=True):
    """Envelope standing in the xy plane, front with seal towards +z."""
    m = Model(('paper', box(w, h, .004, (0, -h/2, 0), .001)), ('paper', plate([(-w/2, h/2), (w/2, h/2), (0, -.012)], .003).at(0, 0, .003)), ('ink', tube([(-w/2, h/2, .0052), (0, -.012, .0052), (w/2, h/2, .0052)], .0007, 4)))
    if seal: m.add('waxglow' if glow else 'wax', lathe([(.001, .006), (.013, .005), (.0165, .0062), (.0205, .004), (.022, 0)], 22).at(M=T((0, -.012, .005), 0, 1, 90))); m.add('waxglow' if glow else 'wax', tube([(math.cos(a)*.008, -.012+math.sin(a)*.008, .0115) for a in np.linspace(.6, 5.2, 12)], .0014, 5))
    return m
def lying(p, yaw=0, s=1): return T(p, 180+yaw, s, -90)
def parcel(w=.4, h=.24, d=.3, col=(1, 1, 1), seal=True, cord=(.9, .85, .7)):
    m = Model(('kraft', box(w, h, d, bev=.008).tint(col))); m.add('rope', box(.012, h+.012, d+.012, (0, -.006, 0), .003).tint(cord)); m.add('rope', box(w+.012, h+.012, .012, (0, -.006, 0), .003).tint(cord)); m.add('paper', box(w*.36, h*.42, .004, (-w*.24, h*.3, d/2+.003)))
    if seal: m.add('wax', lathe([(.001, .012), (.02, .01), (.03, .009), (.034, 0)], 20).at(0, h, 0))
    return m
def postbox(lit=True):
    """Yellow letterbox with a lamp, 1.8 m high: the thing the player finds in every world."""
    return Model(('timber', box(.12, 1.02, .12, bev=.01)), ('postgold', box(.38, .46, .28, (0, 1., 0), .04)), ('postgold', lathe([(.001, .13), (.2, .1), (.29, .02), (.27, 0)], 4, smooth=False).at(0, 1.46, 0, 45, 1)), ('iron', box(.25, .03, .02, (0, 1.32, .142))), ('paper', box(.15, .09, .01, (.01, 1.3, .15))), ('iron', tube([(math.cos(a)*.052, 1.16+math.sin(a)*.052, .146) for a in np.linspace(.4, 6., 16)], .009, 6)), ('iron', tube([(.045, 1.175, .146), (.1, 1.2, .146)], [.009, .02], 6)), ('iron', tube([(0, 1.56, 0), (0, 1.64, 0)], .012, 6)), ('postlamp' if lit else 'pane', ball(.055, 2, (0, 1.7, 0))), ('iron', lathe([(.001, 1.83), (.03, 1.8), (.1, 1.75), (.1, 1.74)], 12)))
POST = False   # The yellow letterbox in every region belongs to one of five background stories. Until the owner has chosen, it stands only in Meridian and in the openings that tell of a letter.
def mark(s, M, home=False):
    """The letterbox in a region."""
    if POST or home: post_mats(); s.place(postbox(), M)
def rack(nx=9, ny=6, c=.3, d=.32, seed=0, fill=.72, y0=.75):
    """Sorting rack with letters and small parcels."""
    rng = R(seed); m = Model(); W = nx*c
    for i in range(nx+1): m.add('timber', box(.022, ny*c+.02, d, (i*c-W/2, y0, 0)))
    for k in range(ny+1): m.add('timber', box(W+.05, .022, d, (0, y0+k*c, 0)))
    m.add('plank', box(W, ny*c, .02, (0, y0, -d/2))); m.add('timber', box(W+.1, y0, d, (0, 0, 0), .02)); [m.add('postgold', box(.07, .035, .008, ((i+.5)*c-W/2, y0+k*c-.004, d/2))) for i in range(nx) for k in range(ny)]
    for i in range(nx):
        for k in range(ny):
            if rng.random() > fill: continue
            x = (i+.5)*c-W/2; y = y0+k*c+.022
            if rng.random() < .25: q = parcel(c*rng.uniform(.5, .78), c*rng.uniform(.35, .6), .2, [(1, 1, 1), (.9, .8, .7), (.8, .9, 1), (1, .85, .8)][int(rng.integers(4))]); m.put(q, T((x, y, .02), rng.normal(0, 6)))
            else: n = int(rng.integers(3, 9)); [m.add('paper', box(.012, c*rng.uniform(.45, .62), d*.68, (x-c*.36+j*.024, y, .03)).tint([(1, 1, 1), (.95, .85, .7), (.8, .88, .95), (.95, .8, .8)][int(rng.integers(4))])) for j in range(n)]
    return m.done()
def wall(w, h, t, holes=(), mt='plaster', z=0):
    """Wall in the xy plane with rectangular openings [(x, y, w, h)], sorted by x."""
    m = Model(); x = -w/2
    for a, y, ww, hh in sorted(holes): m.add(mt, box(a-ww/2-x, h, t, ((x+a-ww/2)/2, 0, z))); y > 0 and m.add(mt, box(ww, y, t, (a, 0, z))); m.add(mt, box(ww, h-y-hh, t, (a, y+hh, z))); x = a+ww/2
    m.add(mt, box(w/2-x, h, t, ((x+w/2)/2, 0, z))); return m
def frame(x, y, w, h, z=0, t=.09, mt='timber', bars=(1, 1), d=.16): m = Model(*[(mt, box(t, h+2*t, d, (x+q*(w/2+t/2), y-t, z), .01)) for q in (-1, 1)], (mt, box(w+2*t, t, d, (x, y+h, z), .01)), (mt, box(w+2*t+.1, t, d+.12, (x, y-t, z), .015))); [m.add(mt, box(.04, h, .04, (x-w/2+w*(k+1)/(bars[0]+1), y, z))) for k in range(bars[0])]; [m.add(mt, box(w, .04, .04, (x, y+h*(k+1)/(bars[1]+1), z))) for k in range(bars[1])]; return m
def room(s, w=6., d=5., h=2.7, win=((-1., .95, 1.5, 1.3),), wallm='plaster', tint=(1, .93, .8), side=(), beams=True, z0=-2.):
    """Room seen from inside. Back wall at z = d with windows, floor boards, beams. side: openings of the right wall."""
    fl = grid_mesh(*(lambda x, z: (x, 0*x, z))(*np.meshgrid(np.linspace(-w/2, w/2, 4), np.linspace(z0, d, 4)))); fl.uv = fl.v[:, [2, 0]].copy(); s.add('plank', fl); b = wall(w+.4, h, .24, win, wallm); b.parts = [(n, x.tint(tint)) for n, x in b.parts]; s.place(b, T((0, 0, d+.12))); [s.place(frame(*q), T((0, 0, d+.1))) for q in win]
    for q, hl in ((-1, ()), (1, side)): c = wall(d-z0+.4, h, .24, hl, wallm); c.parts = [(n, x.tint(tint)) for n, x in c.parts]; s.place(c, T((q*(w/2+.12), 0, (d+z0)/2), -90*q)); [s.place(frame(*o), T((q*(w/2+.1), 0, (d+z0)/2), -90*q)) for o in hl]
    s.add(wallm, box(w+.4, h, .2, (0, 0, z0-.1)).tint(tint)); s.add('plank', box(w+.6, .12, d-z0+.6, (0, h, (d+z0)/2))); beams and [s.add('timber', box(w, .2, .16, (0, h-.2, z), .012)) for z in np.arange(z0+.6, d, 1.15)]; s.add('timber', box(w, .14, .03, (0, 0, d-.015)))
@cached
def station(lit=.6):
    """Post station: small stone house, blue door, golden lamp, bell, letterbox."""
    m = house(77, 7.2, 7.4, 1, 2.9, 0, 4.2, (1, .95, .85), lit, 'slate', 'stone', False, True, True, True, True, .6); m.put(postbox(), T((-2.5, 0, 4.6))); m.add('postgold', box(1.7, .5, .07, (0, 3.05, 4.1), .02)); m.add('iron', box(1.5, .02, .02, (0, 3.6, 4.1))); m.add('postlamp', ball(.13, 2, (1.5, 2.85, 4.5))); m.add('iron', tube([(1.5, 3.2, 3.8), (1.5, 3.25, 4.5), (1.5, 3., 4.5)], .025, 6)); m.add('postgold', lathe([(.001, .34), (.09, .31), (.13, .1), (.19, 0), (.17, 0)], 20).at(-1.5, 2.75, 4.4)); m.add('iron', tube([(-1.5, 3.25, 3.8), (-1.5, 3.25, 4.4), (-1.5, 3.08, 4.4)], .02, 5)); return m.done()
def seamgate(w=3, h=4.4, lit=True, mt='stonebig'):
    """Seam gate: old stone arch with a thin bright line where the two worlds touch."""
    m = Model((mt, archway(w+1.7, h+.9, w/2, .9, point=.2)), ('postgold', lathe([(.001, .1), (.3, .08), (.36, 0)], 24).at(M=T((0, h+.35, .46), 0, 1, 90)))); a = np.linspace(0, pi, 20)
    if lit: m.add('seam', tube([(w/2, 0, .3), (w/2, h-w*.62, .3)]+[(math.cos(q)*w/2, h-w*.62+math.sin(q)*w*.62, .3) for q in a[1:-1]]+[(-w/2, h-w*.62, .3), (-w/2, 0, .3)], .022, 6))
    return m
