extends RefCounted
# Phones: the camera cutout, rounded corners and the gesture bar take a part of the screen.
# Buttons and texts stay inside the rest; only backgrounds reach the edge.

# Nodes in this group are backgrounds and dimmers that cover the whole screen.
const BEHIND := "behind_cutout"
# Tests and pictures: margins in window pixels (left, top, right, bottom) instead of the real ones.
static var forced := Vector4.ZERO

# Margins in canvas units: left, top, right, bottom.
static func margin(window: Window) -> Vector4:
	if window==null or window.size.x<=0 or window.size.y<=0:
		return Vector4.ZERO
	var pixels := forced
	if pixels==Vector4.ZERO and OS.has_feature("mobile"):
		pixels = from_rects(DisplayServer.get_display_safe_area(),window.size)
	if pixels==Vector4.ZERO:
		return pixels
	return (pixels*(window.get_visible_rect().size.x/float(window.size.x))).ceil()

# A report that makes no sense must never hide the game, so each side is limited.
static func from_rects(safe: Rect2i, full: Vector2i) -> Vector4:
	if safe.size.x<=0 or safe.size.y<=0:
		return Vector4.ZERO
	var most := Vector2(full)*0.12
	return Vector4(clampf(safe.position.x,0,most.x),clampf(safe.position.y,0,most.y),
		clampf(full.x-safe.end.x,0,most.x),clampf(full.y-safe.end.y,0,most.y))

static func stretch(control: Control, space: Vector4) -> void:
	control.offset_left = -space.x
	control.offset_top = -space.y
	control.offset_right = space.z
	control.offset_bottom = space.w
