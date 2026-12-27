extends SubViewport
# The picture of the block city. It reads core/city_fight.gd and never changes it.
const Fight := preload("res://core/city_fight.gd")
const World := preload("res://core/block_world.gd")
const Blocks := preload("res://ui/city_blocks.gd")
const Models := preload("res://ui/city_models.gd")
const Kit := preload("res://ui/mesh_kit.gd")
const Arena := preload("res://ui/arena_3d.gd")
const Scenery := preload("res://ui/scenery_3d.gd")
const SPRITES := 900
const BITS := 260
enum { DISC, BAND, GLOW, FIRE, SMOKE, SPARK }
const TONES := ["#000000","#55565a","#55565a","#55565a","#55565a","#55565a","#a09c92","#5d7430","#6d5038","#9a4a36","#6b635c","#95958f","#d0c098","#93a8b2",
	"#a8c8dc","#ffd890","#74808a","#40688a","#a87e4e","#bcb6a8","#76726a","#5c4836","#4a6824","#96703f","#ac2218","#cdb486","#56544f","#c4a068","#d8488a","#a0a6aa","#74808a","#ffd890"]
# Clear day: the sun of the light, soft clouds with a grey belly.
const SKY := """shader_type sky;
"""+Scenery.NOISE+"""
uniform vec3 high_tone = vec3(0.055,0.19,0.44);
uniform vec3 low_tone = vec3(0.50,0.64,0.78);
uniform vec3 haze = vec3(0.62,0.70,0.76);
uniform vec3 glow = vec3(1.0,0.82,0.55);
uniform vec3 cloud_light = vec3(0.95,0.94,0.92);
uniform vec3 cloud_dark = vec3(0.52,0.57,0.64);
uniform vec3 disc = vec3(2.6,2.4,2.0);
uniform float stars = 0.0;
float layers(vec2 p) { return noise(p)*0.50+noise(p*2.1+7.3)*0.25+noise(p*4.3+3.1)*0.14+noise(p*8.9+1.7)*0.07+noise(p*18.1)*0.04; }
void sky() {
	float h = max(EYEDIR.y,0.0);
	vec3 c = mix(low_tone,high_tone,pow(clamp(h*1.35,0.0,1.0),0.62));
	c = mix(haze,c,smoothstep(0.0,0.16,h));
	float near = max(dot(EYEDIR,LIGHT0_DIRECTION),0.0);
	c += glow*(pow(near,6.0)*0.10+pow(near,60.0)*0.35);
	if (!AT_CUBEMAP_PASS) {
		if (stars>0.0) {
			vec2 g = EYEDIR.xz/(EYEDIR.y+0.35)*70.0;
			vec2 cell = floor(g);
			float s = hash(cell);
			c += vec3(0.9,0.95,1.0)*stars*step(0.965,s)*smoothstep(0.22,0.0,length(fract(g)-0.5))*smoothstep(0.02,0.25,h)*(s-0.94)*16.0;
		}
		vec2 p = EYEDIR.xz/max(EYEDIR.y+0.12,0.05)*0.75;
		float f = layers(p);
		float toward = layers(p+LIGHT0_DIRECTION.xz*0.16);
		float thick = smoothstep(0.50,0.70,f)*smoothstep(0.03,0.22,h);
		vec3 lit = mix(cloud_light,cloud_dark,clamp((toward-0.46)*3.2,0.0,1.0));
		c = mix(c,lit+glow*pow(near,8.0)*0.25,thick*0.92);
		c = mix(c,disc,smoothstep(0.9992,0.9996,near)*(1.0-thick*0.8));
	}
	COLOR = c;
}"""
const WATER := """shader_type spatial;
render_mode specular_schlick_ggx;
varying vec3 spot;
void vertex() { spot = VERTEX; }
float wave(vec2 p) { return sin(p.x*0.9+TIME*0.9)+sin(p.y*1.1-TIME*0.7)+sin((p.x+p.y)*0.6+TIME*1.3)*0.8+sin((p.x-p.y)*2.1-TIME*1.7)*0.35; }
void fragment() {
	vec2 p = spot.xz*0.55;
	float e = 0.12;
	float w = wave(p);
	vec3 n = normalize(vec3((w-wave(p+vec2(e,0.0)))*0.22,1.0,(w-wave(p+vec2(0.0,e)))*0.22));
	NORMAL = normalize((VIEW_MATRIX*vec4(n,0.0)).xyz);
	float edge = pow(1.0-clamp(dot(NORMAL,VIEW),0.0,1.0),4.0);
	ALBEDO = mix(vec3(0.010,0.060,0.075),vec3(0.18,0.30,0.38),edge);
	ROUGHNESS = 0.12;
	SPECULAR = 0.6;
}"""
const WALL := """shader_type spatial;
render_mode unshaded, cull_disabled, blend_add, depth_draw_never, shadows_disabled, fog_disabled;
varying vec3 spot;
void vertex() { spot = (MODEL_MATRIX*vec4(VERTEX,1.0)).xyz; }
void fragment() {
	float grid = max(smoothstep(0.94,1.0,abs(fract(spot.y*0.25-TIME*0.12)*2.0-1.0)),smoothstep(0.96,1.0,abs(fract(UV.x*48.0)*2.0-1.0)));
	float low = smoothstep(26.0,0.0,spot.y);
	ALBEDO = vec3(0.16,0.42,1.0)*(0.10+0.55*grid+0.35*pow(low,3.0))*low;
}"""

# Daytime: sun direction, sun, ambient light, fog, sky.
const HOURS := [
	{"turn":Vector3(-42,-52,0),"sun":Color("#ffeed2"),"power":1.15,"soft":Color("#b4c2d4"),"soft_power":1.05,"fog":Color("#b4c4d0"),"night":0.0,
		"sky":{"high_tone":Vector3(0.055,0.19,0.44),"low_tone":Vector3(0.50,0.64,0.78),"haze":Vector3(0.62,0.70,0.76),"glow":Vector3(1.0,0.82,0.55),"cloud_light":Vector3(0.95,0.94,0.92),"cloud_dark":Vector3(0.52,0.57,0.64),"disc":Vector3(2.6,2.4,2.0),"stars":0.0}},
	{"turn":Vector3(-15,-62,0),"sun":Color("#ff9f5c"),"power":1.55,"soft":Color("#a59cc0"),"soft_power":0.80,"fog":Color("#c08f86"),"night":0.55,
		"sky":{"high_tone":Vector3(0.07,0.10,0.28),"low_tone":Vector3(0.62,0.34,0.30),"haze":Vector3(0.90,0.50,0.28),"glow":Vector3(1.0,0.50,0.18),"cloud_light":Vector3(1.0,0.58,0.42),"cloud_dark":Vector3(0.30,0.22,0.34),"disc":Vector3(3.0,1.7,0.8),"stars":0.0}},
	{"turn":Vector3(-48,-40,0),"sun":Color("#b4c8f4"),"power":0.85,"soft":Color("#7f90bc"),"soft_power":1.45,"fog":Color("#2a3a60"),"night":1.0,
		"sky":{"high_tone":Vector3(0.018,0.034,0.095),"low_tone":Vector3(0.075,0.115,0.235),"haze":Vector3(0.150,0.180,0.300),"glow":Vector3(0.25,0.32,0.50),"cloud_light":Vector3(0.20,0.25,0.38),"cloud_dark":Vector3(0.05,0.07,0.13),"disc":Vector3(1.6,1.7,1.9),"stars":1.0}}]
