extends Node3D
# Draws the blocks of the city (core/block_world.gd) as pieces of 16x16x16. Only sides you can see are built,
# equal neighbours become one strip, corners are darkened. A changed piece is rebuilt in the background.
const World := preload("res://core/block_world.gd")
const C := World.CHUNK
const P := C+2               # with a border of one block
const PP := P*P
const TILE := 256
const COLUMNS := 5
const TILE_COUNT := 30
# Tile on top, on the side, below: by material.
const TOP := [0,0,1,2,3,4,5,6,8,11,11,11,11,11,14,15,16,17,18,19,20,21,22,23,24,25,26,27,28,29,16,15]
const SIDE := [0,8,8,8,8,8,5,7,8,9,10,11,12,13,14,15,16,17,18,19,11,21,22,23,24,25,26,27,28,29,16,15]
const LEAF_CUT := """	if (blade<0.5) {
		// A tuft of grass: single blades, narrow at the top, some with a flower.
		float n = floor(at.x*11.0);
		float tall = 0.35+0.65*hash(vec2(n,floor(spot.x+spot.z)));
		float h = COLOR.b/tall;
		if (abs(fract(at.x*11.0)-0.5)>0.42*(1.0-h)) discard;
		tone = mix(vec3(0.085,0.165,0.030),vec3(0.26,0.42,0.08),h);
		float kind = hash(vec2(n*1.7,floor(spot.z*2.0)));
		if (h>0.72 && kind>0.93) tone = kind>0.965 ? vec3(0.85,0.55,0.05) : vec3(0.75,0.10,0.12);
	} else if (dot(tone,vec3(0.3,0.6,0.1))<0.030) discard;
	else tone *= vec3(1.22,1.02,1.15);
"""
const SOLID := """shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx;
uniform sampler2DArray paint : source_color, filter_linear_mipmap, repeat_enable;
uniform sampler2DArray relief : filter_linear_mipmap, repeat_enable;
uniform bool fine = true;
uniform float night = 0.0;
uniform float wet = 0.0;
uniform vec4 lamps[8];
varying float blade;
varying vec3 spot;
varying flat vec3 out_way;
varying flat float layer;
void vertex() {
	spot = VERTEX; blade = COLOR.a;
	if (blade<0.5) VERTEX.xz += vec2(sin(TIME*1.7+spot.x*0.9+spot.z*0.6),cos(TIME*1.3+spot.z*0.8))*0.07*COLOR.b;
	out_way = NORMAL; layer = floor(COLOR.g*255.0+0.5); }
float hash(vec2 p) { p = fract(p*vec2(0.1031,0.1030)); p += dot(p,p.yx+33.33); return fract((p.x+p.y)*p.x*1.7); }
float noise(vec2 p) {
	vec2 i = floor(p); vec2 f = fract(p); f = f*f*(3.0-2.0*f);
	return mix(mix(hash(i),hash(i+vec2(1.0,0.0)),f.x),mix(hash(i+vec2(0.0,1.0)),hash(i+vec2(1.0,1.0)),f.x),f.y);
}
void fragment() {
	vec3 u = abs(out_way.x)>0.5 ? vec3(0.0,0.0,-sign(out_way.x)) : vec3(abs(out_way.y)>0.5 ? 1.0 : sign(out_way.z),0.0,0.0);
	vec3 v = abs(out_way.y)>0.5 ? vec3(0.0,0.0,1.0) : vec3(0.0,-1.0,0.0);
	vec3 at = vec3(dot(spot,u),dot(spot,v),layer);
	vec3 tone = texture(paint,at).rgb;
	// Large soft stains, so that a long wall does not look like the same tile again and again.
	float stain = noise(at.xy*0.23+out_way.xz*7.0)*0.6+noise(at.xy*0.9+3.7)*0.4;
	tone *= 0.80+0.40*stain;
	bool wall = abs(out_way.y)<0.5;
	if (wall) {
		// Rain has washed dirt down the walls, and near the street they are darker.
		float run = noise(vec2(at.x*2.6,at.y*0.16+3.0))*0.6+noise(vec2(at.x*7.0,at.y*0.4))*0.4;
		tone *= 1.0-0.42*smoothstep(0.52,0.80,run);
		tone *= mix(0.66,1.0,smoothstep(2.8,6.5,spot.y+stain*1.5));
	} else if (layer>5.5 && layer<6.5) tone = mix(tone*vec3(1.25,1.0,0.7),tone*vec3(0.70,1.0,0.75),smoothstep(0.35,0.65,noise(at.xy*0.13+9.0)));
	//CUT
	float dark = COLOR.r;
	// Wet streets: smooth puddles in the hollows, the rest darker and a little shiny.
	float water = 0.0;
	if (wet>0.0 && out_way.y>0.5 && (layer<5.5 || abs(layer-19.0)<0.5 || abs(layer-20.0)<0.5)) {
		water = smoothstep(0.50,0.60,noise(at.xy*0.31+21.0)*0.7+noise(at.xy*1.3)*0.3)*wet;
		tone *= 1.0-0.22*wet-0.16*water;
	}
	ALBEDO = tone*mix(0.30,1.0,dark);
	AO = dark;
	AO_LIGHT_AFFECT = 0.55;
	vec3 r = texture(relief,at).rgb;
	ROUGHNESS = mix(r.b,0.05,water);
	if (wet>0.0 && !wall) ROUGHNESS = min(ROUGHNESS,mix(1.0,0.42,wet));
	SPECULAR = 0.4+0.25*water;
	if (blade<0.5) NORMAL = normalize((VIEW_MATRIX*vec4(0.0,1.0,0.0,0.0)).xyz);
	else if (fine) {
		vec2 n = (r.rg*2.0-1.0)*(1.0-water*0.94);
		NORMAL = normalize((VIEW_MATRIX*vec4(u*n.x+v*n.y+out_way*sqrt(max(0.05,1.0-dot(n,n))),0.0)).xyz);
	}
	if (abs(layer-15.0)<0.5) EMISSION = tone*(1.0-step(0.30,r.b))*(1.3+night*0.9);
	else if (abs(layer-28.0)<0.5) {
		float pick = hash(floor(spot.xz/9.0+0.01)+0.5);
		vec3 glow = pick<0.33 ? vec3(0.02,0.50,1.0) : pick<0.66 ? vec3(1.0,0.05,0.38) : vec3(1.0,0.36,0.02);
		EMISSION = tone*glow*(1.0-step(0.30,r.b))*(1.2+night*0.7);
		ALBEDO *= mix(vec3(1.0),glow,1.0-step(0.30,r.b));
	}
	if (night>0.4) {
		// Light under the street lamps nearest to the eye.
		vec3 sum = vec3(0.0);
		// Their light runs towards you over the wet ground.
		vec3 eye = normalize(CAMERA_POSITION_WORLD-spot);
		vec3 up = (INV_VIEW_MATRIX*vec4(NORMAL,0.0)).xyz;
		float shine = 0.0;
		float hard = mix(40.0,700.0,water);
		for (int i = 0; i<8; i++) {
			vec3 to = lamps[i].xyz-spot;
			float d = length(to);
			float cone = smoothstep(0.15,0.75,to.y/max(d,0.01));
			sum += lamps[i].w*vec3(1.0,0.74,0.42)*max(dot(out_way,to/max(d,0.01)),0.0)*cone*smoothstep(11.0,1.0,d);
			if (!wall && wet>0.0) shine += lamps[i].w*pow(max(dot(up,normalize(to/max(d,0.01)+eye)),0.0),hard)*smoothstep(46.0,6.0,d);
		}
		EMISSION += tone*sum*dark*2.0*night+vec3(1.0,0.70,0.36)*shine*(0.10+0.9*water)*wet*0.8;
		// The lit sky and the signs of the city lie in the puddles.
		EMISSION += vec3(0.030,0.050,0.115)*water*night*(0.5+0.5*pow(1.0-clamp(dot(NORMAL,VIEW),0.0,1.0),2.0));
	}
}"""
# Flying pieces: the same surfaces on a small cube. The layer comes with each piece.
const LOOSE := """shader_type spatial;
uniform sampler2DArray paint : source_color, filter_linear_mipmap, repeat_enable;
varying vec3 spot;
varying flat vec3 out_way;
varying flat float layer;
varying flat float shade;
void vertex() { spot = VERTEX+0.5; out_way = abs(NORMAL); layer = INSTANCE_CUSTOM.x; shade = COLOR.r; }
void fragment() {
	vec2 at = out_way.x>0.5 ? vec2(spot.z,1.0-spot.y) : out_way.y>0.5 ? spot.xz : vec2(spot.x,1.0-spot.y);
	ALBEDO = texture(paint,vec3(at,layer)).rgb*shade;
	ROUGHNESS = 0.85;
}"""
const GLASS := """shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx, depth_draw_opaque;
uniform sampler2DArray paint : source_color, filter_linear_mipmap, repeat_enable;
uniform sampler2DArray relief : filter_linear_mipmap, repeat_enable;
uniform float night = 0.0;
uniform vec3 low_sky = vec3(0.50,0.64,0.78);
uniform vec3 high_sky = vec3(0.10,0.28,0.55);
uniform vec3 sun_way = vec3(0.0,1.0,0.0);
uniform vec3 sun_tone = vec3(1.0,0.8,0.5);
varying vec3 spot;
varying flat vec3 out_way;
void vertex() { spot = VERTEX; out_way = NORMAL; }
void fragment() {
	vec3 u = abs(out_way.x)>0.5 ? vec3(0.0,0.0,-sign(out_way.x)) : vec3(abs(out_way.y)>0.5 ? 1.0 : sign(out_way.z),0.0,0.0);
	vec3 v = abs(out_way.y)>0.5 ? vec3(0.0,0.0,1.0) : vec3(0.0,-1.0,0.0);
	vec3 at = vec3(dot(spot,u),dot(spot,v),14.0);
	float frame = step(0.30,texture(relief,at).b);
	vec3 tone = texture(paint,at).rgb;
	float edge = pow(1.0-clamp(dot(NORMAL,VIEW),0.0,1.0),3.0);
	vec3 back = reflect(-VIEW,NORMAL);
	float high = clamp((INV_VIEW_MATRIX*vec4(back,0.0)).y*0.8+0.35,0.0,1.0);
	vec3 far = normalize((INV_VIEW_MATRIX*vec4(back,0.0)).xyz);
	vec3 seen = mix(low_sky,high_sky,high);
	// Clouds, the sun and the houses across the street stand in the pane.
	vec2 c = far.xz/(abs(far.y)+0.25)*1.7;
	float cloud = sin(c.x*2.1+sin(c.y*1.7)*1.3)*0.5+sin(c.y*3.3+c.x*1.1)*0.3;
	seen += seen*smoothstep(0.05,0.75,cloud)*0.55;
	float turn = atan(far.x,far.z)*7.0+dot(floor(spot/8.0),vec3(0.7,0.0,1.3));
	float roof = 0.10+0.34*fract(sin(floor(turn)*37.7)*431.3);
	if (far.y<roof) {
		vec2 pane = fract(vec2(turn*5.0,far.y*26.0));
		float hole = step(0.25,pane.x)*step(0.35,pane.y);
		seen = mix(low_sky*0.42,low_sky*0.16,hole)*(0.75+0.4*fract(sin(floor(turn)*91.7)*77.1));
	}
	seen += sun_tone*pow(max(dot(far,sun_way),0.0),160.0)*3.0;
	ALBEDO = mix(tone*0.35,tone,frame);
	EMISSION = seen*(0.50+0.60*edge)*(1.0-frame);
	if (night>0.4) {
		// Rooms with the light on, one floor and a few metres each.
		vec3 room = floor((spot-out_way*0.5)/vec3(5.0,4.0,5.0)+vec3(0.01,0.25,0.01));
		float pick = fract(sin(dot(room,vec3(12.99,78.23,37.72)))*43758.5);
		EMISSION = EMISSION*0.35+vec3(1.0,0.70,0.36)*step(0.52,pick)*(0.35+0.5*fract(pick*7.0))*(1.0-frame)*night;
	}
	ROUGHNESS = mix(0.06,0.6,frame);
	ALPHA = mix(0.58+0.38*edge,1.0,frame);
}"""

