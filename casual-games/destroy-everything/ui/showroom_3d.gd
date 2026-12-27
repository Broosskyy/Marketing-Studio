extends "res://ui/arena_3d.gd"
# Your mech on a stage in 3D: in the wardrobe it turns, walks and shoots with the chosen look, in the menu
# it fights a boss. Picture only, it reads nothing but the look and has no rules of its own.
const FLOOR := preload("res://art/arena_v060/reactor_floor.svg")
const WORLD_FLOORS := [preload("res://art/arena_v060/scrapyard_floor.svg"),preload("res://art/arena_v060/reactor_floor.svg"),preload("res://art/arena_v060/harbor_floor.svg"),preload("res://art/arena_v060/frost_floor.svg"),preload("res://art/arena_v062/magma_floor.svg"),preload("res://art/arena_v070/neon_floor.svg")]
const HALL := Vector2(960,960)
const MIDDLE := Vector2(480,480)
const ROUND := 2.2
const CRATES := ["crate","explosive","barrel","hazard"]
# Switched with the 3D setting; the flat pictures stay where 3D is off or refused by the device.
static var allowed := false
static var refused := false

static func allow(on: bool) -> void:
	allowed = on and not refused

# What the drawing of the machine asks of a run and of the view.
class Wearer extends RefCounted:
	var region := 1
	var form := 2
	var loadout := 0
	var pos := Vector2(480,480)
	var radius := 52.0
	var running := true
	var won := false
	var dash_time := 0.0
	var dash_dir := Vector2.UP
	var overdrive_left := 0.0
	var elapsed := 1.0
	var map_size := Vector2(960,960)
	const Career := preload("res://core/eater_career.gd")
	const KIT_COLORS: Array = []
	var look_mech := "mech_original"
	var look_shiny := false
	var look_aura := "aura_original"
	var look_beam := "beam_original"
	var look_blast := "blast_original"
	var damage_flash := 0.0
	var evo_wave := 0.0
	func _blast_color() -> Color:
		var how: Variant = BURSTS.get(look_blast.trim_prefix("blast_"))
		return Color(how[1][0]) if how!=null else Color("#ff9a3a")

var wearer := Wearer.new()
var lamp := SpotLight3D.new()

func _ready() -> void:
	super()
	# A lamp from the front: dark paint has to be seen as well.
	lamp.light_color = Color("#fff4e0")
	lamp.light_energy = 5.0
	lamp.spot_range = 16.0
	lamp.spot_angle = 24.0
	add_child(lamp)
var turned := 0.6
var turn_speed := 0.55
var round_at := 0.0
var rounds := 0
var goal := {}
var boss := -1
var boss_made := {}
var fired := false

func _skills(_view, _r: float) -> void:
	pass

func wear(mech: String, blast: String, beam: String, aura: String, shiny: bool) -> void:
	wearer.look_mech = mech
	wearer.look_blast = blast
	wearer.look_beam = beam
	wearer.look_aura = aura
	wearer.look_shiny = shiny

# A finger turns the machine; afterwards it goes on turning by itself.
func turn(way: float) -> void:
	turned = wrapf(turned+way*0.012,-PI,PI)

# foe: -1 shows the machine alone with a target, 0 to 5 the boss of a world.
func paint(canvas: Control, delta: float, animated: bool, foe: int = -1) -> void:
	act(canvas,delta,animated,foe)
	render_target_update_mode = SubViewport.UPDATE_ONCE
	look_once()
	canvas.draw_texture_rect(get_texture(),Rect2(Vector2.ZERO,canvas.size),false)

func act(canvas: Control, delta: float, animated: bool, foe: int) -> void:
	run = wearer
	calm = not animated
	chase = true
	lite = true
	blast_look = wearer.look_blast.trim_prefix("blast_")
	blast_tone = wearer._blast_color()
	delta = clampf(delta,0.0,0.05)
	var pixels := Vector2i((canvas.size*canvas.get_viewport_transform().get_scale().x*0.9).max(Vector2(8,8)))
	if size!=pixels: size = pixels
	var world := 1 if foe<0 else foe
	var wanted := "%d %s %s" % [world,calm,foe<0]
	if key!=wanted:
		key = wanted
		wearer.region = world
		_clear()
		goal = {}
		boss_made = {}
		var paint_kit = _land(WORLD_FLOORS,world,HALL)
		# The stage the machine stands on.
		if foe<0: paint_kit.tube(Vector3(12,0,12),Vector3(12,0.10,12),2.35,2.25,Color("#22304a"),28)
		_static(paint_kit,false,false)
		var solid := Kit.new()
		_border(solid,world,HALL*U)
		_static(solid,false,true)
	boss = foe
	Kit.set_gloss(1.0)
	sky.glow_enabled = not calm
	sun.shadow_enabled = not calm
	sun.directional_shadow_max_distance = 26.0
	sky.fog_depth_begin = 20.0
	sky.fog_depth_end = 80.0
	clock += delta
	wearer.elapsed += delta
	used = 0
	flash_light.light_energy = move_toward(flash_light.light_energy,0.0,delta*16.0)
	_look(foe)
	if foe<0: _practice(delta)
	else: _duel(delta,foe)
	_player(wearer,delta)
	_jets(wearer)
	_move_bits(delta)
	quads.buffer = sheet
	quads.visible_instance_count = used

