# The 3D arena with a film camera, only for recording (tools/reels/film.gd). The fight, the models and the
# effects are those of the game; only the camera is not the one the player has.
extends "res://ui/arena_3d.gd"
var shot := {}          # cam, and pairs "from:to" for a (angle), d (distance), h (height), k (aim height), fov
var part := 0.0         # 0..1, how far the shot has come
var tick := 0.0
var jolt := 0.0
var subject := Vector3.ZERO
var rival := Vector3.ZERO
var rival_r := 2.0
var line := Vector2.UP
var known := false
var key_light := DirectionalLight3D.new()
var picture := Vector2i(900,1600)

func _ready() -> void:
	super()
	key_light.light_specular = 0.6
	add_child(key_light)

func _pair(name: String, base: float) -> float:
	if not shot.has(name): return base
	var p: PackedStringArray = String(shot[name]).split(":")
	return float(p[0]) if p.size()<2 else lerpf(float(p[0]),float(p[1]),smoothstep(0.0,1.0,part))

func paint_field(view, delta: float) -> void:
	if size!=picture: size = picture
	msaa_3d = Viewport.MSAA_4X
	show_run(view,delta)
	render_target_update_mode = SubViewport.UPDATE_ONCE

# Machines are never see-through in a film; scenery right in front of the lens is left out instead.
func _actor(view, entry: Dictionary, delta: float) -> void:
	super(view,entry,delta)
	if entry.fade<=0.0: return
	entry.fade = 0.0
	_tint(entry.made,Color.WHITE,0.0,1.0,0.0)
	if int(entry.data.kind)!=2: entry.made.root.visible = false

func shows(_at: Vector2, _extent: float) -> bool: return true

func event(e: Dictionary, blast: Color) -> void:
	super(e,blast)
	if e.has("p"): jolt = minf(1.0,jolt+clampf(float(e.get("r",20.0))/260.0,0.0,0.5)*clampf(1.4-at3(e.p).distance_to(eye.position)/22.0,0.0,1.0))

func _camera(view, delta: float) -> void:
	super(view,delta)
	tick += delta
	var r: float = 1.0 if float(shot.get("abs","0"))>0.0 else maxf(0.9,grown*bulk)   # abs=1: the camera does not step back when the mech grows
	var boss: Variant = null
	for a in run.actors:
		if int(a.kind)==2 and float(a.hp)>0.0: boss = a
	var ease := 1.0-exp(-delta*7.0) if known else 1.0
	subject = subject.lerp(at3(run.pos),ease)
	if boss!=null:
		rival = rival.lerp(at3(boss.p),ease) if rival!=Vector3.ZERO else at3(boss.p)
		rival_r = view._boss_view_radius(float(boss.r))*U*(1.0+(bulk-1.0)*0.6)
	elif rival==Vector3.ZERO: rival = subject+Vector3(ahead.x,0,ahead.y)*8.0
	var toward := Vector2(rival.x-subject.x,rival.z-subject.z)
	line = line.lerp(toward.normalized(),1.0-exp(-delta*3.0)) if known else toward.normalized()
	known = true
	var a := deg_to_rad(_pair("a",30.0))
	var d := _pair("d",4.0)
	var h := _pair("h",0.8)
	var k := _pair("k",1.2)
	var from := Vector3.ZERO
	var look := Vector3.ZERO
	match String(shot.get("cam","orbit")):
		"orbit":    # round the mech, the angle in the world
			from = subject+Vector3(sin(a),0,cos(a))*d*r+Vector3.UP*h*r
			look = subject+Vector3.UP*k*r
		"over":     # past the mech up to the boss
			var way := Vector3(line.x,0,line.y).rotated(Vector3.UP,a)
			from = subject-way*d*r+Vector3.UP*h*r
			look = subject.lerp(rival,_pair("m",0.6))+Vector3.UP*k*rival_r
		"boss":     # in front of the boss, looking up at it
			var way := -Vector3(line.x,0,line.y).rotated(Vector3.UP,a)
			from = rival+way*d*rival_r+Vector3.UP*h*rival_r
			look = rival+Vector3.UP*k*rival_r
		"duel":     # from the side, both in the picture
			var mid := subject.lerp(rival,_pair("m",0.5))
			var way := Vector3(line.x,0,line.y).rotated(Vector3.UP,PI*0.5+a)
			from = mid+way*(d*r+subject.distance_to(rival)*0.75)+Vector3.UP*h*r
			look = mid+Vector3.UP*k*r
	jolt = move_toward(jolt,0.0,delta*2.2)
	var shake := jolt*jolt*0.35
	look += Vector3(sin(tick*41.0),sin(tick*53.0+1.0),sin(tick*47.0+2.0))*shake+Vector3(sin(tick*1.1),sin(tick*1.7),cos(tick*1.3))*0.05*r
	# Not outside of the wall around the arena.
	var edge: Vector2 = run.map_size*U
	from.x = clampf(from.x,-1.0,edge.x+1.0)
	from.z = clampf(from.z,-1.0,edge.y+1.0)
	from.y = maxf(from.y,0.35)
	eye.near = 0.3
	eye.far = 220.0
	eye.fov = _pair("fov",50.0)
	eye.position = from
	eye.look_at(look)
	key_light.light_energy = _pair("light",0.9)
	key_light.global_basis = eye.global_basis*Basis.from_euler(Vector3(-0.35,-0.6,0))
	side = eye.global_basis.x
	up = eye.global_basis.y
	sun.directional_shadow_max_distance = 46.0
	sky.fog_depth_begin = 26.0
	sky.fog_depth_end = 120.0
	positional_shadow_atlas_size = 0
