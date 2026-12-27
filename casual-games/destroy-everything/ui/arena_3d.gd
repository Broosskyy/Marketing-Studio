extends SubViewport
# The arena of World Eater in 3D. Picture only: it reads the running game (core/world_eater.gd) and never
# changes it, so 2D and 3D play by exactly the same rules. One world unit is 40 units of the rules.
const Kit := preload("res://ui/mesh_kit.gd")
const Models := preload("res://ui/models_3d.gd")
const Rules := preload("res://core/world_eater.gd")
const Look := preload("res://ui/cosmetic_art.gd")
const Scenery := preload("res://ui/scenery_3d.gd")
const U := 0.025
const PITCH := 56.0
const LENS := 40.0
const SPRITES := 720
const CHUNKS := 150
const MAX_BITS := 230
const MAX_WRECK := 48
const ENEMIES := ["scout","shooter","heavy","repair","guard","mortar","bomber","swarm","carrier","runner"]
const BOSSES := ["colossus","sentinel","leviathan","warden","titan","tyrant"]
const YARD := ["crate","tire","soda","explosive","toolbox","engine","barrel","dumpster","battery","gears","scrap","scrap"]
const PROPS := [YARD,
	["console","coolant","plasma","hazard","reactor","cables","emitter","containment","battery","gears","wall","pillar"],
	["cargo","tire","bollard","tank","buoy","engine","barrel","dumpster","battery","gears","scrap","scrap"],YARD,YARD,
	["console","plasma","emitter","cables","battery","container_red","console","plasma","gears","containment","battery","cables"]]
const HOUSES := [["shack","crusher","workshop"],["reactor","containment","pillar"],["container_blue","container_red","warehouse"],["frost_tower","frost_relay"],["magma_tower"],["neon_tower"]]
const STATIONS := ["crusher","console","cargo","frost_relay","coolant","emitter"]
# Sky and fog, light from above, sun, strength of the sun, colour of the ground picture, trim
const MOOD := [
	["#4a4038","#c8c2b8","#ffe2b0",1.15,"#d8cfc2","#f2b01e"],
	["#16283c","#a8c4e4","#dcecff",0.95,"#c4d2e2","#4fe0ff"],
	["#2c4a5c","#b8ccd8","#fff0d0",1.15,"#ccd6da","#e0aa63"],
	["#7fa6c4","#c4dcf0","#ffffff",0.70,"#8fa4b8","#a8e6ff"],
	["#3a1c16","#c4b6c8","#ffe0c8",1.10,"#a4a0b0","#ff7a2a"],
	["#170f2e","#a898e0","#d0b8ff",0.80,"#b8b0e0","#ff3fd0"]]
const SPRITE := """shader_type spatial;
render_mode unshaded, blend_premul_alpha, depth_draw_never, cull_disabled, shadows_disabled, fog_disabled;
varying flat vec4 kind;
varying flat vec4 tone;
void vertex() { kind = INSTANCE_CUSTOM; tone = COLOR; }
float noise(vec2 p) {
	vec2 i = floor(p); vec2 f = fract(p); f = f*f*(3.0-2.0*f);
	vec4 h = fract(sin(vec4(dot(i,vec2(12.9,78.2)),dot(i+vec2(1.0,0.0),vec2(12.9,78.2)),dot(i+vec2(0.0,1.0),vec2(12.9,78.2)),dot(i+vec2(1.0,1.0),vec2(12.9,78.2))))*437.58);
	return mix(mix(h.x,h.y,f.x),mix(h.z,h.w,f.x),f.y);
}
void fragment() {
	vec2 p = UV*2.0-1.0;
	float d = length(p);
	vec3 c = pow(tone.rgb,vec3(2.2));
	float a = tone.a;
	float add = 0.0;
	int k = int(kind.x+0.5);
	if (k==0) {
		// disc with a rim: y rim width, z fill, w part of the circle
		if (d>1.0) discard;
		float soft = fwidth(d)*1.5;
		float rim = smoothstep(1.0-kind.y-soft,1.0-kind.y,d)*(1.0-smoothstep(1.0-soft,1.0,d));
		if (kind.w<0.999 && fract(atan(p.x,-p.y)/6.2832+1.0)>kind.w) rim = 0.0;
		a *= max(rim,kind.z*step(d,1.0));
		add = 0.35;
	} else if (k==1) {
		// band: y softness of the edge, w glow
		float edge = abs(p.y);
		a *= mix(1.0-smoothstep(0.86,1.0,edge),pow(max(0.0,1.0-edge),1.6),kind.y);
		a *= mix(1.0,1.0-smoothstep(0.7,1.0,abs(p.x)),kind.z);
		add = kind.w;
	} else if (k==2) {
		a *= pow(max(0.0,1.0-d),2.0);
		add = 1.0;
	} else if (k==3) {
		// fire: y age, z seed
		float n = noise(p*2.6+kind.z*17.0)*0.6+noise(p*5.5-kind.z*9.0)*0.4;
		float body = 1.0-smoothstep(0.30,1.0,d+(0.5-n)*0.7+kind.y*0.35);
		c = mix(c,vec3(1.0,0.93,0.70),clamp((1.0-d*1.5)*(1.0-kind.y*1.3),0.0,1.0));
		a *= body;
		add = 0.55*(1.0-kind.y);
	} else if (k==4) {
		float n = noise(p*2.4+kind.z*13.0);
		a *= 1.0-smoothstep(0.25,1.0,d+(0.5-n)*0.6);
	} else if (k>5) {
		// Solid little shapes for looks. x stays, y points up.
		vec2 q = vec2(p.x,-p.y);
		vec2 m = abs(q);
		float e = fwidth(q.x)+fwidth(q.y);
		float far = 1.0;
		if (k==6) { far = m.x/0.42+m.y-1.0; c *= q.x>0.0 ? 1.25 : 0.70; }
		else if (k==7) {
			float hex = max(m.x*0.866+m.y*0.5,m.y);
			far = hex-0.92;
			c *= q.y>m.x*0.58 ? 1.35 : q.x>0.0 ? 0.95 : 0.65;
			if (hex<0.42) c = pow(tone.rgb,vec3(2.2))*1.5;
			if (hex>0.74) c = vec3(1.0,0.75,0.18);
		} else if (k==8) far = sqrt(m.x)+sqrt(m.y)-1.0;
		else if (k==9) {
			float turn = atan(q.y,q.x);
			turn = abs(mod(turn+0.5236,1.0472)-0.5236);
			vec2 arm = vec2(cos(turn),sin(turn))*d;
			far = max(arm.y-0.085,arm.x-0.95);
			far = min(far,max(abs(arm.y-(arm.x-0.42))-0.09,max(0.42-arm.x,arm.x-0.72)));
		} else if (k==10) {
			far = m.x-0.60*sqrt(max(0.0,1.0-q.y*q.y))*(0.62+0.38*q.y);
			far = max(far,q.y-0.72-m.x*0.9);
			c *= 0.78+0.28*q.y;
		} else if (k==11) {
			float y = q.y-kind.y*m.x*0.5;
			far = max(y-(0.30-0.22*m.x*m.x),-0.34*(1.0-m.x)+0.20*abs(sin(m.x*6.2832))-0.04-y);
			far = max(far,m.x-0.97);
			far = min(far,max(abs(m.x-0.10)-0.05,max(q.y-0.52,-q.y)));
		} else if (k==12) {
			float edge = max(m.x,m.y);
			far = max(edge-0.95,0.89-edge);
			a *= max(1.0-smoothstep(-e,e,far),0.35*max(0.0,1.0-abs(edge-0.90)*9.0));
			far = -1.0;
			add = 0.5;
		} else if (k==13) {
			float tip = 0.80-1.0*abs(fract(q.x/0.8+0.5)-0.5)*2.0;
			far = max(m.x-0.84,max(q.y-max(tip,-0.30),-0.70-q.y));
			if (q.y<-0.42) c *= 0.7;
		} else if (k==14) { far = d-0.92; c = mix(c*(1.1-0.6*d),vec3(1.0),smoothstep(0.30,0.12,length(q-vec2(-0.30,0.35)))); }
		else { far = max(m.x-0.92,m.y-0.60); c = mix(c*0.62,vec3(1.0),smoothstep(0.35,0.0,abs(q.x+q.y*0.5-kind.y))); }
		a *= 1.0-smoothstep(-e*0.5,e*0.5,far);
	} else {
		// spark: pointed at both ends
		float body = max(0.0,1.0-abs(p.y)/max(0.05,1.0-abs(p.x)));
		a *= body;
		add = 1.0;
	}
	if (a<0.004) discard;
	ALBEDO = c*a;
	ALPHA = a*(1.0-add);
}"""

var run
var eye := Camera3D.new()
var sun := DirectionalLight3D.new()
var flash_light := OmniLight3D.new()
var sky := Environment.new()
var own_light := OmniLight3D.new()
var stage := Node3D.new()
var things := Node3D.new()
var player := {}
var actors: Array = []
var key := ""
var quads := MultiMesh.new()
var chunks := MultiMesh.new()
var sheet := PackedFloat32Array()
var used := 0
var chunk_sheet := PackedFloat32Array()
var bits: Array = []
var shards: Array = []
var wreck: Array = []
var later: Array = []
var dice := RandomNumberGenerator.new()
var calm := false
var lite := false
# Share of the full sharpness. Falls step by step on a device that cannot keep up, and stays there.
var detail := 1.0
var detail_wait := 3.0
var ground_look: ShaderMaterial
var side := Vector3.RIGHT
var up := Vector3.UP
var focus := Vector3.ZERO
var focus_set := false
var span := 640.0
# Behind the mech: the camera stands low, looks to the horizon and turns with the player.
var chase := false
# With the camera in the arena machines are drawn larger than the rules count them: easier to see on a phone.
var bulk := 1.0
# Where the picture lies, in units of the field. Empty: exactly on the field. Bigger: behind the whole screen.
var frame := Rect2()
# How high marks on the ground lie: above painted roads.
var lift := 0.0
var area_shown := Vector2(50,50)
var speed_kick := 0.0
var ahead := Vector2.UP
var clock := 0.0
var last_shown := 0
var station_nodes: Array = []
var pad_nodes: Array = []
var vent_nodes: Array = []
var drone: Node3D
var rocks: Array = []
var aim_at := Vector2.ZERO
var ring_tone := Color("#82e9ca")
var aim_left := 0.0
var tones := {}

static func at3(p: Vector2, height: float = 0.0) -> Vector3:
	return Vector3(p.x*U,height*U,p.y*U)

func _init() -> void:
	own_world_3d = true
	transparent_bg = false
	handle_input_locally = false
	gui_disable_input = true
	render_target_update_mode = SubViewport.UPDATE_DISABLED
	msaa_3d = Viewport.MSAA_2X
	positional_shadow_atlas_size = 0
	dice.seed = 77

# Some graphics drivers refuse 3D and leave the picture empty. Looked at right after the start.
signal picture_empty
var looked := false

func look_once() -> void:
	if looked:
		return
	looked = true
	for attempt in 6:
		for i in 3: await RenderingServer.frame_post_draw
		if not is_inside_tree() or not flat_picture(get_texture().get_image()): return
	picture_empty.emit()

static func flat_picture(image: Image) -> bool:
	if image==null or image.is_empty():
		return false
	var first := image.get_pixel(image.get_width()/2,image.get_height()/2)
	for x in range(1,16):
		for y in range(1,16):
			var tone := image.get_pixel(image.get_width()*x/16,image.get_height()*y/16)
			if absf(tone.r-first.r)+absf(tone.g-first.g)+absf(tone.b-first.b)>0.04: return false
	return true

func _ready() -> void:
	var air := WorldEnvironment.new()
	sky.background_mode = Environment.BG_COLOR
	sky.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	sky.fog_enabled = true
	sky.fog_mode = Environment.FOG_MODE_DEPTH
	sky.fog_sky_affect = 0.0
	air.environment = sky
	add_child(air)
	sun.rotation_degrees = Vector3(-54,-38,0)
	sun.directional_shadow_mode = DirectionalLight3D.SHADOW_ORTHOGONAL
	sun.shadow_opacity = 0.85
	add_child(sun)
	# Weak light from the camera: the side you look at is never black, whatever paint you wear.
	var fill := DirectionalLight3D.new()
	fill.rotation_degrees = Vector3(-32,18,0)
	fill.light_energy = 0.55
	fill.light_specular = 0.2
	add_child(fill)
	flash_light.omni_range = 9.0
	own_light.omni_range = 7.0
	own_light.light_energy = 0.0
	flash_light.light_energy = 0.0
	add_child(flash_light)
	eye.fov = LENS
	eye.near = 0.5
	eye.far = 140.0
	add_child(own_light)
	eye.rotation_degrees = Vector3(-PITCH,0,0)
	add_child(eye)
	eye.make_current()
	add_child(stage)
	add_child(things)
	var plate := QuadMesh.new()
	plate.size = Vector2(2,2)
	var paint := ShaderMaterial.new()
	paint.shader = Shader.new()
	paint.shader.code = SPRITE
	plate.material = paint
	quads.transform_format = MultiMesh.TRANSFORM_3D
	quads.use_colors = true
	quads.use_custom_data = true
	quads.mesh = plate
	quads.instance_count = SPRITES
	quads.visible_instance_count = 0
	sheet.resize(SPRITES*20)
	_field(quads)
	var kit := Kit.new()
	kit.box(Vector3.ZERO,Vector3.ONE,Color.WHITE)
	chunks.transform_format = MultiMesh.TRANSFORM_3D
	chunks.use_colors = true
	chunks.mesh = kit.mesh()
	var stone := StandardMaterial3D.new()
	stone.vertex_color_use_as_albedo = true
	stone.vertex_color_is_srgb = true
	stone.roughness = 0.7
	chunks.mesh.surface_set_material(0,stone)
	chunks.instance_count = CHUNKS
	chunks.visible_instance_count = 0
	chunk_sheet.resize(CHUNKS*16)
	_field(chunks)