var heaven := ShaderMaterial.new()
var night := 0.0
var beams := SpotLight3D.new()

func set_hour(hour: int) -> void:
	var now: Dictionary = HOURS[hour]
	night = now.night
	sun.rotation_degrees = now.turn
	sun.light_color = now.sun
	sun.light_energy = now.power
	air.ambient_light_color = now.soft
	air.ambient_light_energy = now.soft_power
	air.fog_light_color = now.fog
	for key in now.sky: heaven.set_shader_parameter(key,now.sky[key])
	blocks.set_night(night)
	_paint().set_shader_parameter("gloss",0.40-0.28*night)

var fight
var blocks: Node3D
var eye := Camera3D.new()
var sun := DirectionalLight3D.new()
var flash := OmniLight3D.new()
var air := Environment.new()
var quads := MultiMesh.new()
var sheet := PackedFloat32Array()
var used := 0
var bits_mesh := MultiMesh.new()
var bits: Array = []         # {p,v,s,c,left,spin,turn}
var men: Array = []
var cars: Array = []
var chests := {}
var shots: Array = []        # rocket models
var puffs: Array = []        # {kind,p,v,s,grow,c,left,all}
var lines: Array = []        # {a,b,left}
var zone_wall := MeshInstance3D.new()
var ghost := MeshInstance3D.new()
var hand_gun := MeshInstance3D.new()
var clock := 0.0
var shake := 0.0
var side := Vector3.RIGHT
var up := Vector3.UP
var dice := RandomNumberGenerator.new()
var calm := false
var lite := false
var detail := 1.0
var detail_wait := 3.0
var smooth_eye := Vector3.ZERO
var zoom := 70.0

func _init() -> void:
	own_world_3d = true
	handle_input_locally = false
	gui_disable_input = true
	render_target_update_mode = SubViewport.UPDATE_DISABLED
	msaa_3d = Viewport.MSAA_2X
	positional_shadow_atlas_size = 0

func _ready() -> void:
	var holder := WorldEnvironment.new()
	air.background_mode = Environment.BG_SKY
	heaven.shader = Shader.new()
	heaven.shader.code = SKY
	air.sky = Sky.new()
	air.sky.sky_material = heaven
	air.sky.radiance_size = Sky.RADIANCE_SIZE_64
	air.sky.process_mode = Sky.PROCESS_MODE_QUALITY
	air.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	air.ambient_light_color = Color("#b4c2d4")
	air.ambient_light_energy = 1.05
	air.tonemap_mode = Environment.TONE_MAPPER_ACES
	air.tonemap_exposure = 0.92
	air.tonemap_white = 6.0
	air.fog_enabled = true
	air.fog_mode = Environment.FOG_MODE_DEPTH
	air.fog_light_color = Color("#b4c4d0")
	air.fog_depth_begin = 45.0
	air.fog_depth_end = 230.0
	air.fog_depth_curve = 1.3
	air.fog_density = 0.75
	air.fog_sky_affect = 0.0
	holder.environment = air
	add_child(holder)
	sun.rotation_degrees = Vector3(-42,-52,0)
	sun.light_color = Color("#ffeed2")
	sun.light_energy = 1.15
	sun.shadow_enabled = true
	sun.directional_shadow_mode = DirectionalLight3D.SHADOW_PARALLEL_2_SPLITS
	sun.directional_shadow_max_distance = 70.0
	sun.directional_shadow_split_1 = 0.22
	sun.shadow_bias = 0.06
	sun.shadow_normal_bias = 1.4
	sun.shadow_blur = 1.2
	add_child(sun)
	flash.light_energy = 0.0
	flash.omni_range = 16.0
	add_child(flash)
	# Head lights of the car you drive.
	beams.light_color = Color("#ffeccc")
	beams.light_energy = 6.0
	beams.spot_range = 34.0
	beams.spot_angle = 32.0
	beams.visible = false
	add_child(beams)
	eye.near = 0.06
	eye.far = 320.0
	add_child(eye)
	eye.make_current()
	blocks = Blocks.new()
	add_child(blocks)
	var sea := MeshInstance3D.new()
	var plane := PlaneMesh.new()
	plane.size = Vector2(900,900)
	sea.mesh = plane
	var water := ShaderMaterial.new()
	water.shader = Shader.new()
	water.shader.code = WATER
	sea.material_override = water
	sea.position = Vector3(World.W*0.5,1.7,World.D*0.5)
	add_child(sea)
	var ring := CylinderMesh.new()
	ring.top_radius = 1.0
	ring.bottom_radius = 1.0
	ring.height = 1.0
	ring.radial_segments = 64
	ring.rings = 0
	ring.cap_top = false
	ring.cap_bottom = false
	zone_wall.mesh = ring
	var glow := ShaderMaterial.new()
	glow.shader = Shader.new()
	glow.shader.code = WALL
	zone_wall.material_override = glow
	zone_wall.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(zone_wall)
	ghost.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var pale := StandardMaterial3D.new()
	pale.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	pale.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	pale.albedo_color = Color(0.3,0.8,1.0,0.4)
	ghost.material_override = pale
	add_child(ghost)
	hand_gun.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	hand_gun.material_override = _paint()
	eye.add_child(hand_gun)
	var plate := QuadMesh.new()
	plate.size = Vector2(2,2)
	var paint := ShaderMaterial.new()
	paint.shader = Shader.new()
	paint.shader.code = Arena.SPRITE
	plate.material = paint
	quads.transform_format = MultiMesh.TRANSFORM_3D
	quads.use_colors = true
	quads.use_custom_data = true
	quads.mesh = plate
	quads.instance_count = SPRITES
	sheet.resize(SPRITES*20)
	_field(quads)
	var cube := BoxMesh.new()
	cube.size = Vector3.ONE
	var rough := ShaderMaterial.new()
	rough.shader = Shader.new()
	rough.shader.code = Blocks.LOOSE
	rough.set_shader_parameter("paint",Blocks.paints[0])
	cube.material = rough
	bits_mesh.transform_format = MultiMesh.TRANSFORM_3D
	bits_mesh.use_colors = true
	bits_mesh.use_custom_data = true
	bits_mesh.mesh = cube
	bits_mesh.instance_count = BITS
	bits_mesh.visible_instance_count = 0
	_field(bits_mesh)

