# Kleidung: Schnitt aus der Koerperflaeche, in Blender als Stoff ueber den Koerper gelegt. Masse in Metern.
import bpy, numpy as np, koerper as k
from scipy.sparse import coo_matrix, diags
def lap(n, F, V, r, mal=.5, fest=None):  # glaetten; Raender bleiben auf ihrer Linie
    e = np.array([(f[i], f[(i + 1) % len(f)]) for f in F for i in range(len(f))]); A = coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), (n, n)).tocsr(); A = ((A + A.T) > 0).astype(float); D = diags(1 / np.maximum(1, np.asarray(A.sum(1)).ravel())); L = D @ A
    for _ in range(r): Q = V + (L @ V - V) * mal; V = Q if fest is None else np.where(fest[:, None], V, Q)
    return V
def rand_(F):  # Randkanten
    z = {}
    for f in F:
        for i in range(len(f)): a, b = f[i], f[(i + 1) % len(f)]; z[(min(a, b), max(a, b))] = z.get((min(a, b), max(a, b)), 0) + 1
    return [e for e, n in z.items() if n == 1]
def stueck(V, wahl, teil=('body',)):  # Flaechen, deren Ecken alle in der Auswahl liegen
    F = [k.F[f] for g in teil for f in k.G[g]]; F = [f for f in F if all(wahl[i] for i in f)]
    i = sorted({j for f in F for j in f}); m = {a: b for b, a in enumerate(i)}; return V[i].copy(), [[m[j] for j in f] for f in F], np.array(i)
def normale(V, F): 
    N = np.zeros_like(V)
    for f in F: a = np.cross(V[f[1]] - V[f[0]], V[f[2]] - V[f[0]]); N[f] += a
    return N / np.maximum(1e-12, np.linalg.norm(N, axis=1))[:, None]
def objekt(n, V, F): m = bpy.data.meshes.new(n); m.from_pydata([(v[0], -v[2], v[1]) for v in V], [], F); o = bpy.data.objects.new(n, m); bpy.context.collection.objects.link(o); m.shade_smooth(); return o
def lies(o):  # fertige Form nach allen Modifikatoren
    d = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); m = d.to_mesh(); V = np.zeros(len(m.vertices) * 3); m.vertices.foreach_get('co', V); V = V.reshape(-1, 3); F = [list(p.vertices) for p in m.polygons]; d.to_mesh_clear(); return np.c_[V[:, 0], V[:, 2], -V[:, 1]], F
def simuliere(o, koll, bilder=40, steif=15, biege=.4, masse=.25, schrumpf=0., pin=None, abstand=.003, teil=1, druck=0., schwer=1.):
    for c in koll: 
        if not any(m.type == 'COLLISION' for m in c.modifiers): c.modifiers.new('k', 'COLLISION'); c.collision.thickness_outer = .002; c.collision.cloth_friction = 12
    if teil: u = o.modifiers.new('u', 'SUBSURF'); u.levels = teil; u.render_levels = teil
    c = o.modifiers.new('c', 'CLOTH'); s = c.settings; s.quality = 5; s.mass = masse; s.tension_stiffness = steif; s.compression_stiffness = steif; s.shear_stiffness = steif * .5; s.bending_stiffness = biege; s.shrink_min = schrumpf; s.air_damping = 2; s.effector_weights.gravity = schwer
    if pin is not None: g = o.vertex_groups.new(name='pin'); [g.add([int(i)], float(w), 'REPLACE') for i, w in enumerate(pin) if w > 0]; s.vertex_group_mass = 'pin'; s.pin_stiffness = 20
    c.collision_settings.distance_min = abstand; c.collision_settings.collision_quality = 2; c.collision_settings.use_self_collision = False; c.point_cache.frame_start = 1; c.point_cache.frame_end = bilder
    sc = bpy.context.scene; sc.frame_start = 1; sc.frame_end = bilder
    for f in range(1, bilder + 1): sc.frame_set(f)
    V, F = lies(o); koll_ = bpy.data.objects.remove(o); sc.frame_set(1); return V, F
M = k.gewichte()
def mitten(V): return {a: np.array(b) for a, b in k.punkte(V).items()}
def strecke(V, a, b): d = b - a; return ((V - a) @ d) / (d @ d)  # 0 am Gelenk a, 1 am Gelenk b
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import bmesh
def baum(V, F): return BVHTree.FromPolygons([tuple(v) for v in V], F)
def abstand(P, B, mind):  # jeden Punkt mindestens so weit vor die Haut schieben
    P = P.copy(); m = np.broadcast_to(mind, len(P))
    for i, p in enumerate(P):
        o, n, _, d = B.find_nearest(Vector(p))
        if o is None: continue
        v = Vector(p) - o; t = v.dot(n)
        if t < m[i]: P[i] = np.array(o) + np.array(n) * m[i] if d < .03 or t < 0 else p
    return P
