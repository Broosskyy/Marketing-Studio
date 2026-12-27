extends Control
# Live preview in the wardrobe: the mech wears the chosen look, shoots a crate and blows it up.
# Shows a different mech every few rounds, because every skin fits all of them.
const Look = preload("res://ui/cosmetic_art.gd")
const AtlasSkin = preload("res://ui/world_eater_skin.gd")
const MECHS := ["player_mk3","kit_scout","player_mk1","kit_bulwark","player_mk4","kit_phantom","kit_demolisher"]
const ROUND := 1.7
var mech := "mech_original"
var blast := "blast_original"
var beam := "beam_original"
var aura := "aura_original"
var shiny := false
var animated := true
var clock := 0.0

func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	clip_contents = true
	visibility_changed.connect(func() -> void: set_process(animated and is_visible_in_tree()))

func show_look(mech_id: String, blast_id: String, beam_id: String, aura_id: String, sparkle: bool, effects_on: bool) -> void:
	mech = mech_id
	blast = blast_id
	beam = beam_id
	aura = aura_id
	shiny = sparkle
	animated = effects_on
	set_process(animated and is_visible_in_tree())
	queue_redraw()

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

func _gui_input(event: InputEvent) -> void:
	if room!=null and event is InputEventMouseMotion and event.button_mask&MOUSE_BUTTON_MASK_LEFT:
		room.turn(event.relative.x)
		queue_redraw()
	elif room!=null and event is InputEventScreenDrag:
		room.turn(event.relative.x)
		queue_redraw()

func _process(delta: float) -> void:
	clock += delta
	room_delta += delta
	queue_redraw()

func _picture(tex: Texture2D, at: Vector2, extent: float, tint: Color = Color.WHITE) -> void:
	if tex==null:
		return
	var area := Vector2(tex.get_size())
	area *= extent/maxf(area.x,area.y)
	draw_texture_rect(tex,Rect2(at-area*0.5,area),false,tint)

func _draw() -> void:
	var w := size.x
	var h := size.y
	if w<60.0 or h<60.0:
		return
	mouse_filter = Control.MOUSE_FILTER_PASS if Showroom.allowed else Control.MOUSE_FILTER_IGNORE
	if _in_3d():
		room.wear(mech,blast,beam,aura,shiny)
		room.paint(self,room_delta,animated)
		room_delta = 0.0
		draw_rect(Rect2(Vector2.ZERO,size),Color("#3a5578"),false,3)
		return
	var tone := Look.beam(beam,clock)
	draw_style_box(AtlasSkin.card(Color("#0f1a2c"),Color("#3a5578"),18),Rect2(Vector2.ZERO,size))
	for i in range(9):
		var x := w*float(i)/8.0
		draw_line(Vector2(w*0.5+(x-w*0.5)*0.4,h*0.62),Vector2(x,h-3),Color(0.5,0.65,0.85,0.10),2)
	draw_line(Vector2(3,h*0.62),Vector2(w-3,h*0.62),Color(0.5,0.65,0.85,0.16),2)
	var step := int(clock/ROUND) if animated else 0
	var phase := fmod(clock,ROUND) if animated else 0.42
	var stand := Vector2(w*0.27,h*0.52)
	var target := Vector2(w*0.78,h*0.55)
	var tall := minf(h*0.90,w*0.46)
	draw_circle(stand+Vector2(0,h*0.02),tall*0.50,Color(tone,0.07))
	draw_circle(stand+Vector2(0,h*0.02),tall*0.38,Color(tone,0.07))
	var kick := -5.0*clampf(1.0-absf(phase-0.42)/0.12,0.0,1.0)
	var key: String = MECHS[int(step/3)%MECHS.size()]
	var place := stand+Vector2(kick,sin(clock*2.4)*3.0 if animated else 0.0)
	var tex := Look.mech(mech,key)
	Look.draw_aura(self,aura,place,tall*0.34,clock,not animated)
	_picture(tex,place,tall)
	if shiny:
		Look.draw_shiny(self,tex,place,tall,clock,not animated)
	var crate := h*0.36
	if phase<0.46:
		_picture(AtlasSkin.art("explosive" if step%2==0 else "crate"),target,crate*clampf(phase/0.18,0.2,1.0))
	if phase>=0.32 and phase<0.60:
		var from := stand+Vector2(tall*0.34,tall*0.03)
		var glow := clampf(1.0-absf(phase-0.44)/0.16,0.0,1.0)
		draw_line(from,target,Color(tone,0.22*glow),30)
		draw_line(from,target,Color(tone,0.85*glow),12,true)
		draw_line(from,target,Color(1,1,1,glow),4,true)
		draw_circle(from,11,Color(tone,0.7*glow))
	if phase>=0.42:
		var age := clampf((phase-0.42)/0.95,0.0,1.0) if animated else 0.25
		var own := Look.blast(blast)
		if own.is_empty():
			_picture(AtlasSkin.art("blast_%02d" % mini(11,int(age*12.0))),target,h*0.95)
		else:
			_picture(own.frames[mini(11,int(age*12.0))],target,h*0.95)
			if age<0.6:
				Look.draw_shards(self,blast,target,h*0.36,age/0.6)