func _field(mesh: MultiMesh) -> void:
	var node := MultiMeshInstance3D.new()
	node.multimesh = mesh
	node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	node.custom_aabb = AABB(Vector3(-50,-50,-50),Vector3(300,200,300))
	add_child(node)

func set_lite(on: bool) -> void:
	lite = on
	sun.shadow_enabled = not on
	msaa_3d = Viewport.MSAA_DISABLED if on else Viewport.MSAA_2X
	blocks.solid_look.set_shader_parameter("fine",not on)

# Some graphics drivers refuse 3D and leave black or white areas behind. A red sheet right in
# front of the camera, high above everything, shows it before the city is built.
func can_draw() -> bool:
	if DisplayServer.get_name()=="headless": return true
	var tool := SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	for p: Vector3 in [Vector3(-9,-9,0),Vector3(9,9,0),Vector3(9,-9,0),Vector3(-9,-9,0),Vector3(-9,9,0),Vector3(9,9,0)]:
		tool.set_normal(Vector3.BACK)
		tool.set_color(Color(0.9,0.05,0.05))
		tool.set_uv(Vector2.ZERO)
		tool.add_vertex(p)
	var red := _mesh(tool.commit())
	red.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(red)
	red.position = Vector3(0,3000,-2)
	eye.position = Vector3(0,3000,0)
	eye.rotation = Vector3.ZERO
	render_target_update_mode = SubViewport.UPDATE_ALWAYS
	var fine := false
	for attempt in 5:
		for i in 2: await RenderingServer.frame_post_draw
		if not is_inside_tree(): return true
		var image := get_texture().get_image()
		if image==null or image.is_empty():
			fine = true
			break
		var tone := image.get_pixel(image.get_width()/2,image.get_height()/2)
		fine = tone.r>0.12 and tone.r>tone.g*1.6 and tone.r>tone.b*1.6
		if fine: break
	render_target_update_mode = SubViewport.UPDATE_DISABLED
	red.queue_free()
	return fine

# The first pictures of a scene are slow, the graphics driver prepares every surface and light.
# That happens behind the loading page, one thing after the other, not in the first seconds of play.
func warm_up() -> void:
	if DisplayServer.get_name()=="headless": return
	var shadows := sun.shadow_enabled
	sun.shadow_enabled = false
	update_picture(0.0,-1)
	render_target_update_mode = SubViewport.UPDATE_ALWAYS
	for step in 3:
		if step==1: sun.shadow_enabled = shadows
		if step==2:
			flash.position = eye.position
			flash.light_energy = 0.5
		await RenderingServer.frame_post_draw
		if not is_inside_tree(): return
		await get_tree().process_frame
		if not is_inside_tree(): return
	flash.light_energy = 0.0

# ---------------------------------------------------------------- a new match
func show_fight(value) -> void:
	fight = value
	blocks.show_world(fight.world)
	set_hour(fight.hour)
	for list in [men,cars]:
		for item in list: item.node.queue_free()
		list.clear()
	for node in chests.values(): node.queue_free()
	chests.clear()
	for node in shots: node.queue_free()
	shots.clear()
	bits.clear(); puffs.clear(); lines.clear()
	for man in fight.men: men.append(_figure(man))
	for car in fight.cars:
		var node := _mesh(Models.car(car.tone,false))
		add_child(node)
		cars.append({"node":node,"wreck":false})
	smooth_eye = fight.camera()

# Painted metal with plates and scratches. Its own material, the 3D arena keeps its look.
static var paint_look: ShaderMaterial
static func _paint() -> ShaderMaterial:
	if paint_look==null:
		paint_look = ShaderMaterial.new()
		paint_look.shader = Kit.material(false).shader
		paint_look.set_shader_parameter("gloss",0.40)
	return paint_look

func _mesh(mesh: Mesh) -> MeshInstance3D:
	var node := MeshInstance3D.new()
	node.mesh = mesh
	node.material_override = _paint()
	return node

func _figure(man) -> Dictionary:
	var root := Node3D.new()
	add_child(root)
	var paint: int = man.team if man.team>=0 else 0 if man.id==0 else 1+(man.id-1)%7
	var made := {"node":root,"step":0.0,"kind":-1,"down":0.0,"parts":{}}
	var hips := Node3D.new()
	root.add_child(hips)
	made.parts["hips"] = hips
	var joints := [["body","hips",Vector3.ZERO],["head","body",Vector3(0,0.57,0)],
		["arm_l","body",Vector3(-0.275,0.47,0)],["hand_l","arm_l",Vector3(0,-0.28,0)],["arm_r","body",Vector3(0.275,0.47,0)],["hand_r","arm_r",Vector3(0,-0.28,0)],
		["thigh_l","hips",Vector3(-0.10,-0.02,0)],["shin_l","thigh_l",Vector3(0,-0.43,0)],["thigh_r","hips",Vector3(0.10,-0.02,0)],["shin_r","thigh_r",Vector3(0,-0.43,0)]]
	for joint in joints:
		var node := _mesh(Models.part(joint[0].get_slice("_",0),paint,man.id==0 or man.team==0))
		node.position = joint[2]
		made.parts[joint[1]].add_child(node)
		made.parts[joint[0]] = node
	var gun := _mesh(null)
	made.parts["body"].add_child(gun)
	made.parts["gun"] = gun
	return made

