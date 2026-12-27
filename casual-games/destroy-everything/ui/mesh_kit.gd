extends RefCounted
# Builds low-poly models from simple solids. Every solid is convex, flat shaded and coloured per corner;
# a colour with alpha below 1 glows. The outline of a model is a second, slightly larger shell, so each
# corner also stores the direction in which it moves outwards.
const SHADE := """shader_type spatial;
render_mode diffuse_lambert, specular_schlick_ggx;
instance uniform vec4 tint : source_color, instance_index(0) = vec4(1.0);
instance uniform float flash : instance_index(1) = 0.0;
instance uniform float power : instance_index(2) = 1.0;
instance uniform float fade : instance_index(3) = 0.0;
// Shiny looks: height and width of a band of light.
instance uniform vec2 shine : instance_index(4) = vec2(-99.0,1.0);
// Camera inside the game: painted metal with plates, scratches and a reflection of the sky.
uniform float gloss = 0.0;
// Night in the block city: a cold edge of light, so that figures stand out.
uniform vec3 edge_light = vec3(0.0);
varying vec3 place;
varying vec3 own;
varying vec3 side;
void vertex() { place = (MODEL_MATRIX*vec4(VERTEX,1.0)).xyz; own = VERTEX; side = NORMAL; }
float hash(vec2 p) { p = fract(p*vec2(0.1031,0.1030)); p += dot(p,p.yx+33.33); return fract((p.x+p.y)*p.x*1.7); }
float noise(vec2 p) {
	vec2 i = floor(p); vec2 f = fract(p); f = f*f*(3.0-2.0*f);
	return mix(mix(hash(i),hash(i+vec2(1.0,0.0)),f.x),mix(hash(i+vec2(0.0,1.0)),hash(i+vec2(1.0,1.0)),f.x),f.y);
}
void fragment() {
	if (fade>0.01) {
		vec2 cell = mod(floor(FRAGCOORD.xy),4.0);
		float step_at = fract((cell.x*5.0+cell.y*3.0)/16.0+mod(cell.x+cell.y,2.0)*0.5);
		if (step_at<fade) discard;
	}
	vec3 base = pow(COLOR.rgb,vec3(2.2));
	float glow = 1.0-COLOR.a;
	ALBEDO = base*tint.rgb*(1.0-glow*0.75);
	ROUGHNESS = 0.62;
	METALLIC = 0.0;
	SPECULAR = 0.35;
	float rim = pow(1.0-clamp(dot(NORMAL,VIEW),0.0,1.0),3.0);
	if (gloss>0.0) {
		vec3 a = abs(side);
		vec2 p = a.y>a.x && a.y>a.z ? own.xz : a.x>a.z ? own.zy : own.xy;
		// Fine marks fade out where they would be smaller than a pixel.
		vec2 step19 = fwidth(p*19.0);
		vec2 step7 = fwidth(p*7.0);
		float worn = mix(noise(p*7.0),0.5,smoothstep(0.35,0.9,max(step7.x,step7.y)))*0.6+mix(noise(p*19.0),0.5,smoothstep(0.35,0.9,max(step19.x,step19.y)))*0.4;
		vec2 seam = abs(fract(p*2.6+0.5)-0.5);
		vec2 wide = fwidth(p*2.6);
		float line = (1.0-smoothstep(0.022,0.022+max(wide.x,wide.y)*1.5,min(seam.x,seam.y)))*(1.0-smoothstep(0.12,0.35,max(wide.x,wide.y)));
		float plate = hash(floor(p*2.6+0.5));
		float solid = (1.0-glow)*gloss;
		ALBEDO *= mix(1.0,(0.86+0.24*plate)*(1.0-0.34*line)*(0.80+0.36*worn)*mix(0.62,1.08,smoothstep(0.0,1.1,place.y)),solid);
		ALBEDO = mix(ALBEDO,vec3(0.42,0.43,0.46),smoothstep(0.76,0.84,worn)*0.45*solid);
		ROUGHNESS = mix(0.62,0.22+0.38*worn,solid);
		METALLIC = 0.45*solid;
		SPECULAR = 0.6;
		rim *= 1.0+0.9*gloss;
	}
	EMISSION = edge_light*rim*(1.0-glow)+base*glow*(0.95+0.15*gloss)*power+(base*tint.rgb+0.06)*rim*0.55+vec3(flash)
		+vec3(1.0,0.98,0.88)*0.9*max(0.0,1.0-abs(place.y+place.x*0.25-MODEL_MATRIX[3].x*0.25-shine.x)/shine.y);
}"""
const SHELL := """shader_type spatial;
render_mode unshaded, cull_front, shadows_disabled;
instance uniform float fade : instance_index(3) = 0.0;
uniform float width = 0.024;
void vertex() {
	vec3 way = vec3(UV.x,UV.y,UV2.x);
	float size = length((MODEL_MATRIX*vec4(1.0,0.0,0.0,0.0)).xyz);
	VERTEX += way*width/max(size,0.001);
}
void fragment() {
	if (fade>0.01) discard;
	ALBEDO = vec3(0.010,0.012,0.020);
}"""
static var _material: ShaderMaterial
static var _plain: ShaderMaterial
static var _matte: ShaderMaterial