func _field(what: MultiMesh) -> void:
	var node := MultiMeshInstance3D.new()
	node.multimesh = what
	node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	node.custom_aabb = AABB(Vector3(-500,-50,-500),Vector3(1500,200,1500))
	add_child(node)

# ---------------------------------------------------------------- building the scene
func _model(id: String) -> Dictionary:
	var root := Node3D.new()
	var top := Node3D.new()
	root.add_child(top)
	var made := {"root":root,"top":top,"legs":[],"arms":[],"spins":[],"guns":[],"meshes":[],"id":id,"float":false}
	for part in Models.get_model(id):
		var mesh := MeshInstance3D.new()
		mesh.mesh = part[1]
		mesh.material_override = Kit.material(not calm)
		mesh.position = part[2]
		made.meshes.append(mesh)
		var name := String(part[0])
		if name.begins_with("leg"):
			root.add_child(mesh)
			made.legs.append([mesh,1.0 if name.begins_with("leg_l") else -1.0])
		else:
			top.add_child(mesh)
			if name.begins_with("arm"): made.arms.append([mesh,-1.0 if name.begins_with("arm_l") else 1.0])
			elif name.begins_with("spin"): made.spins.append([mesh,1.6 if name=="spin_ring" else 26.0])
			elif name.begins_with("gun"): made.guns.append([mesh,part[2]])
			elif name.begins_with("float"): made.float = true
	return made

func _put(id: String, at: Vector2, size: float, parent: Node = null, turn: float = 0.0) -> Dictionary:
	var made := _model(id)
	made.root.position = at3(at)
	made.root.scale = Vector3.ONE*size*U
	made.root.rotation.y = turn
	(parent if parent!=null else things).add_child(made.root)
	return made

func _clear() -> void:
	for node in stage.get_children()+things.get_children():
		node.queue_free()
	actors.clear()
	player = {}
	bits.clear()
	shards.clear()
	wreck.clear()
	later.clear()
	station_nodes.clear()
	pad_nodes.clear()
	vent_nodes.clear()
	rocks.clear()
	drone = null
	focus_set = false

func _build(floors: Array) -> void:
	_clear()
	# Everything that can appear later is made now, so that nothing stutters in the middle of a fight.
	for id in ENEMIES+[BOSSES[clampi(run.region,0,5)],"vault","core","drone"]: Models.get_model(id)
	var region := clampi(run.region,0,MOOD.size()-1)
	var size: Vector2 = run.map_size*U
	var paint = _land(floors,region,run.map_size)
	_roads(paint,region)
	_scatter(paint,region,run.map_size)
	_static(paint,false,false)
	var solid := Kit.new()
	_border(solid,region,size)
	_static(solid,true,true)
	for at in run.vent_centers:
		vent_nodes.append(_put("grid" if region==5 else "vent",at,Rules.VENT_RADIUS*0.92,stage))
	for at in run.repair_pads:
		_put("pad",at,34.0,stage)
	for station in run.stations:
		station_nodes.append(_put(STATIONS[region],station.p,30.0,stage,0.35))
	if run.defense:
		_put("reactor",run.defense_core,Rules.DEFENSE_CORE_RADIUS*0.8,stage)

# Light, fog, ground picture and the dark land around it.
func _land(floors: Array, region: int, area: Vector2):
	var mood: Array = MOOD[region]
	var haze := Color(mood[0])
	sky.background_color = haze
	sky.background_mode = Environment.BG_SKY if chase else Environment.BG_COLOR
	if chase:
		haze = Color(Scenery.LOOKS[region][2])
		sky.sky = Scenery.dome(region)
		sky.reflected_light_source = Environment.REFLECTION_SOURCE_SKY
	sky.fog_light_color = haze
	sky.ambient_light_color = Color(mood[1])
	sky.ambient_light_energy = 0.80 if chase else 1.05
	sky.tonemap_mode = Environment.TONE_MAPPER_ACES if chase else Environment.TONE_MAPPER_LINEAR
	# The ice is bright by itself.
	sky.tonemap_exposure = (0.95 if region==3 else 1.10) if chase else 1.0
	sky.tonemap_white = 4.0 if chase else 1.0
	sky.adjustment_enabled = chase
	sky.adjustment_contrast = 1.06
	sky.adjustment_saturation = 1.22
	_simple()
	area_shown = area*U
	sun.light_color = Color(mood[2])
	sun.light_energy = mood[3]*(1.95 if chase else 1.45)
	var size: Vector2 = area*U
	var ground := MeshInstance3D.new()
	var plane := PlaneMesh.new()
	plane.size = size
	ground.mesh = plane
	ground.position = Vector3(size.x*0.5,0,size.y*0.5)
	var floor_look := StandardMaterial3D.new()
	var picture: Texture2D = floors[clampi(region,0,floors.size()-1)]
	floor_look.albedo_texture = picture
	floor_look.albedo_color = Color(mood[4])
	floor_look.uv1_scale = Vector3(area.x/picture.get_width(),area.y/picture.get_height(),1)
	floor_look.roughness = 0.9
	floor_look.metallic_specular = 0.2
	floor_look.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC if chase else BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	# Drawn first, so that roads win where the depth cannot tell them from the ground.
	floor_look.render_priority = -1
	ground.material_override = floor_look
	if chase:
		var wet := Scenery.ground(region,picture,Vector2(area.x/picture.get_width(),area.y/picture.get_height()),area*U,calm)
		wet.set_shader_parameter("tint",Color(mood[4]))
		wet.render_priority = -1
		ground.material_override = wet
		ground_look = wet
		wet.set_shader_parameter("simple",lite)
	stage.add_child(ground)
	var paint := Kit.new()
	paint.flat(Rect2(-90,-90,size.x+180,90),-0.02,haze.darkened(0.45))
	paint.flat(Rect2(-90,size.y,size.x+180,90),-0.02,haze.darkened(0.45))
	paint.flat(Rect2(-90,0,90,size.y),-0.02,haze.darkened(0.45))
	paint.flat(Rect2(size.x,0,90,size.y),-0.02,haze.darkened(0.45))
	return paint

func _static(kit, outline: bool, shade: bool) -> void:
	var node := MeshInstance3D.new()
	node.mesh = kit.mesh()
	node.material_override = Kit.matte() if chase else Kit.material(outline and not calm)
	node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if shade else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	stage.add_child(node)

# The same roads and lanes as on the flat map.
func _roads(k, region: int) -> void:
	var w: float = run.map_size.x
	var h: float = run.map_size.y
	var put := func(x: float, y: float, a: float, b: float, tone: String, height := 0.006, light := false) -> void:
		k.flat(Rect2(x*U,y*U,a*U,b*U),height,Color(Color(tone),0.0 if light else 1.0))
	match region:
		0:
			for y in [535,770]:
				put.call(0,y,w,90,"#46525a")
				for x in range(20,int(w),95): put.call(x,y+43,44,4,"#d9c27a",0.012)
			for x in [565,1190]:
				put.call(x,0,80,h,"#46525a",0.009)
				for y in range(20,int(h),95): put.call(x+38,y,4,44,"#d9c27a",0.015)
		2:
			for y in [580,1120]:
				put.call(0,y-58,w,116,"#56666c")
				for x in range(30,int(w),115): put.call(x,y-2,58,5,"#f0cd7f",0.012)
			for y in [64.0,h-64.0]:
				put.call(0,y-16,w,32,"#34647a")
				for x in range(30,int(w),85): put.call(x,y-4,38,8,"#e0aa63",0.012)
		3:
			for x in [450,1750]: put.call(x-30,0,60,h,"#5f8fb0")
			for y in [390,1210]: put.call(0,y-18,w,36,"#6fa3c2",0.009)
		4:
			for y in [520,1250]:
				put.call(0,y-48,w,96,"#573429")
				put.call(0,y-50,w,5,"#ff8a3a",0.012,true)
				put.call(0,y+45,w,5,"#ff8a3a",0.012,true)
		5:
			for y in [450,1300]:
				put.call(0,y-50,w,100,"#2a2150")
				put.call(0,y-52,w,5,"#2ed9ff",0.012,true)
				put.call(0,y+47,w,5,"#ff4fd9",0.012,true)
			put.call(1150,0,100,h,"#2a2150",0.009)
			put.call(1148,0,5,h,"#2ed9ff",0.015,true)
			put.call(1247,0,5,h,"#ff4fd9",0.015,true)

# Flat plates, tracks and stains so that the ground does not look empty. Nothing here can be hit.
func _scatter(k, region: int, area: Vector2, amount: int = 70) -> void:
	var own := RandomNumberGenerator.new()
	own.seed = 900+region
	var tone := Color(MOOD[region][0])
	for i in range(amount):
		var at := Vector2(own.randf_range(40,area.x-40),own.randf_range(40,area.y-40))*U
		k.place = Transform3D(Basis(Vector3.UP,own.randf_range(0,TAU)),Vector3(at.x,0,at.y))
		var r := own.randf_range(0.3,0.9)
		if i%3==0:
			k.flat(Rect2(-r,-r*0.6,r*2.0,r*1.2),0.018,tone.lightened(0.10))
			for j in range(3): k.flat(Rect2(-r*0.85,-r*0.4+j*r*0.35,r*1.7,r*0.12),0.022,tone.darkened(0.35))
		elif i%3==1:
			for j in range(2): k.flat(Rect2(-r*1.6,-0.3+j*0.45,r*3.2,0.13),0.018,tone.darkened(0.25))
		else:
			k.box(Vector3(0,0.05,0),Vector3(0.22,0.14,0.18)*(0.8+r),tone.lightened(0.25),Vector3(0.2,0,0.1))
	k.place = Transform3D.IDENTITY

# gaps: places in the wall that stay open for a road.
func _border(k, region: int, size: Vector2, gaps: Array = []) -> void:
	var own := RandomNumberGenerator.new()
	own.seed = 40+region
	var haze := Color(MOOD[region][0])
	var wall := haze.lerp(Color("#59616e"),0.6)
	var trim := Color(MOOD[region][5])
	var light := Color(trim,0.0)
	var line := func(from: Vector3, way: Vector3, length: float) -> void:
		var count := maxi(1,roundi(length/3.0))
		var each := length/float(count)
		var flat_way := absf(way.x)>0.5
		for i in range(count):
			var at := from+way*(float(i)+0.5)*each
			if gaps.any(func(gap): return Vector3(gap).distance_to(at)<2.4): continue
			k.box(at+Vector3(0,0.42,0),Vector3(each*0.94,0.84,0.45) if flat_way else Vector3(0.45,0.84,each*0.94),wall,Vector3.ZERO,0.06)
			k.box(at+Vector3(0,0.88,0),Vector3(each*0.70,0.10,0.24) if flat_way else Vector3(0.24,0.10,each*0.70),light if i%2==0 else trim,Vector3.ZERO,0.02)
			var post := from+way*float(i)*each
			k.box(post+Vector3(0,0.62,0),Vector3(0.56,1.24,0.56),wall.darkened(0.3),Vector3.ZERO,0.06)
	line.call(Vector3(0,0,-0.3),Vector3.RIGHT,size.x)
	line.call(Vector3(0,0,size.y+0.3),Vector3.RIGHT,size.x)
	line.call(Vector3(-0.3,0,0),Vector3.BACK,size.y)
	line.call(Vector3(size.x+0.3,0,0),Vector3.BACK,size.y)
	# Skyline behind the walls; low in front so that it never hides the arena.
	var town: Object = Kit.new() if chase else k
	var cliffs: Object = Kit.new() if chase else k
	for i in range(130 if chase else 46):
		var spot := i%4
		var wide := own.randf_range(2.0,4.6)
		var tall := own.randf_range(2.5,9.0) if spot!=1 or chase else own.randf_range(0.6,1.4)
		var off := own.randf_range(3.5,11.0)
		if chase:
			# Seen from the ground: a whole town around the arena, higher the further away.
			off = own.randf_range(5.5,30.0)
			tall *= 0.7+off*0.075
		var at := Vector3(own.randf_range(-6,size.x+6),0,-off) if spot==0 else Vector3(own.randf_range(-6,size.x+6),0,size.y+off) if spot==1 else Vector3(-off,0,own.randf_range(-4,size.y+4)) if spot==2 else Vector3(size.x+off,0,own.randf_range(-4,size.y+4))
		var tone := haze.lerp(Color("#3a4252"),own.randf_range(0.2,0.6)).darkened(own.randf_range(0.0,0.3))
		if region==4:
			cliffs.crystal(at-Vector3(0,tall*0.5 if chase else 0.0,0),at+Vector3(own.randf_range(-1,1),tall,own.randf_range(-1,1)),wide*(0.95 if chase else 0.5),tone,6)
			continue
		if region==3 and i%3!=0:
			cliffs.crystal(at-Vector3(0,tall*0.45 if chase else 0.0,0),at+Vector3(own.randf_range(-1,1),tall*0.8,0),wide*(0.75 if chase else 0.4),Color("#a9d6ee"),5)
			continue
		if chase:
			_house(town,own,at,wide,tall,tone.darkened(0.25),light)
			continue
		k.box(at+Vector3(0,tall*0.5,0),Vector3(wide,tall,wide*0.8),tone,Vector3.ZERO,0.10)
		if tall>2.0:
			for row in range(int(tall/1.3)):
				if own.randf()<0.65: k.box(at+Vector3(own.randf_range(-0.2,0.2)*wide,0.9+row*1.3,wide*0.4),Vector3(wide*own.randf_range(0.25,0.6),0.16,0.06),light if own.randf()<0.6 else Models.AMBER,Vector3.ZERO,0.01)
	if chase:
		for part in [[town,false],[cliffs,true]]:
			if part[0].points.is_empty(): continue
			var node := MeshInstance3D.new()
			node.mesh = part[0].mesh()
			node.material_override = Scenery.town(region,calm,part[1])
			node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			stage.add_child(node)

