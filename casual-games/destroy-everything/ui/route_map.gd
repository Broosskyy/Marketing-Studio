extends Control
# Route of a multi-arena run, drawn from bottom (start) to top (final boss): what is done, where you
# are, what you can pick next. Replaces the old letter grid ("S K / E E S"), which nobody could read.
const AtlasSkin = preload("res://ui/world_eater_skin.gd")
const ICONS := {"fight":"scout","elite":"shield_guard","rest":"repair","forge":"icon_blueprint","treasure":"chest_rare","boss":"icon_boss_emblem"}
const COLORS := {"fight":"#3d9bff","elite":"#ff5d62","rest":"#3fd174","forge":"#ffb52e","treasure":"#9b6dff","boss":"#ff8a3c"}

var rows: Array = []
var names: Dictionary = {}
var row := 0
var col := 0
var options: Array[int] = []

func _init() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	# No minimum height: on small phones the choices and the bank button need the room, not the map.
	size_flags_vertical = Control.SIZE_EXPAND_FILL
	resized.connect(queue_redraw)

# map: rows of nodes with a "kind"; at: current row/column; next: reachable columns of the next row.
func show_route(map: Array, at: Vector2i, next: Array[int], kind_names: Dictionary) -> void:
	rows = map
	row = at.x
	col = at.y
	options = next
	names = kind_names
	show()
	queue_redraw()

func _straight() -> bool:
	return rows.all(func(nodes: Array) -> bool: return nodes.size()==1)

# Same reach rule as the game (core/world_eater.gd adventure_options).
static func linked(from: int, from_count: int, to: int, to_count: int) -> bool:
	if from_count<=1 or to_count<=1:
		return true
	return absf(float(to)-float(from)*float(to_count-1)/float(from_count-1))<=1.01

func node_position(r: int, c: int) -> Vector2:
	var step := size.y/float(maxi(1,rows.size()))
	var count := (rows[r] as Array).size()
	var spread := minf(size.x/float(count),190.0)
	return Vector2(size.x*0.5+(float(c)-float(count-1)*0.5)*spread,size.y-step*(float(r)+0.5))

func _draw() -> void:
	if rows.is_empty() or size.y<110.0:
		return
	if _straight():
		_draw_line_of_bosses()
		return
	var step := size.y/float(rows.size())
	var radius := clampf(step*0.28,16.0,40.0)
	draw_style_box(AtlasSkin.card(Color("#101a2d"),Color("#2a3a5c"),18),Rect2(Vector2.ZERO,size))
	for r in range(rows.size()-1):
		for a in range((rows[r] as Array).size()):
			for b in range((rows[r+1] as Array).size()):
				if not linked(a,(rows[r] as Array).size(),b,(rows[r+1] as Array).size()):
					continue
				var open: bool = r==row and a==col and b in options
				draw_line(node_position(r,a),node_position(r+1,b),Color("#ffd36b") if open else Color("#33486b"),6.0 if open else 3.0,true)
	var font := get_theme_default_font()
	for r in range(rows.size()):
		for c in range((rows[r] as Array).size()):
			var kind := String(rows[r][c].kind)
			var at := node_position(r,c)
			var here := r==row and c==col
			var next: bool = r==row+1 and c in options
			var live := here or next or r>row+1
			var color := Color(String(COLORS.get(kind,"#3d9bff")))
			var disc := radius*(1.12 if here or next else 0.9)
			draw_circle(at,disc+4.0,Color("#ffd36b") if here or next else Color("#0b1424"))
			draw_circle(at,disc,color.darkened(0.35) if live else Color("#26344d"))
			var art := AtlasSkin.art(String(ICONS.get(kind,"scout")))
			if art!=null:
				var extent := Vector2(art.get_size())
				extent *= disc*1.5/maxf(extent.x,extent.y)
				draw_texture_rect(art,Rect2(at-extent*0.5,extent),false,Color(1,1,1,1.0 if live else 0.3))
			if here:
				draw_arc(at,disc+9.0,0,TAU,40,Color(1,1,1,0.75),3.0,true)
			if (next or (r>row and kind=="boss")) and names.has(kind) and step>=74.0:
				var caption := String(names[kind])
				var line := at+Vector2(-80,disc+19.0)
				draw_string_outline(font,line,caption,HORIZONTAL_ALIGNMENT_CENTER,160,17,6,Color("#0b1424"))
				draw_string(font,line,caption,HORIZONTAL_ALIGNMENT_CENTER,160,17,Color("#ffe9b0"))

# Expedition, dungeon, boss hunt: no choice of way, so the space shows who waits next, big, and
# the row of all bosses below it.
func _draw_line_of_bosses() -> void:
	draw_style_box(AtlasSkin.card(Color("#101a2d"),Color("#2a3a5c"),18),Rect2(Vector2.ZERO,size))
	var font := get_theme_default_font()
	var step := (size.x-24.0)/float(rows.size())
	var radius := clampf(minf(step*0.34,size.y*0.14),14.0,40.0)
	var base := size.y-radius-20.0
	var next := mini(row+1,rows.size()-1)
	var stage := base-radius-24.0
	var hero_art: Texture2D = rows[next][0].get("art")
	if hero_art!=null and stage>=90.0:
		var room := stage-30.0
		var extent := Vector2(hero_art.get_size())
		extent *= room/maxf(extent.x,extent.y)
		var middle := Vector2(size.x*0.5,34.0+room*0.5)
		draw_circle(middle,room*0.46,Color("#ff8a3c",0.10))
		draw_circle(middle,room*0.34,Color("#ff8a3c",0.10))
		draw_texture_rect(hero_art,Rect2(middle-extent*0.5,extent),false)
		draw_string_outline(font,Vector2(0,26),String(names.get("next","")),HORIZONTAL_ALIGNMENT_CENTER,size.x,20,6,Color("#0b1424"))
		draw_string(font,Vector2(0,26),String(names.get("next","")),HORIZONTAL_ALIGNMENT_CENTER,size.x,20,Color("#ffd36b"))
	for r in range(rows.size()):
		var at := Vector2(12.0+step*(float(r)+0.5),base)
		if r<rows.size()-1:
			draw_line(at,at+Vector2(step,0),Color("#3fa56d") if r<row else Color("#ffd36b") if r==row else Color("#33486b"),5.0,true)
	for r in range(rows.size()):
		var at := Vector2(12.0+step*(float(r)+0.5),base)
		var done := r<=row
		draw_circle(at,radius+4.0,Color("#6ed18d") if done else Color("#ffd36b") if r==next else Color("#0b1424"))
		draw_circle(at,radius,Color("#1f5a3c") if done else Color("#2b3a55"))
		var art: Texture2D = rows[r][0].get("art")
		if art!=null:
			var extent := Vector2(art.get_size())
			extent *= radius*1.6/maxf(extent.x,extent.y)
			draw_texture_rect(art,Rect2(at-extent*0.5,extent),false,Color(1,1,1,0.35 if done else 1.0))
		if done:
			draw_polyline(PackedVector2Array([at+Vector2(-0.4,0.0)*radius,at+Vector2(-0.1,0.32)*radius,at+Vector2(0.45,-0.35)*radius]),Color.WHITE,6.0,true)