# Bends an arm so that the hand reaches a point given in the space of the body.
func _reach(made: Dictionary, hand: String, target: Vector3) -> void:
	var arm: Node3D = made.parts["arm_"+hand]
	var fore: Node3D = made.parts["hand_"+hand]
	var to := target-arm.position
	var far := clampf(to.length(),0.08,0.575)
	var way := to.normalized()
	# Two bones of 0.28 and 0.30; the elbow hangs down and a little outwards.
	var bend := acos(clampf((0.28*0.28+far*far-0.30*0.30)/(2.0*0.28*far),-1.0,1.0))
	var out := Vector3(-0.5 if hand=="l" else 0.5,-1.0,0.15)
	out = (out-way*out.dot(way)).normalized()
	var elbow := arm.position+(way*cos(bend)+out*sin(bend))*0.28
	var hand_at := arm.position+way*far
	arm.basis = _along(elbow-arm.position)
	fore.basis = arm.basis.inverse()*_along(hand_at-elbow)

# A bone that hangs along -y is turned to point along "way".
static func _along(way: Vector3) -> Basis:
	var y := -way.normalized()
	var x := y.cross(Vector3.BACK if absf(y.z)<0.95 else Vector3.UP).normalized()
	return Basis(x,y,x.cross(y))

func _pose(made: Dictionary, man, delta: float, first: bool) -> void:
	var root: Node3D = made.node
	root.visible = (man.alive or made.down<1.6) and not (first and man.id==0) and man.car<0
	if not root.visible: return
	var p: Dictionary = made.parts
	root.position = man.pos-Vector3(0,man.climb,0)
	if not man.alive:
		# Falls over and sinks.
		made.down += delta
		var fall := clampf(made.down*2.6,0.0,1.0)
		p.hips.rotation = Vector3(-PI*0.48*fall*fall,0,0)
		p.hips.position = Vector3(0,lerpf(0.92,0.16,fall*fall),0)
		if made.down>1.1: root.position.y -= (made.down-1.1)*1.2
		return
	made.down = 0.0
	var turn := lerp_angle(root.rotation.y,man.yaw,1.0-exp(-delta*18.0))
	root.rotation.y = turn
	var local: Vector3 = man.vel.rotated(Vector3.UP,-man.yaw)
	var pace := Vector2(local.x,local.z).length()
	made.step = fmod(made.step+delta*(2.0+pace*1.25),TAU)
	var t: float = made.step
	var swing := clampf(pace/6.0,0.0,1.0)*0.85
	var back := -1.0 if local.z>0.5 else 1.0
	var hips := Vector3(0,0.92-0.03*swing+absf(sin(t))*0.05*swing,0)
	var hips_turn := Vector3(-0.10*swing*back,0,0)
	var body_turn := Vector3(-man.pitch*-0.35,0,0)
	var legs := {"l":Vector2(sin(t)*swing*back,maxf(0.0,-cos(t))*1.3*swing),"r":Vector2(-sin(t)*swing*back,maxf(0.0,cos(t))*1.3*swing)}
	var sway := clampf(-local.x*0.06,-0.35,0.35)*(1.0-0.6*absf(local.z)/maxf(1.0,pace))
	if man.flying:
		hips_turn.x = clampf(local.z*0.075,-1.1,0.4)
		legs = {"l":Vector2(-0.15,0.25),"r":Vector2(0.10,0.55)}
		body_turn.x -= hips_turn.x*0.45
	elif not man.on_ground and man.stun<=0.0: legs = {"l":Vector2(0.75,1.1),"r":Vector2(-0.10,0.5)}
	if man.stun>0.0 or man.flung>0.3: body_turn += Vector3(0.45,0.25,0)
	var beam_on: bool = man.beam>0.0
	var charge: bool = man.charging and not beam_on
	if charge:
		legs = {"l":Vector2(0.35,0.55),"r":Vector2(-0.30,0.45)}
		hips.y -= 0.08
	# Hands and weapon, in the space of the body.
	var aim := Vector3(0,sin(man.pitch*0.65),-cos(man.pitch*0.65))
	var right := Vector3(0.22,0.10+sin(t)*0.04*swing,-0.12)
	var left := Vector3(-0.22,0.10-sin(t)*0.04*swing,-0.12)
	var gun: MeshInstance3D = p.gun
	var kind: int = man.gun
	if made.kind!=kind:
		made.kind = kind
		gun.mesh = Models.gun(kind) if kind>=1 and kind<=4 else null
	var hit: float = man.strike
	if beam_on:
		right = Vector3(0.07,0.42,0)+aim*0.52
		left = Vector3(-0.07,0.42,0)+aim*0.52
	elif charge:
		right = Vector3(0.30,0.10,-0.10)
		left = Vector3(-0.30,0.10,-0.10)
	elif hit>0.0 or kind==Fight.FISTS:
		right = Vector3(0.14,0.40,-0.26)
		left = Vector3(-0.14,0.42,-0.34)
		var out := sin(clampf(hit,0.0,1.0)*PI)
		match man.move_kind if hit>0.0 else -1:
			0:
				left = left.lerp(Vector3(0,0.46,0)+aim*0.62,out)
				body_turn.y -= 0.55*out
			1:
				right = right.lerp(Vector3(0,0.46,0)+aim*0.62,out)
				body_turn.y += 0.55*out
			2:
				legs = {"l":Vector2(0.0,0.15),"r":Vector2(1.65*out,0.25*(1.0-out))}
				hips_turn.x += 0.45*out
			3:
				right = right.lerp(Vector3(0.08,0.85,-0.28),out)
				hips_turn.x += 0.25*out
	elif kind==Fight.ENERGY:
		right = Vector3(0.16,0.42,0)+aim*(0.55 if man.shot_age<0.3 else 0.36)
		left = Vector3(-0.22,0.26,-0.20)
	else:
		var kick := maxf(0.0,1.0-man.shot_age*9.0)*0.06
		var hold := Vector3(0.12,0.40,0)+aim*((0.42 if kind==Fight.PISTOL else 0.26)-kick)
		if man.reload>0.0: hold += Vector3(0,-0.10,0)
		if kind==Fight.ROCKET: hold = Vector3(0.20,0.42,0)+aim*0.10
		gun.position = hold
		gun.basis = Basis(Vector3.RIGHT,man.pitch*0.65-(0.5 if man.reload>0.0 else 0.0))
		right = hold+gun.basis*Vector3(0,-0.03,0.02)
		left = hold+gun.basis*(Vector3(0,0.02,-0.30) if kind in [2,3] else Vector3(-0.04,-0.03,0.0) if kind==1 else Vector3(-0.02,0.02,-0.26))
		if man.reload>0.0: left = hold+Vector3(-0.03,-0.14-0.06*sin(man.reload*9.0),-0.08)
	gun.visible = gun.mesh!=null and hit<=0.0 and not beam_on and not charge
	var soft := 1.0-exp(-delta*20.0)
	p.hips.position = p.hips.position.lerp(hips,soft)
	p.hips.rotation = Vector3(lerpf(p.hips.rotation.x,hips_turn.x,soft),0,lerpf(p.hips.rotation.z,sway,soft))
	p.body.rotation = p.body.rotation.lerp(body_turn,1.0-exp(-delta*26.0))
	p.head.rotation.x = clampf(man.pitch-p.body.rotation.x-p.hips.rotation.x,-0.8,0.8)
	for s in ["l","r"]:
		p["thigh_"+s].rotation.x = lerp_angle(p["thigh_"+s].rotation.x,legs[s].x,soft)
		p["shin_"+s].rotation.x = lerp_angle(p["shin_"+s].rotation.x,-legs[s].y,soft)
	_reach(made,"r",right)
	_reach(made,"l",left)

