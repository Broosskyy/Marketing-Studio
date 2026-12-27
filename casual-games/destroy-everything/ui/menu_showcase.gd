extends Control
# Animated key-art strip at the top of the main menu: your mech lasers a boss.
# Drawn in the engine from existing sprites (no text in graphics). Bosses rotate every few
# seconds, only bosses the player has already unlocked are shown. Static when effects are off.

const AtlasSkin = preload("res://ui/world_eater_skin.gd")
const Look = preload("res://ui/cosmetic_art.gd")
const BOSSES := ["colossus","sentinel","leviathan","frost_warden","magma_titan"]
const BOSS_GLOW := [Color("#ff7a3c"),Color("#5fd3ff"),Color("#4fb3a8"),Color("#9fe3ff"),Color("#ff5a2a"),Color("#ff3df0")]
const SWAP := 4.0

var animated := true
var boss_count := 1
var player_tex: Texture2D
var boss_tex: Array[Texture2D] = []
var t := 0.0
var beam_look := "beam_original"
var aura_look := "aura_original"
var sparkle := false
var mech_look := "mech_original"
var blast_look := "blast_original"

func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	custom_minimum_size.y = 240
	player_tex = AtlasSkin.art("player_mk3")
	for name in BOSSES:
		boss_tex.append(AtlasSkin.art(name))
	# Neon City's boss is a bundled vector drawing, not an atlas sprite.
	boss_tex.append(load("res://art/arena_v070/glitch_tyrant.svg"))
	visibility_changed.connect(func(): set_process(animated and is_visible_in_tree()))

func setup(effects_on: bool, bosses_open: int) -> void:
	animated = effects_on
	boss_count = clampi(bosses_open,1,BOSSES.size()+1)
	set_process(animated and is_visible_in_tree())
	queue_redraw()

func set_looks(mech: String, beam: String, aura: String, shiny: bool) -> void:
	mech_look = mech
	player_tex = Look.mech(mech,"player_mk3")
	beam_look = beam
	aura_look = aura
	sparkle = shiny
	queue_redraw()

func current_boss() -> int:
	return int(t/_hold())%boss_count if animated else 0

# A world in 3D stays longer: setting up the next one costs a moment.
func _hold() -> float:
	return SWAP*4.0 if room!=null else SWAP

# The same preview in 3D, where the player switched it on.
const Showroom = preload("res://ui/showroom_3d.gd")
var room: Showroom
var room_delta := 0.0

func _in_3d() -> bool:
	if Showroom.allowed and room==null:
		room = Showroom.new()
		add_child(room)
		room.picture_empty.connect(func() -> void:
			Showroom.refused = true
			Showroom.allowed = false
			queue_redraw())
	elif not Showroom.allowed and room!=null:
		room.queue_free()
		room = null
	return room!=null

func _process(delta: float) -> void:
	t += delta
	room_delta += delta
	# Behind an open window nobody looks at the fight: do not draw 3D twice.
	if room!=null and not get_viewport().get_embedded_subwindows().is_empty():
		return
	queue_redraw()

func _draw() -> void:
	var w := size.x
	var h := size.y
	if w<=0 or h<=0:
		return
	if _in_3d():
		room.wear(mech_look,blast_look,beam_look,aura_look,sparkle)
		room.paint(self,room_delta,animated,current_boss())
		room_delta = 0.0
		if animated and boss_count>1:
			# Dark for a moment while the next world is set up.
			var part := fmod(t,_hold())
			var dark := 1.0-clampf(minf(part/0.35,(_hold()-part)/0.35),0.0,1.0)
			draw_rect(Rect2(0,0,w,h),Color(0.03,0.05,0.09,dark))
		draw_rect(Rect2(0,0,w,h),Color(0.9,0.72,0.41,0.55),false,2)
		return
	# Arena backdrop: dark floor with perspective lines and a warm horizon.
	draw_rect(Rect2(0,0,w,h),Color("#0d1626"))
	draw_rect(Rect2(0,h*0.55,w,h*0.45),Color("#162236"))
	for i in range(7):
		var x := w*(float(i)/6.0)
		draw_line(Vector2(w*0.5+(x-w*0.5)*0.35,h*0.55),Vector2(x,h),Color(0.45,0.6,0.8,0.10),2)
	for i in range(3):
		var y := h*0.55+h*0.45*pow(float(i+1)/4.0,1.6)
		draw_line(Vector2(0,y),Vector2(w,y),Color(0.45,0.6,0.8,0.08),2)
	var boss := current_boss()
	var swap_fade := 1.0
	if animated:
		var phase := fmod(t,SWAP)
		swap_fade = clampf(minf(phase/0.35,(SWAP-phase)/0.35),0.0,1.0) if boss_count>1 else 1.0
	var bob := sin(t*2.2)*4.0 if animated else 0.0
	var boss_at := Vector2(w*0.73,h*0.50+bob*0.6)
	var player_at := Vector2(w*0.24,h*0.62-bob)
	var glow: Color = BOSS_GLOW[boss]
	for k in range(4):
		draw_circle(boss_at,h*(0.48-0.08*float(k)),Color(glow,0.06*swap_fade))
	for k in range(3):
		draw_circle(player_at,h*(0.30-0.07*float(k)),Color(0.43,0.9,1.0,0.07))
	# Laser from the mech into the boss, flickering, with an impact flare.
	var flicker := (0.75+0.25*sin(t*37.0)) if animated else 0.9
	var from := player_at+Vector2(h*0.16,-h*0.06)
	var to := boss_at+Vector2(-h*0.10,h*0.02)
	var laser := Look.beam(beam_look,t)
	draw_line(from,to,Color(laser,0.25*flicker),14)
	draw_line(from,to,Color(laser,0.75*flicker),6)
	draw_line(from,to,Color(1,1,1,0.95*flicker),2)
	draw_circle(to,10.0+4.0*flicker,Color(1.0,0.9,0.6,0.55*flicker))
	draw_circle(to,5.0,Color(1,1,1,0.95))
	if animated:
		for i in range(6):
			var a := float(i)*TAU/6.0+t*3.0
			var r := 12.0+fmod(t*60.0+float(i)*9.0,26.0)
			draw_circle(to+Vector2.from_angle(a)*r,2.0,Color(1.0,0.8,0.4,1.0-r/38.0))
	var boss_sprite: Texture2D = boss_tex[boss]
	if boss_sprite!=null:
		var bs := h*1.0
		draw_texture_rect(boss_sprite,Rect2(boss_at-Vector2(bs,bs)*0.5,Vector2(bs,bs)),false,Color(1,1,1,swap_fade))
	if player_tex!=null:
		var ps := h*0.62
		Look.draw_aura(self,aura_look,player_at,ps*0.34,t,not animated)
		draw_texture_rect(player_tex,Rect2(player_at-Vector2(ps,ps)*0.5,Vector2(ps,ps)),false)
		if sparkle:
			Look.draw_shiny(self,player_tex,player_at,ps,t,not animated)
	# Soft vignette edges so the strip blends into the panel.
	draw_rect(Rect2(0,0,w,h),Color(0.9,0.72,0.41,0.55),false,2)
