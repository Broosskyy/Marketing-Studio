"""Zweige aus 3D-Scans (Poly Haven, CC0) als flache Karten rendern: <python mit bpy> blattkarten.py <modelle> <ziel>
Ergebnis: laub_farbe.png (RGBA, 2x2 Karten) und laub_relief.png (Normalen in Kartenlage)"""
import bpy, sys, os, math, numpy as np
from mathutils import Vector, Matrix
MOD, ZIEL = sys.argv[1:3]; G = 1024
def leer(): bpy.ops.wm.read_factory_settings(use_empty=True)
def lade(n):
    leer(); bpy.ops.import_scene.gltf(filepath=f'{MOD}/{n}/{n}.gltf'); return [o for o in bpy.data.objects if o.type == 'MESH']
def stoffe(o, art):  # nur Farbe oder nur Normale ausgeben, Alpha bleibt
    for m in o.data.materials:
        nt = m.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); aus = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'); em = nt.nodes.new('ShaderNodeEmission'); tr = nt.nodes.new('ShaderNodeBsdfTransparent'); mi = nt.nodes.new('ShaderNodeMixShader')
        if art == 'farbe' and b.inputs['Base Color'].links: nt.links.new(b.inputs['Base Color'].links[0].from_socket, em.inputs[0])
        elif art == 'relief':
            ge = nt.nodes.new('ShaderNodeNewGeometry'); q = b.inputs['Normal'].links[0].from_socket if b.inputs['Normal'].links else ge.outputs['Normal']; v = nt.nodes.new('ShaderNodeVectorTransform'); v.vector_type = 'NORMAL'; v.convert_from = 'WORLD'; v.convert_to = 'CAMERA'; nt.links.new(q, v.inputs[0])
            fl = nt.nodes.new('ShaderNodeVectorMath'); fl.operation = 'MULTIPLY_ADD'; fl.inputs[1].default_value = (.5, .5, -.5); fl.inputs[2].default_value = (.5, .5, .5); nt.links.new(v.outputs[0], fl.inputs[0]); nt.links.new(fl.outputs[0], em.inputs[0])
        if 'gras' in m.name:  # hier steckt die Durchsicht nur als Schwarz im Farbbild
            bw = nt.nodes.new('ShaderNodeRGBToBW'); g = nt.nodes.new('ShaderNodeMath'); g.operation = 'GREATER_THAN'; g.inputs[1].default_value = .012; nt.links.new(b.inputs['Base Color'].links[0].from_socket, bw.inputs[0]); nt.links.new(bw.outputs[0], g.inputs[0]); nt.links.new(g.outputs[0], mi.inputs[0])
        elif b.inputs['Alpha'].links: nt.links.new(b.inputs['Alpha'].links[0].from_socket, mi.inputs[0])
        else: mi.inputs[0].default_value = 1
        nt.links.new(tr.outputs[0], mi.inputs[1]); nt.links.new(em.outputs[0], mi.inputs[2]); nt.links.new(mi.outputs[0], aus.inputs[0])
def schnitt(o, mitte, r):  # alles ausserhalb der Kugel weg
    me = o.data; n = len(me.polygons); c = np.empty(n * 3, np.float32); me.polygons.foreach_get('center', c); c = c.reshape(-1, 3); import bmesh
    k = np.linalg.norm(c - np.array(mitte), axis=1) < r; bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[bm.faces[i] for i in np.nonzero(~k)[0]], context='FACES'); q = me.copy(); bm.to_mesh(q); bm.free(); p = bpy.data.objects.new('t', q); bpy.context.scene.collection.objects.link(p); return p
def bild(pfad, M, br, farbe):
    s = bpy.context.scene; s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'; s.cycles.samples = 24 if farbe else 8; s.cycles.use_denoising = False; s.cycles.transparent_max_bounces = 64; s.render.film_transparent = True; s.render.resolution_x = s.render.resolution_y = G; s.view_settings.view_transform = 'Standard' if farbe else 'Raw'; s.render.image_settings.color_mode = 'RGBA'; s.render.image_settings.color_depth = '8'
    c = bpy.data.cameras.new('k'); c.type = 'ORTHO'; c.ortho_scale = br; k = bpy.data.objects.new('k', c); s.collection.objects.link(k); k.matrix_world = M; s.camera = k; s.render.filepath = pfad; bpy.ops.render.render(write_still=True)
def duenn(p, teil, nr):  # ganze Blaetter weglassen, damit man durch den Zweig sehen kann
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components; import bmesh
    me = p.data; E = np.empty(len(me.edges) * 2, np.int32); me.edges.foreach_get('vertices', E); E = E.reshape(-1, 2); n = len(me.vertices); _, L = connected_components(coo_matrix((np.ones(len(E)), (E[:, 0], E[:, 1])), (n, n)), directed=False); w = np.random.default_rng(nr).random(L.max() + 1); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.material_index == 1 and w[L[f.verts[0].index]] > teil], context='FACES'); bm.to_mesh(me); bm.free()