var world
var pieces := {}             # Vector3i -> MeshInstance3D
var waiting: Array[Vector3i] = []
var working := {}            # Vector3i -> {task, box}
var solid_look: ShaderMaterial
var glass_look: ShaderMaterial
var leaf_look: ShaderMaterial
var total := 1
var lamps: Array[Vector3i] = []
var near_lamps: Array[Vector3] = []
var lamp_wait := 0.0
var night := 0.0

func set_night(much: float) -> void:
	night = much
	lamp_wait = 0.0
	for look in [solid_look,leaf_look,glass_look]: look.set_shader_parameter("night",much)

# The eight lamps nearest to the eye that still hang there.
func light_lamps(eye: Vector3, delta: float) -> void:
	lamp_wait -= delta
	if night<=0.4 or lamp_wait>0.0: return
	lamp_wait = 0.25
	var list: Array = []
	for cell in lamps:
		if world.kind(cell.x,cell.y,cell.z)==World.LAMP: list.append([eye.distance_squared_to(Vector3(cell)),cell])
	list.sort_custom(func(a: Array, b: Array) -> bool: return a[0]<b[0])
	near_lamps.clear()
	var told := PackedVector4Array()
	for i in 8:
		if i>=list.size():
			told.append(Vector4.ZERO)
			continue
		var at := Vector3(list[i][1])+Vector3(0.5,0.65,0.5)
		near_lamps.append(at)
		# The farthest ones fade, so that none switches on or off in sight.
		told.append(Vector4(at.x,at.y,at.z,1.0-smoothstep(34.0,48.0,sqrt(list[i][0]))))
	for look in [solid_look,leaf_look]: look.set_shader_parameter("lamps",told)