# A tower with steps, roof lights and glowing edges. The windows come from the shader.
func _house(k, own: RandomNumberGenerator, at: Vector3, wide: float, tall: float, tone: Color, light: Color) -> void:
	var deep := wide*own.randf_range(0.7,1.0)
	k.box(at+Vector3(0,tall*0.5,0),Vector3(wide,tall,deep),tone)
	var top := tall
	if tall>7.0:
		k.box(at+Vector3(0,tall+tall*0.11,0),Vector3(wide*0.68,tall*0.22,deep*0.68),tone.lightened(0.05))
		top = tall*1.22
	if own.randf()<0.45:
		# Glowing edges on every corner.
		for x in [-0.5,0.5]:
			for z in [-0.5,0.5]: k.box(at+Vector3(x*wide,tall*0.5,z*deep),Vector3(0.10,tall,0.10),light)
	if own.randf()<0.5: k.box(at+Vector3(0,tall+0.05,0),Vector3(wide*1.03,0.12,deep*1.03),light)
	if own.randf()<0.4:
		k.tube(at+Vector3(0,top,0),at+Vector3(0,top+2.4,0),0.06,0.03,tone.darkened(0.4),4)
		k.ball(at+Vector3(0,top+2.45,0),Vector3.ONE*0.22,Color(1.0,0.15,0.12,0.0),Vector3.ZERO,5,3)

# ---------------------------------------------------------------- flat pictures in the room
func _quad(origin: Vector3, x: Vector3, y: Vector3, tone: Color, kind: float, a: float, b: float, c: float) -> void:
	if used>=SPRITES or tone.a<=0.003:
		return
	# Smoke and light right in front of the eye would only cover the picture.
	if chase and kind>=2.0 and origin.distance_squared_to(eye.position)<9.0:
		return
	var i := used*20
	used += 1
	sheet[i] = x.x; sheet[i+1] = y.x; sheet[i+2] = 0.0; sheet[i+3] = origin.x
	sheet[i+4] = x.y; sheet[i+5] = y.y; sheet[i+6] = 1.0; sheet[i+7] = origin.y
	sheet[i+8] = x.z; sheet[i+9] = y.z; sheet[i+10] = 0.0; sheet[i+11] = origin.z
	sheet[i+12] = tone.r; sheet[i+13] = tone.g; sheet[i+14] = tone.b; sheet[i+15] = tone.a
	sheet[i+16] = kind; sheet[i+17] = a; sheet[i+18] = b; sheet[i+19] = c

# A circle on the ground: rim in rule units, fill 0..1, part of the circle 0..1.
func disc(at: Vector2, r: float, tone: Color, rim: float = 4.0, fill: float = 0.0, part: float = 1.0, height: float = 1.2) -> void:
	if r<=0.5:
		return
	_quad(at3(at,height)+Vector3(0,lift+used*0.00025,0),Vector3(r*U,0,0),Vector3(0,0,-r*U),tone,0.0,clampf(rim/r,0.0,1.0),fill,clampf(part,0.0,1.0))

func lane(from: Vector2, to: Vector2, width: float, tone: Color, soft: float = 0.0) -> void:
	var way := (to-from)*0.5*U
	if way.length()<0.001:
		return
	var across := way.normalized().orthogonal()*width*0.5*U
	_quad(at3((from+to)*0.5,1.4)+Vector3(0,lift+used*0.00025,0),Vector3(way.x,0,way.y),Vector3(across.x,0,across.y),tone,1.0,soft,0.0,0.4)

func glow(at: Vector3, r: float, tone: Color) -> void:
	_quad(at,side*r,up*r,tone,2.0,0.0,0.0,0.0)

# Part of a ring that may start anywhere.
func arc(at: Vector2, r: float, start: float, part: float, tone: Color, rim: float, height: float = 1.6) -> void:
	var x := Vector3(cos(start),0,sin(start))*r*U
	var y := Vector3(sin(start),0,-cos(start))*r*U
	_quad(at3(at,height)+Vector3(0,lift+used*0.00025,0),x,y,tone,0.0,clampf(rim/r,0.0,1.0),0.0,part)

# A small solid shape that faces you: 6 crystal, 7 cut stone, 8 star, 9 snowflake, 10 petal, 11 bat, 13 crown, 14 ball, 15 plate.
func shape(kind: int, at: Vector3, size: float, tone: Color, turn: float = 0.0, extra: float = 0.0) -> void:
	_quad(at,(side*cos(turn)+up*sin(turn))*size,(up*cos(turn)-side*sin(turn))*size,tone,float(kind),extra,0.0,0.0)

# A line through the room that always shows its broad side.
func ray(from: Vector3, to: Vector3, width: float, tone: Color, soft: float = 1.0, add: float = 0.9) -> void:
	var way := (to-from)*0.5
	var mid := (from+to)*0.5
	var across := way.cross(eye.global_position-mid).normalized()*width*0.5
	_quad(mid,way,across,tone,1.0,soft,0.25,add)

func beam(from: Vector3, to: Vector3, width: float, tone: Color, alpha: float) -> void:
	if not calm:
		ray(from,to,width*5.0,Color(tone,alpha*0.45))
	ray(from,to,width*1.7,Color(tone,alpha),0.6)
	ray(from,to,width*0.7,Color(1,1,1,alpha),0.3)
	glow(to,width*4.5,Color(tone,alpha*0.9))
	glow(from,width*3.0,Color(tone,alpha*0.7))

func bolt(from: Vector3, to: Vector3, width: float, tone: Color, alpha: float) -> void:
	var last := from
	var reach := from.distance_to(to)
	for i in range(1,6):
		var next := from.lerp(to,float(i)/5.0)
		if i<5: next += Vector3(dice.randf_range(-1,1),dice.randf_range(-0.6,1),dice.randf_range(-1,1))*minf(0.45,reach*0.12)
		ray(last,next,width*4.0,Color(tone,alpha*0.5))
		ray(last,next,width,Color(1,1,1,alpha),0.3)
		last = next
	glow(to,width*7.0,Color(tone,alpha))

# ---------------------------------------------------------------- sparks, fire, smoke, splinters
# kind 3 fire, 4 smoke, 5 spark, 2 glow
func _bit(kind: int, at: Vector3, speed: Vector3, life: float, size: float, tone: Color, grow: float = 0.0, fall: float = 0.0) -> void:
	if calm:
		return
	if bits.size()>=(MAX_BITS/2 if lite else MAX_BITS):
		bits.pop_front()
	bits.append([kind,at,speed,life,life,size,tone,grow,fall,dice.randf()])

func _any() -> Vector3:
	return Vector3(dice.randf_range(-1,1),dice.randf_range(-0.2,1),dice.randf_range(-1,1)).normalized()

# What floats in the air of a world, search lights over the town and the fire of the engines.
func _air(_delta: float) -> void:
	var region: int = clampi(run.map_index if "map_index" in run and not "region" in run else run.region,0,5)
	var trim := Color(Scenery.LOOKS[region][5])
	var mid := Vector3(area_shown.x*0.5,0,area_shown.y*0.5)
	if not calm:
		for i in range(4):
			var turn := float(i)*TAU/4.0+0.6
			var foot := mid+Vector3(cos(turn)*(area_shown.x*0.5+14.0),4.0,sin(turn)*(area_shown.y*0.5+14.0))
			var lean := Vector3(sin(clock*0.31+i*1.7)*0.55,1.0,cos(clock*0.23+i*2.1)*0.55).normalized()
			ray(foot,foot+lean*34.0,3.2,Color(trim.lightened(0.45),0.11),1.0,1.0)
		# Air traffic between the towers.
		for i in range(6):
			var far := fposmod(clock*(2.2+0.5*i)+i*23.0,130.0)-65.0
			var tall := 11.0+i*2.3
			var place := mid+(Vector3(far,tall,-area_shown.y*0.5-9.0-i*3.0) if i%2==0 else Vector3(-far,tall,area_shown.y*0.5+9.0+i*3.0))
			glow(place,0.55,Color(1.0,0.95,0.8,0.9))
			if fmod(clock+i*0.3,1.2)<0.2: glow(place+Vector3(0.7,0,0),0.75,Color(1.0,0.2,0.15,1.0))
	if calm or lite: return
	# Wrapped around the camera, so a few dozen are enough everywhere.
	var middle := eye.position-eye.global_basis.z*9.0
	for i in range(64):
		var seed := Vector3(fposmod(i*7.31,1.0),fposmod(i*3.77+0.2,1.0),fposmod(i*5.13+0.6,1.0))
		var drift := Vector3(0.35,0.7,0.1)
		if region==3: drift = Vector3(0.9,-1.5,0.4)
		elif region==2: drift = Vector3(1.3,-0.1,0.2)
		elif region==5: drift = Vector3(0.0,0.9,0.0)
		var spot := seed*Vector3(24,11,24)+drift*clock*(0.6+seed.x*0.8)
		spot.x += sin(clock*0.7+i)*0.4
		var place := Vector3(middle.x-12.0+fposmod(spot.x-middle.x,24.0),fposmod(spot.y,11.0),middle.z-12.0+fposmod(spot.z-middle.z,24.0))
		var twinkle := 0.55+0.45*sin(clock*3.0+i*1.9)
		match region:
			3: glow(place,0.05+0.05*seed.y,Color(1,1,1,0.85))
			4: glow(place,0.05+0.07*seed.y,Color(1.0,0.42+0.25*seed.x,0.10,twinkle))
			5: shape(12,place,0.05+0.05*seed.y,Color(trim if i%2==0 else Color("#2bf5ff"),twinkle*0.8))
			_: glow(place,0.04+0.05*seed.y,Color(trim.lightened(0.35),twinkle*0.55))

# Two jets on the back of the machine, longer while it runs, a long flame during the dash.
func _jets(view) -> void:
	var r: float = player.r*U
	var back: Node3D = player.made.top
	var tone: Color = view._blast_color()
	var push: float = (0.35+0.65*float(player.much))*(2.6 if run.dash_time>0 else 1.0)*(1.4 if run.overdrive_left>0.0 else 1.0)
	own_light.position = at3(run.pos)+Vector3(0,r*1.9,0)-Vector3(ahead.x,0,ahead.y)*r*1.2
	own_light.light_color = tone.lerp(Color("#8fdcff"),0.5) if run.overdrive_left>0.0 else tone
	own_light.light_energy = 0.0 if calm else 0.7+0.5*push
	for x in [-0.20,0.20]:
		var from := back.to_global(Vector3(x,0.31+1.12-back.position.y,-0.74))
		var way := (back.global_basis*Vector3(0,-0.45,-1.0)).normalized()
		var long := r*push*(0.85+0.15*sin(clock*47.0+x*9.0))
		ray(from,from+way*long,r*0.42,Color(tone,0.9),1.0,1.0)
		ray(from,from+way*long*0.6,r*0.18,Color(1.0,0.97,0.88,1.0),1.0,1.0)
		glow(from,r*0.55*(0.7+0.3*push),Color(tone,0.75))
	if run.dash_time>0 and not calm:
		# Speed: light streaks past the camera.
		for i in range(10):
			var turn := TAU*i/10.0+dice.randf()*0.5
			var out := (side*cos(turn)+up*sin(turn))*dice.randf_range(1.6,3.2)
			var from := eye.position-eye.global_basis.z*dice.randf_range(5.0,9.0)+out
			ray(from,from+eye.global_basis.z*2.4,0.05,Color(0.85,0.95,1.0,0.55),1.0,1.0)