# ---------------------------------------------------------------- every frame
func update_picture(delta: float, build_piece: int) -> void:
	clock += delta
	blocks.work(3.0)
	var me = fight.me
	var first: bool = fight.ego and me.car<0
	used = 0
	# Camera: exactly where the player turns it, only the place is smoothed.
	var goal: Vector3 = fight.camera()
	smooth_eye = goal if first or smooth_eye.distance_to(goal)>6.0 else smooth_eye.lerp(goal,1.0-exp(-delta*22.0))
	shake = maxf(0.0,shake-delta*1.6)
	eye.position = smooth_eye
	if not calm and shake>0.0: eye.position += Vector3(sin(clock*61.0),sin(clock*53.0),0.0)*0.05*shake*shake
	eye.rotation = Vector3(fight.want.pitch,fight.want.yaw,0)
	var wide := 72.0
	if fight.want.aim and me.gun!=Fight.FISTS and me.car<0: wide = 42.0 if first else 52.0
	elif me.car>=0: wide = 78.0
	zoom = lerpf(zoom,wide,1.0-exp(-delta*14.0))
	eye.fov = zoom
	side = eye.basis.x
	up = eye.basis.y
	for i in men.size(): _pose(men[i],fight.men[i],delta,first)
	_spare(delta)
	for i in cars.size():
		var car = fight.cars[i]
		var node: MeshInstance3D = cars[i].node
		node.position = car.pos
		node.rotation = Vector3(car.tilt,car.yaw,-car.steer*0.05*clampf(car.speed/14.0,0.0,1.0))
		if not car.alive and not cars[i].wreck:
			cars[i].wreck = true
			node.mesh = Models.car(car.tone,true)
		if cars[i].wreck and dice.randf()<delta*7.0 and _near(car.pos,60.0): puff(SMOKE,car.pos+Vector3(dice.randf_range(-0.5,0.5),1.2,0),Vector3(0.3,1.6,0),0.5,1.2,Color(0.09,0.09,0.09,0.7),2.2)
	blocks.light_lamps(eye.position,delta)
	beams.visible = me.car>=0 and night>0.4
	if beams.visible:
		var mine: MeshInstance3D = cars[me.car].node
		beams.transform = mine.transform*Transform3D(Basis(Vector3.RIGHT,-0.10),Vector3(0,0.9,-2.3))
	# Right behind you is a wall: the camera is close, and you see through yourself.
	var close := clampf((2.3-smooth_eye.distance_to(fight.eyes(me)))/1.3,0.0,0.8)
	# In a corner there is no room beside you, and your own head would hide the cross hair.
	if me.car<0: close = maxf(close,clampf((0.40-(smooth_eye-fight.eyes(me)).dot(side))*4.0,0.0,0.65))
	for part in men[0].parts.values():
		if part is MeshInstance3D: part.set_instance_shader_parameter("fade",close)
	_hand(first,me)
	_things(delta)
	_ghost(build_piece)
	zone_wall.position = Vector3(fight.zone_at.x,16.0,fight.zone_at.z)
	zone_wall.scale = Vector3(fight.zone_r,34.0,fight.zone_r)
	for man in fight.men: _energy_look(man,delta,first)
	if night>0.4: _night_glow()
	_effects(delta)
	quads.visible_instance_count = used
	quads.buffer = sheet
	flash.light_energy = maxf(0.0,flash.light_energy-delta*22.0)
	_keep_pace(delta)

func _night_glow() -> void:
	for at in blocks.near_lamps: sprite(GLOW,at-Vector3(0,0.15,0),1.1,Color(1.0,0.72,0.38,0.30*night))
	for car in fight.cars:
		if not car.alive or (car.driver<0 and not car.auto) or not _near(car.pos,75.0): continue
		var turn := Basis(Vector3.UP,car.yaw)
		var toward: float = (eye.position-car.pos).normalized().dot(-turn.z)
		for s in [-0.66,0.66]:
			if toward>0.0: sprite(GLOW,car.pos+turn*Vector3(s,0.64,-2.2),0.9,Color(1.0,0.93,0.75,0.75*toward))
			else: sprite(GLOW,car.pos+turn*Vector3(s,0.66,2.2),0.45,Color(1.0,0.10,0.06,-0.6*toward))

# Far figures and cars cast no shadow: nobody sees it, and it costs as much as the figure.
var spare_wait := 0.0
func _spare(delta: float) -> void:
	spare_wait -= delta
	if spare_wait>0.0: return
	spare_wait = 0.4
	for i in men.size():
		var cast := GeometryInstance3D.SHADOW_CASTING_SETTING_ON if _near(fight.men[i].pos,28.0) else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		if men[i].get("cast",-1)==cast: continue
		men[i].cast = cast
		for part in men[i].parts.values():
			if part is GeometryInstance3D: part.cast_shadow = cast
	for i in cars.size(): cars[i].node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if _near(fight.cars[i].pos,40.0) else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF

func _near(p: Vector3, far: float) -> bool:
	return eye.position.distance_squared_to(p)<far*far