static var paints: Array = []

static func load_paints() -> void:
	if not paints.is_empty(): return
	for file in ["blocks_color","blocks_relief"]:
		var sheet: Image = (load("res://art/city/%s.webp" % file) as Texture2D).get_image()
		if sheet.is_compressed(): sheet.decompress()
		sheet.convert(Image.FORMAT_RGB8)
		var list: Array[Image] = []
		for i in TILE_COUNT:
			var part := sheet.get_region(Rect2i(i%COLUMNS*TILE,i/COLUMNS*TILE,TILE,TILE))
			part.generate_mipmaps()
			list.append(part)
		var stack := Texture2DArray.new()
		stack.create_from_images(list)
		paints.append(stack)

func _init() -> void:
	load_paints()
	solid_look = ShaderMaterial.new()
	solid_look.shader = Shader.new()
	solid_look.shader.code = SOLID
	glass_look = ShaderMaterial.new()
	glass_look.shader = Shader.new()
	glass_look.shader.code = GLASS
	leaf_look = ShaderMaterial.new()
	leaf_look.shader = Shader.new()
	leaf_look.shader.code = SOLID.replace("	//CUT\n",LEAF_CUT).replace("diffuse_burley,","diffuse_burley, cull_disabled,")
	for look in [solid_look,glass_look,leaf_look]:
		look.set_shader_parameter("paint",paints[0])
		look.set_shader_parameter("relief",paints[1])