func explode(at: Vector3, r: float, tone: Color, smoke: bool = true) -> void:
	if chase and not calm:
		# Close to the ground everything is bigger: a ring in the dust, a flare and embers that rain down.
		if at.y<2.5: _bit(16,at,Vector3.ZERO,0.45,r*0.5,tone.lightened(0.35),r*3.4)
		_bit(17,at,Vector3.ZERO,0.20,r*4.2,tone.lightened(0.55))
		for i in range(2 if lite else 7):
			var throw := _any()*dice.randf_range(3.0,7.0)*(0.7+r*0.25)
			throw.y = absf(throw.y)+3.0
			_bit(2,at,throw,dice.randf_range(0.7,1.3),0.10+r*0.05,tone.lightened(0.25),-0.05,11.0)
	_bit(2,at,Vector3.ZERO,0.22,r*2.4,tone.lightened(0.4))
	for i in range(clampi(int(5+r*3.0),6,14)):
		var way := _any()
		_bit(3,at+way*r*0.25,way*r*1.7,dice.randf_range(0.30,0.55),r*dice.randf_range(0.40,0.62),tone,r*0.6)
	for i in range(8):
		_bit(5,at,_any()*dice.randf_range(4,9)*(0.6+r*0.3),dice.randf_range(0.25,0.5),0.07+r*0.03,tone.lightened(0.5),0.0,9.0)
	if smoke:
		for i in range(4): _bit(4,at+_any()*r*0.4,Vector3(0,dice.randf_range(0.6,1.4),0),dice.randf_range(0.8,1.3),r*0.55,Color(0.16,0.15,0.17,0.26),r*0.7)
	if flash_light.light_energy<2.0*r:
		flash_light.position = at+Vector3(0,1.0,0)
		flash_light.light_color = tone
		flash_light.light_energy = minf(5.0,1.6+r*1.6)

# Every explosion look throws its own shapes: [shape, colours, how many, size, fall, speed].
const BURSTS := {"plasma":[5,["#8cebff","#ffffff"],9,1.0,0.0,1.6],"frost":[6,["#9fdcff","#dbf7ff"],8,1.0,5.0,1.0],
	"fireworks":[5,["#ff5a6e","#ffd24a","#5affa0","#5ab4ff","#d07aff"],16,1.0,5.0,1.7],"crystal":[6,["#8ff7e6","#cc80ff"],10,1.0,4.0,1.0],
	"emerald":[7,["#2ee08c"],7,0.85,6.0,0.9],"neon":[12,["#ff2bd6","#2bf5ff"],5,1.3,0.0,0.7],"void":[14,["#a86bff","#dcbcff"],10,0.55,0.0,-1.0],
	"royal":[8,["#ffe173","#fff3c0"],9,1.25,0.0,1.0],"magma":[14,["#ff5a14","#ffc23c"],10,0.65,10.0,1.1],"chrome":[15,["#d5e4f5","#aebfd2"],9,0.9,7.0,1.0],
	"solar":[5,["#ffdb59","#ff9a3a"],15,1.3,0.0,1.9],"winter":[9,["#c4ecff","#f2fcff"],9,1.15,2.0,0.8],"blossom":[10,["#ffa8d1","#ffdced"],12,0.8,1.6,0.8],
	"summer":[14,["#33dbdb","#ffc25c"],11,0.6,7.0,1.0],"halloween":[11,["#8a3fd8","#ff8c1a"],7,1.6,-3.0,1.0]}
var blast_look := "original"
var blast_tone := Color("#ff9a3a")

func burst(at: Vector3, r: float, much: float = 1.0) -> void:
	var how: Variant = BURSTS.get(blast_look)
	if how==null or calm:
		return
	var count := maxi(3,int(float(how[2])*much*(0.6 if lite else 1.0)))
	var size := clampf(r*0.20,0.13,0.55)*float(how[3])
	for i in range(count):
		var a := TAU*(float(i)+dice.randf()*0.6)/float(count)
		var way := Vector3(cos(a),dice.randf_range(0.35,1.0),sin(a))
		var speed := float(how[5])*(1.0+r*1.6)*dice.randf_range(1.6,2.4)
		var start := at+way*r*(0.35 if speed>0.0 else 1.9)
		var tone := Color(how[1][i%how[1].size()])
		if int(how[0])==5: _bit(5,start,way*speed*1.1,dice.randf_range(0.55,0.9),size*0.5,tone,0.0,float(how[4]))
		else: _bit(int(how[0]),start,way*speed,dice.randf_range(0.65,1.05),size*dice.randf_range(0.8,1.2),tone,0.0,float(how[4]))

func splinter(at: Vector3, r: float, count: int, colors: Array) -> void:
	if calm: count = mini(count,3)
	for i in range(count):
		if shards.size()>=CHUNKS: shards.pop_front()
		var way := _any()
		shards.append([at+way*r*0.4,way*dice.randf_range(2.0,5.0)*(0.7+r*0.35)+Vector3(0,2.6,0),_any(),dice.randf_range(4,14),clampf(r*dice.randf_range(0.10,0.26),0.05,0.4),colors[i%colors.size()],dice.randf_range(0.8,1.4),0.0])

func _tones(id: String) -> Array:
	if not tones.has(id):
		var found: Array = []
		for part in Models.get_model(id):
			var colors: PackedColorArray = part[1].surface_get_arrays(0)[Mesh.ARRAY_COLOR]
			for i in range(0,colors.size(),maxi(1,colors.size()/5)): found.append(Color(colors[i],1.0))
		tones[id] = found
	return tones[id]

func _destroy(entry: Dictionary) -> void:
	var node: Node3D = entry.made.root
	var a: Dictionary = entry.data
	var r := float(a.r)*U
	var at := at3(a.p,float(a.r)*0.8)
	var kind := int(a.kind)
	if kind==5:
		node.queue_free()
		for i in range(6): _bit(5,at,_any()*4.0,0.4,0.12,Color("#ffe27a"))
		return
	splinter(at,r,4 if kind==0 else 9 if kind==1 else 20,_tones(entry.made.id))
	burst(at,r,0.4 if kind==0 else 0.9 if kind==1 else 2.0)
	if kind==0:
		for i in range(3): _bit(4,at+_any()*r*0.5,Vector3(0,0.8,0)+_any()*0.6,0.6,r*0.8,Color(0.55,0.52,0.48,0.40),r)
	else:
		explode(at,r*(0.9 if kind==1 else 1.2),blast_tone if blast_look!="original" else Color("#ff8a2e"))
	if kind==2 and chase and not calm:
		# The end of a boss: pillar of light, flames all around and glowing pieces.
		for i in range(5): _bit(16,at3(a.p),Vector3.ZERO,0.6+0.22*i,r*(0.5+0.3*i),Color("#ffe0a0"),r*(3.0+2.0*i))
		for i in range(8 if lite else 26):
			var throw := _any()*dice.randf_range(6.0,13.0)
			throw.y = absf(throw.y)+4.0
			_bit(2,at,throw,dice.randf_range(1.0,1.9),r*0.22,Color("#ffb648"),-0.1,9.0)
		for i in range(10): _bit(3,at+_any()*r*0.8,_any()*r*1.2,dice.randf_range(0.6,1.2),r*0.9,Color("#ff8a2e"),r*0.8)
		_bit(18,at3(a.p),Vector3.ZERO,1.3,r*1.6,Color("#ffd890"))
	if kind==2:
		for i in range(7): later.append([0.12*float(i),at+_any()*r*1.4,r*0.8])
	if kind in [1,2] and not calm:
		# The machine breaks into its real parts.
		for mesh in entry.made.meshes:
			if wreck.size()>=MAX_WRECK: break
			var spot: Transform3D = mesh.global_transform
			mesh.get_parent().remove_child(mesh)
			things.add_child(mesh)
			mesh.global_transform = spot
			mesh.set_instance_shader_parameter("flash",0.0)
			mesh.set_instance_shader_parameter("tint",Color(0.45,0.42,0.42))
			var way := _any()
			wreck.append([mesh,way*dice.randf_range(2.0,4.5)+Vector3(0,3.6,0),_any(),dice.randf_range(2,7),1.5 if kind==1 else 2.6,spot.basis.get_scale().x])
	node.queue_free()

# What just happened in the rules (the same events the flat picture and the sounds use).
func event(e: Dictionary, blast: Color) -> void:
	if run==null or player.is_empty():
		return
	var at := at3(e.p,18.0)
	var r := float(e.r)*U
	var fx := String(e.get("fx",""))
	match int(e.kind):
		0:
			if fx in ["","arc","halo"]:
				aim_at = e.p
				aim_left = 0.5
				player.recoil = 1.0
			for i in range(2): _bit(5,at,_any()*5.0,0.22,0.07,Color("#ffe9a0"),0.0,6.0)
		2:
			if fx=="pulse" or fx=="orbital":
				for i in range(18):
					var way := Vector3(cos(TAU*i/18.0),0.05,sin(TAU*i/18.0))
					_bit(5,at+way*r*0.2,way*r*2.0,0.42,0.12,Color("#8ff4ff"))
			elif fx=="frost_blast":
				for i in range(9): _bit(5,at,_any()*6.0,0.5,0.14,Color("#c8f2ff"),0.0,8.0)
				splinter(at,r*0.6,6,[Color("#c8f2ff"),Color("#7fcdf5")])
			else:
				explode(at,r*0.62,Color("#ff6a1e") if fx=="magma_blast" else blast)
				if fx!="magma_blast": burst(at,r*0.62)
		3:
			for i in range(7): _bit(5,at3(run.pos,run.radius*1.3),_any()*5.5,0.32,0.09,Color("#ff7a4a"),0.0,8.0)
		5:
			if fx in ["","fusion","elite_defeated","second_wind"]:
				for i in range(12):
					var way := Vector3(cos(TAU*i/12.0),0,sin(TAU*i/12.0))
					_bit(5,at+way*r*0.4,way*0.8+Vector3(0,dice.randf_range(2.5,5.0),0),0.6,0.10,Color("#ffe27a"))
		6:
			later.append([0.0 if fx=="meteor" else 0.24,at,r*0.75])
		9:
			for i in range(24):
				var way := Vector3(cos(TAU*i/24.0),0.10,sin(TAU*i/24.0))
				_bit(3,at+way*r*0.35,way*r*1.5,0.5,0.55,Color("#ff9a3a"),0.4)

# ---------------------------------------------------------------- every picture
# Draws one picture and puts it into the field: sharp on phones with many pixels, never more than is needed there.
# Called with the smoothed time of a frame.
func ease_off(frame_time: float, delta: float) -> void:
	detail_wait -= delta
	if detail_wait<=0.0:
		detail_wait = 1.5
		if frame_time>0.021: detail = maxf(0.6,detail-0.1)

# Slow devices do without clouds, puddles, plates and scratches.
func _simple() -> void:
	Kit.set_gloss(1.0 if chase and not lite else 0.0)
	if chase and sky.sky!=null: sky.sky.sky_material.set_shader_parameter("simple",lite)
	if ground_look!=null: ground_look.set_shader_parameter("simple",lite)

func paint_field(view, delta: float) -> void:
	var field: Control = view.field
	var wanted: Vector2 = (frame.size if frame.has_area() else field.size)*view.get_viewport_transform().get_scale().x*(minf(detail,0.62) if lite else detail)
	wanted *= minf(1.0,1500.0/maxf(1.0,maxf(wanted.x,wanted.y)))
	var pixels := Vector2i(wanted.max(Vector2(2,2)))
	if size!=pixels:
		size = pixels
	if view.run.running: ease_off(view.frame_average,delta)
	show_run(view,delta)
	render_target_update_mode = SubViewport.UPDATE_ONCE
	look_once()
	if not frame.has_area():
		field.draw_texture_rect(get_texture(),Rect2(Vector2.ZERO,field.size),false)

func show_run(view, delta: float) -> void:
	run = view.run
	calm = view.reduced
	if view.fx_lite and not lite:
		lite = true
		_simple()
	blast_look = String(view.look_blast).trim_prefix("blast_")
	blast_tone = view._blast_color()
	var region := clampi(run.region,0,MOOD.size()-1)
	chase = view.chase_view
	var wanted := "%s %d %d %s %s %d %s" % [chase,run.get_instance_id(),run.region,run.map_size,run.stations.map(func(s): return s.p),run.vent_centers.size(),str(calm)]
	if wanted!=key:
		key = wanted
		_build(view.REGION_FLOORS)
	sun.shadow_enabled = not calm and not lite
	sky.glow_enabled = not calm and not lite
	sky.glow_intensity = 0.85 if chase else 0.55
	sky.glow_bloom = 0.08 if chase else 0.05
	# The materials are shared with the stage of the wardrobe and the menu.
	Kit.set_gloss(1.0 if chase and not lite else 0.0)
	delta = clampf(delta,0.0,0.05)
	clock += delta
	used = 0
	flash_light.light_energy = move_toward(flash_light.light_energy,0.0,delta*16.0)
	_camera(view,delta)
	_grounds(view,region)
	_player(view,delta)
	if chase and run.running: _jets(view)
	else: own_light.light_energy = 0.0
	_actors(view,delta)
	_shots(view)
	_visuals(view)
	if chase: _air(delta)
	_move_bits(delta)
	quads.buffer = sheet
	quads.visible_instance_count = used

# Low behind the machine. The way it looks (view.look_angle) also turns the stick, see world_eater_view.gd.
# Flight around the mech at the start of a run, turn towards a boss that falls, step back at an evolution.
# Only the picture moves: the stick keeps its direction the whole time.
const FLIGHT := 1.5
const FALL := 0.7
var flight := 0.0
var swing := 0.0

