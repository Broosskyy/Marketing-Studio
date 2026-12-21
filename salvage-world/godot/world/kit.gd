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
func lathe(p:Vector3,sections:Array,col:Color,count:=12,smooth:=false):
	var first_vertex = v.size()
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
	if smooth:
		var collected := {}
		for i in range(first_vertex,v.size()):
			var vertex = v[i]
			collected[vertex] = collected.get(vertex,Vector3.ZERO) + n[i]
		for i in range(first_vertex,v.size()):
			n[i] = collected[v[i]].normalized()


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

# Smooth ellipsoid with intentionally uneven contours for carved stone and foliage.
func sculpt(center: Vector3, extent: Vector3, color: Color, segments := 12, rings := 8, irregularity := 0.06):
	for row in rings:
		for column in segments:
			var points = []
			var normals = []
			for corner in [Vector2i(0,0), Vector2i(0,1), Vector2i(1,1), Vector2i(1,0)]:
				var longitude = float(column + corner.x) * TAU / segments
				var latitude = float(row + corner.y) * PI / rings - PI * .5
				var unit = Vector3(cos(longitude)*cos(latitude), sin(latitude), sin(longitude)*cos(latitude))
				var contour = 1.0 + irregularity * sin(unit.x * 6.0 + unit.z * 7.0) * cos(unit.y * 8.0)
				points.append(center + unit * extent * contour)
				normals.append((unit / extent).normalized())
			for index in [0,2,1,0,3,2]:
				v.append(pose * points[index])
				n.append(pose.basis * normals[index])
				c.append(color.lerp(Color.WHITE, .08 * (normals[index].y + 1.0)))