func show_world(value) -> void:
	finish()
	world = value
	world.dirty.clear()
	waiting.clear()
	lamps.clear()
	var spot: int = world.cells.find(World.LAMP)
	while spot>=0:
		lamps.append(World.place(spot))
		spot = world.cells.find(World.LAMP,spot+1)
	for piece in pieces.values(): (piece as MeshInstance3D).mesh = null
	for y in ceili(float(World.H)/C):
		for z in World.D/C:
			for x in World.W/C: waiting.append(Vector3i(x,y,z))
	total = waiting.size()

func done_part() -> float:
	return 1.0-float(waiting.size()+working.size())/float(maxi(1,total))

# Starts and collects work. The budget (milliseconds) counts what is done here in the main thread.
func work(budget: float, at_once: int = 3) -> void:
	if world==null: return
	var began := Time.get_ticks_usec()
	for c in world.dirty.keys():
		if working.has(c): continue
		world.dirty.erase(c)
		if not c in waiting: waiting.push_front(c)
	for c in working.keys():
		if WorkerThreadPool.is_task_completed(working[c].task):
			WorkerThreadPool.wait_for_task_completion(working[c].task)
			_put_up(c,working[c].box)
			working.erase(c)
	while not waiting.is_empty() and working.size()<at_once and Time.get_ticks_usec()-began<budget*1000.0:
		var c: Vector3i = waiting.pop_front()
		var box := {"pad":_cut_out(c)}
		if (box.pad as PackedByteArray).is_empty():
			if pieces.has(c): pieces[c].mesh = null
			continue
		working[c] = {"box":box,"task":WorkerThreadPool.add_task(_build.bind(c*C,box))}