func _look(foe: int) -> void:
	var wide := float(size.x)/maxf(1.0,float(size.y))
	eye.keep_aspect = Camera3D.KEEP_HEIGHT
	eye.near = 0.5
	eye.fov = 34.0
	var sway := 0.0 if calm else sin(clock*0.35)*0.7
	if foe<0:
		# Room for the target on the right, where the picture is wide enough.
		var shift := clampf((wide-1.0)*1.35,0.0,2.4)
		eye.position = Vector3(12.0+shift*0.8+sway,2.7,18.6)
		eye.look_at(Vector3(12.0+shift,1.75,12))
	else:
		eye.position = Vector3(13.6+sway,2.4,22.2)
		eye.look_at(Vector3(13.6,2.45,12))
	var stand := at3(wearer.pos,60.0)
	lamp.position = stand+Vector3(-3.0,4.5,7.5)
	lamp.look_at(stand)
	side = eye.global_basis.x
	up = eye.global_basis.y
	ahead = Vector2(0,-1)

func _shoot(at: Vector2, height: float, share: float) -> void:
	aim_at = at
	aim_left = 0.2
	var guns: Array = player.made.guns
	if guns.is_empty(): return
	var from: Vector3 = guns[0][0].to_global(Vector3(0.02,-0.46,1.25))
	var tone := Look.beam(wearer.look_beam,clock)
	var to := at3(at,height)
	ray(from,to,0.75,Color(tone,0.5*share))
	ray(from,to,0.28,Color(tone,share),0.4)
	ray(from,to,0.09,Color(1,1,1,share),0.3)
	glow(from,0.55*share,tone)
	glow(to,0.8*share,tone)
	player.recoil = share

# Turns, and every round a crate falls and is blown up in the chosen way.
func _practice(delta: float) -> void:
	var before := round_at
	if not calm:
		turned = wrapf(turned+turn_speed*delta,-PI,PI)
		round_at += delta
	if round_at>=ROUND:
		round_at = 0.0
		before = 0.0
		rounds += 1
		fired = false
		if rounds%4==0: wearer.form = [2,3,1,0][(rounds/4)%4]
	if not player.is_empty(): player.face = turned
	var place := MIDDLE+Vector2(clampf(float(size.x)/maxf(1.0,float(size.y))-1.0,0.0,1.8)*108.0,0)
	if place.x<MIDDLE.x+80.0: return
	if goal.is_empty() and not fired:
		goal = _put(CRATES[rounds%CRATES.size()],place,26.0)
	if not goal.is_empty():
		var drop := clampf(1.0-round_at/0.35,0.0,1.0) if not calm else 0.0
		goal.root.position = at3(place)+Vector3(0,drop*drop*6.0,0)
		goal.root.rotation.y = 0.5
	if player.is_empty() or calm: return
	if round_at>0.7 and round_at<1.05: _shoot(place,24.0,1.0-absf(round_at-0.88)/0.18)
	if before<0.95 and round_at>=0.95 and not goal.is_empty():
		fired = true
		var at := at3(place,22.0)
		splinter(at,0.8,10,_tones(goal.id))
		explode(at,1.0,blast_tone)
		burst(at,1.0,1.4)
		goal.root.queue_free()
		goal = {}

func _duel(delta: float, foe: int) -> void:
	wearer.pos = MIDDLE+Vector2(-72,0)
	wearer.form = 3
	var place := MIDDLE+Vector2(210,-40)
	if boss_made.is_empty(): boss_made = _put(BOSSES[foe],place,66.0,null,-1.0)
	if not player.is_empty(): player.face = 0.9
	_walk(boss_made,0.0,0.0,delta,0.0 if calm else 0.3+0.3*sin(clock*1.3))
	boss_made.root.rotation.y = -0.75+(0.0 if calm else 0.12*sin(clock*0.8))
	if player.is_empty(): return
	var beat := fmod(clock,1.3)
	if calm or beat<0.65:
		var hit := place+Vector2(-30,30)
		_shoot(hit,70.0,0.9 if calm else 0.75+0.25*sin(clock*37.0))
		if not calm and dice.randf()<0.35: _bit(5,at3(hit,70.0),_any()*5.0,0.4,0.07,Color("#ffd98a"),0.0,8.0)
	elif not calm and beat-delta<0.65:
		explode(at3(place+Vector2(-20,30),dice.randf_range(40,110)),0.8,blast_tone)
		burst(at3(place,80.0),0.9,0.8)