func _hand(first: bool, me) -> void:
	hand_gun.visible = first and me.alive and me.gun>=1 and me.gun<=4 and me.beam<=0.0 and me.strike<=0.0 and not me.charging
	if not hand_gun.visible: return
	hand_gun.mesh = Models.gun(me.gun)
	var walk: float = clampf(me.speed_now/6.0,0.0,1.0) if me.on_ground else 0.0
	var kick := maxf(0.0,1.0-me.shot_age*8.0)
	var at := Vector3(0.13,-0.21,-0.58) if not fight.want.aim else Vector3(0.0,-0.150,-0.50)
	if me.gun==Fight.ROCKET: at = Vector3(0.16,-0.30,-0.45)
	at += Vector3(sin(clock*8.0)*0.008,absf(cos(clock*8.0))*0.010,0)*walk+Vector3(0,0,kick*0.05)
	if me.reload>0.0: at.y -= 0.12
	hand_gun.position = at
	hand_gun.rotation = Vector3(kick*0.05-(0.55 if me.reload>0.0 else 0.0),0,0)

func _things(delta: float) -> void:
	for i in fight.chests.size():
		var chest: Dictionary = fight.chests[i]
		if not chests.has(i):
			var node := _mesh(Models.pack() if chest.get("drop",false) else Models.chest())
			node.position = chest.p
			add_child(node)
			chests[i] = node
		var node: MeshInstance3D = chests[i]
		node.visible = not chest.open
		if chest.open: continue
		if chest.get("drop",false):
			node.rotation.y += delta*1.6
			node.position = chest.p+Vector3(0,0.12+0.06*sin(clock*2.5+i),0)
		if _near(chest.p,70.0):
			sprite(GLOW,chest.p+Vector3(0,0.5,0),1.0,Color(1.0,0.78,0.30,0.30))
			beam_line(chest.p,chest.p+Vector3(0,3.2,0),0.28,Color(1.0,0.78,0.30,0.22),1.0)
	while shots.size()<fight.rockets.size():
		var node := _mesh(Models.rocket())
		add_child(node)
		shots.append(node)
	for i in shots.size():
		var node: MeshInstance3D = shots[i]
		var shot: Dictionary = fight.rockets[i] if i<fight.rockets.size() else {}
		node.visible = not shot.is_empty() and shot.kind==Fight.ROCKET
		if shot.is_empty() or shot.kind==-1: continue
		if node.visible:
			node.position = shot.p
			node.basis = Basis.looking_at(shot.v.normalized())
			sprite(FIRE,shot.p-shot.v.normalized()*0.4,0.32,Color(1.0,0.6,0.2,0.9),Vector4(0,0.2,clock*3.0,0))
			if dice.randf()<delta*60.0: puff(SMOKE,shot.p-shot.v.normalized()*0.5,Vector3.ZERO,0.16,0.7,Color(0.72,0.72,0.72,0.5),0.7)
		else:
			var gold: bool = shot.by>=0 and fight.men[shot.by].power>0.0
			var tone := Color(1.0,0.80,0.25) if gold else Color(0.30,0.75,1.0) if shot.by==0 else Color(1.0,0.35,0.25)
			sprite(GLOW,shot.p,0.75,Color(tone,0.9))
			sprite(GLOW,shot.p,0.30,Color(1,1,1,1))
			beam_line(shot.p,shot.p-shot.v*0.045,0.20,Color(tone,0.7),1.0)

func _ghost(piece: int) -> void:
	ghost.visible = piece>=0 and fight.me.alive and fight.me.car<0
	if not ghost.visible: return
	var kit := Kit.new()
	for c in fight.plan(piece): kit.box(Vector3(c)+Vector3.ONE*0.5,Vector3.ONE*0.96,Color.WHITE,Vector3.ZERO,0.02)
	ghost.visible = not kit.points.is_empty()
	if ghost.visible: ghost.mesh = kit.mesh()
	(ghost.material_override as StandardMaterial3D).albedo_color = Color(0.25,0.80,1.0,0.42) if fight.can_build(piece) else Color(1.0,0.25,0.20,0.35)

# Aura while charging, in the strong form, and the great beam.
func _energy_look(man, delta: float, first: bool) -> void:
	if not man.alive or not _near(man.pos,110.0): return
	var tone := Color(1.0,0.78,0.22) if man.power>0.0 else Color(0.35,0.78,1.0) if man.id==0 else Color(1.0,0.40,0.30)
	var body: Vector3 = man.pos+Vector3(0,0.95,0)
	var eyes_only: bool = first and man.id==0
	if (man.power>0.0 or man.charging) and not eyes_only:
		var strong := 1.0 if man.charging else 0.7
		for i in 7:
			var t := fmod(clock*1.9+i/7.0,1.0)
			var a := i*2.4+floorf(clock*1.9+i/7.0)*1.7
			var foot: Vector3 = man.pos+Vector3(cos(a)*0.42,t*1.3,sin(a)*0.42)
			beam_line(foot,foot+Vector3(-cos(a)*0.12,0.85+0.4*sin(a),-sin(a)*0.12),0.20*(1.0-t),Color(tone,0.55*(1.0-t)*strong),1.0)
		sprite(GLOW,body,1.55+0.12*sin(clock*21.0),Color(tone,0.30*strong))
		ring(man.pos+Vector3(0,0.06,0),0.8+0.5*fmod(clock*1.8,1.0),0.12,Color(tone,0.6*(1.0-fmod(clock*1.8,1.0))))
		if man.charging and dice.randf()<delta*14.0 and man.on_ground: chip(man.pos+Vector3(dice.randf_range(-1,1),0.05,dice.randf_range(-1,1)),World.ROAD,0.07,Vector3(0,3.4,0))
	if man.flying and dice.randf()<delta*30.0: puff(GLOW,man.pos+Vector3(0,0.1,0),Vector3.ZERO,0.3,-0.2,Color(tone,0.5),0.35)
	if man.beam<=0.0: return
	var from: Vector3 = fight.beam_start(man)
	var fat := minf(1.0,man.beam*5.0)*(1.0+0.12*sin(clock*48.0))*(1.5 if man.power>0.0 else 1.0)
	beam_line(from,man.beam_end,1.25*fat,Color(tone,0.35),1.0)
	beam_line(from,man.beam_end,0.80*fat,Color(tone.darkened(0.15),1.0),0.15)
	beam_line(from,man.beam_end,0.50*fat,Color(tone.lightened(0.35),1.0),0.3)
	beam_line(from,man.beam_end,0.30*fat,Color(1,1,1,1),0.3)
	sprite(GLOW,from,1.5*fat,Color(tone,0.8))
	sprite(GLOW,man.beam_end,3.0*fat,Color(tone,0.75))
	sprite(GLOW,man.beam_end,1.2*fat,Color(1,1,1,0.9))
	flash.position = from.lerp(man.beam_end,0.5)
	flash.light_color = tone
	flash.light_energy = maxf(flash.light_energy,4.0)
	if dice.randf()<delta*12.0: puff(SMOKE,man.beam_end+Vector3(0,1,0),Vector3(dice.randf_range(-2,2),dice.randf_range(2,4),dice.randf_range(-2,2)),0.5,1.6,Color(0.75,0.72,0.70,0.3),0.8)

