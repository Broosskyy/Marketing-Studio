extends Control
var snapshot: Dictionary={}
func _ready() -> void:
	mouse_filter=Control.MOUSE_FILTER_IGNORE
	custom_minimum_size=Vector2(0,220)
func update_state(value: Dictionary) -> void:
	snapshot=value
	queue_redraw()
func _draw() -> void:
	draw_rect(Rect2(Vector2.ZERO,size),Color("#142b39"))
	var scale_factor:=minf(size.x/960.0,size.y/600.0)
	var offset: Vector2=(size-Vector2(960,600)*scale_factor)*0.5
	for x in range(0,961,80):
		draw_line(offset+Vector2(x,0)*scale_factor,offset+Vector2(x,600)*scale_factor,Color("#284959"),1)
	for y in range(0,601,60):
		draw_line(offset+Vector2(0,y)*scale_factor,offset+Vector2(960,y)*scale_factor,Color("#284959"),1)
	for enemy in snapshot.get("enemies",[]):
		var at:=offset+Vector2(float(enemy.x),float(enemy.y))*scale_factor
		draw_circle(at,10,Color("#e98d65"))
		draw_circle(at,5,Color("#713f49"))
	for player in snapshot.get("players",[]):
		if int(player.hp)<=0:
			continue
		var at:=offset+Vector2(float(player.x),float(player.y))*scale_factor
		var own: bool=player.id==snapshot.get("you")
		var tint:=Color("#83e7c2") if own else Color("#81baff") if snapshot.get("mode")=="coop" else Color("#ffb470")
		draw_circle(at,12,tint)
		draw_arc(at,16,0,TAU,24,tint,2)
		draw_rect(Rect2(at+Vector2(-16,-23),Vector2(32,5)),Color("#28313c"))
		draw_rect(Rect2(at+Vector2(-16,-23),Vector2(32*float(player.hp)/100,5)),tint)
		draw_string(ThemeDB.fallback_font,at+Vector2(-18,27),str(player.name),HORIZONTAL_ALIGNMENT_LEFT,-1,12,Color.WHITE)
