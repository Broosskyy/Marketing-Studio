"""Off-line Blender model check, not a Unity capture."""
import bpy, sys, os, struct, math
from pathlib import Path
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.render.engine='CYCLES'
scene.cycles.samples=16
scene.cycles.use_denoising=False
scene.render.resolution_x=1200
scene.render.resolution_y=720
scene.render.resolution_percentage=100
scene.world=bpy.data.worlds.new('Studio')
scene.world.use_nodes=True
scene.world.node_tree.nodes['Background'].inputs[0].default_value=(.53,.67,.95,1)
scene.view_settings.view_transform='AgX'
scene.view_settings.look='AgX - Medium High Contrast'
mat=bpy.data.materials.new('Pigment')
mat.use_nodes=True
node=mat.node_tree.nodes.new('ShaderNodeVertexColor')
node.layer_name='Pigment'
mat.node_tree.links.new(node.outputs[0],mat.node_tree.nodes['Principled BSDF'].inputs[0])
def part(name,p=(0,0,0),parent=None,angle=0):
    m=bpy.data.meshes.new(name)
    if name!='Joint':
        with (Path(__file__).resolve().parents[1]/'Assets/Resources/Art'/(name+'.bytes')).open('rb') as f:
            nv,ni=struct.unpack('<ii',f.read(8))
            v=list(struct.iter_unpack('<3f4B',f.read(nv*16)))
            faces=list(struct.iter_unpack('<3H',f.read()))
        assert len(faces)*3==ni
        m.from_pydata([(x,-z,y) for x,y,z,*_ in v],[],faces)
        assert not m.validate()
        attr=m.color_attributes.new(name='Pigment',type='BYTE_COLOR',domain='POINT')
        for d,c in zip(attr.data,v):d.color_srgb=[s/255 for s in c[3:]]
        m.materials.append(mat)
        for f in m.polygons:f.use_smooth=True
    obj=bpy.data.objects.new(name,m)
    scene.collection.objects.link(obj)
    obj.parent=parent
    obj.location=(p[0],-p[2],p[1])
    obj.rotation_euler.z=angle
    return obj
def model(x,z,rot):
    root=part('Joint',(x,.91,z),None,rot)
    part('Jacket',parent=root)
    part('Head',(0,.498,0),root,-.12)
    for s in [-1,1]:
        a=part('Thigh',(s*.103,0,0),root)
        a.rotation_euler.y=-s*.105
        part('Boot',(0,-.415,0),a)
        a=part('Sleeve',(s*.217,.414,0),root)
        a.rotation_euler.y=-s*.26
        a.rotation_euler.x=-.19
        g=part('Glove',(0,-.292,0),a)
        g.rotation_euler.x=-.39
        if s==1: part('Hook',(0,-.26,0),g).rotation_euler.x=.94
bpy.ops.mesh.primitive_plane_add(size=200,location=(0,0,-.009))
ground=bpy.context.object
floor=bpy.data.materials.new('Floor')
floor.diffuse_color=(.12,.25,.26,1)
ground.data.materials.append(floor)
bpy.ops.object.light_add(type='SUN',location=(1,-4,8))
sun=bpy.context.object
sun.rotation_euler=(.62,-.48,-.4)
sun.data.energy=3
sun.data.angle=.13
sun.data.color=(1,.81,.62)
bpy.ops.object.camera_add()
cam=bpy.context.object
scene.camera=cam
def render(file,eye,look,lens):
    cam.location=eye
    cam.rotation_euler=(Vector(look)-cam.location).to_track_quat('-Z','Y').to_euler()
    cam.data.lens=lens
    scene.render.filepath=str(Path.cwd()/(file+'-Blender.png'))
    bpy.ops.render.render(write_still=True)
model(-.61,0,.37)
model(.51,0,3.8)
part('Wasp',(1.39,1.34,-1.45),None,-.52)
part('Token',(-1.35,0,0))
render('Pilotin',(0,-5.35,1.47),(0,0,.96),54)
for o in list(scene.objects):
    if o not in [sun,cam,ground]: bpy.data.objects.remove(o,do_unlink=True)
part('Chandlery',(-7,0,3),None,.52)
part('Inn',(2,0,5),None,-.21)
part('Forge',(10,0,1.7),None,-.8)
part('Mill',(-3,0,13))
part('Sails',(-3,6.6,10.36)).rotation_euler.y=.52
part('Maple0',(-10,0,-.1))
part('Lime0',(11,0,4))
part('Lime0',(-1,0,6))
part('Flags',(0,0,-1))
for i in range(32):
    s=(-1)**i
    part('Meadow',(s*(3+i%7),0,-(i%5)),None,i)
render('Dorf',(5,29,6),(0,-3,3.85),42)