func _direct(view, delta: float) -> Vector2:
	if run.running and not view.arena_flown:
		flight = FLIGHT if run.elapsed<0.5 and not calm else 0.0
		view.arena_flown = true
	# Whoever wants to move at once gets the normal view sooner.
	flight = maxf(0.0,flight-delta*(3.0 if view.stick.length()>0.2 and flight<FLIGHT-0.25 else 1.0))
	var t := flight/FLIGHT
	var turn := t*t*(3.0-2.0*t)
	var goal := 0.0
	if view.boss_burst>0.0 and not calm:
		var way: Vector2 = Vector2(view.boss_burst_at)-run.pos
		if way.length()>20.0:
			goal = clampf(ahead.angle_to(way),-0.65,0.65)*minf(1.0,view.boss_burst*2.2)
			if view.outro_left>0.0:
				# The run is won: a slow turn around the explosion.
				goal = clampf(ahead.angle_to(way),-1.2,1.2)+(1.0-view.boss_burst)*0.9
	swing = lerpf(swing,goal,1.0-exp(-delta*6.0))
	return Vector2(turn*PI*0.95+swing,1.0+turn*0.9+(0.0 if calm else clampf(view.evo_wave,0.0,1.0)*0.30+clampf(view.boss_burst,0.0,1.0)*0.25))

func _camera_behind(view, delta: float) -> void:
	var r: float = run.radius*U
	bulk = lerpf(1.35,1.0,clampf((r-0.7)/1.3,0.0,1.0))
	eye.keep_aspect = Camera3D.KEEP_HEIGHT
	speed_kick = lerpf(speed_kick,0.0 if calm else 1.0 if run.dash_time>0 else 0.35 if run.overdrive_left>0.0 else 0.0,1.0-exp(-delta*(14.0 if run.dash_time>0 else 5.0)))
	eye.fov = (62.0 if size.y>size.x*1.6 else 58.0 if size.x<=size.y else 46.0)+6.0*speed_kick
	eye.near = 1.4
	ahead = Vector2.UP.rotated(view.look_angle)
	var target := at3(run.pos)
	focus = focus.lerp(target,1.0-exp(-delta*16.0)) if focus_set and delta>0.0 else target
	focus_set = true
	var shot := _direct(view,delta)
	ahead = ahead.rotated(shot.x)
	# High enough to see what comes from behind, low enough for the town on the horizon.
	# It moves away as the machine grows: a big mech must never hide the fight.
	var back := (3.2+r*7.4)*shot.y
	var tall := (3.0+r*7.2)*shot.y
	# Never far behind the wall: there the camera comes closer and rises.
	var edge: Vector2 = run.map_size*U
	var place := Vector2(focus.x,focus.z)-ahead*back
	var share := 1.0
	for axis in 2:
		var room: float = Vector2(focus.x,focus.z)[axis]+2.2 if ahead[axis]>0.0 else edge[axis]+2.2-Vector2(focus.x,focus.z)[axis]
		share = minf(share,room/maxf(0.01,absf(ahead[axis])*back))
	share = clampf(share,0.3,1.0)
	# Straight along the line of sight, so the mech stays in the middle.
	var held := Vector2(focus.x,focus.z)-ahead*back*share
	tall += place.distance_to(held)*0.55
	eye.position = Vector3(held.x,tall,held.y)
	# On a wide screen the buttons cover the bottom: look closer to the mech, so that it stands higher.
	var far := (1.0 if size.x<=size.y else 0.35)*share
	var goal := focus+Vector3(ahead.x,0,ahead.y)*(3.2+r*3.0)*far+Vector3(0,(r*1.5+0.4)*maxf(far,0.4),0)
	eye.look_at(goal)
	if not calm:
		if view.shake>0.0:
			eye.position += (eye.global_basis.x*sin(run.elapsed*79.0)+eye.global_basis.y*cos(run.elapsed*61.0))*view.shake*U*0.35
	side = eye.global_basis.x
	up = eye.global_basis.y
	sun.directional_shadow_max_distance = back+20.0
	sky.fog_depth_begin = back+16.0
	sky.fog_depth_end = back+90.0

# Can this place be seen? Only asked for the camera behind the mech, where half the arena is out of the picture.
func shows(at: Vector2, extent: float) -> bool:
	var way := at3(at,extent*0.6)-eye.position
	var depth := way.dot(-eye.global_basis.z)
	var r := (extent+30.0)*U
	if depth<-r or depth>62.0: return false
	var tall := tan(deg_to_rad(eye.fov*0.5))*maxf(depth,0.0)
	return absf(way.dot(side))<tall*float(size.x)/maxf(1.0,float(size.y))+r*1.6 and absf(way.dot(up))<tall+r*2.0

# How large a length of the rules looks at a place, in units of the field.
func measure(at: Vector2, length: float, field: Vector2) -> float:
	var depth := (at3(at,20.0)-eye.position).dot(-eye.global_basis.z)
	return length*U/maxf(0.5,depth)*(frame.size.y if frame.has_area() else field.y)*0.5/tan(deg_to_rad(eye.fov*0.5))

func _camera(view, delta: float) -> void:
	if chase:
		_camera_behind(view,delta)
		return
	bulk = 1.0
	eye.fov = LENS
	eye.near = 0.5
	eye.rotation_degrees = Vector3(-PITCH,0,0)
	var box: Vector2 = Vector2(size).max(Vector2.ONE)
	eye.keep_aspect = Camera3D.KEEP_WIDTH if box.x<=box.y else Camera3D.KEEP_HEIGHT
	span = view.field.size[view.field.size.min_axis_index()]/maxf(0.1,view.zoom)*0.86
	var back := span*0.5*U/tan(deg_to_rad(LENS*0.5))
	var half := Vector2(span*0.5*maxf(1.0,box.x/box.y),span*0.5*maxf(1.0,box.y/box.x)*0.8)
	var goal: Vector2 = run.pos
	for axis in 2:
		# The view may pass the wall a little: there is a world behind it.
		var keep: float = half[axis]-110.0
		goal[axis] = run.map_size[axis]*0.5 if keep*2.0>=run.map_size[axis] else clampf(goal[axis],keep,run.map_size[axis]-keep)
	var target := at3(goal,run.radius*0.9)
	focus = focus.lerp(target,1.0-exp(-delta*14.0)) if focus_set and delta>0.0 else target
	focus_set = true
	var tilt := deg_to_rad(PITCH)
	eye.position = focus+Vector3(0,sin(tilt),cos(tilt))*back
	if not calm and view.shake>0.0:
		eye.position += Vector3(sin(run.elapsed*79.0),cos(run.elapsed*61.0),0)*view.shake*U*0.8
	side = eye.global_basis.x
	up = eye.global_basis.y
	sun.directional_shadow_max_distance = back*1.9
	sky.fog_depth_begin = back*1.25
	sky.fog_depth_end = back*3.4

# Where a point of the rules is in the picture (in the units of the field).
func spot(at: Vector2, height: float, field: Vector2) -> Vector2:
	var place := at3(at,height)
	var whole := frame if frame.has_area() else Rect2(Vector2.ZERO,field)
	if chase and eye.is_position_behind(place):
		# Behind the camera: below the picture, on the side where it is.
		return whole.position+whole.size*Vector2(0.5+signf((place-eye.position).dot(side))*0.8,1.5)
	return whole.position+eye.unproject_position(place)/Vector2(size)*whole.size

# The part of the ground that can be seen.
func seen() -> Rect2:
	var found := Rect2()
	var first := true
	for corner in [Vector2.ZERO,Vector2(size.x,0),Vector2(0,size.y),Vector2(size)]:
		var from := eye.project_ray_origin(corner)
		var way := eye.project_ray_normal(corner)
		if way.y>-0.05: way = Vector3(way.x,-0.05,way.z)
		var hit := from+way*(-from.y/way.y)
		var p := Vector2(hit.x,hit.z)/U
		if first: found = Rect2(p,Vector2.ZERO)
		else: found = found.expand(p)
		first = false
	return found

func _grounds(view, region: int) -> void:
	for scar in view.scars:
		disc(scar.p,float(scar.r)*1.1,Color(0.02,0.02,0.03,0.34),0.0,1.0,1.0,0.7)
	var hot: bool = run.vent_clock>=3.0 and run.vent_shutdown<=0.0
	var warning: bool = run.vent_clock>=2.0 and run.vent_shutdown<=0.0
	var pulse := 0.5+0.5*sin(clock*9.0)
	for at in run.vent_centers:
		var tone := (Color("#b7ecff") if hot else Color("#75b5ff") if warning else Color("#425c8c")) if region==3 else (Color("#ff3fd0") if hot else Color("#ffce69") if warning else Color("#5b4f9a")) if region==5 else Color("#ff6a3a") if hot else Color("#ffce69") if warning else Color("#527fba")
		disc(at,Rules.VENT_RADIUS,tone,5.0,0.30 if hot else 0.12+0.12*pulse if warning else 0.08)
		if region==5:
			if hot or warning:
				var reach: float = Rules.VENT_RADIUS*0.79
				for i in range(5):
					var o := (float(i)-2.0)*reach*0.5
					for flip in [false,true]:
						var a := Vector2(o,-reach) if flip else Vector2(-reach,o)
						var b := Vector2(o,reach) if flip else Vector2(reach,o)
						ray(at3(at+a,20.0),at3(at+b,20.0),0.16 if hot else 0.05,Color(tone,0.9 if hot else 0.4+0.3*pulse))
		elif hot and view._in_view(at,90.0):
			for i in range(1 if lite else 2):
				var way := Vector2.from_angle(dice.randf()*TAU)*dice.randf()*Rules.VENT_RADIUS*0.6
				if region==4 or region==0: _bit(3,at3(at+way,6.0),Vector3(0,dice.randf_range(3,6),0),0.55,0.42,Color("#ff6a1e"),0.3)
				else: _bit(4,at3(at+way,6.0),Vector3(0,dice.randf_range(3,6),0),0.6,0.45,Color(0.85,0.97,1.0,0.5) if region==3 else Color(0.55,0.85,1.0,0.5),0.8)
	for at in run.repair_pads:
		disc(at,38.0,Color("#82ffc1"),3.0,0.10+0.06*pulse)
	var own: Color = view._station_color()
	for i in range(run.stations.size()):
		var station: Dictionary = run.stations[i]
		var ready: bool = run.elapsed>=6.0 and not bool(station.used)
		var tone := own if ready else Color("#72858b")
		disc(station.p,Rules.STATION_RADIUS,tone,4.0,0.10)
		if run.station_focus==i:
			disc(station.p,Rules.STATION_RADIUS+10.0,Color("#ff856d") if run.station_contested else own,8.0,0.0,float(station.progress)/Rules.STATION_HOLD)
		if ready:
			_pillar(station.p,16.0,170.0,Color(own,0.35))
		if i<station_nodes.size():
			_tint(station_nodes[i],Color.WHITE if ready else Color(0.55,0.6,0.65),0.0,1.0 if ready else 0.25)
	if run.defense:
		_defense()
	for unit in run.actors:
		if bool(unit.get("elite",false)) and float(unit.hp)>0.0 and float(unit.get("warning",0.0))>0.0:
			_elite(unit)
		if int(unit.kind)==1 and int(unit.art)==5 and float(unit.get("windup",0.0))>0.0:
			var left := float(unit.windup)/0.9
			disc(unit.aim,75.0,Color("#ff7a3a"),4.0,0.24)
			disc(unit.aim,75.0*(1.0-left),Color("#ffe6b0"),4.0)
			glow(at3(unit.aim,40.0+420.0*left),0.6,Color("#ff8a3a"))
	while rocks.size()<run.meteors.size():
		var rock := _put("scrap",Vector2.ZERO,26.0)
		_tint(rock,Color(0.6,0.35,0.25),0.25,1.0)
		rocks.append(rock.root)
	for i in range(rocks.size()):
		rocks[i].visible = i<run.meteors.size()
		if not rocks[i].visible: continue
		var meteor: Dictionary = run.meteors[i]
		var left := clampf(float(meteor.left)/1.1,0.0,1.0)
		disc(meteor.p,125.0,Color("#ff7a3a"),5.0,0.22)
		disc(meteor.p,125.0*(1.0-left),Color("#ffdc99"),4.0)
		var from := at3(meteor.p,30.0)+Vector3(-3.0,13.0,-4.0)*left
		rocks[i].position = from
		rocks[i].rotation = Vector3(clock*5.0,clock*3.0,0)
		_bit(3,from,Vector3(-1,3,-1),0.4,0.55,Color("#ff7a1e"),-0.2)
	if run.boss_warning>0:
		_boss_marks()

func _pillar(at: Vector2, width: float, height: float, tone: Color) -> void:
	var mid := at3(at,height*0.5)
	_quad(mid,Vector3(0,height*0.5*U,0),side*width*U,tone,1.0,1.0,1.0,1.0)