def schnitt(P, F, ebene, n, nur=None):  # alles jenseits der Ebene glatt abschneiden; nur: Auswahl der Punkte
    b = bmesh.new(); L = [b.verts.new(p) for p in P]; b.verts.ensure_lookup_table(); [b.faces.new([L[i] for i in f]) for f in F]; fa = [f for f in b.faces if nur is None or all(nur[v.index] for v in f.verts)] if nur is not None and not b.verts.index_update() else list(b.faces)
    g = fa + list({e for f in fa for e in f.edges}) + list({v for f in fa for v in f.verts}); bmesh.ops.bisect_plane(b, geom=g, dist=1e-5, plane_co=ebene, plane_no=n, clear_outer=True); bmesh.ops.triangulate(b, faces=[f for f in b.faces if len(f.verts) > 4])
    bmesh.ops.remove_doubles(b, verts=b.verts, dist=.0006); bmesh.ops.remove_doubles(b, verts=[v for v in b.verts if v.is_boundary], dist=.0045)  # keine Splitter am Saum
    ob = set(); # nur das groesste zusammenhaengende Stueck behalten
    for v in b.verts:
        if v in ob: continue
        st, l = [v], {v}
        while st:
            for e in st.pop().link_edges:
                for q in e.verts:
                    if q not in l: l.add(q); st.append(q)
        if len(l) > len(ob): ob = l
    bmesh.ops.delete(b, geom=[v for v in b.verts if v not in ob], context='VERTS'); b.verts.index_update(); Q = np.array([v.co[:] for v in b.verts]); G_ = [[v.index for v in f.verts] for f in b.faces]; b.free(); return Q, G_
def feldschnitt(P, F, f):  # alles mit f < 0 entfernen, Rand glatt durch die Kanten
    P = [tuple(p) for p in P]; neu = {}; G_ = []
    def kante(a, b):
        e = (min(a, b), max(a, b))
        if e not in neu: t = f[a] / (f[a] - f[b]); neu[e] = len(P); P.append(tuple(np.array(P[a]) * (1 - t) + np.array(P[b]) * t))
        return neu[e]
    for q in F:
        r = []
        for i, a in enumerate(q):
            b = q[(i + 1) % len(q)]
            if f[a] >= 0: r.append(a)
            if (f[a] >= 0) != (f[b] >= 0): r.append(kante(a, b))
        if len(r) > 2: G_.append(r)
    P = np.array(P); return schnitt(P, G_, (0, 99, 0), (0, 1, 0))
def randglatt(P, F, r=12, mal=.5):  # Saeume ausrunden
    z = {}
    for f in F:
        for i in range(len(f)): z[(f[i], f[(i + 1) % len(f)])] = 1
    n = {}
    for a, b in z:
        if (b, a) not in z: n.setdefault(a, set()).add(b); n.setdefault(b, set()).add(a)
    i = np.array([a for a, l in n.items() if len(l) == 2]); P = P.copy()
    if len(i) == 0: return P
    a, b = np.array([sorted(n[x]) for x in i]).T
    for _ in range(r): P[i] += ((P[a] + P[b]) / 2 - P[i]) * mal
    return P
WARZE = []  # hier liegen die Maschen der Grundform zu eng
def naechste(P, V, n=13380):  # naechster Koerperpunkt, zum Uebernehmen von Gewichten
    from scipy.spatial import cKDTree
    return cKDTree(V[:n]).query(P)[1]
def huelle(P, achse, r):  # Abstand von der Achse mindestens r (Zahl oder je Punkt)
    d = (P - achse) * [1, 0, 1]; l = np.linalg.norm(d, axis=1); k_ = np.maximum(1, r / np.maximum(l, 1e-4)); return achse * [1, 0, 1] + P * [0, 1, 0] + d * k_[:, None]