def karte(name, nr, mitte, r, hin, br, teil=1):
    """hin: Wuchsrichtung, zeigt in der Karte nach oben"""
    for art in ('farbe', 'relief'):
        o = lade(name)[0]; p = schnitt(o, mitte, r); teil < 1 and duenn(p, teil, nr); [setattr(q, 'hide_render', True) for q in bpy.data.objects if q != p]; stoffe(p, art); y = Vector(hin).normalized(); z = (Vector((0, 0, 1)) - y * y.z).normalized(); x = y.cross(z); M = Matrix((x, y, z)).transposed().to_4x4(); M.translation = Vector(mitte) + z * 3; bild(f'{ZIEL}/karte{nr}_{art}.png', M, br, art == 'farbe')
def laub():
    o = lade('tree_small_02')[0]; me = o.data; n = len(me.polygons); c = np.empty(n * 3, np.float32); me.polygons.foreach_get('center', c); c = c.reshape(-1, 3); mi = np.empty(n, np.int32); me.polygons.foreach_get('material_index', mi); L = c[mi == 1]
    from scipy.spatial import cKDTree
    t = cKDTree(L[::20]); rng = np.random.default_rng(3); K = L[rng.integers(0, len(L), 400)]; d = np.array([len(t.query_ball_point(k, .42)) for k in K]); m = L.mean(0); f = d * np.clip(np.linalg.norm((K - m)[:, :2], axis=1), 0, 1.2); wahl = []
    for i in np.argsort(-f):
        if all(np.linalg.norm(K[i] - K[j]) > .75 for j in wahl): wahl.append(i)
        if len(wahl) == 4: break
    for nr, i in enumerate(wahl): h = K[i] - m; h[2] *= .3; karte('tree_small_02', nr, [float(v) for v in K[i]], .3, [float(v) for v in h], .6, .5 if nr else .32)
def nadel():  # zwei lange Fichtenaeste von oben
    o = lade('fir_sapling_medium')[0]; me = o.data; n = len(me.polygons); c = np.empty(n * 3, np.float32); me.polygons.foreach_get('center', c); c = c.reshape(-1, 3)
    for nr, (z, w) in enumerate(((2.2, None), (4.4, None))):
        k = c[(abs(c[:, 2] - z) < .5) & (np.hypot(c[:, 0], c[:, 1]) > .4)]; a = np.arctan2(k[:, 1], k[:, 0]); h, e = np.histogram(a, 24, (-math.pi, math.pi)); j = h.argmax(); a0 = (e[j] + e[j + 1]) / 2; r = np.percentile(np.hypot(*k[abs(a - a0) < .2][:, :2].T), 98); q = k[abs(a - a0) < .2]; zz = float(np.median(q[:, 2])); R = (r + .1) / 2
        karte('fir_sapling_medium', 4 + nr, [math.cos(a0) * R, math.sin(a0) * R, zz], R, [math.cos(a0), math.sin(a0), .0], 2 * R)
def gras():  # Streifen aus vielen Bueschen von der Seite: 6 kurzer Rasen, 7 hohe Wiese
    rng = np.random.default_rng(5)
    for nr, br, L in ((6, .5, [('grass_medium_01', ('large', 'mid', 'small'), 46, 1.0)]), (7, .62, [('grass_medium_01', ('large', 'mid', 'tall'), 40, 1.25), ('grass_medium_02', ('_c', '_d', '_e'), 12, 1.0)])):
        for art in ('farbe', 'relief'):
            leer(); rng = np.random.default_rng(nr); alle = []
            for n, w, anz, gr in L:
                vor = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=f'{MOD}/{n}/{n}.gltf'); neu = [o for o in bpy.data.objects if o not in vor]; V = [o for o in neu if any(x in o.name for x in w)]
                for o in V: stoffe(o, art) if not o.data.materials[0].get('ok') else None; o.data.materials[0]['ok'] = 1
                for i in range(anz): o = V[rng.integers(len(V))]; k = bpy.data.objects.new('g', o.data); bpy.context.scene.collection.objects.link(k); k.location = (rng.uniform(-.36, .36) * br, rng.uniform(-.1, .1), -.005); k.rotation_euler = (0, 0, rng.uniform(0, 6.3)); g = gr * rng.uniform(.75, 1.15); k.scale = (g, g, g)
                for o in neu: o.hide_render = True
            M = Matrix(((1, 0, 0), (0, 0, -1), (0, 1, 0))).to_4x4(); M.translation = Vector((0, -3, br / 2)); bild(f'{ZIEL}/karte{nr}_{art}.png', M, br, art == 'farbe')
if __name__ == '__main__': os.makedirs(ZIEL, exist_ok=True); [globals()[n]() for n in (sys.argv[3:] or ('laub', 'nadel', 'gras'))]