# ---------------------------------------------------------------- what happened
func take(event: Dictionary) -> void:
	match event.kind:
		"shot":
			var man = fight.men[event.by]
			var at: Vector3 = event.p+Fight.way_of(man.yaw,man.pitch)*0.35
			if event.by==0 and fight.ego: at = eye.position+eye.basis*Vector3(0.16,-0.13,-1.0)
			if event.gun in [1,2,3,4] and _near(at,80.0):
				puff(FIRE,at,Vector3.ZERO,0.20 if event.gun!=3 else 0.34,0.5,Color(1.0,0.75,0.35,1.0),0.06)
				puff(GLOW,at,Vector3.ZERO,0.7,0.0,Color(1.0,0.7,0.3,0.7),0.06)
				if event.by==0:
					flash.position = at
					flash.light_color = Color(1.0,0.75,0.4)
					flash.light_energy = 3.0
		"line":
			if lines.size()<60 and (_near(event.from,90.0) or _near(event.to,60.0)):
				var from: Vector3 = event.from
				if event.by==0 and fight.ego: from = eye.position+eye.basis*Vector3(0.16,-0.14,-0.9)
				lines.append({"a":from,"b":event.to,"left":0.07})
		"chip":
			if not _near(event.p,60.0): return
			var tone := Color(TONES[event.what])
			for i in 2: chip(event.p,event.what,0.05,Vector3(dice.randf_range(-2,2),dice.randf_range(0.5,3.0),dice.randf_range(-2,2)))
			puff(SMOKE,event.p,Vector3(0,0.5,0),0.10,0.7,Color(tone.lerp(Color(0.6,0.6,0.6),0.5),0.45),0.4)
		"break":
			var at := Vector3(event.cell)+Vector3.ONE*0.5
			if not _near(at,75.0): return
			for i in 5: chip(at+Vector3(dice.randf_range(-0.4,0.4),dice.randf_range(-0.4,0.4),dice.randf_range(-0.4,0.4)),event.what,dice.randf_range(0.10,0.24),Vector3(dice.randf_range(-3,3),dice.randf_range(0,4),dice.randf_range(-3,3)))
			if dice.randf()<0.5: puff(SMOKE,at,Vector3(0,0.4,0),0.4,1.0,Color(0.62,0.59,0.55,0.5),0.9)
		"fall":
			var list: Array = event.cells
			var every := maxi(1,list.size()/110)
			for i in range(0,list.size(),every):
				var at := Vector3(list[i][0])+Vector3.ONE*0.5
				if list[i][1] in [World.WINDOW,World.WINDOW_LIT,World.LAMP,World.POLE]:
					for k in 3: chip(at+Vector3(0,k*0.3-0.3,0),list[i][1],0.2,Vector3(0,-1,0))
					continue
				if _near(at,110.0): bits.append({"p":at,"v":Vector3(dice.randf_range(-0.8,0.8),0,dice.randf_range(-0.8,0.8)),"s":0.94 if every==1 else 1.3,"what":list[i][1],"shade":1.0,"left":2.6,"turn":Vector3.ZERO,"spin":Vector3(dice.randf_range(-1.6,1.6),dice.randf_range(-1,1),dice.randf_range(-1.6,1.6))})
				if i%(every*6)==0 and _near(at,110.0): puff(SMOKE,at,Vector3(dice.randf_range(-1,1),-0.6,dice.randf_range(-1,1)),0.9,1.7,Color(0.60,0.57,0.53,0.55),2.0)
			if list.size()>12: shake = maxf(shake,0.7)
		"boom":
			if not _near(event.p,140.0): return
			var r: float = event.r
			var energy: bool = event.what==Fight.ENERGY
			if energy:
				puff(GLOW,event.p,Vector3.ZERO,r*0.8,3.0,Color(0.45,0.82,1.0,0.9),0.22)
				puff(SMOKE,event.p,Vector3(0,0.6,0),0.4,1.6,Color(0.55,0.55,0.58,0.45),0.6)
			else:
				puff(GLOW,event.p,Vector3.ZERO,r*1.6,4.0,Color(1.0,0.75,0.4,1.0),0.16)
				for i in 9:
					var way := Vector3(dice.randf_range(-1,1),dice.randf_range(-0.2,1.2),dice.randf_range(-1,1))
					puff(FIRE,event.p+way*r*0.25,way*r*1.1,r*0.30,1.6,Color(1.0,0.52,0.16,1.0),dice.randf_range(0.35,0.65))
					puff(SMOKE,event.p+way*r*0.3,way*r*0.4+Vector3(0,1.4,0),r*0.35,1.3,Color(0.16,0.15,0.14,0.75),dice.randf_range(1.0,2.0))
			for i in 6: puff(SPARK,event.p,Vector3(dice.randf_range(-9,9),dice.randf_range(0,10),dice.randf_range(-9,9)),0.12,0.0,Color(1.0,0.8,0.4) if not energy else Color(0.6,0.9,1.0),0.45)
			flash.position = event.p+Vector3(0,0.8,0)
			flash.light_color = Color(0.5,0.8,1.0) if energy else Color(1.0,0.65,0.3)
			flash.light_energy = maxf(flash.light_energy,3.0 if energy else 8.0)
			shake = maxf(shake,clampf((0.5 if energy else 1.3)-eye.position.distance_to(event.p)*0.025,0.0,1.2))
		"hit":
			if event.zone: return
			for i in 3: puff(SPARK,event.p,Vector3(dice.randf_range(-3,3),dice.randf_range(0,4),dice.randf_range(-3,3)),0.07,0.0,Color(1.0,0.85,0.45),0.25)
		"blow":
			puff(GLOW,event.p,Vector3.ZERO,1.0 if event.strong else 0.55,2.0,Color(1.0,0.92,0.7,0.9) if not event.guard else Color(0.4,0.8,1.0,0.9),0.14)
			for i in 8 if event.strong else 4: puff(SPARK,event.p,Vector3(dice.randf_range(-7,7),dice.randf_range(-2,7),dice.randf_range(-7,7)),0.12,0.0,Color(1.0,0.9,0.6),0.25)
			shake = maxf(shake,0.6 if event.strong else 0.3)
		"crash":
			if _near(event.p,80.0):
				for i in 4: puff(SMOKE,event.p,Vector3(dice.randf_range(-2,2),dice.randf_range(0,1.5),dice.randf_range(-2,2)),0.4,1.6,Color(0.60,0.57,0.53,0.5),0.8)
				shake = maxf(shake,0.35)
		"power":
			puff(GLOW,event.p+Vector3(0,1,0),Vector3.ZERO,3.0,5.0,Color(1.0,0.82,0.3,0.9),0.35)
			for i in 14: chip(event.p+Vector3(dice.randf_range(-1,1),0.1,dice.randf_range(-1,1)),World.ROAD,0.12,Vector3(dice.randf_range(-3,3),dice.randf_range(3,8),dice.randf_range(-3,3)))
			shake = 1.0
		"down":
			for i in 5: puff(SMOKE,event.p+Vector3(0,0.8,0),Vector3(dice.randf_range(-1,1),dice.randf_range(0,2),dice.randf_range(-1,1)),0.3,1.2,Color(0.2,0.2,0.22,0.6),0.8)

