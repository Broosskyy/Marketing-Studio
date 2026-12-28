extends Node
# Browser only. Godot tells the game when an Android app goes to the background, but not when a browser
# tab does: a run went straight on after the return, before the player had a finger on the screen.
# This passes the browser's own signal on as the same notification, so runs pause and progress is saved.
# (The sound is stopped by deploy/web_head.html, because Godot stands still while the tab is hidden.)

# Nobody steers while turning the phone either, so a run waits then, too. The app stays upright.

var listener: JavaScriptObject
var upright := true

func _ready() -> void:
	if not OS.has_feature("web"):
		return
	listener = JavaScriptBridge.create_callback(func(_event: Array) -> void: tell(int(JavaScriptBridge.eval("document.hidden?1:0",true))==1))
	JavaScriptBridge.get_interface("document").addEventListener("visibilitychange",listener)
	upright = _is_upright()
	get_window().size_changed.connect(_shape_changed)

func _is_upright() -> bool:
	var shape := get_viewport().get_visible_rect().size
	return shape.y>shape.x

func _shape_changed() -> void:
	if _is_upright()==upright:
		return
	upright = not upright
	if DisplayServer.is_touchscreen_available():
		tell(true)

func tell(away: bool) -> void:
	get_tree().root.propagate_notification(NOTIFICATION_APPLICATION_FOCUS_OUT if away else NOTIFICATION_APPLICATION_FOCUS_IN)