func _defense() -> void:
	var share: float = run.defense_core_hp/Rules.DEFENSE_CORE_HP
	var tone := Color("#5fd4ff") if run.defense_core_hp>35.0 else Color("#ff6f5e")
	disc(run.defense_core,Rules.DEFENSE_CORE_RADIUS+20.0,tone,8.0,0.12,share)
	while pad_nodes.size()<run.defense_pads.size():
		pad_nodes.append({"level":-1})
	for i in range(run.defense_pads.size()):
		var pad: Dictionary = run.defense_pads[i]
		var level := int(pad.level)
		var tesla := int(pad.get("type",0))==Rules.DEFENSE_TESLA
		var cost: int = run.defense_pad_cost(i)
		var rich: bool = level<Rules.DEFENSE_COSTS.size() and run.defense_parts>=cost
		var own := Color("#ffd24d") if rich else (Color("#8fb8ff") if tesla else Color("#62d28a")) if level>0 else Color("#7d8fa8")
		disc(pad.p,Rules.DEFENSE_PAD_RADIUS,own,5.0 if rich else 3.0,0.14)
		if level>0 and run.defense_focus==i:
			disc(pad.p,run.defense_turret_range(level),Color(own,0.4),3.0)
		if run.defense_focus==i and float(pad.progress)>0.0:
			disc(pad.p,Rules.DEFENSE_PAD_RADIUS+10.0,Color.WHITE,8.0,0.0,float(pad.progress)/Rules.DEFENSE_BUILD_TIME)
		var shown: Dictionary = pad_nodes[i]
		if int(shown.level)!=level or shown.get("tesla",false)!=tesla:
			if shown.has("made"): shown.made.root.queue_free()
			pad_nodes[i] = {"level":level,"tesla":tesla}
			if level>0:
				pad_nodes[i].made = _put("tesla" if tesla else "turret",pad.p,22.0+5.0*level,stage)
		elif level>0 and not tesla:
			var near := _nearest(pad.p,run.defense_turret_range(level))
			if near!=Vector2.INF:
				var turn: Vector2 = near-Vector2(pad.p)
				shown.made.root.rotation.y = lerp_angle(shown.made.root.rotation.y,atan2(turn.x,turn.y),0.15)

func _nearest(from: Vector2, reach: float) -> Vector2:
	var best := Vector2.INF
	for a in run.actors:
		if int(a.kind) in [1,2] and from.distance_to(a.p)<reach:
			reach = from.distance_to(a.p)
			best = a.p
	return best

func _elite(unit: Dictionary) -> void:
	var at: Vector2 = unit.p
	var aim: Vector2 = unit.aim
	match int(unit.art):
		0:
			var end := (at+(aim-at).normalized()*minf(300.0,at.distance_to(aim)+55.0)).clamp(Vector2(30,30),run.map_size-Vector2(30,30))
			lane(at,end,48.0,Color(1.0,0.42,0.24,0.42))
			lane(at,end,5.0,Color("#ffc586"))
		1:
			for i in range(5):
				lane(at,at+Vector2.from_angle((aim-at).angle()+float(i-2)*0.20)*360.0,7.0,Color(1.0,0.42,0.24,0.7))
		2:
			disc(at,120.0,Color("#ff8a4a"),5.0,0.22)
			disc(at,120.0*(1.0-float(unit.warning)/0.85),Color("#ffe3a2"),4.0)

func _boss_marks() -> void:
	var from: Vector2 = run.boss_origin
	var aim: Vector2 = run.boss_aim
	var done: float = 1.0-run.boss_warning/0.95
	var red := Color("#ff5a3a")
	var pale := Color("#ffd38b")
	glow(at3(from,60.0),1.4+done*1.4,Color("#ff8b69"))
	match int(run.boss_pattern):
		8:
			for at in run.magma_blast_sites():
				disc(at,72.0,red,5.0,0.26)
				disc(at,72.0*done,pale,4.0)
		7:
			for at in run.frost_blast_sites():
				disc(at,78.0,Color("#7fd4ff"),5.0,0.26)
				disc(at,78.0*done,Color("#ebf9ff"),4.0)
		3,4:
			for turn in ([0.0,PI*0.5] if run.boss_pattern==4 else [0.0]):
				var way := Vector2.from_angle(run.beam_angle+turn)*650.0
				lane(from-way,from+way,50.0,Color(0.8,0.3,1.0,0.34))
				lane(from-way,from+way,6.0,Color("#e8b3ff"))
		10:
			var end: Vector2 = run.boss_charge_end()
			lane(from,end,run.BOSS_CHARGE_WIDTH*2.0,Color(1.0,0.25,0.15,0.36))
			lane(from,from.lerp(end,done),9.0,pale)
			disc(end,run.BOSS_CHARGE_WIDTH,red,5.0)
		9:
			disc(from,120.0,Color("#c77dff"),6.0,0.14)
	if run.boss_pattern in [5,6]:
		# Only the ring is dangerous; the inner circle is safe.
		disc(from,270.0,red,180.0,0.0)
		disc(from,92.0,Color("#a9ffce"),6.0)
	if run.boss_pattern in [0,2]:
		var extent: float = 165.0 if run.boss_pattern==2 else 135.0
		disc(aim,extent,red,6.0,0.26)
		disc(aim,extent*done,pale,5.0)
	if run.boss_pattern in [1,2,6]:
		var count := 12 if run.boss_pattern in [2,6] else 8
		for i in range(count):
			var way := Vector2.from_angle((aim-from).angle()+float(i)*TAU/float(count))
			lane(from+way*56.0,from+way*420.0,6.0,Color(1.0,0.47,0.22,0.65))

func _tint(made: Dictionary, tone: Color, flash: float, power: float, fade: float = 0.0) -> void:
	var now := [tone,snappedf(flash,0.05),snappedf(power,0.05),snappedf(fade,0.05)]
	if made.get("look")==now:
		return
	made.look = now
	for mesh in made.meshes:
		if is_instance_valid(mesh):
			mesh.set_instance_shader_parameter("tint",tone)
			mesh.set_instance_shader_parameter("flash",now[1])
			mesh.set_instance_shader_parameter("power",now[2])
			mesh.set_instance_shader_parameter("fade",now[3])

# Walking: legs swing against each other, arms the other way, the body bounces.
func _walk(made: Dictionary, step: float, much: float, delta: float, raise: float = 0.0) -> void:
	var swing := sin(step)*0.62*much
	for leg in made.legs: leg[0].rotation.x = swing*leg[1]
	for arm in made.arms: arm[0].rotation.x = lerpf(-swing*arm[1]*0.6,-2.3,raise)
	for part in made.spins: part[0].rotation.y += part[1]*delta
	made.top.position.y = 0.12*sin(clock*2.6+step) if made.float else absf(cos(step))*0.07*much+0.02*sin(clock*2.2)

func _player(view, delta: float) -> void:
	var look := String(view.look_mech).trim_prefix("mech_")
	var id := "mech:%s:%d" % [look,clampi(run.form,0,3)]
	var kept := 0.0
	var kit := int(run.loadout) if run.running or view.result_card.visible else maxi(0,view.loadout_picker.selected)
	if kit>=view.Career.KIT_COUNT: kit = 0
	if player.is_empty() or player.made.id!=id or player.kit!=kit or player.shiny!=view.look_shiny:
		if not player.is_empty():
			kept = player.made.root.rotation.y
			player.made.root.queue_free()
			_bit(2,at3(run.pos,run.radius),Vector3.ZERO,0.4,run.radius*U*4.0,Color("#9dfff0"))
		var worn := _put(id,run.pos,run.radius)
		if kit>0:
			for part in Models.get_model("kit_%d" % kit):
				var gear := MeshInstance3D.new()
				gear.mesh = part[1]
				gear.position = part[2]
				gear.material_override = Kit.material(not calm)
				worn.top.add_child(gear)
				worn.meshes.append(gear)
				if String(part[0]).begins_with("spin"): worn.spins.append([gear,3.0])
		player = {"made":worn,"kit":kit,"shiny":view.look_shiny,"last":run.pos,"step":0.0,"much":0.0,"recoil":0.0,"r":run.radius,"face":kept}
	var made: Dictionary = player.made
	var root: Node3D = made.root
	var moved: Vector2 = run.pos-Vector2(player.last)
	player.last = run.pos
	player.r = lerpf(player.r,run.radius,1.0-exp(-delta*9.0))
	var r: float = player.r
	var walking := moved.length()>0.4 and delta>0.0
	if walking: player.face = atan2(moved.x,moved.y)
	player.much = move_toward(player.much,1.0 if walking else 0.0,delta*7.0)
	player.step += minf(moved.length()/maxf(8.0,r*0.42),0.8)
	root.position = at3(run.pos)
	root.scale = Vector3.ONE*r*U*bulk*(1.0+0.10*maxf(0.0,view.evo_wave))
	root.rotation.y = lerp_angle(root.rotation.y,player.face,1.0-exp(-delta*13.0)) if delta>0.0 else player.face
	aim_left = maxf(0.0,aim_left-delta)
	# The upper body follows the target, the legs follow the way.
	var turn := 0.0
	if aim_left>0.0:
		var way: Vector2 = aim_at-run.pos
		turn = wrapf(atan2(way.x,way.y)-root.rotation.y,-PI,PI)
	made.top.rotation.y = lerp_angle(made.top.rotation.y,turn,1.0-exp(-delta*16.0))
	made.top.rotation.x = 0.30 if run.dash_time>0 else 0.08*player.much
	_walk(made,player.step,player.much,delta)
	player.recoil = move_toward(player.recoil,0.0,delta*7.0)
	for gun in made.guns: gun[0].position = gun[1]-Vector3(0,0,0.22*player.recoil)
	var hurt: float = clampf(view.damage_flash,0.0,1.0)
	_tint(made,Color(1.0,1.0-0.5*hurt,1.0-0.5*hurt),hurt*0.35 if not calm else 0.0,1.0+0.35*float(run.overdrive_left>0.0))
	if view.look_shiny:
		# A band of light runs up the machine every few seconds, stars twinkle on it.
		var sweep := fmod(clock,2.6)/1.0
		var band := root.position.y+r*U*(-0.3+3.6*sweep) if sweep<1.0 and not calm else -99.0
		for mesh in made.meshes: mesh.set_instance_shader_parameter("shine",Vector2(band,r*U*0.24))
		for i in range(5):
			var beat := 0.8 if calm else maxf(0.0,sin(clock*2.6+float(i)*1.9))
			shape(8,at3(run.pos,r*(0.5+0.42*float(i)))+side*sin(float(i)*2.3+0.4)*r*U*0.85+eye.basis.z*r*U*0.9,r*U*0.34*beat,Color(1.0,1.0,0.88,beat))
	# Rings on the ground around you.
	disc(run.pos,r*1.18,ring_tone,3.0,0.12)
	if kit>0: disc(run.pos,r*1.38,view.KIT_COLORS[kit],4.0)
	if view.look_aura!="aura_original": _aura(view,r)
	if run.overdrive_left>0:
		disc(run.pos,r*1.75,Color("#edb2ff"),7.0,0.16,0.82)
		glow(at3(run.pos,r),r*U*2.4,Color(0.75,0.45,1.0,0.28))
		if delta>0.0: _bit(5,at3(run.pos+Vector2.from_angle(dice.randf()*TAU)*r,4.0),Vector3(0,5,0),0.4,0.10,Color("#e6a8ff"))
	if run.dash_time>0 and delta>0.0:
		var back := at3(run.pos-run.dash_dir*r*0.9,r)
		for i in range(2): _bit(3,back+_any()*0.2,-Vector3(run.dash_dir.x,0,run.dash_dir.y)*5.0,0.28,r*U*0.6,Color("#4fd4ff") if view.look_beam=="beam_original" else Look.beam(view.look_beam,run.elapsed),-0.4)
	elif walking and not lite and dice.randf()<0.22:
		_bit(4,at3(run.pos-moved.normalized()*r*0.7,3.0),Vector3(0,0.4,0),0.5,r*U*0.35,Color(0.65,0.6,0.52,0.28),0.5)
	if run.running: _skills(view,r)