func finish() -> void:
	for c in working: WorkerThreadPool.wait_for_task_completion(working[c].task)
	working.clear()

func _exit_tree() -> void:
	finish()

# Copy of a piece with a border of one block; empty when there is only air in it.
func _cut_out(c: Vector3i) -> PackedByteArray:
	var pad := PackedByteArray()
	var cells: PackedByteArray = world.cells
	var x0 := c.x*C-1
	var some := false
	var blank := PackedByteArray()
	blank.resize(P)
	for y in range(c.y*C-1,c.y*C+C+1):
		for z in range(c.z*C-1,c.z*C+C+1):
			if y<0 or y>=World.H or z<0 or z>=World.D:
				pad.append_array(blank)
				continue
			var row := z*World.W+y*World.LAYER
			var a := maxi(0,x0)
			var b := mini(World.W,x0+P)
			var line := cells.slice(row+a,row+b)
			if line.count(0)<line.size(): some = true
			if x0<0: pad.append(0)
			pad.append_array(line)
			if b<x0+P: pad.append(0)
	return pad if some else PackedByteArray()

func _build(origin: Vector3i, box: Dictionary) -> void:
	var pad: PackedByteArray = box.pad
	box["solid"] = _sides(pad,origin,0)
	box["glass"] = _sides(pad,origin,World.WINDOW)
	box["leaf"] = _sides(pad,origin,World.LEAVES)
	if pad.has(World.GRASS): box["leaf"] = _tufts(box.leaf,pad,origin)

# Grass that stands up: two crossed sheets on about every second block of lawn.
static func _tufts(leaf: Array, pad: PackedByteArray, origin: Vector3i) -> Array:
	var data := leaf
	if data.is_empty():
		data = []
		data.resize(Mesh.ARRAY_MAX)
		data[Mesh.ARRAY_VERTEX] = PackedVector3Array()
		data[Mesh.ARRAY_NORMAL] = PackedVector3Array()
		data[Mesh.ARRAY_COLOR] = PackedColorArray()
		data[Mesh.ARRAY_INDEX] = PackedInt32Array()
	var points: PackedVector3Array = data[Mesh.ARRAY_VERTEX]
	var normals: PackedVector3Array = data[Mesh.ARRAY_NORMAL]
	var colors: PackedColorArray = data[Mesh.ARRAY_COLOR]
	var corners: PackedInt32Array = data[Mesh.ARRAY_INDEX]
	for y in range(1,C+1):
		for z in range(1,C+1):
			for x in range(1,C+1):
				var id := y*PP+z*P+x
				if pad[id]!=World.GRASS or pad[id+PP]!=0: continue
				var luck := posmod((origin.x+x)*73+(origin.z+z)*179+(origin.x+x)*(origin.z+z)*13,16)
				if luck>8: continue
				var tall := 0.20+0.022*luck
				var at := Vector3(origin)+Vector3(x-0.5,y,z-0.5)+Vector3(luck*0.03-0.12,0,0.12-luck*0.025)
				for s in 2:
					var u := Vector3(0.5,0,0) if s==0 else Vector3(0,0,0.5)
					var i := points.size()
					for k in 4:
						points.append(at+u*(-1.0 if k%2==0 else 1.0)+Vector3(0,tall if k>1 else 0.0,0))
						normals.append(Vector3(0,0,1) if s==0 else Vector3(1,0,0))
						colors.append(Color(1.0,6.0/255.0,1.0 if k>1 else 0.0,0.0))
					for o in [0,1,3,0,3,2]: corners.append(i+o)
	if points.is_empty(): return []
	data[Mesh.ARRAY_VERTEX] = points
	data[Mesh.ARRAY_NORMAL] = normals
	data[Mesh.ARRAY_COLOR] = colors
	data[Mesh.ARRAY_INDEX] = corners
	return data