def oberteil(V, B, arm=.55, saum=-.01, kragen=.0, weit=.014, unten=.9, aermel=.02, tief=.0, eng=0.):
    J = mitten(V); w = np.zeros(len(V), bool); w[:13380] = True; w &= (V[:, 1] > J['leg'][1] + min(saum, 0) - .05) & (M[:, [2, 13, 14]].sum(1) < .5); w &= V[:, 1] < J['neck'][1] + .04
    P, F, idx = stueck(V, w); n = len(P); N = normale(P, F); P = lap(n, F, P, 12)
    if WARZE: from scipy.spatial import cKDTree; d = cKDTree(np.array(WARZE)).query(P)[0]; P = lap(n, F, P, 160, (.6 * np.clip((.10 - d) / .07, 0, 1) ** 2)[:, None])
    P = abstand(P, B, weit)
    a = M[idx][:, [3, 4, 5, 6]].sum(1); ach = np.array([0, 0, J['chest'][2]]) + 0 * P; ach[:, 2] = np.interp(P[:, 1], [J['leg'][1], J['chest'][1], J['neck'][1]], [J['leg'][2] - .005, J['chest'][2] + .01, J['neck'][2]])
    d = P - ach; th = np.arctan2(d[:, 0], d[:, 2]); r = np.hypot(d[:, 0], d[:, 2]); by = J['arm'][1] - .13; g = (np.abs(P[:, 1] - by) < .035) & (a < .3); bins = np.linspace(-np.pi, np.pi, 41); m = (bins[1:] + bins[:-1]) / 2; R = np.array([np.median(r[g & (np.abs(np.angle(np.exp(1j * (th - x)))) < .2)]) if (g & (np.abs(np.angle(np.exp(1j * (th - x)))) < .2)).any() else np.median(r[g]) for x in m])
    soll = np.interp(th, np.r_[m - 2 * np.pi, m, m + 2 * np.pi], np.r_[R, R, R]) * unten; u = np.clip((by - P[:, 1]) / .05, 0, 1) * (a < .5); P = np.where((u > 0)[:, None], P * (1 - u)[:, None] + huelle(P, ach, soll) * u[:, None], P)  # faellt von der Brust gerade herunter
    for s, x in ((-1, [3, 4]), (1, [5, 6])):  # Aermel weiter als der Arm
        f = np.array([s, 1, 1]); A, E, H = J['arm'] * f, J['fore'] * f, J['hand'] * f; q = M[idx][:, x].sum(1); t = np.clip(strecke(P, A, E), 0, 1); u2 = np.clip(strecke(P, E, H), 0, 1); c = A + (E - A) * t[:, None] + (H - E) * u2[:, None]; d = P - c; l = np.linalg.norm(d, axis=1); P = P + d / np.maximum(l, .01)[:, None] * (aermel * np.clip(strecke(P, A, E) * 1.6, 0, 1) * (1 - eng * np.clip((u2 - min(.62, arm - 1.34)) / .3, 0, 1)) * (q > .4))[:, None]
    P = lap(n, F, P, 3); k_ = naechste(P, V)
    for s, x in ((-1, [3, 4, 13]), (1, [5, 6, 14])):
        f = np.array([s, 1, 1]); A, E, H = J['arm'] * f, J['fore'] * f, J['hand'] * f; c = A + (E - A) * arm if arm <= 1 else E + (H - E) * (arm - 1); k_ = naechste(P, V); P, F = schnitt(P, F, c, (E - A) if arm <= 1 else (H - E), M[k_][:, x].sum(1) > .5)
    P, F = schnitt(P, F, (0, J['leg'][1] + saum, 0), (0, -1, 0)); q = (P - J['neck'] - [0, -.01 - tief, .004 + tief * .5]) * [1, .55, 1.05]; P, F = feldschnitt(P, F, np.where(P[:, 1] > J['neck'][1] - .1 - tief, np.linalg.norm(q, axis=1) - .066 - kragen, 1)); return randglatt(P, F), F
def hose(V, B, lang=.95, bund=.09, weit=.006, rohr=.07, eng=.86, falten=1.):
    J = mitten(V); w = np.zeros(len(V), bool); w[:13380] = True; w &= (V[:, 1] < J['leg'][1] + bund + .04) & (M[:, [3, 4, 5, 6, 13, 14]].sum(1) < .5); P, F, idx = stueck(V, w & (M[:, [11, 12]].sum(1) < .9)); n = len(P); P = lap(n, F, P, 8); P = abstand(P, B, weit)
    for s, x in ((-1, [7, 8, 11]), (1, [9, 10, 12])):
        f = np.array([s, 1, 1]); A, E, H = J['leg'] * f, J['shin'] * f, J['foot'] * f; q = (M[idx][:, x].sum(1) > .5) & (P[:, 1] < A[1] - .12); y = P[:, 1]; c = np.c_[np.interp(y, [H[1], E[1], A[1]], [H[0], E[0], A[0]]), y, np.interp(y, [H[1], E[1], A[1]], [H[2] + .005, E[2] - .01, A[2]])]; r = np.interp(y, [H[1], (H[1] + E[1]) / 2, E[1], A[1] - .12], [rohr * eng, rohr * (.5 + .5 * eng), rohr, rohr]); P = np.where(q[:, None], huelle(P, c, r), P)
    P = lap(n, F, P, 3); P = abstand(P, B, weit); fa = np.exp(-((P[:, 1] - J['foot'][1] - .06) / .07) ** 2) + .55 * np.exp(-((P[:, 1] - J['shin'][1]) / .06) ** 2); w_ = np.arctan2(np.abs(P[:, 0]) - J['shin'][0], P[:, 2]); P += normale(P, F) * (.006 * falten * fa * np.sin(P[:, 1] * 260 + 2.2 * np.sin(w_ + P[:, 1] * 9)))[:, None]; P, F = schnitt(P, F, (0, J['leg'][1] + bund, 0), (0, 1, 0)); y = J['foot'][1] + (J['leg'][1] - J['foot'][1]) * (1 - lang); P, F = schnitt(P, F, (0, y, 0), (0, -1, 0)); return randglatt(P, F), F
def schulterhalt(P, J): # Kragen und Schultern halten den Stoff
    o = np.clip((P[:, 1] - J['arm'][1] + .01) / .03, 0, 1) * (np.abs(P[:, 0]) < J['arm'][0] + .02); return np.maximum(o, np.clip(1 - (np.linalg.norm((P - J['neck']) * [1, .8, .8], axis=1) - .1) / .03, 0, 1))