func chip(at: Vector3, what: int, much: float, way: Vector3) -> void:
	if bits.size()>=BITS: bits.pop_front()
	bits.append({"p":at,"v":way,"s":much,"what":what,"shade":dice.randf_range(0.75,1.0),"left":1.1,"turn":Vector3.ZERO,"spin":Vector3(dice.randf_range(-9,9),dice.randf_range(-9,9),0)})

func puff(kind: int, at: Vector3, way: Vector3, much: float, grow: float, tone: Color, time: float) -> void:
	if puffs.size()>260: puffs.pop_front()
	puffs.append({"kind":kind,"p":at,"v":way,"s":much,"grow":grow,"c":tone,"left":time,"all":time,"seed":dice.randf()})

func _effects(delta: float) -> void:
	for i in range(puffs.size()-1,-1,-1):
		var f: Dictionary = puffs[i]
		f.left -= delta
		if f.left<=0.0:
			puffs.remove_at(i)
			continue
		f.p += f.v*delta
		f.v *= exp(-delta*2.5)
		f.s = maxf(0.01,f.s+f.grow*delta)
		var part: float = f.left/f.all
		if f.kind==SPARK:
			f.v.y -= 12.0*delta
			beam_line(f.p,f.p-f.v*0.05,f.s*0.4,Color(f.c,part),1.0)
		elif f.kind==GLOW: sprite(GLOW,f.p,f.s,Color(f.c,f.c.a*part))
		else: sprite(f.kind,f.p,f.s,Color(f.c,f.c.a*minf(1.0,part*1.6)),Vector4(0,1.0-part,f.seed,0))
	for i in range(lines.size()-1,-1,-1):
		var line: Dictionary = lines[i]
		line.left -= delta
		beam_line(line.a,line.b,0.022,Color(1.0,0.86,0.55,clampf(line.left*9.0,0.0,0.6)),1.0)
		if line.left<=0.0: lines.remove_at(i)
	while bits.size()>BITS: bits.pop_front()
	var n := 0
	for i in range(bits.size()-1,-1,-1):
		var b: Dictionary = bits[i]
		b.left -= delta
		if b.left<=0.0:
			bits.remove_at(i)
			continue
		b.v.y -= 18.0*delta
		var next: Vector3 = b.p+b.v*delta
		if b.v.y<0.0 and fight.world.kind(floori(next.x),floori(next.y-b.s*0.4),floori(next.z))!=0:
			b.v = Vector3(b.v.x*0.5,-b.v.y*0.22,b.v.z*0.5)
			b.spin *= 0.5
		else: b.p = next
		b.turn += b.spin*delta
		var much: float = b.s*minf(1.0,b.left*2.5)
		bits_mesh.set_instance_transform(n,Transform3D(Basis.from_euler(b.turn).scaled(Vector3.ONE*much),b.p))
		bits_mesh.set_instance_color(n,Color(b.shade,b.shade,b.shade))
		bits_mesh.set_instance_custom_data(n,Color(Blocks.SIDE[b.what],0,0,0))
		n += 1
	bits_mesh.visible_instance_count = n

# ---------------------------------------------------------------- flat pictures that face the camera
func sprite(kind: int, at: Vector3, much: float, tone: Color, data := Vector4.ZERO) -> void:
	_quad(at,side*much,up*much,tone,Vector4(kind,data.y,data.z,data.w))

func ring(at: Vector3, r: float, rim: float, tone: Color) -> void:
	_quad(at,Vector3(r,0,0),Vector3(0,0,-r),tone,Vector4(DISC,rim,0.05,1.0))

func beam_line(a: Vector3, b: Vector3, wide: float, tone: Color, glow: float) -> void:
	var way := b-a
	if way.length()<0.001: return
	var across := way.cross(eye.position-(a+b)*0.5)
	if across.length()<0.00001: across = side
	_quad((a+b)*0.5,way*0.5,across.normalized()*wide,tone,Vector4(BAND,1.0,0.0,glow))

func _quad(at: Vector3, x: Vector3, y: Vector3, tone: Color, data: Vector4) -> void:
	if used>=SPRITES: return
	var o := used*20
	sheet[o] = x.x; sheet[o+1] = y.x; sheet[o+2] = 0.0; sheet[o+3] = at.x
	sheet[o+4] = x.y; sheet[o+5] = y.y; sheet[o+6] = 0.0; sheet[o+7] = at.y
	sheet[o+8] = x.z; sheet[o+9] = y.z; sheet[o+10] = 0.0; sheet[o+11] = at.z
	sheet[o+12] = tone.r; sheet[o+13] = tone.g; sheet[o+14] = tone.b; sheet[o+15] = tone.a
	sheet[o+16] = data.x; sheet[o+17] = data.y; sheet[o+18] = data.z; sheet[o+19] = data.w
	used += 1

# A device that cannot keep up gets fewer pixels, then no shadows.
func _keep_pace(delta: float) -> void:
	detail_wait -= delta
	if detail_wait>0.0: return
	detail_wait = 1.5
	var pace := Engine.get_frames_per_second()
	if OS.is_debug_build() and OS.has_feature("android"): print("City picture: %d per second, detail %.2f, simple %s, %s" % [pace,detail,lite,size])
	if pace>0.0 and pace<38.0 and not Engine.is_editor_hint():
		if detail>0.5: detail = maxf(0.5,detail-0.12)
		elif not lite: set_lite(true)
		scaling_3d_scale = detail