static func material(outline: bool = true) -> ShaderMaterial:
	if _material==null:
		var shade := Shader.new()
		shade.code = SHADE
		var shell := Shader.new()
		shell.code = SHELL
		_plain = ShaderMaterial.new()
		_plain.shader = shade
		_material = ShaderMaterial.new()
		_material.shader = shade
		var hull := ShaderMaterial.new()
		hull.shader = shell
		_material.next_pass = hull
	return _material if outline else _plain

# For the ground, roads and walls: never glossy.
static func matte() -> ShaderMaterial:
	if _matte==null:
		_matte = ShaderMaterial.new()
		_matte.shader = material(false).shader
	return _matte

static var _gloss := -1.0
static func set_gloss(much: float) -> void:
	if much==_gloss: return
	_gloss = much
	for paint in [material(true),material(false)]: paint.set_shader_parameter("gloss",much)

var points := PackedVector3Array()
var normals := PackedVector3Array()
var colors := PackedColorArray()
var ways := PackedVector2Array()
var ways2 := PackedVector2Array()
# Everything that follows is placed with this (used for tilted groups and mirrored sides).
var place := Transform3D.IDENTITY

func _solid(faces: Array, tone: Color) -> void:
	var middle := Vector3.ZERO
	var count := 0
	for face in faces:
		for p in face:
			middle += p
			count += 1
	middle /= float(maxi(1,count))
	var out := {}
	var flat: Array = []
	for face in faces:
		var n := Vector3.ZERO
		for i in range(face.size()):
			n += (face[i]-face[0]).cross(face[(i+1)%face.size()]-face[0])
		n = n.normalized()
		var turned := n.dot(face[0]-middle)<0.0
		if turned: n = -n
		flat.append([n,turned])
		for p in face:
			var key := Vector3i((p*2000.0).round())
			out[key] = out.get(key,Vector3.ZERO)+n
	for f in range(faces.size()):
		var face: Array = faces[f]
		var n: Vector3 = flat[f][0]
		for i in range(1,face.size()-1):
			# Godot shows the side whose corners run clockwise.
			var three := [face[0],face[i],face[i+1]] if flat[f][1] else [face[0],face[i+1],face[i]]
			for p in three:
				points.append(p)
				normals.append(n)
				colors.append(tone)
				var way: Vector3 = Vector3(out[Vector3i((p*2000.0).round())]).normalized()
				ways.append(Vector2(way.x,way.y))
				ways2.append(Vector2(way.z,0.0))

func _spot(at: Vector3, turn: Vector3) -> Transform3D:
	return place*Transform3D(Basis.from_euler(turn),at)

# A box with cut edges.
func box(at: Vector3, size: Vector3, tone: Color, turn := Vector3.ZERO, cut := -1.0, taper := 1.0) -> void:
	var t := _spot(at,turn)
	var h := size*0.5
	var c := minf(minf(h.x,h.y),h.z)*0.28 if cut<0.0 else cut
	var near := func(s: Vector3, axis: int) -> Vector3:
		var p := Vector3(s.x*(h.x-c),s.y*(h.y-c),s.z*(h.z-c))
		p[axis] = s[axis]*h[axis]
		if taper!=1.0 and s.y>0.0:
			p.x *= taper
			p.z *= taper
		return t*p
	var faces: Array = []
	for axis in range(3):
		var u := (axis+1)%3
		var v := (axis+2)%3
		for side in [-1.0,1.0]:
			var ring: Array = []
			for corner in [[-1.0,-1.0],[1.0,-1.0],[1.0,1.0],[-1.0,1.0]]:
				var s := Vector3.ZERO
				s[axis] = side
				s[u] = corner[0]
				s[v] = corner[1]
				ring.append(near.call(s,axis))
			faces.append(ring)
		for a in ([-1.0,1.0] if c>0.0 else []):
			for b in [-1.0,1.0]:
				var low := Vector3.ZERO
				low[axis] = -1.0
				low[u] = a
				low[v] = b
				var high := low
				high[axis] = 1.0
				faces.append([near.call(low,u),near.call(high,u),near.call(high,v),near.call(low,v)])
	for x in ([-1.0,1.0] if c>0.0 else []):
		for y in [-1.0,1.0]:
			for z in [-1.0,1.0]:
				var s := Vector3(x,y,z)
				faces.append([near.call(s,0),near.call(s,1),near.call(s,2)])
	_solid(faces,tone)

