extends Control
# Charge display drawn over an ability button: the part that is still charging is shaded from the
# top, a thin bar along the bottom fills up, and a short flash marks the moment it becomes ready.
# Purely visual; the button keeps its text, icon and input.

var ratio := 1.0
var accent := Color.WHITE
var flash := 0.0
var active := false
var reduced := false

func _init(color: Color = Color.WHITE) -> void:
	accent = color
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	set_process(false)

# ratio 0..1 (1 = ready). active marks a running effect (overdrive burning), drawn as a draining bar.
func set_charge(value: float, is_active: bool = false) -> void:
	value = clampf(value, 0.0, 1.0)
	if value >= 1.0 and ratio < 1.0 and not is_active and not reduced:
		flash = 1.0
		set_process(true)
	if not is_equal_approx(value, ratio) or is_active != active:
		ratio = value
		active = is_active
		queue_redraw()

func _process(delta: float) -> void:
	flash = maxf(0.0, flash - delta * 3.0)
	if flash <= 0.0:
		set_process(false)
	queue_redraw()

func _draw() -> void:
	var area := size
	if area.x <= 0.0 or area.y <= 0.0:
		return
	var inset := 5.0
	var inner := Rect2(Vector2(inset, inset), area - Vector2(inset, inset) * 2.0)
	if ratio < 1.0 and not active:
		draw_rect(Rect2(inner.position, Vector2(inner.size.x, inner.size.y * (1.0 - ratio))), Color(0.02, 0.04, 0.08, 0.38))
	var bar := Rect2(Vector2(inner.position.x + 6.0, inner.end.y - 7.0), Vector2(inner.size.x - 12.0, 5.0))
	draw_rect(bar, Color(0, 0, 0, 0.35))
	draw_rect(Rect2(bar.position, Vector2(bar.size.x * ratio, bar.size.y)), Color.WHITE if ratio >= 1.0 and not active else accent)
	if flash > 0.0:
		draw_rect(inner, Color(1, 1, 1, 0.45 * flash))
		draw_rect(inner.grow(2.0 * flash), Color(accent, flash), false, 3.0)