# Steps in the copy for: out of the face, along the strip, across the strip.
const FACES := [
	[PP,1,P,Vector3(0,1,0),Vector3(1,0,0),Vector3(0,0,1),Vector3(0,1,0)],
	[-PP,1,P,Vector3(0,-1,0),Vector3(1,0,0),Vector3(0,0,1),Vector3(0,0,0)],
	[1,P,PP,Vector3(1,0,0),Vector3(0,0,1),Vector3(0,1,0),Vector3(1,0,0)],
	[-1,P,PP,Vector3(-1,0,0),Vector3(0,0,1),Vector3(0,1,0),Vector3(0,0,0)],
	[P,1,PP,Vector3(0,0,1),Vector3(1,0,0),Vector3(0,1,0),Vector3(0,0,1)],
	[-P,1,PP,Vector3(0,0,-1),Vector3(1,0,0),Vector3(0,1,0),Vector3(0,0,0)]]
const SHADE := [1.0,0.76,0.56,0.40]

static func _sides(pad: PackedByteArray, origin: Vector3i, only: int) -> Array:
	var points := PackedVector3Array()
	var normals := PackedVector3Array()
	var colors := PackedColorArray()
	var corners := PackedInt32Array()
	# Windows and leaves are see-through: each has its own surface and hides nothing behind it.
	if only!=0 and not pad.has(only): return []
	for f in 6:
		var face: Array = FACES[f]
		var out: int = face[0]
		var along: int = face[1]
		var across: int = face[2]
		var normal: Vector3 = face[3]
		var u: Vector3 = face[4]
		var v: Vector3 = face[5]
		var lift: Vector3 = Vector3(origin)+(face[6] as Vector3)
		var turned := u.cross(v).dot(normal)>0.0
		var tiles: Array = TOP if f==0 else SIDE
		# Step of the third direction.
		var deep := absi(out)
		for d in range(1,C+1):
			for b in range(1,C+1):
				var id := d*deep+b*across+along
				var open := false
				var start := 0
				var tile := 0
				var low := 0
				var high := 0
				for a in range(1,C+2):
					var here := 0
					var c00 := 0
					var c10 := 0
					var c01 := 0
					var c11 := 0
					if a<=C:
						here = pad[id]
						if here!=0 and here<World.POLE and (here==only or (only==0 and here!=World.WINDOW and here!=World.LEAVES)):
							var front := pad[id+out]
							if front!=0 and front<World.POLE and (front==only or (front!=World.WINDOW and front!=World.LEAVES)): here = 0
							else:
								var n := id+out
								var l := int(pad[n-along]!=0)
								var r := int(pad[n+along]!=0)
								var t := int(pad[n+across]!=0)
								var s := int(pad[n-across]!=0)
								c00 = 3 if l+s==2 else l+s+int(pad[n-along-across]!=0)
								c10 = 3 if r+s==2 else r+s+int(pad[n+along-across]!=0)
								c01 = 3 if l+t==2 else l+t+int(pad[n-along+across]!=0)
								c11 = 3 if r+t==2 else r+t+int(pad[n+along+across]!=0)
						else: here = 0
					var kind: int = tiles[here] if here!=0 else -1
					if open and (kind!=tile or c00!=low or c10!=low or c01!=high or c11!=high):
						_quad(points,normals,colors,corners,lift+_corner(f,d,b,start),u*float(a-start),v,normal,tile,low,low,high,high,turned)
						open = false
					if kind>=0 and not open:
						if c00==c10 and c01==c11:
							open = true
							start = a
							tile = kind
							low = c00
							high = c01
						else: _quad(points,normals,colors,corners,lift+_corner(f,d,b,a),u,v,normal,kind,c00,c10,c01,c11,turned)
					id += along
	if only==0 and (pad.has(World.POLE) or pad.has(World.LAMP)): _thin(points,normals,colors,corners,pad,origin)
	if points.is_empty(): return []
	var data := []
	data.resize(Mesh.ARRAY_MAX)
	data[Mesh.ARRAY_VERTEX] = points
	data[Mesh.ARRAY_NORMAL] = normals
	data[Mesh.ARRAY_COLOR] = colors
	data[Mesh.ARRAY_INDEX] = corners
	return data