# A tube, cone or crystal between two points.
func tube(from: Vector3, to: Vector3, r0: float, r1: float, tone: Color, sides := 8) -> void:
	var a := place*from
	var b := place*to
	var axis := (b-a).normalized()
	var side := axis.cross(Vector3.UP if absf(axis.y)<0.95 else Vector3.RIGHT).normalized()
	var other := axis.cross(side)
	var k := place.basis.get_scale().x
	var low: Array = []
	var high: Array = []
	for i in range(sides):
		var w := side*cos(TAU*i/sides)+other*sin(TAU*i/sides)
		low.append(a+w*r0*k)
		high.append(b+w*r1*k)
	var faces: Array = []
	for i in range(sides):
		var j := (i+1)%sides
		if r1<=0.0005: faces.append([low[i],low[j],b])
		elif r0<=0.0005: faces.append([a,high[j],high[i]])
		else: faces.append([low[i],low[j],high[j],high[i]])
	if r0>0.0005: faces.append(low)
	if r1>0.0005: faces.append(high)
	_solid(faces,tone)

func crystal(from: Vector3, to: Vector3, r: float, tone: Color, sides := 5) -> void:
	var mid := from.lerp(to,0.35)
	tube(from,mid,r*0.45,r,tone,sides)
	tube(mid,to,r,0.0,tone.lightened(0.18) if tone.a>=1.0 else tone,sides)

func ball(at: Vector3, size: Vector3, tone: Color, turn := Vector3.ZERO, sides := 8, rows := 5) -> void:
	var t := _spot(at,turn)
	var ring := func(row: int) -> Array:
		var v := PI*float(row)/float(rows)
		var line: Array = []
		for i in range(sides):
			var u := TAU*float(i)/float(sides)
			line.append(t*(Vector3(sin(v)*cos(u),cos(v),sin(v)*sin(u))*size*0.5))
		return line
	var faces: Array = []
	for row in range(rows):
		var a: Array = ring.call(row)
		var b: Array = ring.call(row+1)
		for i in range(sides):
			var j := (i+1)%sides
			if row==0: faces.append([a[0],b[i],b[j]])
			elif row==rows-1: faces.append([a[i],b[0],a[j]])
			else: faces.append([a[i],b[i],b[j],a[j]])
	_solid(faces,tone)

# A flat piece of floor, seen from above.
func flat(area: Rect2, height: float, tone: Color) -> void:
	var a := area.position
	var b := area.end
	for p in [Vector3(a.x,height,a.y),Vector3(b.x,height,a.y),Vector3(b.x,height,b.y),Vector3(a.x,height,a.y),Vector3(b.x,height,b.y),Vector3(a.x,height,b.y)]:
		points.append(place*p)
		normals.append(Vector3.UP)
		colors.append(tone)
		ways.append(Vector2.ZERO)
		ways2.append(Vector2.ZERO)

# The same on the left and on the right.
func both(draw: Callable) -> void:
	var keep := place
	draw.call(1.0)
	place = keep*Transform3D(Basis.from_scale(Vector3(-1,1,1)),Vector3.ZERO)
	draw.call(-1.0)
	place = keep

func mesh() -> ArrayMesh:
	var data := []
	data.resize(Mesh.ARRAY_MAX)
	data[Mesh.ARRAY_VERTEX] = points
	data[Mesh.ARRAY_NORMAL] = normals
	data[Mesh.ARRAY_COLOR] = colors
	data[Mesh.ARRAY_TEX_UV] = ways
	data[Mesh.ARRAY_TEX_UV2] = ways2
	var made := ArrayMesh.new()
	made.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,data)
	return made