func _aura(view, r: float) -> void:
	var tone: Color = Look.color(view.look_aura)
	var t := 0.0 if calm else clock
	var big := r*U
	disc(run.pos,r*1.55,Color(tone,0.55),2.0,0.14)
	# A point on the circle around the mech: angle, distance and height in body sizes.
	var spot := func(a: float, far: float, tall: float) -> Vector3: return at3(run.pos+Vector2.from_angle(a)*r*far,r*tall)
	match String(view.look_aura).trim_prefix("aura_"):
		"ember":
			for i in range(12):
				var rise := fmod(t*0.5+float(i)*0.37,1.0)
				glow(spot.call(float(i)*2.4+t*0.5,1.35-0.35*rise,0.1+2.6*rise),big*0.52*(1.0-rise)+0.05,Color(1.0,0.45+0.4*(1.0-rise),0.15,minf(1.0,1.6*(1.0-rise))))
		"ice":
			disc(run.pos,r*1.45,Color(tone,0.8),3.0)
			for i in range(6): shape(6,spot.call(t*0.7+float(i)*TAU/6.0,1.5,0.7+0.12*sin(t*2.0+i)),big*0.36,Color("#e2f8ff"))
		"storm":
			for i in range(3):
				var start := t*2.2+float(i)*TAU/3.0
				var last: Vector3 = spot.call(start,1.45,0.5)
				for k in range(1,5):
					var next: Vector3 = spot.call(start+float(k)*0.26,1.45+0.2*sin(float(k)*2.7+floorf(t*12.0)+i),0.5+0.45*sin(float(k)*3.1+floorf(t*14.0)+i))
					ray(last,next,big*0.24,Color(tone,0.6))
					ray(last,next,big*0.06,Color.WHITE,0.3)
					last = next
		"hero":
			for i in range(12):
				var a := t*0.35+float(i)*TAU/12.0
				ray(spot.call(a,0.9,0.05),spot.call(a,1.95 if i%2==0 else 1.6,0.05),big*0.24,Color(tone,0.55))
			_pillar(run.pos,r*1.25,r*2.6,Color(tone,0.20))
		"master":
			for i in range(8): shape(15,spot.call(t*0.8+float(i)*TAU/8.0,1.6,0.7),big*0.24,tone if i%2==0 else Color("#ffd45a"),0.0,sin(t*2.0+i)*1.6)
			for i in range(6): arc(run.pos,r*1.3,-t*1.2+float(i)*TAU/6.0,0.10,tone,3.0)
		"crystal":
			for i in range(8): shape(6,spot.call(t*0.55+float(i)*TAU/8.0,1.5+0.1*sin(t*2.2+i*PI),0.8+0.3*sin(t*1.7+i*1.3)),big*0.38,tone if i%2==0 else Color("#c77aff"))
		"emerald":
			disc(run.pos,r*1.5,Color("#ffd96b"),3.0)
			for i in range(6): shape(7,spot.call(t*0.6+float(i)*TAU/6.0,1.5,0.75),big*0.26,tone,sin(t+i)*0.3)
		"crown":
			disc(run.pos,r*1.5,tone,3.0)
			for i in range(5): shape(8,spot.call(-t*1.1+float(i)*TAU/5.0,1.5,0.8),big*0.40,Color("#ffe680"),0.0)
		"void":
			for i in range(3):
				for k in range(7): shape(14,spot.call(-t*1.5+float(i)*TAU/3.0-float(k)*0.20,1.62-0.05*k,0.7+0.12*k),big*(0.20-0.022*k),Color(tone.lightened(0.07*k),0.95-0.09*k))
		"neon":
			for i in range(2):
				var a := t*(0.9 if i==0 else -0.9)+float(i)*0.4
				_quad(at3(run.pos,3.0+18.0*i),Vector3(cos(a),0,sin(a))*big*1.35,Vector3(sin(a),0,-cos(a))*big*1.35,tone if i==0 else Color("#ff2bd6"),12.0,0.0,0.0,0.0)
		"magma":
			disc(run.pos,r*1.45,tone,7.0)
			disc(run.pos,r*1.42,Color("#ffdb66"),2.0)
			for i in range(7):
				var at: Vector3 = spot.call(t*0.4+float(i)*TAU/7.0,1.45,0.35+0.25*sin(t*2.0+i*2.0))
				glow(at,big*0.36,Color("#ff6a1e"))
				shape(14,at,big*0.19,Color("#5a2014"))
		"chrome":
			for i in range(3): arc(run.pos,r*1.6,t*0.7+float(i)*TAU/3.0,0.24,tone,r*0.18,r*0.4)
			arc(run.pos,r*1.6,-t*2.6,0.06,Color.WHITE,r*0.18,r*0.42)
			for i in range(3): shape(8,spot.call(t*0.7+float(i)*TAU/3.0,1.55,0.5),big*0.3*absf(sin(t*2.0+i)),Color.WHITE)
		"solar":
			for i in range(16):
				var a := t*0.25+float(i)*TAU/16.0
				ray(spot.call(a,1.1,0.05),spot.call(a,1.6+(0.32 if i%2==0 else 0.12)+0.12*sin(t*4.0+i*1.7),0.05),big*0.26,tone if i%2==0 else Color("#ffeb8c"))
			disc(run.pos,r*1.24,Color("#fff0a8"),4.0)
			for i in range(3): shape(8,spot.call(-t*0.9+float(i)*TAU/3.0,1.7,0.9),big*0.34,Color("#ffffdb"))
		"royal":
			disc(run.pos,r*1.45,Color("#5c9bff"),4.0)
			for i in range(6): shape(13,spot.call(t*0.5+float(i)*TAU/6.0,1.5,0.7),big*0.24,tone)
		"winter":
			for i in range(6): shape(9,spot.call(t*0.45+float(i)*TAU/6.0,1.5,0.8+0.2*sin(t+i)),big*0.32,tone,t*0.8)
			for i in range(8):
				var drop := fmod(t*0.3+float(i)*0.29,1.0)
				glow(spot.call(float(i)*2.1,1.2,2.6-2.6*drop),big*0.13,Color(1,1,1,sin(drop*PI)))
		"blossom":
			for i in range(10): shape(10,spot.call(t*0.6+float(i)*TAU/10.0,1.45+0.18*sin(t*1.6+i*2.4),0.6+0.5*sin(t*1.1+i*1.9)),big*(0.24 if i%2==0 else 0.17),tone if i%2==0 else Color("#ffe6f2"),t*1.3+i*1.9)
		"summer":
			for i in range(5):
				arc(run.pos,r*1.6,t*0.9+float(i)*TAU/5.0,0.14,tone,r*0.22)
				arc(run.pos,r*1.64,t*0.9+float(i)*TAU/5.0,0.14,Color("#f0fffa"),3.0,3.0)
				shape(14,spot.call(t*0.9+float(i)*TAU/5.0+0.9,1.55,0.25+0.4*absf(sin(t*2.4+i))),big*0.12,Color("#7ff0ee"))
			for i in range(4): shape(8,spot.call(float(i)*TAU/4.0+0.5,1.7,0.8),big*0.3*maxf(0.0,sin(t*2.4+i*1.6)),Color("#ffdb73"))
		"halloween":
			disc(run.pos,r*1.35,Color("#ff8c1a"),3.0)
			for i in range(5): shape(11,spot.call(t*1.1+float(i)*TAU/5.0,1.55,1.0+0.25*sin(t*3.0+i)),big*0.44,tone,0.0,0.4 if calm else sin(t*9.0+i*1.4))

func _skills(view, r: float) -> void:
	if run.orbit_blades:
		var cyclone: bool = run.has_fusion(Rules.FUSION_CYCLONE)
		if run.has_fusion(Rules.FUSION_HALO): disc(run.pos,run.radius+(180.0 if cyclone else 140.0),Color(0.35,0.84,1.0,0.6),4.0,0.0,1.0,14.0)
		var blades := 5 if cyclone else 3
		for i in range(blades):
			var a: float = run.elapsed*(6.0 if cyclone else 4.0)+float(i)*TAU/float(blades)
			var far: float = run.radius+(84.0 if cyclone else 44.0)
			var tip := at3(run.pos+Vector2.from_angle(a)*far,r*0.9)
			var tail := at3(run.pos+Vector2.from_angle(a-0.55)*far,r*0.9)
			ray(tail,tip,0.5,Color("#59e6ff"))
			glow(tip,0.55,Color("#b8faff"))
	if run.shield_left>0.0:
		var push: float = run.shield_left/Rules.SHIELD_TIME
		glow(at3(run.pos,r),r*U*3.4,Color(0.45,0.85,1.0,push))
		disc(run.pos,r*(1.75+0.6*(1.0-push)),Color(0.8,0.97,1.0,push),8.0)
	elif run.shield_ready():
		for i in range(3):
			var a: float = clock*1.3+TAU*float(i)/3.0
			glow(at3(run.pos+Vector2.from_angle(a)*r*1.7,r),0.28,Color("#9fe4ff"))
		disc(run.pos,r*1.7,Color(0.45,0.85,1.0,0.45),3.0)
	if run.skills[view.Skills.DRONE]>0:
		if drone==null: drone = _put("drone",run.pos,13.0).root
		drone.position = at3(run.drone_position(),r*2.0+6.0*sin(clock*3.0))
		drone.rotation.y = clock*1.4

func _name_of(a: Dictionary) -> String:
	var art := int(a.art)
	var region := clampi(run.region,0,5)
	match int(a.kind):
		0:
			if region==3 and art%3==0: return "ice"
			return PROPS[region][art%12]
		1: return ENEMIES[clampi(art,0,9)]
		2: return "overlord" if run.overlord else BOSSES[region]
		3: return HOUSES[region][art%HOUSES[region].size()]
		4: return "vault"
		5: return "core"
	return "truck"

func _actors(view, delta: float) -> void:
	# The rules keep their list in order: walk along both lists at the same time.
	var next: Array = []
	var old := 0
	for a in run.actors:
		var found := -1
		for j in range(old,actors.size()):
			if is_same(actors[j].data,a):
				found = j
				break
		if found>=0:
			for j in range(old,found): _gone(actors[j])
			next.append(actors[found])
			old = found+1
		else:
			next.append(_new_actor(a))
	for j in range(old,actors.size()): _gone(actors[j])
	actors = next
	for entry in actors:
		_actor(view,entry,delta)

func _gone(entry: Dictionary) -> void:
	if float(entry.data.hp)<=0.0 and not bool(entry.data.get("escaped",false)) and (run.running or run.won): _destroy(entry)
	else: entry.made.root.queue_free()

func _new_actor(a: Dictionary) -> Dictionary:
	var kind := int(a.kind)
	var turn := 0.0
	# Things stand turned a little, always the same way for the same place.
	if kind in [0,3]: turn = fposmod(a.p.x*0.37+a.p.y*0.71,1.4)-0.7
	var made := _put(_name_of(a),a.p,float(a.r),null,turn)
	return {"data":a,"made":made,"last":Vector2(a.p),"step":dice.randf()*TAU,"much":0.0,"face":turn,"hp":float(a.hp),"hit":0.0,"age":0.0 if run.elapsed>0.5 and kind!=0 else 1.0,"fade":0.0,"fall":FALL if kind==2 and chase and not calm and run.running else 0.0}

# A boss falls from the sky. The rules know it from the first moment, so the fall is short.
func _falling(view, entry: Dictionary, delta: float) -> float:
	if float(entry.get("fall",0.0))<=0.0: return 0.0
	entry.fall = maxf(0.0,entry.fall-delta)
	entry.age = 1.0
	var at: Vector2 = entry.data.p
	var r: float = view._boss_view_radius(float(entry.data.r))
	var left: float = entry.fall/FALL
	if left>0.0:
		disc(at,r*(1.8-0.8*left),Color(1.0,0.25,0.15,0.9*(1.0-left)+0.1),8.0,0.25)
		var top := at3(at,r)+Vector3(0,left*left*24.0,0)
		ray(top,top+Vector3(0,7.0,0),r*U*1.5,Color(1.0,0.55,0.2,0.6),1.0,1.0)
		return left*left*24.0
	view.shake = maxf(view.shake,20.0)
	var big := r*U
	explode(at3(at,8.0),big*1.1,Color("#ffb060"))
	for i in range(3): _bit(16,at3(at),Vector3.ZERO,0.45+0.18*i,big*(0.6+0.3*i),Color("#ffd9a0"),big*(2.2+1.5*i))
	for i in range(22):
		var turn := TAU*i/22.0
		_bit(4,at3(at)+Vector3(cos(turn),0.15,sin(turn))*big*0.7,Vector3(cos(turn)*7.0,0.9,sin(turn)*7.0),0.9,big*0.35,Color(0.42,0.38,0.36,0.42),big*0.6)
	return 0.0

