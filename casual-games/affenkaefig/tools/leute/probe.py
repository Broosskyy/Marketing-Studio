# Schnelles Bild in Blender: bv/bin/python probe.py bild.png name
import sys, os; sys.path.insert(0, os.path.dirname(__file__))
import bpy, numpy as np, koerper as k
def netz(n, V, F): m = bpy.data.meshes.new(n); m.from_pydata([(v[0], -v[2], v[1]) for v in V], [], F); o = bpy.data.objects.new(n, m); bpy.context.collection.objects.link(o); m.shade_smooth(); return o
def buehne(px=(700, 900), kam=((0, -3.2, 1.35), (0, 0, .9)), fov=35, n=24):
    s = bpy.context.scene; s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'; s.cycles.samples = n; s.cycles.use_denoising = True; s.render.resolution_x, s.render.resolution_y = px; w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.55, .62, .72, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .7
    l = bpy.data.objects.new('l', bpy.data.lights.new('l', 'SUN')); l.data.energy = 3; l.data.angle = .1; l.rotation_euler = (.9, .15, .6); bpy.context.collection.objects.link(l)
    from mathutils import Vector
    c = bpy.data.objects.new('c', bpy.data.cameras.new('c')); c.data.angle = np.radians(fov); c.location = kam[0]; c.rotation_euler = (Vector(kam[1]) - Vector(kam[0])).to_track_quat('-Z', 'Y').to_euler(); bpy.context.collection.objects.link(c); s.camera = c
def leer(): bpy.ops.wm.read_factory_settings(use_empty=True)
if __name__ == '__main__':
    leer(); L = [dict(mann=0, herkunft={'caucasian': 1}), dict(mann=1, herkunft={'caucasian': 1}, kraft=.65), dict(mann=1, herkunft={'african': 1}, kraft=.7), dict(mann=0, herkunft={'asian': 1}, gewicht=.4)]; import time
    for i, p in enumerate(L):
        t = time.time(); V = k.haltung(k.forme(p)); F = [k.F[f] for g in ('body', 'helper-l-eye', 'helper-r-eye') for f in k.G[g]]; print(i, 'Hoehe', V[:13380, 1].max(), {a: np.round(b, 3).tolist() for a, b in k.punkte(V).items()}, round(time.time() - t, 1)); o = netz(f'p{i}', V, F); o.location.x = (i - 1.5) * 1.15
        q = o.modifiers.new('s', 'SUBSURF'); q.render_levels = 1; m = bpy.data.materials.new('h'); m.use_nodes = True; m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.55, .36, .27, 1); m.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = .5; o.data.materials.append(m)
    buehne((1500, 800), ((0, -5.5, 1.1), (0, 0, .88))); bpy.context.scene.render.filepath = sys.argv[1]; bpy.ops.render.render(write_still=True)