# Lamp posts are thinner than a block.
static func _thin(points: PackedVector3Array, normals: PackedVector3Array, colors: PackedColorArray, corners: PackedInt32Array, pad: PackedByteArray, origin: Vector3i) -> void:
	for y in range(1,C+1):
		for z in range(1,C+1):
			for x in range(1,C+1):
				var id := y*PP+z*P+x
				var what := pad[id]
				if what<World.POLE: continue
				var at := Vector3(origin)+Vector3(x-1,y-1,z-1)
				if what==World.POLE:
					_block(points,normals,colors,corners,at+Vector3(0.42,0,0.42),Vector3(0.16,1,0.16),16)
					continue
				# The arm reaches to the post, the light hangs under it.
				var arm_x: bool = pad[id-1]==World.POLE or pad[id+1]==World.POLE
				_block(points,normals,colors,corners,at+(Vector3(-0.5,0.80,0.45) if pad[id-1]==World.POLE else Vector3(0.2,0.80,0.45) if arm_x else Vector3(0.45,0.80,0.2) if pad[id+P]==World.POLE else Vector3(0.45,0.80,-0.5)),Vector3(1.3,0.1,0.1) if arm_x else Vector3(0.1,0.1,1.3),16)
				_block(points,normals,colors,corners,at+Vector3(0.22,0.66,0.36) if arm_x else at+Vector3(0.36,0.66,0.22),Vector3(0.56,0.14,0.28) if arm_x else Vector3(0.28,0.14,0.56),15)

static func _block(points: PackedVector3Array, normals: PackedVector3Array, colors: PackedColorArray, corners: PackedInt32Array, at: Vector3, much: Vector3, tile: int) -> void:
	for f in 6:
		var face: Array = FACES[f]
		var u: Vector3 = face[4]
		var v: Vector3 = face[5]
		_quad(points,normals,colors,corners,at+(face[6] as Vector3)*much,u*much,v*much,face[3],tile,0,0,0,0,u.cross(v).dot(face[3])>0.0)

static func _corner(f: int, d: int, b: int, a: int) -> Vector3:
	if f<2: return Vector3(a-1,d-1,b-1)
	if f<4: return Vector3(d-1,b-1,a-1)
	return Vector3(a-1,b-1,d-1)

static func _quad(points: PackedVector3Array, normals: PackedVector3Array, colors: PackedColorArray, corners: PackedInt32Array, at: Vector3, u: Vector3, v: Vector3, normal: Vector3, tile: int, c00: int, c10: int, c01: int, c11: int, turned: bool) -> void:
	var i := points.size()
	points.append(at)
	points.append(at+u)
	points.append(at+v)
	points.append(at+u+v)
	var layer := float(tile)/255.0
	for c in [c00,c10,c01,c11]:
		normals.append(normal)
		colors.append(Color(SHADE[c],layer,0.0))
	# The cut through the square runs between the lighter corners.
	var order := [0,1,3,0,3,2] if c00+c11<=c10+c01 else [0,1,2,1,3,2]
	if turned: order = [0,3,1,0,2,3] if c00+c11<=c10+c01 else [0,2,1,1,2,3]
	for o in order: corners.append(i+int(o))

func _put_up(c: Vector3i, box: Dictionary) -> void:
	if not pieces.has(c):
		var made := MeshInstance3D.new()
		pieces[c] = made
		add_child(made)
	var piece: MeshInstance3D = pieces[c]
	var solid: Array = box.get("solid",[])
	var glass: Array = box.get("glass",[])
	var leaf: Array = box.get("leaf",[])
	if solid.is_empty() and glass.is_empty() and leaf.is_empty():
		piece.mesh = null
		return
	var mesh := ArrayMesh.new()
	for part in [[solid,solid_look],[leaf,leaf_look],[glass,glass_look]]:
		if part[0].is_empty(): continue
		mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,part[0])
		mesh.surface_set_material(mesh.get_surface_count()-1,part[1])
	piece.mesh = mesh