func _actor(view, entry: Dictionary, delta: float) -> void:
	var a: Dictionary = entry.data
	var height := _falling(view,entry,delta)
	var root: Node3D = entry.made.root
	var kind := int(a.kind)
	var at: Vector2 = a.p
	var r: float = view._boss_view_radius(float(a.r)) if kind==2 else float(a.r)
	var visible_now: bool = view._in_view(at,r*2.0+60.0)
	root.visible = visible_now
	if float(a.hp)<float(entry.hp)-0.01: entry.hit = 1.0
	entry.hp = float(a.hp)
	if not visible_now:
		entry.last = at
		return
	entry.hit = move_toward(entry.hit,0.0,delta*7.0)
	entry.age = minf(1.0,entry.age+delta*3.5)
	var moved: Vector2 = at-Vector2(entry.last)
	entry.last = at
	var grown: float = entry.age
	var extent: float = r*U*(1.0+(bulk-1.0)*0.6 if kind in [1,2] else 1.0)*(1.0-pow(1.0-grown,3.0))*(1.0+0.10*entry.hit)
	root.position = at3(at)+Vector3(0,height,0)
	root.scale = Vector3.ONE*maxf(0.001,extent)
	var tone := Color.WHITE
	var power := 1.0
	var fade := 0.0
	if kind in [1,2,6]:
		var to_player: Vector2 = run.pos-at
		var walking := moved.length()>0.15
		if kind==2 or (kind==1 and not walking) or bool(a.get("elite",false)): entry.face = atan2(to_player.x,to_player.y)
		elif walking: entry.face = atan2(moved.x,moved.y)
		root.rotation.y = lerp_angle(root.rotation.y,entry.face,1.0-exp(-delta*9.0))
		entry.much = move_toward(entry.much,1.0 if walking else 0.0,delta*6.0)
		entry.step += minf(moved.length()/maxf(6.0,r*0.42),0.8)
		var raise := 0.0
		if kind==2 and run.boss_warning>0.0: raise = sin(clampf(1.0-run.boss_warning/0.95,0.0,1.0)*PI*0.5)
		elif float(a.get("warning",0.0))>0.0: raise = 0.6
		_walk(entry.made,entry.step,entry.much,delta,raise)
	if kind==1:
		var elite := bool(a.get("elite",false))
		if elite:
			var resting := float(a.get("recovery",0.0))>0.0
			tone = Color("#ffe9a0") if not resting else Color("#b5ffe0")
			disc(at,r*1.45,Color("#acffd4") if resting else Color("#ffe083"),5.0,0.14)
		elif int(a.art) in [3,4]:
			disc(at,r*1.35,Color("#82ffbd") if int(a.art)==3 else Color("#6edbff"),3.0)
		if int(a.art)==6: power = 0.8+0.8*absf(sin(clock*6.0))
	elif kind==2:
		if run.boss_phase==3: tone = Color("#ffc4ac")
		power = 1.0+0.6*absf(sin(clock*3.0))
		disc(at,r*1.3,Color("#a8ffd2") if run.boss_recover>0 else Color("#ff6a4a"),5.0,0.10)
	elif kind==4 or kind==5:
		_pillar(at,r*0.8,240.0 if kind==4 else 90.0,Color(1.0,0.82,0.35,0.55))
		disc(at,r*1.6,Color("#ffdc75"),4.0,0.12)
		root.rotation.y += delta*(0.0 if kind==4 else 2.4)
		if kind==5: root.position.y += (0.12+0.10*sin(clock*3.0+at.x))
	elif kind==0:
		# With the camera in the arena only what is close gets a ring, otherwise the ground is full of them.
		if run.radius>=float(a.r)*1.12 and (not chase or at.distance_to(run.pos)<run.radius+110.0): disc(at,r*1.22,Color(0.45,0.95,0.72,0.6),2.5)
	elif kind==3:
		# You must never vanish behind a house: it becomes see-through.
		var off: Vector2 = at-run.pos
		if chase: fade = 0.0
		elif off.y>0.0 and off.y<r*2.6+run.radius and absf(off.x)<r*1.1+run.radius: fade = 0.62
		var share := float(a.hp)/float(a.max_hp)
		tone = Color.WHITE.lerp(Color(0.55,0.5,0.5),clampf((0.65-share)*1.5,0.0,1.0))
		if share<0.35 and dice.randf()<0.10: _bit(4,at3(at,r*1.8),Vector3(0,1.4,0),1.1,r*U*0.4,Color(0.08,0.08,0.10,0.5),0.7)
	if chase and kind!=5 and r>22.0:
		# Whatever stands between the camera and the mech lets you look through.
		var from := Vector2(eye.position.x,eye.position.z)/U
		var line: Vector2 = run.pos-from
		var way := clampf((at-from).dot(line)/maxf(1.0,line.length_squared()),0.0,1.0)
		if way<0.97 and at.distance_to(from+line*way)<r*1.05+run.radius*0.5 and at.distance_to(run.pos)>run.radius: fade = 0.72
	entry.fade = move_toward(entry.fade,fade,maxf(delta*3.5,0.0))
	_tint(entry.made,tone,entry.hit*(0.07 if kind==3 else 0.22 if chase else 0.55) if not calm else 0.0,power,entry.fade)

func _shots(view) -> void:
	for shot in run.shots:
		if not view._in_view(shot.p,60.0): continue
		var tone := Color("#ff974f") if shot.get("boss",false) else Color("#ed85ff")
		var at := at3(shot.p,24.0)
		var way: Vector2 = Vector2(shot.v).normalized()
		ray(at-Vector3(way.x,0,way.y)*0.9,at,0.36,tone)
		glow(at,0.62,tone)
		glow(at,0.26,Color.WHITE)
		disc(shot.p,12.0,Color(tone,0.35),0.0,1.0)

func _visuals(view) -> void:
	var own: bool = view.look_beam!="beam_original"
	var paint: Color = Look.beam(view.look_beam,run.elapsed)
	var chest: float = run.radius*1.15
	for e in view.visuals:
		var alpha := clampf(float(e.life)/float(e.get("max_life",0.32)),0.0,1.0)
		var open := 1.0-alpha
		var p: Vector2 = e.p
		var from: Vector2 = e.get("from",p)
		var r := float(e.r)
		var fx := String(e.get("fx",""))
		match int(e.kind):
			0:
				var tone := Color("#ffd966") if fx=="arc" else Color("#ff8c40") if fx=="turret" else Color("#8cffb2") if fx=="drone" else paint if own else Color("#59e6ff")
				var start := at3(from,28.0)
				if from.distance_to(run.pos)<run.radius:
					# From the barrel, not from the middle of the machine.
					var way := (p-from).normalized()
					start = at3(run.pos+way*run.radius*1.1-way.orthogonal()*run.radius*0.5,chest)
				elif fx=="drone": start = at3(from,run.radius*2.0)
				elif fx=="turret": start = at3(from,40.0)
				beam(start,at3(p,18.0),0.16 if fx!="arc" else 0.20,tone,alpha)
			1:
				disc(p,r*(0.6+open*1.7),Color(1.0,0.78,0.38,alpha),3.0+7.0*alpha)
			2:
				var tone := Color("#ffbf48") if fx=="orbital" else Color("#ff8a3a") if fx=="magma_blast" else Color("#c8f2ff") if fx=="frost_blast" else Color("#7ff3ff") if fx=="pulse" else Color("#ffb060")
				disc(p,r*(0.35+0.75*open),Color(tone,alpha),4.0+14.0*alpha,0.18)
				if fx=="pulse": disc(p,r*(0.2+0.6*open),Color(1,1,1,alpha*0.7),6.0,0.0,1.0,run.radius)
			3:
				disc(p,r*(0.62+0.5*open),Color(1.0,0.25,0.15,alpha),4.0+8.0*alpha,0.25)
			4:
				if fx=="dash": ray(at3(from,20.0),at3(p,20.0),0.8,Color(paint if own else Color("#7fd9ff"),alpha*0.7))
				else:
					var tone := Color("#66ffa6") if fx=="repair_drone" else Color("#ffd959") if fx=="thunder" else Color("#a8a0ff")
					bolt(at3(from,360.0 if fx=="thunder" and from.distance_to(p)<1.0 else 26.0),at3(p,18.0),0.10,tone,alpha)
			5:
				disc(p,r*(0.45+0.65*open),Color(1.0,0.83,0.32,alpha),7.0,0.10)
			6:
				disc(p,r*(0.5+0.6*open),Color(1.0,0.65,0.3,alpha),6.0,0.12)
				if fx!="meteor" and open<0.40:
					var t := open/0.40
					var a := at3(from,run.radius*2.4).lerp(at3(p,8.0),t)+Vector3(0,sin(t*PI)*2.4,0)
					var b := at3(from,run.radius*2.4).lerp(at3(p,8.0),maxf(0.0,t-0.16))+Vector3(0,sin(maxf(0.0,t-0.16)*PI)*2.4,0)
					ray(b,a,0.5,Color("#ff9a3a"))
					glow(a,0.6,Color("#ffe9a0"))
			8:
				var big := from.distance_to(p)>400.0
				beam(at3(from,22.0),at3(p,22.0),0.55 if big else 0.22,Color("#b45cff"),alpha)
			9:
				disc(p,r*(0.35+0.70*open),Color(1.0,0.67,0.22,alpha),26.0,0.10)
	if view.boss_burst>0.0 and not calm:
		var t: float = 1.0-view.boss_burst
		for i in range(4):
			var k := clampf(t*1.25-float(i)*0.12,0.0,1.0)
			if k>0.0 and k<1.0: disc(view.boss_burst_at,40.0+k*(520.0+i*90.0),Color(["#fff2c2","#ffb347","#ff5a3c","#7fe8ff"][i],1.0-k),22.0*(1.0-k)+4.0,0.0,1.0,2.0+i*8.0)
		glow(at3(view.boss_burst_at,70.0),9.0*view.boss_burst,Color(1.0,0.8,0.5,view.boss_burst))
	if view.evo_wave>0.0 and not calm:
		disc(run.pos,run.radius+20.0+(1.0-view.evo_wave)*260.0,Color(0.55,1.0,0.9,view.evo_wave),16.0*view.evo_wave+3.0)
		_pillar(run.pos,run.radius*1.6,420.0,Color(0.6,1.0,0.9,view.evo_wave*0.8))

func _move_bits(delta: float) -> void:
	for i in range(later.size()-1,-1,-1):
		later[i][0] -= delta
		if later[i][0]<=0.0:
			explode(later[i][1],later[i][2],Color("#ff8a2e"))
			later.remove_at(i)
	for i in range(bits.size()-1,-1,-1):
		var b: Array = bits[i]
		b[3] -= delta
		if b[3]<=0.0:
			bits.remove_at(i)
			continue
		b[1] += b[2]*delta
		b[2].y -= b[8]*delta
		b[2] *= 1.0-minf(0.9,delta*2.2)
		var left: float = b[3]/b[4]
		var tone: Color = b[6]
		var size: float = maxf(0.02,b[5]+b[7]*(1.0-left))
		if b[1].y<0.04: b[1].y = 0.04
		match b[0]:
			2: glow(b[1],size,Color(tone,left))
			3: _quad(b[1],side*size,up*size,Color(tone.lerp(Color("#7a2a12"),1.0-left),minf(1.0,left*1.8)),3.0,1.0-left,b[9],0.0)
			4: _quad(b[1],side*size,up*size,Color(tone,tone.a*minf(1.0,left*1.6)),4.0,0.0,b[9],0.0)
			6,7,8,9,10,11,13,14,15:
				# Shapes tumble while they fly; bats beat their wings instead.
				var spin: float = 0.0 if b[0] in [11,13,14] else (b[9]-0.5)*9.0*(b[4]-b[3])+b[9]*TAU
				shape(b[0],b[1],size*minf(1.0,left*2.5),Color(tone,minf(1.0,left*3.0)),spin,sin(b[3]*24.0+b[9]*6.0) if b[0]==11 else sin(b[3]*9.0+b[9]*6.0)*1.6)
			18:
				ray(b[1],b[1]+Vector3(0,30.0,0),size*(0.35+0.65*left),Color(tone,left*0.9),1.0,1.0)
				ray(b[1],b[1]+Vector3(0,30.0,0),size*0.3*left,Color(1,1,0.95,left),1.0,1.0)
			16:
				disc(Vector2(b[1].x,b[1].z)/U,size/U,Color(tone,left*0.9),size/U*0.22*left+2.0,0.10*left)
			17:
				_quad(b[1],side*size*(0.6+0.4*left),up*size*0.10*left,Color(tone,left),2.0,0.0,0.0,0.0)
			12:
				var open: float = size*(1.0+3.2*(1.0-left))
				_quad(b[1],side.rotated(eye.basis.z,b[9]*TAU+left*2.0)*open,up.rotated(eye.basis.z,b[9]*TAU+left*2.0)*open,Color(tone,left),12.0,0.0,0.0,0.0)
			_:
				var way: Vector3 = b[2]*0.055
				if way.length()<0.12: way = way.normalized()*0.12 if way.length()>0.001 else up*0.12
				var across := way.cross(eye.global_position-b[1]).normalized()*size
				_quad(b[1],way,across,Color(tone,left),5.0,0.0,0.0,0.0)
	var n := 0
	for i in range(shards.size()-1,-1,-1):
		var s: Array = shards[i]
		s[6] -= delta
		if s[6]<=0.0:
			shards.remove_at(i)
			continue
		s[1].y -= 13.0*delta
		s[0] += s[1]*delta
		if s[0].y<s[4]*0.5:
			s[0].y = s[4]*0.5
			s[1] = Vector3(s[1].x*0.6,absf(s[1].y)*0.35,s[1].z*0.6)
			s[3] *= 0.5
		s[7] += s[3]*delta
		var extent: float = s[4]*minf(1.0,s[6]*3.0)
		var b := Basis(s[2],s[7]).scaled(Vector3(extent,extent*0.6,extent*1.2))
		var k := n*16
		var tone: Color = s[5]
		chunk_sheet[k] = b.x.x; chunk_sheet[k+1] = b.y.x; chunk_sheet[k+2] = b.z.x; chunk_sheet[k+3] = s[0].x
		chunk_sheet[k+4] = b.x.y; chunk_sheet[k+5] = b.y.y; chunk_sheet[k+6] = b.z.y; chunk_sheet[k+7] = s[0].y
		chunk_sheet[k+8] = b.x.z; chunk_sheet[k+9] = b.y.z; chunk_sheet[k+10] = b.z.z; chunk_sheet[k+11] = s[0].z
		chunk_sheet[k+12] = tone.r; chunk_sheet[k+13] = tone.g; chunk_sheet[k+14] = tone.b; chunk_sheet[k+15] = 1.0
		n += 1
	chunks.buffer = chunk_sheet
	chunks.visible_instance_count = n
	for i in range(wreck.size()-1,-1,-1):
		var w: Array = wreck[i]
		var mesh: MeshInstance3D = w[0]
		w[4] -= delta
		if w[4]<=0.0:
			mesh.queue_free()
			wreck.remove_at(i)
			continue
		w[1].y -= 13.0*delta
		mesh.position += w[1]*delta
		mesh.rotate(w[2],w[3]*delta)
		if mesh.position.y<0.12:
			mesh.position.y = 0.12
			w[1] = Vector3(w[1].x*0.5,absf(w[1].y)*0.3,w[1].z*0.5)
			w[3] *= 0.4
		if w[4]<0.4: mesh.scale = Vector3.ONE*maxf(0.001,w[5]*w[4]/0.4)
