extends RefCounted
# Build whole architectural modules or articulated body segments in a single draw.
var v:=PackedVector3Array()
var n:=PackedVector3Array()
var c:=PackedColorArray()
var pose:=Transform3D.IDENTITY
const U=Vector3.UP
const R=Vector3.RIGHT
const B=Vector3.BACK

func tri(a:Vector3,b:Vector3,d:Vector3,col:Color):
	var norm:Vector3=pose.basis*((b-a).cross(d-a)).normalized()
	for pt in [a,d,b]:
		v.append(pose*pt)
		n.append(norm)
		c.append(col)

func quad(a,b,d,e,col):
	tri(a,b,d,col)
	tri(a,d,e,col)

func box(p:Vector3,s:Vector3,col:Color,rot:=Vector3.ZERO):
	var m=Basis.from_euler(rot).scaled_local(s*0.5)
	for axes in [[m.x,m.y,m.z],[m.y,m.z,m.x],[m.z,m.x,m.y]]:
		var x=axes[0]
		var y=axes[1]
		var z=axes[2]
		quad(p+z-x-y,p+z+x-y,p+z+x+y,p+z-x+y,col)
		quad(p-z+x-y,p-z-x-y,p-z-x+y,p-z+x+y,col)

func beam(a:Vector3,b:Vector3,r:float,col:Color,end:=-1.0,count:=8):
	var axis=(b-a).normalized()
	var x=axis.cross(R if abs(axis.x)<0.9 else B).normalized()
	var y=axis.cross(x)
	if end<0: end=r
	var prev=x
	for i in range(1,count+1):
		var angle=i*TAU/count
		var point=x*cos(angle)+y*sin(angle)
		quad(a+prev*r,a+point*r,b+point*end,b+prev*end,col)
		tri(a,a+point*r,a+prev*r,col)
		tri(b,b+prev*end,b+point*end,col)
		prev=point

# Horizontal sections (half width, height, half depth, depth offset).
func lathe(p:Vector3,sections:Array,col:Color,count:=12):
	var last=[]
	for s in sections:
		var ring=[]
		for j in count:
			var a=(j+0.5)*TAU/count
			ring.append(p+Vector3(s[0]*cos(a),s[1],s[2]*sin(a)+s[3],))
		for j in count:
			if last.is_empty(): tri(p+Vector3(0,s[1],s[3]),ring[j-1],ring[j],col)
			else: quad(last[j-1],ring[j-1],ring[j],last[j],col)
		last=ring
	for j in count: tri(p+Vector3(0,sections[-1][1],sections[-1][3]),last[j],last[j-1],col)

func oval(p:Vector3,s:Vector3,col:Color,k:=9):
	var rings=[]
	for i in 6:
		var angle=(i-2.5)*0.56
		rings.append([cos(angle)*s.x,sin(angle)*s.y,cos(angle)*s.z,0])
	lathe(p,rings,col,k)

func mesh(mat:Material=null,lod:=false):
	var arr=[]
	arr.resize(Mesh.ARRAY_MAX)
	arr[Mesh.ARRAY_VERTEX]=v
	arr[Mesh.ARRAY_NORMAL]=n
	arr[Mesh.ARRAY_COLOR]=c
	var m=ArrayMesh.new()
	m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,arr)
	if lod:
		var importer=ImporterMesh.new()
		importer.add_surface(Mesh.PRIMITIVE_TRIANGLES,arr)
		importer.generate_lods(60,25,[])
		m=importer.get_mesh()
	if mat==null:
		mat=StandardMaterial3D.new()
		mat.vertex_color_use_as_albedo=true
		mat.vertex_color_is_srgb=true
		mat.roughness=0.79
	m.surface_set_material(0,mat)
	return m

func place(parent:Node3D,at:=Vector3.ZERO,mat:Material=null,lod:=false):
	var mi=MeshInstance3D.new()
	mi.mesh=mesh(mat,lod)
	parent.add_child(mi)
	mi.position=at
	return mi
